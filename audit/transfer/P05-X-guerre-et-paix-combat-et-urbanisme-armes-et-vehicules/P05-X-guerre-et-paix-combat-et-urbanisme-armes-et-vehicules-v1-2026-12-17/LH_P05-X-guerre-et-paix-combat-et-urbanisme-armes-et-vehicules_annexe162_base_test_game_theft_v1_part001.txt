"""Behavioural regressions for concrete, resource-specific theft decisions.

These are game situations, not empirical assertions about criminal behaviour.
The paired cases change usable reserves or opportunities and inspect choices
and transfers.  They do not impose a target crime rate or prohibit theft.
"""
from copy import deepcopy
import unittest

from worldfit.game_core import GameWorld, create_world
from worldfit.game_links import decision_inputs


class ConcreteTheftContracts(unittest.TestCase):
    def situation(self, held=0):
        world = create_world(seed="theft-regression", population=3)
        actor = "person-0000"
        p = world.persons[actor]
        p["body"].update(water_ml=33500, energy_kj=20000, fatigue=0, sleep_debt=0)
        p["inventory"].update(water_ml=held, food_kj=2400)
        p["traits"]["weights"] = {course: (1000 if course == "survival" else 0)
                                  for course in p["traits"]["weights"]}
        p["extension"]["norms"]["do_not_steal"]["strength"] = 0
        # A closed legal route leaves drinking owned water and taking another
        # person's water as distinct alternatives. It is not a theft override.
        p["social"]["rights"].remove("water")
        for uid, other in world.persons.items():
            if uid != actor:
                other["inventory"].update(water_ml=1800, food_kj=8000)
                p["relations"][uid].update(attachment=200, trust=300)
        world._initial_totals = world._raw_totals()
        return world, actor

    def test_existing_water_changes_choice_from_theft_to_drinking(self):
        empty, actor = self.situation(held=0)
        supplied = GameWorld.from_snapshot(empty.snapshot())
        supplied.persons[actor]["inventory"]["water_ml"] = 700
        self.assertEqual(empty._choose(actor)["action"], "steal")
        self.assertEqual(supplied._choose(actor)["action"], "drink")

    def test_target_is_selected_for_the_needed_resource_not_mixed_units(self):
        world, actor = self.situation()
        food_holder, water_holder = "person-0001", "person-0002"
        world.persons[food_holder]["inventory"].update(water_ml=0, food_kj=8000)
        world.persons[water_holder]["inventory"].update(water_ml=1800, food_kj=0)
        choice = world._choose(actor)
        self.assertEqual(choice["action"], "steal")
        self.assertEqual(choice["target"], water_holder)
        self.assertEqual(choice["context"]["resource"], "water_ml")

    def test_tiny_obtainable_amount_is_less_valuable_than_useful_amount(self):
        tiny, actor = self.situation()
        useful = GameWorld.from_snapshot(tiny.snapshot())
        for uid in ("person-0001", "person-0002"):
            tiny.persons[uid]["inventory"]["water_ml"] = 1
        low = next(o for o in tiny.decision_options(actor) if o["action"] == "steal")
        high = next(o for o in useful.decision_options(actor) if o["action"] == "steal")
        self.assertLess(low["score"], high["score"])
        self.assertLess(low["context"]["expected_amount"], high["context"]["expected_amount"])
        self.assertNotEqual(tiny._choose(actor)["action"], "steal")
        self.assertEqual(useful._choose(actor)["action"], "steal")

    def test_planned_resource_does_not_change_with_a_later_need(self):
        world, actor = self.situation()
        choice = world._choose(actor)
        target = choice["target"]
        world._start_action(actor, choice, deliberated=True)
        before = deepcopy(world.persons[target]["inventory"])
        world.persons[actor]["body"].update(water_ml=41000, energy_kj=1000)
        world._finish_action(actor, "steal", target)
        outcome = world.persons[actor]["activity"]["last_outcome"]
        self.assertEqual(outcome["resource"], "water_ml")
        self.assertGreater(outcome["amount"], 0)
        self.assertLess(world.persons[target]["inventory"]["water_ml"], before["water_ml"])
        self.assertEqual(world.persons[target]["inventory"]["food_kj"], before["food_kj"])

    def test_remote_stock_cannot_create_a_theft_opportunity(self):
        world, actor = self.situation()
        for uid in ("person-0001", "person-0002"):
            world.persons[uid]["position"] = "workshop"
        before = world.decision_options(actor)
        world.persons["person-0001"]["inventory"]["water_ml"] = 100000
        self.assertEqual(world.decision_options(actor), before)
        self.assertFalse(next(o for o in before if o["action"] == "steal")["feasible"])

    def test_concrete_plan_survives_checkpoint_with_same_transfer(self):
        world, actor = self.situation()
        world._start_action(actor, world._choose(actor), deliberated=True)
        restored = GameWorld.from_snapshot(world.snapshot())
        world.run(4)
        restored.run(4)
        self.assertEqual(world.snapshot(), restored.snapshot())
        self.assertTrue(any(event["kind"] == "action_completed" and
                            event["facts"].get("action") == "steal" and
                            event["facts"].get("amount", 0) > 0 for event in world.events))

    def test_property_norm_exception_requires_critical_state_not_ordinary_need(self):
        world, actor = self.situation()
        p = world.persons[actor]
        p["extension"]["norms"]["do_not_steal"]["strength"] = 900
        p["body"]["water_ml"] = world.parameters["needs"]["water"]["enter"] - 1
        ordinary_need = decision_inputs(world, actor)["steal"]
        p["body"]["water_ml"] = world.parameters["body"]["critical_water_ml"] + 1
        before_emergency = decision_inputs(world, actor)["steal"]
        p["body"]["water_ml"] = world.parameters["body"]["critical_water_ml"] - 1
        emergency = decision_inputs(world, actor)["steal"]
        self.assertEqual(ordinary_need, before_emergency)
        self.assertGreater(emergency, ordinary_need)
        p["extension"]["norms"]["do_not_steal"]["exceptions"] = []
        without_exception = decision_inputs(world, actor)["steal"]
        self.assertEqual(without_exception, ordinary_need)


if __name__ == "__main__":
    unittest.main()
