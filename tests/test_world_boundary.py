"""Contract and failure witnesses for the P11 ordinary reservation boundary."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
import json
from multiprocessing import get_context
import os
from pathlib import Path
import signal
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from worldfit.world_boundary import (
    Authority, CALENDAR, Grant, Interval, MANDATES, OBSERVATIONS, Receipt, Refusal,
    Reservation, RIGHTS, Slot, Stamp, WorldBoundary,
)


KEY = "fixture:room"
SLOT = Slot("fixture:slot", KEY, Interval(10, 20), "fixture:seat", 2)
OWNER = Authority(KEY, "fixture:owner", "fixture:authority-source", Interval(0, 100))
MANDATE = Grant("fixture:mandate", "fixture:actor", KEY, Interval(0, 100))
RIGHT = replace(MANDATE, uid="fixture:right")
REQUEST = Reservation("fixture:request", MANDATE.actor_uid, MANDATE.uid, RIGHT.uid, KEY,
                      SLOT.uid, SLOT.version, SLOT.unit_uid, SLOT.capacity, 10)


def open_world(path, *, authorities=(OWNER,), slots=(SLOT,), mandates=(MANDATE,), rights=(RIGHT,)):
    return WorldBoundary.create(path, world_uid="fixture:world", authorities=authorities,
                                slots=slots, mandates=mandates, rights=rights)


def resolve(world, request=REQUEST, tick=3):
    return world.resolve(world.propose(request, tick=tick))


def interrupt_worker(path, stage):
    def stop_here(name):
        if name == stage:
            os.kill(os.getpid(), signal.SIGKILL)

    with WorldBoundary(path) as world:
        if stage == "after_receipt":
            receipt = world.engage(resolve(world), tick=3)
            world.notify(receipt, tick=3, hook=stop_here)
        else:
            world.engage(resolve(world), tick=3, hook=stop_here)


def journal(path):
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        return [{**dict(row), "payload": json.loads(row["payload"]), "fact": json.loads(row["fact"])}
                for row in db.execute("SELECT * FROM journal ORDER BY seq")]


def witness(case, **data):
    target = os.environ.get("P11_BOUNDARY_EVIDENCE")
    if target:
        with Path(target).open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"case": case, **data}, sort_keys=True) + "\n")


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "reference.sqlite"

    def state(self, world):
        return {"head": world.head(), "clock": world.clock().wire(), "balance": world.balance(SLOT.uid),
                "journal": journal(self.path), "observations": world.observe(REQUEST.actor_uid, tick=100)}

    def test_commit_exact_replay_and_conflicting_reuse(self):
        with open_world(self.path) as world:
            before = self.state(world)
            resolution = resolve(world)
            self.assertEqual(self.state(world), before)
            first = world.engage(resolution, tick=3)
            self.assertEqual(first.committed_at.wire(), {"tick": "3", "microstep": "0", "phase": "commit"})
            self.assertEqual(first.proposed_at.phase, "propose")
            self.assertEqual(first.resolved_at.phase, "resolve")
            self.assertEqual(first.authority, OWNER)
            self.assertEqual([read.schema_uid for read in first.reads], [CALENDAR, MANDATES, RIGHTS])
            after = self.state(world)
            self.assertEqual(len(after["journal"]), 1)
            self.assertEqual(after["head"][0], 1)
            self.assertEqual(after["balance"],
                             {"unit_uid": SLOT.unit_uid, "capacity": 2, "available": 0, "reserved": 2})
            self.assertEqual(world.engage(resolve(world, tick=50), tick=50), first)
            with self.assertRaisesRegex(Refusal, "^occurrence_conflict$"):
                resolve(world, replace(REQUEST, quantity=1), tick=50)
            self.assertEqual(self.state(world), after)
            witness("commit_and_replay", before=before, after=after, receipt=asdict(first),
                    exact_replay=True, changed_payload_refusal="occurrence_conflict")

    def test_refusals_do_not_change_any_committed_state(self):
        cases = [
            ("mandate_missing", replace(REQUEST, mandate_uid="unknown"), 3),
            ("right_missing", replace(REQUEST, right_uid="unknown"), 3),
            ("unit_mismatch", replace(REQUEST, unit_uid="fixture:seconds"), 3),
            ("insufficient_capacity", replace(REQUEST, quantity=3), 3),
            ("stale_version", replace(REQUEST, expected_version=1), 3),
            ("proposal_expired", replace(REQUEST, valid_until_tick=2), 3),
            ("slot_expired", replace(REQUEST, valid_until_tick=21), 11),
            ("slot_missing", replace(REQUEST, authority_key="unbound"), 3),
        ]
        with open_world(self.path) as world:
            before = self.state(world)
            for code, request, tick in cases:
                with self.subTest(code=code):
                    with self.assertRaisesRegex(Refusal, f"^{code}$"):
                        resolve(world, request, tick)
                    after = self.state(world)
                    self.assertEqual(after, before)
                    witness(code, before=before, after=after, request=asdict(request), tick=tick)
            world.engage(resolve(world), tick=3)
            before = self.state(world)
            conflict = replace(REQUEST, occurrence_uid="other", expected_version=1, quantity=1)
            with self.assertRaisesRegex(Refusal, "^reservation_conflict$"):
                resolve(world, conflict)
            after = self.state(world)
            self.assertEqual(after, before)
            witness("reservation_conflict", before=before, after=after, request=asdict(conflict))

    def test_admission_is_rechecked_at_commit(self):
        fixtures = [
            ("mandate_revoked", replace(MANDATE, revoked_at=4), RIGHT, REQUEST, 4),
            ("mandate_expired", replace(MANDATE, validity=Interval(0, 4)), RIGHT, REQUEST, 4),
            ("proposal_expired", MANDATE, RIGHT, replace(REQUEST, valid_until_tick=3), 4),
            ("slot_expired", MANDATE, RIGHT, replace(REQUEST, valid_until_tick=20), 11),
            ("clock_regression", MANDATE, RIGHT, REQUEST, 2),
        ]
        for index, (code, mandate, right, request, tick) in enumerate(fixtures):
            with self.subTest(code=code):
                self.path = self.path.with_name(f"guard-{index}.sqlite")
                with open_world(self.path, mandates=(mandate,), rights=(right,)) as world:
                    candidate = resolve(world, request)
                    before = self.state(world)
                    with self.assertRaisesRegex(Refusal, f"^{code}$"):
                        world.engage(candidate, tick=tick)
                    after = self.state(world)
                    self.assertEqual(after, before)
                    witness(f"commit_guard/{code}", before=before, after=after, attempted_tick=tick)
                    world.engage(candidate, tick=3)

    def test_right_covers_reserved_interval(self):
        for index, (code, right) in enumerate([
            ("right_expired", replace(RIGHT, validity=Interval(0, 19))),
            ("right_revoked", replace(RIGHT, revoked_at=19)),
        ]):
            self.path = self.path.with_name(f"right-{index}.sqlite")
            with open_world(self.path, rights=(right,)) as world:
                before = self.state(world)
                with self.assertRaisesRegex(Refusal, f"^{code}$"):
                    resolve(world)
                after = self.state(world)
                self.assertEqual(after, before)
                witness(code, before=before, after=after, right=asdict(right))

    def test_authority_exclusivity_and_half_open_turnover(self):
        new_owner = replace(OWNER, owner_uid="fixture:next-owner", source_uid="fixture:next-source",
                            validity=Interval(20, 100), version=1)
        with self.assertRaisesRegex(ValueError, "overlapping authority intervals"):
            open_world(self.path, authorities=(OWNER, new_owner))
        self.assertFalse(self.path.exists())
        adjacent = replace(OWNER, validity=Interval(0, 20))
        next_slot = replace(SLOT, uid="fixture:next-slot", interval=Interval(20, 30))
        with open_world(self.path, authorities=(adjacent, new_owner), slots=(SLOT, next_slot)) as world:
            self.assertEqual(world.engage(resolve(world), tick=3).authority, adjacent)
            future = replace(REQUEST, occurrence_uid="fixture:next", slot_uid=next_slot.uid,
                             valid_until_tick=30)
            before = self.state(world)
            with self.assertRaisesRegex(Refusal, "^authority_inactive$"):
                resolve(world, future, tick=19)
            after = self.state(world)
            self.assertEqual(after, before)
            receipt = world.engage(resolve(world, future, tick=20), tick=20)
            self.assertEqual(receipt.authority, new_owner)
            witness("authority_turnover", overlapping_binding_refused=True, early_refusal="authority_inactive",
                    before=before, after=after, next_receipt=asdict(receipt))

    def test_two_distinct_writers_only_one_reserves_the_same_version(self):
        self.check_race(same_occurrence=False)

    def test_two_retries_receive_the_same_receipt(self):
        self.check_race(same_occurrence=True)

    def check_race(self, same_occurrence):
        start = Barrier(2, timeout=10)
        other = REQUEST if same_occurrence else replace(REQUEST, occurrence_uid="fixture:other")

        def writer(request):
            with WorldBoundary(self.path) as world:
                resolution = resolve(world, request)
                start.wait()
                try:
                    return world.engage(resolution, tick=3)
                except Refusal as exc:
                    return exc.code

        with open_world(self.path) as world:
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(writer, [REQUEST, other]))
            if same_occurrence:
                self.assertIsInstance(results[0], Receipt)
                self.assertEqual(results[0], results[1])
            else:
                self.assertEqual(results.count("stale_version"), 1)
                self.assertEqual(sum(isinstance(item, Receipt) for item in results), 1)
            after = self.state(world)
            self.assertEqual(len(after["journal"]), 1)
            self.assertEqual(after["balance"]["reserved"], 2)
            witness("concurrent_" + ("retry" if same_occurrence else "distinct"),
                    outcomes=[asdict(item) if isinstance(item, Receipt) else item for item in results], after=after)

    def test_passive_observation_and_notification_follow_commit(self):
        with open_world(self.path) as world:
            seen = []

            def observe_during_write(stage):
                with WorldBoundary(self.path) as reader:
                    seen.append((stage, reader.observe(REQUEST.actor_uid, tick=100)))

            receipt = world.engage(resolve(world), tick=3, hook=observe_during_write)
            self.assertEqual(seen[:2], [("after_journal", []), ("before_commit", [])])
            data = seen[2][1]
            self.assertEqual(seen[2][0], "after_commit")
            self.assertEqual(data[0]["fact"]["schema_uid"], OBSERVATIONS)
            self.assertEqual(data[0]["fact"]["notification_at"],
                             {"tick": "3", "microstep": "0", "phase": "notify"})
            after = self.state(world)
            self.assertEqual(world.observe(REQUEST.actor_uid, tick=2), [])
            self.assertEqual(world.observe("unrelated-actor", tick=100), [])
            self.assertEqual(world.observe(REQUEST.actor_uid, tick=3), data)
            self.assertEqual(self.state(world), after)
            with self.assertRaisesRegex(Refusal, "^uncommitted_receipt$"):
                world.notify(replace(receipt, available_after=100), tick=3)
            outcomes = [world.notify(receipt, tick=tick) for tick in (2, 3, 5)]
            self.assertEqual(outcomes, ["not-due", "received", "duplicate"])
            self.assertEqual(self.state(world), after)
            witness("notification_and_passive_reads", visibility=seen, outcomes=outcomes, committed=after)

    @unittest.skipUnless(os.name == "posix" and hasattr(signal, "SIGKILL"), "requires POSIX process interruption")
    def test_process_interruption_and_recovery(self):
        for stage in ("before_commit", "after_commit", "after_receipt"):
            with self.subTest(stage=stage):
                self.path = self.path.with_name(f"{stage}.sqlite")
                with open_world(self.path) as world:
                    before = self.state(world)
                    anchor = world.source_anchor
                process = get_context("spawn").Process(target=interrupt_worker, args=(self.path, stage))
                process.start()
                process.join(20)
                if process.is_alive():
                    process.kill()
                    process.join()
                    self.fail(f"worker did not hit {stage}")
                self.assertEqual(process.exitcode, -signal.SIGKILL)
                with WorldBoundary(self.path, expected_anchor=anchor) as world:
                    recovered = self.state(world)
                    if stage == "before_commit":
                        self.assertEqual(recovered, before)
                    else:
                        self.assertEqual(len(recovered["journal"]), 1)
                        self.assertEqual(recovered["balance"]["reserved"], 2)
                    receipt = world.engage(resolve(world), tick=3)
                    outcome = world.notify(receipt, tick=3)
                    self.assertEqual(outcome, "duplicate" if stage == "after_receipt" else "received")
                    self.assertEqual(world.head()[0], 1)
                    witness("sigkill/" + stage, exitcode=process.exitcode, before=before, recovered=recovered,
                            after_retry=self.state(world), notification_retry=outcome)

    def test_exact_g1r_time_vector_and_near_int64_limit(self):
        # G1R reference stamp at 200 years, and the int64 upper bound.
        for tick in (6_307_200_000_000_000, (1 << 63) - 3):
            self.path = self.path.with_name(f"time-{tick}.sqlite")
            validity = Interval(tick - 1, tick + 2)
            slot = replace(SLOT, interval=Interval(tick, tick + 1))
            authority = replace(OWNER, validity=validity)
            mandate = replace(MANDATE, validity=validity)
            right = replace(RIGHT, validity=validity)
            request = replace(REQUEST, valid_until_tick=tick)
            with open_world(self.path, slots=(slot,), authorities=(authority,), mandates=(mandate,),
                            rights=(right,)) as world:
                receipt = world.engage(resolve(world, request, tick=tick), tick=tick)
                self.assertEqual(receipt.committed_at.wire(),
                                 {"tick": str(tick), "microstep": "0", "phase": "commit"})
            with WorldBoundary(self.path) as world:
                self.assertEqual(world.clock().tick, tick)
                self.assertEqual(world.engage(resolve(world, request, tick=tick), tick=tick), receipt)
                witness("exact_time", stamp=receipt.committed_at.wire(), journal=journal(self.path))

    def test_checkpoint_suffix_and_corrupted_prefix_or_outbox(self):
        with open_world(self.path, slots=(replace(SLOT, capacity=20),)) as world:
            for index in range(17):
                request = replace(REQUEST, occurrence_uid=f"fixture:series:{index}", quantity=1,
                                  expected_version=index)
                world.engage(resolve(world, request), tick=3)
            expected = self.state(world)
            anchor = world.source_anchor
        with sqlite3.connect(self.path) as db:
            checkpoints = db.execute("SELECT seq FROM checkpoints ORDER BY seq").fetchall()
        self.assertEqual(checkpoints, [(0,), (16,)])
        with WorldBoundary(self.path, expected_anchor=anchor) as world:
            self.assertEqual(self.state(world), expected)
            self.assertEqual(world.clock(), Stamp(3, 16, "commit"))
        with self.assertRaisesRegex(ValueError, "source anchor mismatch"):
            WorldBoundary(self.path, expected_anchor="different-source")
        with sqlite3.connect(self.path) as db:
            row = db.execute("SELECT * FROM outbox WHERE seq=2").fetchone()
            db.execute("DELETE FROM outbox WHERE seq=2")
        with self.assertRaisesRegex(ValueError, "incomplete durable outbox"):
            WorldBoundary(self.path)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO outbox VALUES (?,?,?,?)", row)
            db.execute("DELETE FROM journal WHERE seq=2")
        with self.assertRaisesRegex(ValueError, "broken causal prefix"):
            WorldBoundary(self.path)
        witness("checkpoint_recovery", head=expected["head"], checkpoints=checkpoints,
                clock=expected["clock"], balance=expected["balance"],
                refusals=["source anchor mismatch", "incomplete durable outbox", "broken causal prefix"])


if __name__ == "__main__":
    unittest.main()
