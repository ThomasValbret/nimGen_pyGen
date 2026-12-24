"""Replays of the bounded P05-J and P09 contrasts on the P11 journal."""
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_world_ports import command, fixture, order, slot
from worldfit import _p05j_h as h, _p05j_market_fixture as market
from worldfit.world_boundary import Authority, Interval, Refusal
from worldfit.world_circuits import WorldCircuits
from worldfit.world_ports import Port


def setup_world(path, loss=0, **storage):
    base, owners = fixture()
    registry = base[2].state
    registry["rule"]["scope"].extend([["dispatch", "J", "o1"], ["enroll", "J", "agenda"],
                                      ["practice", "J", "agenda"]])
    registry["rights"].append(registry["rights"][0] | {"id": "o1"})
    route = h.Transport(0, {"ab": h.Link("a", "b", 2, 1, 2, 0),
                            "bc": h.Link("b", "c", 2, 2, 3, loss)}, {}, {}, 20)
    extra = (
        Port("H", "cargo", "freight", "food", {"transport": asdict(route), "departures": {},
             "origin_tick": 1, "quantum_us": 1, "book_key": "F", "sites": {"s": "a", "b": "c"}}),
        Port("B", "B", "skill", None, {"holder": "b", "agenda": "D", "population": "E",
             "site": "N", "instrument": True, "score": "1/4", "start": 0, "end": 30, "activities": {}}),
    )
    ports = tuple(replace(p, state=market.open_book(10, 2)) if p.kind == "F" else p for p in base)
    bindings = tuple(Authority(p.authority_key, p.kind, "fixture:P09", Interval(0, 100)) for p in extra)
    return WorldCircuits.create(path, world_uid="P11", authorities=owners + bindings,
                                ports=ports + extra, **storage)


SHIP = command("shipment", "F", 1, "ship", {"order": "o1", "transport": "cargo",
                                            "route": ["ab", "bc"]}, permission=True)


def settle(arrival):
    return command("pay", "F", 2, "settle", {"arrival": arrival, "order": "o1"})


def seat(uid, version, start, end):
    return command(uid, "D", version, "enroll", {"skill": "B", "start": start, "end": end,
                   "quantity": 1, "unit_uid": "place"}, permission=True)


def act(uid="second", version=1, enrollment="seat2", completed=True):
    return command(uid, "B", version, "practice", {"enrollment": enrollment,
                   "completed": completed}, permission=True)


def revoke(tick):
    return command("revoke", "G", 0, "revoke_mandate", {"mandate_uid": "m", "receipt_tick": tick},
                   actor="registrar")


class Circuits(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "world.sqlite"
        self.w = setup_world(self.path)
        self.addCleanup(lambda: self.w.close())

    def witness(self, status, **data):
        if path := os.environ.get("P11_CIRCUIT_EVIDENCE"):
            with Path(path).open("a") as out:
                print(json.dumps(dict(case=self._testMethodName, status=status, head=self.w.head(),
                                      **data), sort_keys=True), file=out)

    def commit(self, request, tick):
        before = self.w.head()
        result = self.w.engage(self.w.resolve(self.w.propose(request, tick=tick)), tick=tick)
        row = asdict(result)
        row.pop("_fact")
        self.witness("replay" if before == self.w.head() else "commit", command=asdict(request),
                     receipt=row | {"fact": result.fact}, before=before, requested_tick=tick)
        return result

    def reject(self, request, tick, code, resolution=None):
        before = self.w.head()
        with self.assertRaises(Refusal) as failure:
            if resolution:
                self.w.engage(resolution, tick=tick)
            else:
                self.commit(request, tick)
        self.assertEqual(failure.exception.code, code)
        self.assertEqual(self.w.head(), before)
        self.witness("refused", code=code, before=before, command=asdict(request), requested_tick=tick)

    def reopen(self):
        head, anchor = self.w.head(), self.w.source_anchor
        self.w.close()
        self.w = WorldCircuits(self.path, expected_anchor=anchor)
        self.assertEqual(head, self.w.head())
        self.witness("restored", anchor=anchor)

    def advance(self, tick, **changes):
        request = command("h" + str(tick), "cargo", tick - 1, "advance", {"availability": changes})
        return self.commit(replace(request, owner_uid="H"), tick)

    def freight(self):
        self.commit(order("o1"), 1)
        self.commit(SHIP, 1)
        self.assertEqual(self.w.balance("F")["goods"]["food"]["in_transit"], 2)
        self.assertEqual(self.w.balance("cargo")["quantity"]["in_transit"], 2)

    def test_delayed_arrival_and_late_revocation(self):
        self.freight()
        self.commit(revoke(2), 2)
        self.advance(2)
        self.advance(3, bc=False)
        self.reopen()
        self.assertEqual(self.w.read("F")["state"]["orders"]["o1"]["shipment"], "shipment")
        self.advance(4, bc=True)
        self.reject(settle("h4"), 4, "arrival_unconfirmed")
        self.assertEqual(self.w.balance("F")["currency"]["X"]["reserved"], 6)
        self.advance(5)
        self.reject(settle("h4"), 5, "arrival_unconfirmed")
        paid = self.commit(settle("h5"), 5)
        self.reopen()
        self.assertEqual(paid, self.commit(settle("h5"), 6))
        self.reject(settle("h4"), 6, "occurrence_conflict")
        self.reject(replace(settle("h5"), occurrence_uid="other", expected_version=3), 6, "not_in_transit")
        book = self.w.read("F")["state"]
        self.assertEqual(book["money"], {"b|X": 4, "b|Y": 9, "c|X": 10, "s|X": 6})
        self.assertEqual(book["stock"]["b|food"], 2)
        self.assertEqual(self.w.balance("F")["currency"]["X"]["reserved"], 0)

    def test_shared_journal_open_route_and_two_practices(self):
        self.commit(seat("seat1", 0, 1, 5), 0)
        self.freight()
        self.advance(2)
        self.advance(3)
        self.commit(act("first", 0, "seat1"), 3)
        self.advance(4)
        self.assertEqual(self.commit(settle("h4"), 4).fact["amount"], 6)
        self.reject(act(), 5, "new_enrollment_required")
        issued = self.commit(seat("seat2", 1, 6, 9), 6)
        self.assertEqual(issued.fact["skill_version"], 1)
        self.assertEqual(self.w.read("B")["state"]["score"], "1/2")
        self.reject(act(completed=False), 7, "practice_unavailable")
        result = self.commit(act(), 7)
        self.assertEqual(result.fact["activity"]["enrollment_version"], issued.version)
        self.assertEqual(result.fact["score"], "2/3")
        self.reopen()
        self.assertEqual(result, self.commit(act(), 10))
        self.reject(act(completed=False), 10, "occurrence_conflict")
        self.reject(act("again", 2), 10, "already_consumed")
        self.assertEqual(len(self.w.read("B")["state"]["activities"]), 2)
        self.assertIsNotNone(self.w.receipt("pay"))

    def test_rollback_both_owners(self):
        self.commit(order("o1"), 1)
        before = self.w.head()
        resolution = self.w.resolve(self.w.propose(SHIP, tick=1))

        def cut(stage):
            if stage == "before_commit":
                raise RuntimeError("cut")

        with self.assertRaisesRegex(RuntimeError, "cut"):
            self.w.engage(resolution, tick=1, hook=cut)
        self.reopen()
        self.assertEqual(before, self.w.head())
        self.assertEqual([self.w.read(k)["version"] for k in ("F", "cargo")], [1, 0])
        self.assertIsNone(self.w.receipt("shipment"))
        self.witness("rollback", before=before)
        self.commit(SHIP, 1)

    def test_wrong_destination(self):
        self.commit(order("o1"), 1)
        self.reject(replace(SHIP, payload=SHIP.payload | {"route": ["ab"]}), 1, "destination_mismatch")

    def test_unqualified_loss(self):
        with setup_world(self.path.with_name("loss.sqlite"), loss=1) as world:
            self.w.close()
            self.w = world
            self.commit(order("o1"), 1)
            self.reject(SHIP, 1, "loss_policy_missing")

    def test_early_revocation(self):
        self.commit(revoke(0), 0)
        buy = order("o1")
        self.reject(replace(buy, permission=replace(buy.permission, expected_version=1)), 1, "permission_denied")

    def first(self):
        self.commit(seat("seat1", 0, 1, 5), 0)
        self.commit(act("first", 0, "seat1"), 3)

    def test_option_and_simple_reservation_do_not_enroll(self):
        self.first()
        self.reject(act(), 6, "new_enrollment_required")
        self.commit(slot("seat2", 1, start=6, end=9), 6)
        self.reject(act(), 7, "new_enrollment_required")

    def test_stale_skill(self):
        self.commit(seat("seat1", 0, 1, 5), 0)
        self.commit(seat("seat2", 1, 6, 9), 1)
        self.commit(act("first", 0, "seat1"), 3)
        self.reject(act(), 7, "stale_skill")

    def test_revocation_at_effect(self):
        self.first()
        self.commit(seat("seat2", 1, 6, 9), 6)
        pending = self.w.resolve(self.w.propose(act(), tick=7))
        self.commit(revoke(7), 7)
        self.reject(act(), 7, "stale_permission", pending)
        self.reject(replace(act(), permission=replace(act().permission, expected_version=1)),
                    7, "permission_denied")
        self.assertEqual(self.w.read("B")["state"]["score"], "1/2")
        self.assertIsNone(self.w.receipt("second"))

    def test_expiry_and_foreign_holder(self):
        self.first()
        self.commit(seat("seat2", 1, 6, 9), 6)
        self.reject(replace(act(), actor_uid="c"), 7, "seat_mismatch")
        self.reject(act(), 9, "practice_unavailable")

    def test_in_transit_is_not_present(self):
        self.commit(command("go", "H", 0, "dispatch", {"cargo": "b", "route": ["NS"],
                            "unit_uid": "person"}, permission=True), 0)
        self.commit(command("leave", "E", 0, "record_departure",
                            {"person_uid": "b", "transport_receipt": "go"}), 0)
        self.commit(seat("seat1", 0, 1, 5), 0)
        self.reject(act("first", 0, "seat1"), 3, "absent")

    def test_settlement_needs_committed_arrival(self):
        self.freight()
        self.reject(settle("future"), 4, "arrival_unconfirmed")
        self.reject(settle("shipment"), 4, "arrival_unconfirmed")
        self.reject(replace(settle("shipment"), actor_uid="c"), 4, "order_mismatch")
        self.assertEqual(self.w.read("F")["state"]["money"]["s|X"], 0)
