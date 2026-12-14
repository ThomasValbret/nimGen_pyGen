"""Regressions for an input arriving at a deferred-action boundary."""
from copy import deepcopy
import unittest

from worldfit.game_core import GameWorld, OCCUPYING_EVENTS, canonical_bytes, create_world


class MovementAdmissionContracts(unittest.TestCase):
    def planning_world(self):
        world = create_world("move-bug", population=2)
        actor = sorted(world.persons)[0]
        p = world.persons[actor]
        p["body"]["fatigue"] = 900
        p["body"]["sleep_debt"] = 900
        p["mind"]["stress"] = 900
        world.run(1, [{"tick": 0, "actor": actor, "kind": "assign", "activity": "rest"}])
        self.assertTrue(any(e["kind"] == "begin_action" and e["due"] == world.tick
                            and e["payload"]["actor"] == actor for e in world.pending))
        return world, actor

    def occupations(self, world, actor):
        return [e for e in world.pending if e["kind"] in OCCUPYING_EVENTS and e["payload"]["actor"] == actor]

    def test_move_at_begin_action_boundary_waits_and_eventually_arrives(self):
        world, actor = self.planning_world()
        world.step([{"tick": world.tick, "actor": actor, "kind": "move", "destination": "workshop"}])
        self.assertEqual(len(self.occupations(world, actor)), 1)
        self.assertEqual(self.occupations(world, actor)[0]["kind"], "action")
        self.assertEqual(len(world.persons[actor]["activity"]["move_requests"]), 1)
        self.assertFalse(any(e["kind"] == "move_started" and e["actor"] == actor for e in world.events))
        for _ in range(6):
            world.step()
            self.assertLessEqual(len(self.occupations(world, actor)), 1)
        starts = [e for e in world.events if e["kind"] == "move_started" and e["actor"] == actor]
        arrivals = [e for e in world.events if e["kind"] == "arrival" and e["actor"] == actor]
        self.assertEqual(len(starts), 1)
        self.assertEqual(starts[0]["facts"]["requested_tick"], 1)
        self.assertTrue(any(e["facts"]["destination"] == "workshop" for e in arrivals))
        self.assertEqual(world.persons[actor]["activity"]["move_requests"], [])

    def test_queued_busy_move_survives_snapshot_and_request_is_not_lost(self):
        world = create_world("move-during-work", population=2)
        actor = sorted(world.persons)[0]
        world.run(1, [{"tick": 0, "actor": actor, "kind": "assign", "activity": "work"}])
        self.assertGreater(world.persons[actor]["activity"]["busy_until"], world.tick)
        world.step([{"tick": 1, "actor": actor, "kind": "move", "destination": "clinic"}])
        self.assertEqual(len(world.persons[actor]["activity"]["move_requests"]), 1)
        restored = GameWorld.from_snapshot(world.snapshot())
        world.run(8)
        restored.run(8)
        self.assertEqual(canonical_bytes(world.snapshot()), canonical_bytes(restored.snapshot()))
        self.assertTrue(any(e["kind"] == "arrival" and e["actor"] == actor
                            and e["facts"]["destination"] == "clinic" for e in world.events))

    def test_invariant_detects_two_distinct_occupying_instances(self):
        world, actor = self.planning_world()
        original = self.occupations(world, actor)[0]
        duplicate = deepcopy(original)
        duplicate["id"] += ":forged-second-occupation"
        world.pending.append(duplicate)
        with self.assertRaisesRegex(AssertionError, "concurrent occupying"):
            world.assert_invariants()


if __name__ == "__main__":
    unittest.main()
