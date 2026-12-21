"""Technical contrasts for the shared journal with explicit fixture credentials."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from worldfit.civil_return import CONSENT, CivilReturn
from worldfit.world_boundary import Authority, Interval, MANDATES, OBSERVATIONS, RIGHTS, Refusal
from worldfit.world_ports import Command, Permission, Port

EVIDENCE = Path(__file__).resolve().parents[1] / "audit/implementation/civil_return"
SOURCE = json.loads((EVIDENCE / "source-prefix.json").read_text())
NOTICE = SOURCE["effect_uid"]
DECISION = SOURCE["decision_uid"]


def fixture(consent_changes=None, *, revocation_effect="emit", recognized=True):
    # These are explicit test inputs. The archived funding mandate is scoped
    # to research funding and provides no authority for this activity.
    scope = [["civil_activity", "fixture:J", "fixture:agenda"]]
    registry = {
        "version": 0, "rule": {"start": 0, "end": 10, "scope": scope},
        "rights": [{"id": "fixture:agenda", "subject": "delegate", "jurisdiction": "fixture:J",
                    "status": "recognized" if recognized else "claimed", "start": 0, "end": 10}],
        "mandates": {"fixture:M": {"principal": "registrar", "agent": "delegate", "start": 0, "end": 10,
                                  "scope": scope, "parent": None, "root_authorized": True}},
        "revocation_effect": revocation_effect,
        "civil_source": SOURCE | {"jurisdiction": "fixture:J"},
    }
    consent = {"holder": "delegate", "purpose": "activity", "start": 5, "end": 7, "revoked": False,
               "target": "fixture:agenda", "occurrence_uid": "D.activity:1",
               "issuer_uid": "fixture:consenting-party", "source_uid": "fixture:consent-document"}
    rows = (
        Port("G", "G", "fixture:registry", None, registry),
        Port("C", "C", "fixture:receiver", None, {"registry_key": "G"}),
        Port("D", "D", "fixture:agenda", "place", {
            "capacity": 1, "reservations": [],
            "civil_binding": {"receiver_key": "C", "mandate_uid": "fixture:M",
                              "consent": consent | (consent_changes or {})},
        }),
    )
    owners = tuple(Authority(row.authority_key, owner, "fixture:EXP-03", Interval(0, 10))
                   for row, owner in zip(rows, ("registrar", "inbox", "agenda-owner")))
    return rows, owners


def receive(occurrence="C.receive:1", *, actor="delegate", version=0, origin=NOTICE):
    return Command(occurrence, "C", "inbox", version, "receive_civil_notice", actor, {"origin": origin})


def activity(*, actor="delegate", version=0, registry_version=2, occurrence="D.activity:1"):
    return Command(occurrence, "D", "agenda-owner", version, "civil_activity", actor,
                   {"start": 5, "end": 6, "quantity": 1, "unit_uid": "place",
                    "receipt_uid": "C.receive:1", "attestation_uid": "fixture:D-execution"},
                   Permission("G", registry_version, "fixture:M", "fixture:J"))


class CivilReturnTests(unittest.TestCase):
    def open(self, **config):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "civil.sqlite"
        rows, owners = fixture(**config)
        self.world = CivilReturn.create(self.path, world_uid="fixture:EXP-03", authorities=owners, ports=rows)
        self.addCleanup(self.world.close)
        self.trace = []

    def prefix(self):
        for uid, phase, version in ((DECISION, "decision", 0), (NOTICE, "effect", 1)):
            self.commit(Command(uid, "G", "registrar", version,
                                "record_civil_" + phase, "registrar", {}), SOURCE[phase + "_tick"])
        self.assert_prefix()

    def commit(self, request, tick, world=None):
        world = world or self.world
        try:
            result = world.engage(world.resolve(world.propose(request, tick=tick)), tick=tick)
        except Refusal as exc:
            self.trace.append({"command": asdict(request), "tick": tick, "refusal": exc.code})
            raise
        self.trace.append({"command": asdict(request), "committed": result.committed_at.wire(),
                           "fact": result.fact, "version": result.version, "head": world.head()})
        return result

    def snapshot(self):
        return {"head": self.world.head(), "state": self.world._store.restore(),
                "journal": [dict(row) | {"payload": json.loads(row["payload"]), "fact": json.loads(row["fact"])}
                            for row in self.world._store.db.execute("SELECT * FROM journal ORDER BY seq")]}

    def reject(self, code, operation):
        before = self.snapshot()
        with self.assertRaises(Refusal) as failure:
            operation()
        self.assertEqual(failure.exception.code, code)
        after = self.snapshot()
        self.assertEqual(before, after)
        self.trace.append({"refusal": code, "head_before": before["head"], "head_after": after["head"]})

    def assert_prefix(self):
        self.assertEqual(self.world.cases("G"), [{
            "id": "case", "source_uid": SOURCE["source_uid"],
            "decision_uid": DECISION, "decision": SOURCE["decision"],
            "effect_uid": NOTICE, "effect": SOURCE["effect"],
        }])
        self.assertEqual(self.world.receipt(DECISION).fact["decision"], SOURCE["decision"])
        self.assertEqual(self.world.receipt(NOTICE).fact["effect"], SOURCE["effect"])

    def witness(self, *, before=None, views=None):
        self.assert_prefix()
        self.assertEqual(self.world._store.verify_archive(), self.world.head()[0])
        if path := os.environ.get("P11_CIVIL_RETURN_EVIDENCE"):
            with Path(path).open("a", encoding="utf-8") as file:
                file.write(json.dumps({"test": self._testMethodName, "before": before,
                                       "after": self.snapshot(), "operations": self.trace, "views": views},
                                      sort_keys=True) + "\n")

    def test_delayed_addressed_notice_and_single_activity(self):
        self.open()
        self.prefix()
        before = self.snapshot()
        self.reject("notice_not_due", lambda: self.commit(receive(), 4))
        self.reject("addressed_receipt_missing", lambda: self.commit(activity(), 4))
        self.assertEqual(self.world.civil_view("C", "delegate", tick=4), [])
        self.assertEqual(self.world.balance("D", tick=5)["reserved"], 0)

        accepted = self.commit(receive(), 5)
        fact = self.commit(activity(), 5)
        self.assertLess(accepted.committed_at.microstep, fact.committed_at.microstep)
        self.assertEqual(fact.fact["activity"]["decision_uid"], DECISION)
        self.assertEqual(fact.fact["activity"]["effect_uid"], NOTICE)
        self.assertEqual(fact.fact["activity"]["notice_receipt_uid"], accepted.occurrence_uid)
        self.assertEqual(fact.fact["activity"]["consent_source_uid"], "fixture:consent-document")
        self.assertEqual({read.schema_uid: read.version for read in fact.reads
                          if read.schema_uid in {CONSENT, OBSERVATIONS, RIGHTS, MANDATES}},
                         {CONSENT: 0, OBSERVATIONS: 1, RIGHTS: 2, MANDATES: 2})
        self.assertEqual(self.world.balance("D", tick=5)["reserved"], 1)
        self.assertEqual(self.world.civil_view("C", "delegate", tick=4), [])
        self.witness(before=before, views={str(t): self.world.civil_view("C", "delegate", tick=t)
                                           for t in (4, 5)})

    def test_other_audience_and_wrong_origin(self):
        self.open()
        self.prefix()
        before = self.snapshot()
        self.reject("outside_notice_audience", lambda: self.commit(receive(actor="other"), 5))
        self.reject("notice_unavailable", lambda: self.commit(receive(origin=DECISION), 5))
        self.commit(receive(), 5)
        self.reject("addressed_receipt_missing", lambda: self.commit(activity(actor="other"), 5))
        self.assertEqual(self.world.civil_view("C", "other", tick=5), [])
        self.assertEqual(self.world.observe("other", tick=5), [])
        self.assertIsNone(self.world.read("D")["state"]["civil_activity"])
        self.assertEqual(self.world.balance("D", tick=5)["reserved"], 0)
        self.witness(before=before, views={"other": [], "delegate": self.world.civil_view("C", "delegate", tick=5)})

    def test_notice_copy_and_reopened_activity_replay(self):
        self.open()
        self.prefix()
        accepted = self.commit(receive(), 5)
        before = self.snapshot()
        self.assertEqual(self.commit(receive(), 5), accepted)
        self.reject("notice_already_received", lambda: self.commit(receive("C.copy", version=1), 5))
        result = self.commit(activity(), 5)
        committed = self.world.head()
        with CivilReturn(self.path, expected_anchor=self.world.source_anchor) as reopened:
            self.assertEqual(self.commit(activity(), 6, reopened), result)
            self.assertEqual(reopened.head(), committed)
        self.reject("occurrence_conflict", lambda: self.commit(
            replace(activity(), payload=activity().payload | {"quantity": 2}), 5))
        self.reject("civil_consent_missing", lambda: self.commit(activity(occurrence="D.copy", version=1), 5))
        self.assertEqual(len(self.world.civil_view("C", "delegate", tick=6)), 1)
        self.assertEqual(self.world.balance("D", tick=5)["reserved"], 1)
        self.witness(before=before)

    def test_revocation_between_receipt_and_commit_at_equal_tick(self):
        for policy in ("emit", "receipt"):
            with self.subTest(policy=policy):
                self.open(revocation_effect=policy)
                self.prefix()
                self.commit(receive(), 5)
                before = self.snapshot()
                prepared = self.world.resolve(self.world.propose(activity(), tick=5))
                self.commit(Command("G.revoke", "G", "registrar", 2, "revoke_mandate",
                                    "registrar", {"mandate_uid": "fixture:M", "receipt_tick": 5}), 5)
                self.reject("stale_permission", lambda: self.world.engage(prepared, tick=5))
                self.reject("permission_denied", lambda: self.commit(activity(registry_version=3), 5))
                self.assertEqual(len(self.world.civil_view("C", "delegate", tick=5)), 1)
                self.assertEqual(self.world.read("D")["state"]["reservations"], [])
                self.assertIsNone(self.world.read("D")["state"]["civil_activity"])
                self.witness(before=before)

    def test_consent_right_and_owner_are_independent(self):
        for changes in ({"holder": "other"}, {"purpose": "research"}, {"revoked": True},
                        {"target": "other"}, {"start": 6}):
            with self.subTest(changes=changes):
                self.open(consent_changes=changes)
                self.prefix()
                self.commit(receive(), 5)
                self.reject("civil_consent_missing", lambda: self.commit(activity(), 5))
                self.witness()

        self.open(recognized=False)
        self.prefix()
        self.commit(receive(), 5)
        self.reject("permission_denied", lambda: self.commit(activity(), 5))
        self.reject("foreign_owner", lambda: self.commit(replace(activity(), owner_uid="other"), 5))
        self.reject("civil_mandate_mismatch", lambda: self.commit(
            replace(activity(), permission=Permission("G", 2, "fixture:M", "foreign")), 5))
        raw_reservation = {key: activity().payload[key] for key in ("start", "end", "quantity", "unit_uid")}
        self.reject("civil_activity_required", lambda: self.commit(
            replace(activity(), action="reserve_slot", payload=raw_reservation), 5))
        self.assertEqual(self.world.read("D")["state"]["reservations"], [])
        self.witness()

    def test_rollback_and_concurrent_same_occurrence(self):
        self.open()
        self.prefix()
        self.commit(receive(), 5)
        before = self.snapshot()
        prepared = self.world.resolve(self.world.propose(activity(), tick=5))

        def interrupted(stage):
            if stage == "before_commit":
                raise RuntimeError(stage)

        with self.assertRaisesRegex(RuntimeError, "before_commit"):
            self.world.engage(prepared, tick=5, hook=interrupted)
        self.assertEqual(before, self.snapshot())
        self.trace.append({"rollback": "before_commit", "head": before["head"]})
        barrier = Barrier(2)

        def writer():
            with CivilReturn(self.path, expected_anchor=self.world.source_anchor) as connection:
                barrier.wait(timeout=10)
                return connection.engage(prepared, tick=5)

        with ThreadPoolExecutor(max_workers=2) as pool:
            receipts = list(pool.map(lambda _: writer(), range(2)))
        self.assertEqual(receipts[0], receipts[1])
        self.assertEqual(self.world.head()[0], before["head"][0] + 1)
        self.assertEqual(self.world.balance("D", tick=5)["reserved"], 1)
        self.trace.append({"concurrent_writers": 2, "receipt": receipts[0].fact})
        self.witness(before=before)
