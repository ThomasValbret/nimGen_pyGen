"""Bounded D witnesses for EXP-02 while the A return port remains open."""

from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_world_ports import command, fixture, order, slot
from worldfit.world_boundary import CALENDAR, MAX_TICK, Interval, Refusal
from worldfit.world_care import DeclaredCareDemand, propose_care_window
from worldfit.world_circuits import WorldCircuits


MINUTE = 60_000_000
WINDOW = Interval(6 * MINUTE, 9 * MINUTE)
TEMPLATE = {"assistance": {"skill": "care", "minutes": 1}}  # P05-J and P09 fixture
PRIMARY = DeclaredCareDemand("need:primary", "b", "episode:primary", "assistance", 2, 1)
INDEPENDENT = DeclaredCareDemand("need:independent", "b", "episode:independent", "assistance", 1, 1)


def witness(case, status, **data):
    if destination := os.environ.get("P11_CARE_EVIDENCE"):
        with Path(destination).open("a", encoding="utf-8") as stream:
            print(json.dumps({"case": case, "status": status, **data}, sort_keys=True), file=stream)


def receipt_record(receipt):
    row = asdict(receipt)
    del row["_fact"]
    return row | {"fact": receipt.fact}


class CarePlanning(unittest.TestCase):
    def test_explicit_demand_is_preserved_in_exact_proposal(self):
        primary = propose_care_window(PRIMARY, TEMPLATE, window=WINDOW, start=WINDOW.start)
        independent = propose_care_window(INDEPENDENT, TEMPLATE, window=WINDOW, start=primary.interval.end)
        self.assertEqual(primary.interval, Interval(6 * MINUTE, 8 * MINUTE))
        self.assertEqual(independent.interval, Interval(8 * MINUTE, 9 * MINUTE))
        self.assertEqual((primary.demand, independent.demand), (PRIMARY, INDEPENDENT))
        self.assertEqual(primary.skill, TEMPLATE["assistance"]["skill"])
        witness(self._testMethodName, "proposed", template=TEMPLATE, window=asdict(WINDOW),
                proposals=[asdict(primary), asdict(independent)])

    def test_zero_declared_count_has_no_candidate(self):
        demand = replace(PRIMARY, count=0)
        self.assertIsNone(propose_care_window(demand, TEMPLATE, window=WINDOW, start=WINDOW.start))
        witness(self._testMethodName, "no_task", demand=asdict(demand))

    def test_rejects_missing_recipe_outside_window_and_premature_date(self):
        cases = (
            (PRIMARY, {}, WINDOW, WINDOW.start, "care_recipe_missing"),
            (PRIMARY, TEMPLATE, WINDOW, 8 * MINUTE, "outside_care_window"),
            (PRIMARY, TEMPLATE, WINDOW, 5 * MINUTE, "outside_care_window"),
            (replace(PRIMARY, declared_at=WINDOW.start + 1), TEMPLATE, WINDOW, WINDOW.start,
             "before_care_demand"),
            (PRIMARY, TEMPLATE, Interval(MAX_TICK - 1, MAX_TICK), MAX_TICK - 1,
             "outside_care_window"),
        )
        for demand, template, window, start, code in cases:
            with self.subTest(code=code, start=start):
                with self.assertRaises(Refusal) as failure:
                    propose_care_window(demand, template, window=window, start=start)
                self.assertEqual(failure.exception.code, code)
                witness(self._testMethodName, "refused", code=code, demand=asdict(demand),
                        template=template, window=asdict(window), start=start)

    def test_duration_and_count_are_typed(self):
        for value in (True, -1, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    replace(PRIMARY, count=value)
                with self.assertRaises(ValueError):
                    propose_care_window(PRIMARY, {"assistance": {"skill": "care", "minutes": value}},
                                        window=WINDOW, start=WINDOW.start)
                witness(self._testMethodName, "invalid_input", value=value)


class OwnerJournal(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "care.sqlite"
        inputs, owners = fixture()
        # Run the inherited authorization and agenda on the canonical minute scale.
        registry = inputs[2].state
        for row in (registry["rule"], *registry["rights"], *registry["mandates"].values()):
            row["end"] = 10 * MINUTE
        owners = [replace(owner, validity=Interval(0, 10 * MINUTE)) for owner in owners]
        self.world = WorldCircuits.create(self.path, world_uid="EXP-02:declared-demand",
                                          authorities=owners, ports=inputs)
        self.addCleanup(lambda: self.world.close())

    def commit(self, request, tick=1):
        return self.world.engage(self.world.resolve(self.world.propose(request, tick=tick)), tick=tick)

    def refuse(self, code, request, tick=1):
        before = self.world.head()
        with self.assertRaises(Refusal) as failure:
            self.commit(request, tick)
        self.assertEqual(failure.exception.code, code)
        self.assertEqual(self.world.head(), before)
        witness(self._testMethodName, "refused", code=code, command=asdict(request), tick=tick,
                head_before=before, head_after=self.world.head())

    def test_agenda_receipt_and_financial_hold_stay_independent(self):
        financial = self.commit(order("stock-hold"))
        balances = self.world.balance("F")
        primary = propose_care_window(PRIMARY, TEMPLATE, window=WINDOW, start=WINDOW.start)
        independent = propose_care_window(INDEPENDENT, TEMPLATE, window=WINDOW, start=primary.interval.end)
        receipts = []
        for version, plan in enumerate((primary, independent)):
            request = slot(f"slot:{version}", version, start=plan.interval.start, end=plan.interval.end)
            receipt = self.commit(request)
            head = self.world.head()
            self.assertEqual(self.commit(request), receipt)
            self.assertEqual(self.world.head(), head)
            self.assertEqual(receipt.authority.authority_key, "D")
            self.assertEqual(receipt.reads[0].schema_uid, CALENDAR)
            self.assertEqual(receipt.committed_at.tick, plan.demand.declared_at)
            receipts.append(receipt_record(receipt))
        self.assertEqual(financial.authority.authority_key, "F")
        self.assertEqual(self.world.receipt("stock-hold"), financial)
        self.assertEqual(self.world.balance("F"), balances)
        availability = [self.world.balance("D", tick=tick) for tick in (WINDOW.start, 8 * MINUTE, WINDOW.end)]
        self.assertEqual([row["available"] for row in availability], [0, 0, 1])
        anchor, head = self.world.source_anchor, self.world.head()
        self.world.close()
        self.world = WorldCircuits(self.path, expected_anchor=anchor)
        self.assertEqual(self.world.head(), head)
        self.assertEqual(self.world.balance("F"), balances)
        self.assertEqual(self.world.receipt("stock-hold"), financial)
        witness(self._testMethodName, "committed_and_replayed", head=head,
                demands=[asdict(PRIMARY), asdict(INDEPENDENT)], agenda_receipts=receipts,
                book_receipt=receipt_record(financial),
                agenda_balances=availability, book_balance_before=balances,
                book_balance_after=self.world.balance("F"))

    def test_capacity_foreign_owner_and_unit_refusals(self):
        primary = propose_care_window(PRIMARY, TEMPLATE, window=WINDOW, start=WINDOW.start)
        independent = propose_care_window(INDEPENDENT, TEMPLATE, window=WINDOW, start=WINDOW.start)
        self.commit(slot("slot:primary", start=primary.interval.start, end=primary.interval.end))
        competing = slot("slot:independent", 1, start=independent.interval.start, end=independent.interval.end)
        self.refuse("owner_refused", competing)
        self.refuse("foreign_owner", replace(competing, owner_uid="F"))
        self.refuse("unit_mismatch", replace(competing, payload=competing.payload | {"unit_uid": "food"}))
        self.assertIsNone(self.world.receipt(competing.occurrence_uid))
        witness(self._testMethodName, "uncovered", demand=asdict(independent.demand), reason="capacity",
                agenda=self.world.read("D"))

    def test_revocation_and_receipt_as_demand_refused(self):
        financial = self.commit(order("stock-hold"))
        request = slot("slot:primary", start=WINDOW.start, end=8 * MINUTE)
        self.refuse("invalid_payload", replace(request, payload=request.payload | {"effect": financial.occurrence_uid}))
        self.refuse("unsupported_action", replace(request, action="reevaluate_need"))
        self.commit(command("revoke", "G", 0, "revoke_mandate", {"mandate_uid": "m", "receipt_tick": 2},
                            actor="registrar"), 2)
        self.refuse("stale_permission", request, 2)
        self.refuse("permission_denied", replace(request, permission=replace(request.permission, expected_version=1)), 2)
        self.assertIsNone(self.world.receipt(request.occurrence_uid))
        self.assertEqual(self.world.read("D")["state"]["reservations"], [])
        self.assertEqual(self.world.receipt("stock-hold"), financial)
