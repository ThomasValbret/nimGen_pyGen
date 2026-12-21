from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from worldfit import _p05g_jurisdiction as g
from worldfit.civil_jurisdiction import CivilJurisdiction, InitialFact, PORT_UID, Relation
from worldfit.world_boundary import Authority, Interval, Refusal


AUTHORITY = Authority("fixture:case", "fixture:registry", "fixture:charter", Interval(0, 100), 1)
FACT = InitialFact("fixture:fact", AUTHORITY.authority_key, "fixture:observed-action", 2,
                   "Observation initiale de l’acte dans le commun")
JURISDICTION = "fixture:jurisdiction-A"
ACT = "record_relation"
MANDATE = "fixture:delegated-mandate"
RELATION = Relation("fixture:relation-occurrence", "fixture:delegate", MANDATE, JURISDICTION,
                    FACT.uid, "fixture:infraction", "fixture:sanction", "fixture:procedure")
SCOPE = [[ACT, JURISDICTION, FACT.case_uid]]
RULE = {"start": 0, "end": 100, "scope": SCOPE}
RIGHT = {"id": FACT.case_uid, "subject": RELATION.actor_uid, "jurisdiction": JURISDICTION,
         "status": "recognized", "start": 0, "end": 100}


def fixture_mandates(policy):
    root = {"principal": AUTHORITY.owner_uid, "agent": "fixture:official", "start": 0, "end": 100,
            "scope": SCOPE, "parent": None, "root_authorized": True}
    child = {"principal": root["agent"], "agent": RELATION.actor_uid, "start": 10, "end": 80,
             "scope": SCOPE, "parent": "fixture:root-mandate"}
    ledger = {"version": 2, "mandates": {"fixture:root-mandate": root, MANDATE: child}}
    return g.revoke(ledger, 2, MANDATE, child["principal"], 20, 30, policy)["mandates"]


class CivilJurisdictionTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.db = Path(temporary.name) / "relation.sqlite"

    def create(self, *, policy="emit", **changes):
        config = {"world_uid": "fixture:civil", "authority": AUTHORITY, "jurisdiction_uid": JURISDICTION,
                  "act_uid": ACT, "initial_fact": FACT, "rule": RULE, "mandates": fixture_mandates(policy),
                  "rights": [RIGHT]}
        return CivilJurisdiction.create(self.db, **(config | changes))

    def snapshot(self, register):
        with closing(sqlite3.connect(self.db)) as db:
            entries = db.execute("SELECT seq, occurrence, stamp, payload, fact FROM journal ORDER BY seq").fetchall()
            outbox_count = db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
        return {"head": register.head(), "fact": asdict(register.initial_fact()),
                "journal": [[seq, uid, tick, json.loads(delta), json.loads(fact)]
                            for seq, uid, tick, delta, fact in entries], "outbox_count": outbox_count}

    def evidence(self, label, **result):
        if destination := os.environ.get("P11_CIVIL_EVIDENCE"):
            with Path(destination).open("a", encoding="utf-8") as file:
                print(json.dumps({"case": label, **result}, ensure_ascii=False, sort_keys=True), file=file)

    def refused(self, register, relation, tick, reason, label):
        before = self.snapshot(register)
        with self.assertRaises(Refusal) as failure:
            register.commit(relation, tick=tick)
        self.assertEqual(failure.exception.code, reason)
        after = self.snapshot(register)
        self.assertEqual(after, before)
        self.evidence(label, requested=asdict(relation), tick=tick, refusal=reason,
                      before_head=before["head"], after=after)

    def test_in_jurisdiction_receipt_replay_and_initial_fact(self):
        with self.create() as register:
            before = self.snapshot(register)
            self.assertEqual(register.qualify(RELATION, tick=10), AUTHORITY)
            self.assertEqual(self.snapshot(register), before)
            receipt = register.commit(RELATION, tick=19)
            after = self.snapshot(register)
            self.assertEqual(receipt["schema_uid"], PORT_UID)
            self.assertEqual(receipt["authority"], asdict(AUTHORITY))
            self.assertEqual(receipt["relation"], asdict(RELATION))
            self.assertEqual(receipt["committed_at"], {"tick": "19", "microstep": "0", "phase": "commit"})
            self.assertEqual(after["fact"], before["fact"])
            self.assertEqual(after["outbox_count"], 0)
            self.assertEqual(after["journal"][0][4]["receipt"], receipt)
            self.assertEqual(after["head"][0], 1)
            self.assertEqual(register.commit(RELATION, tick=30), receipt)
            self.assertEqual(self.snapshot(register), after)
            anchor = register.source_anchor
        with CivilJurisdiction(self.db, expected_anchor=anchor) as reopened:
            self.assertEqual(reopened.commit(RELATION, tick=31), receipt)
            self.assertEqual(self.snapshot(reopened), after)
            self.evidence("admitted_replayed_reopened", before=before, after=after, receipt=receipt)

    def test_same_fact_outside_jurisdiction(self):
        with self.create() as register:
            outside = replace(RELATION, jurisdiction_uid="fixture:jurisdiction-B")
            self.refused(register, outside, 19, "outside_jurisdiction", "outside_jurisdiction")

    def test_commit_revalidates_qualification_at_each_effective_time(self):
        for policy, boundary in (("emit", 20), ("receipt", 30)):
            with self.subTest(policy=policy):
                self.db = self.db.with_name(f"{policy}.sqlite")
                mandates = fixture_mandates(policy)
                with self.create(policy=policy) as register:
                    before = self.snapshot(register)
                    owner = register.qualify(RELATION, tick=boundary - 1)
                    self.assertEqual(owner, AUTHORITY)
                    self.assertEqual(self.snapshot(register), before)
                    self.evidence(f"qualified_before_{policy}", tick=boundary - 1, mandate=mandates[MANDATE],
                                  authority=asdict(owner), before=before)
                    self.refused(register, RELATION, boundary, "competence_denied", f"revoked_at_{policy}")
                    self.refused(register, RELATION, boundary + 1, "competence_denied", f"revoked_after_{policy}")

    def test_duplicate_relation_and_conflicting_replay(self):
        with self.create() as register:
            register.commit(RELATION, tick=12)
            conflict = replace(RELATION, sanction_uid="fixture:different-sanction")
            self.refused(register, conflict, 13, "occurrence_conflict", "conflicting_replay")
            duplicate = replace(RELATION, occurrence_uid="fixture:other-occurrence")
            self.refused(register, duplicate, 13, "relation_already_committed", "duplicate_relation")

    def test_scope_and_recognized_right_are_required(self):
        with self.create(rights=[RIGHT | {"status": "claimed"}]) as register:
            self.refused(register, RELATION, 19, "right_missing", "claim_without_recognized_right")
            self.refused(register, replace(RELATION, actor_uid="fixture:other-actor"), 19,
                         "competence_denied", "mandate_holder_mismatch")
            self.refused(register, replace(RELATION, fact_uid="fixture:other-fact"), 19,
                         "fact_unavailable", "unknown_fact")

    def test_owner_binding_and_half_open_interval(self):
        foreign = fixture_mandates("emit")
        foreign["fixture:root-mandate"]["principal"] = "fixture:unrelated-registry"
        with self.assertRaisesRegex(ValueError, "different owner"):
            self.create(mandates=foreign)
        self.assertFalse(self.db.exists())
        with self.create(authority=replace(AUTHORITY, validity=Interval(11, 19))) as register:
            self.refused(register, RELATION, 10, "authority_inactive", "owner_before_interval")
            self.refused(register, RELATION, 19, "authority_inactive", "owner_at_interval_end")

    def test_failure_before_commit_preserves_fact_and_allows_retry(self):
        def interrupt(stage):
            if stage == "before_commit":
                raise RuntimeError("fixture: interrupted before commit")

        with self.create() as register:
            before = self.snapshot(register)
            with self.assertRaisesRegex(RuntimeError, "interrupted before commit"):
                register.commit(RELATION, tick=12, hook=interrupt)
            rollback = self.snapshot(register)
            self.assertEqual(rollback, before)
            register.commit(RELATION, tick=12)
            after = self.snapshot(register)
            self.assertEqual(after["head"][0], 1)
            self.assertEqual(after["fact"], before["fact"])
            self.evidence("rollback_and_retry", before=before, rollback=rollback, after=after)

    def test_concurrent_retries_have_one_commit(self):
        with self.create() as store:
            anchor = store.source_anchor
            before = self.snapshot(store)
        barrier = Barrier(2, timeout=5)

        def commit():
            with CivilJurisdiction(self.db, expected_anchor=anchor) as register:
                barrier.wait()
                return register.commit(RELATION, tick=12)

        with ThreadPoolExecutor(max_workers=2) as pool:
            left, right = tuple(pool.map(lambda _: commit(), range(2)))
        self.assertEqual(left, right)
        with CivilJurisdiction(self.db, expected_anchor=anchor) as register:
            after = self.snapshot(register)
        self.assertEqual(after["head"][0], 1)
        self.assertEqual(after["fact"], before["fact"])
        self.evidence("concurrent_retry", before=before, after=after, left=left, right=right)
