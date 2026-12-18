"""Independent material contracts for the social routine adapter.

Each regression follows an observed defect: an action must spend time or
resources, a paid service must remain available, and a displayed cost must
affect the corresponding balance. Numerical settings below are controlled
game fixtures, not empirical estimates. The tests do not prescribe a plot.
"""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from worldfit.social_life import create_social_world


ROOT = Path(__file__).resolve().parents[1]
F, H = "person-0000", "person-0001"


def fixture():
    result = json.loads((ROOT / "data/game/social_household.json").read_text())
    result["initial_inputs"] = []
    return result


def actor_spec(config, uid):
    return next(person for person in config["persons"] if person["id"] == uid)


def social_events(world, kind, actor=None):
    return [event for event in world.events
            if event["kind"] == "social_" + kind and
            (actor is None or event["actor"] == actor)]


class SocialTimeAndWorkContracts(unittest.TestCase):
    def test_a_night_of_rest_recovers_fatigue_and_sleep_debt(self):
        world = create_social_world(seed="material-sleep", config=fixture())
        body = world.persons[F]["body"]
        body.update(fatigue=500, sleep_debt=500)
        world.run(6)
        self.assertLess(body["fatigue"], 500)
        self.assertLess(body["sleep_debt"], 500)
        self.assertTrue(world.conservation_report()["ok"])

    def test_one_hour_of_wages_is_counted_once_in_the_income_flow(self):
        world = create_social_world(seed="material-wages", config=fixture())
        start = world.profile(F)["work"]["start"]
        world.run(start)
        before = world.accounts[F]
        world.run(1)
        paid = world.accounts[F] - before
        self.assertGreater(paid, 0, "The positive control must actually earn wages")
        self.assertEqual(world.persons[F]["flows"]["income"], paid)
        self.assertEqual(world.social["attendance_hours"][F], 1)
        self.assertTrue(world.conservation_report()["ok"])

    def test_illness_counts_each_missed_scheduled_hour_only_once(self):
        world = create_social_world(seed="material-absence", config=fixture())
        world.persons[F]["body"]["integrity"] = 100
        start = world.profile(F)["work"]["start"]
        world.run(start + 1)
        self.assertEqual(world.social["missed_work_hours"][F], 1)
        world.run(1)
        self.assertEqual(world.social["missed_work_hours"][F], 2)
        self.assertEqual(world.social["attendance_hours"][F], 0)

    def test_resting_ill_at_the_workplace_does_not_count_as_paid_work(self):
        world = create_social_world(seed="material-sick-at-work", config=fixture())
        world.run(world.profile(F)["work"]["start"] + 1)
        self.assertEqual(world.persons[F]["position"], world.profile(F)["work"]["place"])
        world.persons[F]["body"]["integrity"] = 100
        money = world.accounts[F]
        attendance = world.social["attendance_hours"][F]
        absence = world.social["missed_work_hours"][F]
        world.run(1)
        self.assertEqual(world.persons[F]["activity"]["current"], "rest")
        self.assertEqual(world.accounts[F], money)
        self.assertEqual(world.social["attendance_hours"][F], attendance)
        self.assertEqual(world.social["missed_work_hours"][F], absence + 1)

    def test_a_dead_copresent_person_cannot_participate_in_confrontation(self):
        world = create_social_world(seed="material-dead-target", config=fixture())
        world.persons[F]["body"]["integrity"] = 0
        world._death(F, shortage=True)
        world.run(1, actions=[{"kind": "social.confront", "actor": H, "target": F, "tick": 0}])
        self.assertEqual(social_events(world, "confrontation"), [])
        self.assertFalse(world.persons[F]["alive"])
        self.assertEqual(world.social["attendance_hours"][F], 0)


class SocialMaterialAccessContracts(unittest.TestCase):
    def test_a_paid_housing_offer_cannot_be_taken_without_funds(self):
        cfg = fixture()
        actor_spec(cfg, F)["money"] = 0
        cfg["housing_offers"] = {"rental": {"vacancies": 1, "entry_cost": 3000}}
        world = create_social_world(seed="material-housing-funds", config=cfg)
        old_home = world.persons[F]["home"]
        before_accounts = deepcopy(world.accounts)
        world._separate(F, H, [])
        self.assertEqual(world.persons[F]["home"], old_home)
        self.assertEqual(world.accounts, before_accounts)
        self.assertFalse(world.profile(F)["separated"])
        self.assertEqual(social_events(world, "separation"), [])

    def test_one_vacancy_cannot_supply_two_separate_homes(self):
        cfg = fixture()
        actor_spec(cfg, F)["money"] = 3000
        cfg["housing_offers"] = {"rental": {"vacancies": 1, "entry_cost": 3000}}
        world = create_social_world(seed="material-housing-capacity", config=cfg)
        old_f_home = world.persons[F]["home"]
        old_h_home = world.persons[H]["home"]
        institution_before = world.accounts["institution"]
        world._separate(F, H, [])
        self.assertNotEqual(world.persons[F]["home"], old_f_home)
        self.assertEqual(world.accounts[F], 0)
        self.assertEqual(world.accounts["institution"], institution_before + 3000)
        h_money = world.accounts[H]
        world._separate(H, F, [])
        self.assertEqual(world.persons[H]["home"], old_h_home)
        self.assertEqual(world.accounts[H], h_money)
        self.assertEqual(len(social_events(world, "separation")), 1)
        self.assertTrue(world.conservation_report()["ok"])

    def test_an_extra_childcare_purchase_extends_paid_time(self):
        world = create_social_world(seed="material-childcare-extension", config=fixture())
        world.run(1, actions=[{"tick": 0, "kind": "social.childcare", "actor": H, "hours": 10}])
        home = world.persons[H]["home"]
        first_until = world.social["childcare_until"][home]
        money = world.accounts[H]
        world.run(1, actions=[{"tick": 1, "kind": "social.childcare", "actor": H, "hours": 1}])
        self.assertEqual(world.social["childcare_until"][home], first_until + 1)
        self.assertEqual(money - world.accounts[H], world.social_parameters["childcare_cost_per_hour"])
        self.assertTrue(world.conservation_report()["ok"])

    def test_incoming_provisions_are_not_ordered_and_paid_for_twice(self):
        world = create_social_world(seed="material-incoming-supply", config=fixture())
        # Isolate two daily purchasing passes with one beneficiary absent.
        # No consumption happens between these passes; the cargo is already
        # owned and paid for, although delivery awaits the recipient.
        world.persons[F]["position"] = "garden"
        world._dispatch_supply()
        incoming_before = {resource: sum(event["cargo"].get(resource, 0)
                           for event in world.pending
                           if event["kind"] == "social_provision" and event["payload"]["actor"] == F)
                           for resource in ("water_ml", "food_kj")}
        self.assertTrue(all(amount > 0 for amount in incoming_before.values()))
        world.tick = 24
        world._process_pending()
        money = world.accounts[F]
        world._dispatch_supply()
        incoming_after = {resource: sum(event["cargo"].get(resource, 0)
                          for event in world.pending
                          if event["kind"] == "social_provision" and event["payload"]["actor"] == F)
                          for resource in ("water_ml", "food_kj")}
        self.assertEqual(incoming_after, incoming_before)
        self.assertEqual(world.accounts[F], money)
        self.assertTrue(world.conservation_report()["ok"])

    def test_separation_really_removes_access_to_spouses_supply_budget(self):
        cfg = fixture()
        actor_spec(cfg, F)["money"] = 0
        actor_spec(cfg, F)["work"]["active"] = False
        # A finite zero-fee public offer isolates budget-sharing from the
        # separate question of financing a deposit (covered above).
        cfg["housing_offers"] = {"rental": {"vacancies": 1, "entry_cost": 0}}
        shared = create_social_world(seed="material-pooling", config=cfg)
        separated = create_social_world(seed="material-pooling", config=cfg)
        separated._separate(F, H, [])
        self.assertTrue(separated.profile(F)["separated"])
        shared.run(2)
        separated.run(2)
        for resource in ("water_ml", "food_kj"):
            self.assertGreater(shared.persons[F]["inventory"][resource],
                               separated.persons[F]["inventory"][resource], resource)
        spouse_payments = sum(event["facts"].get("payments", {}).get(H, 0)
                              for event in social_events(shared, "provisions_arrived", F))
        self.assertGreater(spouse_payments, 0)
        self.assertLess(shared.accounts[H], separated.accounts[H])
        self.assertTrue(shared.conservation_report()["ok"])
        self.assertTrue(separated.conservation_report()["ok"])


class SocialInheritedInputContracts(unittest.TestCase):
    def test_inherited_move_is_executed_or_rejected_atomically(self):
        world = create_social_world(seed="material-legacy-move", config=fixture())
        before = world.snapshot()
        try:
            world.run(3, actions=[{"tick": 0, "kind": "move", "actor": F,
                                    "destination": "garden", "delay": 1}])
        except ValueError:
            self.assertEqual(world.snapshot(), before)
            return
        arrivals = [event for event in world.events if event["actor"] == F and
                    event["kind"] in {"arrival", "social_arrival"} and
                    event["facts"].get("place", event["facts"].get("destination")) == "garden"]
        self.assertTrue(arrivals, "Accepted movement must produce a material arrival")
        self.assertTrue(all(event["tick"] >= 1 for event in arrivals))
        self.assertTrue(any(action["kind"] == "move" for action in world.book))

    def test_unsupported_inherited_activity_cannot_commit_a_valid_prefix(self):
        world = create_social_world(seed="material-unsupported-activity", config=fixture())
        before = world.snapshot()
        with self.assertRaises(ValueError):
            world.run(1, actions=[
                {"tick": 0, "kind": "social.childcare", "actor": H, "hours": 3},
                {"tick": 0, "kind": "assign", "actor": F, "activity": "care", "target": H},
            ])
        self.assertEqual(world.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
