"""G4-D04 reference guard and replay through the public entry points."""

from dataclasses import asdict
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_world_ports import fixture, slot
from worldfit.game_core import canonical_bytes
from worldfit.social_life import EmploymentContention, SocialWorld
from worldfit.world_boundary import Refusal
from worldfit.world_ports import Command, WorldPorts


FIRST, SECOND = "person-0002", "person-0003"
REFUSAL = "contention de poste sans politique ratifiée"


def world_with_vacancy():
    world = SocialWorld(seed="g5-employment", config={"initial_inputs": []})
    world.profile(SECOND)["work"]["active"] = False
    return world


def application(actor, transport_id=None, *, tick=0):
    action = {"kind": "social.job_join", "actor": actor, "tick": tick}
    if transport_id is not None:
        action["id"] = transport_id
    return action


def employment(snapshot):
    return [contract for contract in snapshot["contracts"].values() if contract["kind"] == "employment"]


def sample(snapshot):
    social = snapshot["environment"]["social_life"]
    return {
        "sha256": sha256(canonical_bytes(snapshot)).hexdigest(),
        "tick": snapshot["tick"],
        "jobs": social["jobs"],
        "candidate_work": {uid: social["profiles"][uid]["work"] for uid in (FIRST, SECOND)},
        "employment": employment(snapshot),
        "events": [event for event in snapshot["events"] if event["type"] in
                   {"social_employment_started", "social_application_rejected"}],
        "event_count": len(snapshot["events"]),
        "scheduled_inputs": snapshot["scheduled_inputs"],
        "applied_ids": snapshot["applied_ids"],
        "book_hashes": snapshot["book_hashes"],
        "input_seq": snapshot["input_seq"],
    }


def witness(case, status, **data):
    if path := os.environ.get("P11_EMPLOYMENT_EVIDENCE"):
        with Path(path).open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"case": case, "status": status, **data}, sort_keys=True) + "\n")


class EmploymentTests(unittest.TestCase):
    def assert_atomic_refusal(self, world, submit, actions, *, case, **axes):
        before = world.snapshot()
        with self.assertRaises(EmploymentContention) as failure:
            submit(actions)
        after = world.snapshot()
        self.assertEqual(str(failure.exception), REFUSAL)
        self.assertEqual(canonical_bytes(after), canonical_bytes(before))
        witness(case, "refused", inputs=actions, before=sample(before), after=sample(after),
                reason=str(failure.exception), **axes)

    def assert_one_award(self, world, actor):
        after = sample(world.snapshot())
        self.assertEqual(after["jobs"]["studio"]["vacancies"], 0)
        self.assertTrue(after["candidate_work"][actor]["active"])
        self.assertEqual([contract["employee"] for contract in after["employment"]], [actor])
        started = [event for event in after["events"] if event["type"] == "social_employment_started"]
        self.assertEqual(len(started), 1)
        self.assertEqual(started[0]["actor"], actor)
        self.assertEqual(started[0]["audience"], [actor])
        return after

    def test_both_candidates_succeed_alone_under_each_transport_name(self):
        for actor in (FIRST, SECOND):
            with self.subTest(actor=actor):
                outcomes = {}
                for name in ("a", "z"):
                    world = world_with_vacancy()
                    before = sample(world.snapshot())
                    action = application(actor, name)
                    world.step([action])
                    after = self.assert_one_award(world, actor)
                    self.assertEqual(after["tick"], 1)
                    outcomes[name] = (after["employment"], after["jobs"], after["candidate_work"])
                    witness("single_candidate", "awarded", inputs=[action], before=before, after=after)
                self.assertEqual(outcomes["a"], outcomes["z"])

    def test_contested_vacancy_refuses_both_orders_and_both_transport_assignments(self):
        for reversed_order, renamed in product((False, True), repeat=2):
            with self.subTest(reversed_order=reversed_order, renamed=renamed):
                world = world_with_vacancy()
                names = ("z", "a") if renamed else ("a", "z")
                actions = [application(FIRST, names[0]), application(SECOND, names[1])]
                if reversed_order:
                    actions.reverse()
                self.assert_atomic_refusal(world, world.step, actions, case="contested_vacancy",
                                           reversed_order=reversed_order, renamed=renamed)

    def test_existing_queue_and_unrelated_prefix_survive_refusal(self):
        world = world_with_vacancy()
        world.schedule_inputs([application(FIRST, "queued")])
        actions = [{"kind": "social.consent", "actor": FIRST, "target": SECOND, "allowed": False},
                   application(SECOND), application(SECOND, tick=5)]
        for entry, submit in (("schedule_inputs", world.schedule_inputs), ("step", world.step),
                              ("run", lambda batch: world.run(1, actions=batch))):
            with self.subTest(entry=entry):
                self.assert_atomic_refusal(world, submit, actions, case="mixed_batch", entry=entry)

    def test_due_conflict_replays_after_serializing_future_inputs(self):
        world = world_with_vacancy()
        actions = [application(FIRST, "a", tick=2), application(SECOND, "z", tick=2)]
        world.run(1, actions=actions)
        checkpoint = canonical_bytes(world.snapshot())
        resumed = SocialWorld.from_snapshot(json.loads(checkpoint))
        for runtime in (world, resumed):
            runtime.step()
        self.assertEqual(canonical_bytes(world.snapshot()), canonical_bytes(resumed.snapshot()))
        for entry, runtime in (("continuous", world), ("restored", resumed), ("retry", resumed)):
            with self.subTest(entry=entry):
                self.assert_atomic_refusal(runtime, runtime.step, [], case="due_conflict",
                                           entry=entry, checkpoint=sha256(checkpoint).hexdigest())

    def test_single_pending_application_replays_and_cannot_consume_twice(self):
        world = world_with_vacancy()
        action = application(FIRST, "first", tick=2)
        world.run(1, actions=[action])
        checkpoint = world.snapshot()
        resumed = SocialWorld.from_snapshot(json.loads(canonical_bytes(checkpoint)))
        world.run(2)
        resumed.run(2)
        self.assertEqual(canonical_bytes(world.snapshot()), canonical_bytes(resumed.snapshot()))
        after = self.assert_one_award(resumed, FIRST)
        self.assertEqual(after["tick"], 3)
        witness("single_pending_resume", "awarded", inputs=[action], before=sample(checkpoint),
                after=after, continuous=sample(world.snapshot()))
        repeat = application(FIRST, "first", tick=3)
        before = resumed.snapshot()
        with self.assertRaisesRegex(ValueError, "Duplicate input id") as failure:
            resumed.step([repeat])
        self.assertEqual(canonical_bytes(resumed.snapshot()), canonical_bytes(before))
        witness("duplicate_input", "refused", inputs=[repeat], reason=str(failure.exception),
                before=sample(before), after=sample(resumed.snapshot()))

        other = application(SECOND, "other", tick=3)
        resumed.step([other])
        final = self.assert_one_award(resumed, FIRST)
        rejected = [event for event in final["events"] if event["type"] == "social_application_rejected"]
        self.assertEqual([event["actor"] for event in rejected], [SECOND])
        self.assertFalse(final["candidate_work"][SECOND]["active"])
        witness("depleted_vacancy", "application_rejected", inputs=[other], before=after, after=final)

    def test_same_tick_schedule_cannot_bypass_guard_by_renaming(self):
        for name in ("a", "z"):
            with self.subTest(name=name):
                world = world_with_vacancy()
                world.profile(SECOND)["work"]["place"] = "administration"
                actions = [application(FIRST, "b"), application(SECOND, "c"),
                           {"kind": "social.change_schedule", "actor": SECOND,
                            "place": "studio", "id": name}]
                self.assert_atomic_refusal(world, world.step, actions, case="schedule_convergence")

    def test_capacity_without_contention_preserves_both_admissions(self):
        for separate_workplaces in (False, True):
            with self.subTest(separate_workplaces=separate_workplaces):
                world = world_with_vacancy()
                jobs = world.social["jobs"]
                if separate_workplaces:
                    world.profile(SECOND)["work"]["place"] = "administration"
                    jobs["administration"] = jobs["studio"].copy()
                else:
                    jobs["studio"]["vacancies"] = 2
                before = sample(world.snapshot())
                actions = [application(FIRST), application(SECOND)]
                world.step(actions)
                after = sample(world.snapshot())
                self.assertEqual({contract["employee"] for contract in after["employment"]}, {FIRST, SECOND})
                self.assertEqual(len(after["employment"]), 2)
                self.assertTrue(all(job["vacancies"] == 0 for job in after["jobs"].values()))
                witness("capacity_sufficient", "awarded", inputs=actions, before=before, after=after,
                        separate_workplaces=separate_workplaces)

    def test_engine01_reservation_does_not_authorize_employment(self):
        ports, owners = fixture()
        with TemporaryDirectory() as directory:
            with WorldPorts.create(Path(directory) / "ports.sqlite", world_uid="producer-reference",
                                   authorities=owners, ports=ports) as world:
                agenda = slot()
                reservation = world.engage(world.resolve(world.propose(agenda, tick=0)), tick=0)
                before = world.head()
                action = Command("employment", agenda.authority_key, agenda.owner_uid, reservation.version,
                                 "social.job_join", agenda.actor_uid, {}, agenda.permission)
                with self.assertRaises(Refusal) as failure:
                    world.propose(action, tick=0)
                self.assertEqual(failure.exception.code, "unsupported_action")
                self.assertEqual(world.head(), before)
                self.assertIsNone(world.receipt(action.occurrence_uid))
                witness("engine01_boundary", "refused", inputs=asdict(action), before=before,
                        after=world.head(), reason=failure.exception.code, reservation=reservation.fact,
                        employment_receipt=world.receipt(action.occurrence_uid))
