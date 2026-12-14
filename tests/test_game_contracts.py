"""Independent contracts for the approximate individual game simulation.

The numerical fixtures in this module are game/test conventions.  A passing
test is evidence about the implemented simulator, not an empirical claim
about human behaviour.  In particular, changing an input journal or a trace
of causes alone never counts as changing a mechanical outcome.
"""

import copy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from worldfit.game_core import GameWorld, create_world


ROOT = Path(__file__).resolve().parents[1]


def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def walk(value, path="$"):
    yield path, value
    if isinstance(value, dict):
        for key in sorted(value):
            yield from walk(value[key], path + "." + str(key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk(child, path + "[" + str(index) + "]")


class GameReplayContracts(unittest.TestCase):
    def test_seed_and_no_input_replay_byte_exactly(self):
        first = create_world(seed="review-replay", population=6)
        second = create_world(seed="review-replay", population=6)
        first.run(12)
        second.run(12)
        self.assertEqual(canonical_bytes(first.snapshot()),
                         canonical_bytes(second.snapshot()))

    def test_snapshot_is_a_detached_json_value(self):
        world = create_world(seed="review-snapshot", population=4)
        before = canonical_bytes(world.snapshot())
        snap = world.snapshot()
        snap["tick"] = 987654
        self.assertEqual(canonical_bytes(world.snapshot()), before)
        self.assertEqual(json.loads(canonical_bytes(world.snapshot())),
                         world.snapshot())

    def test_state_contains_no_binary_floats(self):
        world = create_world(seed="review-numbers", population=4)
        world.run(8)
        offenders = [path for path, value in walk(world.snapshot())
                     if isinstance(value, float)]
        self.assertEqual(offenders, [], "Runtime state must use exact JSON representations")

    def test_resume_preserves_future_inputs_and_event_queue(self):
        whole = create_world(seed="review-resume", population=6)
        segmented = create_world(seed="review-resume", population=6)
        actor = sorted(whole.persons)[0]
        inputs = [
            {"tick": 0, "actor": actor, "kind": "assign", "activity": "rest"},
            {"tick": 7, "actor": actor, "kind": "assign", "activity": "work"},
        ]
        whole.run(12, actions=copy.deepcopy(inputs))
        segmented.run(5, actions=copy.deepcopy(inputs))
        # Round-trip through canonical JSON as a saved game would: dictionary
        # insertion order must not become an accidental part of the simulator.
        restored = GameWorld.from_snapshot(json.loads(canonical_bytes(segmented.snapshot())))
        restored.run(7)
        self.assertEqual(canonical_bytes(whole.snapshot()),
                         canonical_bytes(restored.snapshot()))

    def test_input_book_retains_its_existing_prefix(self):
        world = create_world(seed="review-book", population=4)
        actor = sorted(world.persons)[0]
        world.run(2, actions=[{"tick": 0, "actor": actor,
                               "kind": "assign", "activity": "rest"}])
        prefix = copy.deepcopy(world.book)
        self.assertTrue(prefix)
        world.run(3, actions=[{"tick": 2, "actor": actor,
                               "kind": "assign", "activity": "work"}])
        self.assertEqual(world.book[:len(prefix)], prefix)


class GameInputContracts(unittest.TestCase):
    def test_negative_resource_transfer_is_rejected_without_state_change(self):
        world = create_world(seed="review-invalid-quantity", population=4)
        actor, target = sorted(world.persons)[:2]
        before = canonical_bytes(world.snapshot())
        invalid = {"tick": 0, "actor": actor, "target": target,
                   "kind": "transfer", "resource": "water_ml", "amount": -1}
        with self.assertRaises(ValueError):
            world.run(1, actions=[invalid])
        self.assertEqual(canonical_bytes(world.snapshot()), before)


class GameLinkContracts(unittest.TestCase):
    def test_all_catalogue_identifiers_are_projected_without_mutating_the_world(self):
        from worldfit.game_links import project_all

        catalogue = json.loads((ROOT / "data/catalogue/individual_compilation.json").read_text())
        expected = {item["id"] for item in catalogue["items"]}
        world = create_world(seed="review-catalogue", population=4)
        world.run(3)
        before = canonical_bytes(world.snapshot())
        projection = project_all(world, sorted(world.persons)[0])
        self.assertEqual(set(projection), expected)
        self.assertEqual(canonical_bytes(world.snapshot()), before)
        # Presence is a shape check only; it is deliberately not called an
        # incidence certificate for the 158 named variables.
        self.assertEqual([key for key, value in projection.items() if value is None], [])

    def test_indexed_variables_preserve_an_indexed_structure(self):
        from worldfit.game_links import project_all

        world = create_world(seed="review-indexes", population=4)
        projection = project_all(world, sorted(world.persons)[0])
        for item, value in projection.items():
            if "[" in item:
                with self.subTest(item=item):
                    self.assertIsInstance(value, (dict, list),
                                          "An indexed family must not silently collapse to one scalar")

    def test_normalised_affect_views_obey_their_original_domains(self):
        from worldfit.game_links import project_all

        world = create_world(seed="review-domains", population=4, scenario="shortage")
        world.run(8)
        for actor in sorted(world.persons):
            projection = project_all(world, actor)
            for name in ("charge_stress", "colere", "curiosite", "fatigue", "joie", "peur"):
                with self.subTest(actor=actor, variable=name):
                    value = Fraction(projection["individu." + name])
                    self.assertGreaterEqual(value, 0)
                    self.assertLessEqual(value, 1)


class GameAtomicInputContracts(unittest.TestCase):
    def test_invalid_extension_is_rejected_before_journalling(self):
        for invalid_kind in ("unknown_action", "unknown_exposure"):
            world = create_world(seed="review-invalid-extension", population=2)
            actor = sorted(world.persons)[0]
            invalid = {"tick": 0, "actor": actor, "kind": "extension.does_not_exist"}
            if invalid_kind == "unknown_exposure":
                invalid.update(kind="extension.protection", exposure="does_not_exist", value=500)
            before = canonical_bytes(world.snapshot())
            with self.subTest(case=invalid_kind), self.assertRaises(ValueError):
                world.run(1, actions=[invalid])
            self.assertEqual(canonical_bytes(world.snapshot()), before)

    def test_unknown_actor_is_rejected_without_state_change(self):
        world = create_world(seed="review-invalid-person", population=4)
        before = canonical_bytes(world.snapshot())
        with self.assertRaises(ValueError):
            world.run(1, actions=[{"tick": 0, "actor": "missing-person",
                                   "kind": "assign", "activity": "rest"}])
        self.assertEqual(canonical_bytes(world.snapshot()), before)

    def test_past_action_is_rejected_without_state_change(self):
        world = create_world(seed="review-invalid-time", population=4)
        world.run(2)
        actor = sorted(world.persons)[0]
        before = canonical_bytes(world.snapshot())
        with self.assertRaises(ValueError):
            world.run(1, actions=[{"tick": 1, "actor": actor,
                                   "kind": "assign", "activity": "rest"}])
        self.assertEqual(canonical_bytes(world.snapshot()), before)

    def test_invalid_batch_cannot_partially_commit_valid_prefix(self):
        world = create_world(seed="review-invalid-batch", population=4)
        actor, target = sorted(world.persons)[:2]
        before = canonical_bytes(world.snapshot())
        inputs = [
            {"tick": 0, "actor": actor, "kind": "assign", "activity": "rest"},
            {"tick": 0, "actor": actor, "target": target,
             "kind": "transfer", "resource": "water_ml", "amount": -1},
        ]
        with self.assertRaises(ValueError):
            world.run(1, actions=inputs)
        self.assertEqual(canonical_bytes(world.snapshot()), before)


class GameConservationContracts(unittest.TestCase):
    def test_supply_transit_consumption_lending_and_repayment_balance_each_tick(self):
        world = create_world(seed="review-balances", population=4)
        actor, target = sorted(world.persons)[:2]
        actions = [
            {"tick": 0, "kind": "deliver_water", "amount": 1500, "delay": 3},
            {"tick": 0, "kind": "deliver_food", "amount": 2000, "delay": 3},
            {"tick": 0, "kind": "deliver_medicine", "amount": 2, "delay": 3},
            {"tick": 0, "actor": actor, "target": target, "kind": "lend",
             "amount": 100, "delay": 2, "due": 24},
            {"tick": 0, "actor": actor, "target": target, "kind": "transfer",
             "resource": "water_ml", "amount": 100, "delay": 3},
            {"tick": 4, "actor": target, "target": actor, "kind": "repay",
             "amount": 40, "delay": 2},
        ]
        world.run(1, actions=actions)
        self.assertTrue(any(key.startswith("escrow:") for key in world.accounts))
        self.assertTrue(any(event["cargo"] for event in world.pending))
        for _ in range(8):
            report = world.conservation_report()
            self.assertTrue(report["ok"])
            for quantity in ("water_ml", "energy_kj", "medicine_doses", "money_tokens", "debt"):
                self.assertEqual(report[quantity]["residual"], 0)
            world.step()
        debts = [contract for contract in world.contracts.values() if contract["kind"] == "debt"]
        self.assertEqual(len(debts), 1)
        self.assertEqual(debts[0]["principal"], 60)
        self.assertEqual(debts[0]["credit"], -debts[0]["debit"])

    def test_fabricated_resource_is_detected(self):
        world = create_world(seed="review-corrupt-stock", population=2)
        world.environment["resource_pool"]["water_ml"] += 1
        with self.assertRaisesRegex(AssertionError, "Conservation"):
            world.assert_invariants()

    def test_rewritten_book_entry_is_detected(self):
        world = create_world(seed="review-corrupt-book", population=2)
        actor = sorted(world.persons)[0]
        world.run(1, actions=[{"tick": 0, "actor": actor, "kind": "assign", "activity": "rest"}])
        world.book[0]["activity"] = "work"
        with self.assertRaisesRegex(AssertionError, "rewritten"):
            world.assert_invariants()

    def test_duplicate_active_object_instance_is_detected(self):
        world = create_world(seed="review-duplicate-object", population=2)
        key = sorted(world.objects)[0]
        world.objects["impossible-second-owner"] = copy.deepcopy(world.objects[key])
        with self.assertRaisesRegex(AssertionError, "multiple active instances"):
            world.assert_invariants()

    def test_contending_requests_cannot_spend_the_same_water_twice(self):
        world = create_world(seed="review-contention", population=2,
                             parameters={"transport": {"channel_capacity_ml": 700},
                                         "initial": {"pool_water_ml": 1000}})
        actors = sorted(world.persons)
        actions = [{"tick": 0, "actor": uid, "kind": "assign", "activity": "fetch_water"}
                   for uid in actors]
        world.run(1, actions=actions)
        allocated = [event for event in world.events if event["kind"] == "water_allocation"]
        self.assertEqual(len(allocated), 2)
        self.assertEqual(sum(event["facts"]["amount"] for event in allocated), 700)
        self.assertEqual(sum(event["facts"]["amount"] > 0 for event in allocated), 1)
        self.assertTrue(any(event["facts"]["denied"] > 0 for event in allocated))
        pending_water = [event for event in world.pending if event["kind"] == "water"]
        self.assertEqual(sum(event["cargo"]["water_ml"] for event in pending_water), 700)
        self.assertEqual(world.conservation_report()["water_ml"]["residual"], 0)


class GameInformationContracts(unittest.TestCase):
    def test_promise_trust_changes_after_receipt_of_the_result(self):
        world = create_world(seed="review-promise-delay", population=2)
        actor, target = sorted(world.persons)
        initial_trust = world.persons[target]["relations"][actor]["trust"]
        actions = [{"tick": tick, "actor": uid, "kind": "assign", "activity": "rest"}
                   for tick in range(4) for uid in (actor, target)]
        actions.append({"tick": 0, "actor": actor, "target": target, "kind": "promise",
                        "resource": "water_ml", "amount": 100, "due": 1})
        world.run(3, actions=actions)
        self.assertEqual(world.persons[target]["relations"][actor]["promises_kept"], 0)
        self.assertEqual(world.persons[target]["relations"][actor]["trust"], initial_trust)
        self.assertTrue(any(event["kind"] == "promise_notice" for event in world.pending))
        world.step()
        self.assertEqual(world.persons[target]["relations"][actor]["promises_kept"], 1)
        self.assertGreater(world.persons[target]["relations"][actor]["trust"], initial_trust)
        self.assertTrue(world.conservation_report()["ok"])

    def test_transfer_emits_no_arrival_before_transport_delay(self):
        world = create_world(seed="review-transfer-delay", population=2)
        actor, target = sorted(world.persons)
        world.run(3, actions=[{"tick": 0, "actor": actor, "target": target,
                              "kind": "transfer", "resource": "water_ml", "amount": 100, "delay": 3}])
        self.assertFalse(any(event["kind"] == "transfer_completed" for event in world.events))
        self.assertTrue(any(event["kind"] == "transfer" for event in world.pending))
        world.step()
        arrivals = [event for event in world.events if event["kind"] == "transfer_completed"]
        self.assertEqual(len(arrivals), 1)
        self.assertEqual(arrivals[0]["tick"], 3)
        self.assertEqual(arrivals[0]["facts"]["amount"], 100)

    def test_message_updates_a_belief_only_after_its_delay(self):
        world = create_world(seed="review-info-delay", population=2)
        actor, target = sorted(world.persons)
        proposition = "review_private_signal"
        world.run(3, actions=[{"tick": 0, "actor": actor, "target": target,
                              "kind": "inform", "proposition": proposition, "value": 0, "delay": 3}])
        self.assertNotIn(proposition, world.persons[target]["mind"]["beliefs"])
        world.step()
        self.assertIn(proposition, world.persons[target]["mind"]["beliefs"])
        self.assertLess(world.persons[target]["mind"]["beliefs"][proposition], 500)

    def test_broken_information_channel_prevents_reception(self):
        open_world = create_world(seed="review-channel", population=2)
        actor, target = sorted(open_world.persons)
        for person in open_world.persons.values():
            person["extension"]["channels"]["radio"]["enabled"] = True
            person["extension"]["channels"]["radio"]["latency_hours"] = 3
        broken_world = GameWorld.from_snapshot(open_world.snapshot())
        proposition = "review_radio_signal"
        message = {"tick": 0, "actor": actor, "target": target, "kind": "extension.inform",
                   "channel": "radio", "proposition": proposition, "value": 0}
        open_world.run(4, actions=[message])
        broken_world.run(4, actions=[message,
                                    {"tick": 0, "actor": target, "kind": "extension.channel",
                                     "channel": "radio", "enabled": False}])
        self.assertIn(proposition, open_world.persons[target]["mind"]["beliefs"])
        self.assertNotIn(proposition, broken_world.persons[target]["mind"]["beliefs"])
        self.assertTrue(any(event["kind"] == "signal_not_received" for event in broken_world.events))

    def test_remote_unobserved_death_does_not_create_grief(self):
        world = create_world(seed="review-remote-loss", population=2)
        actor, target = sorted(world.persons)
        world.persons[target]["alive"] = False
        world.persons[target]["position"] = "well"
        world.run(2, actions=[{"tick": 0, "actor": actor, "kind": "assign", "activity": "rest"}])
        self.assertNotIn(target, world.persons[actor]["extension"]["grief"])
        self.assertFalse(any(event["kind"] == "loss_registered" and event["actor"] == actor
                             for event in world.events))

    def test_unobserved_remote_state_cannot_change_local_target_scores(self):
        world = create_world(seed="review-remote-observation", population=2)
        actor, target = sorted(world.persons)
        world.persons[target]["position"] = "well"
        before = copy.deepcopy(world.decision_options(actor))
        world.persons[target]["body"]["pathogen"] = 950
        world.persons[target]["inventory"]["water_ml"] = 3000
        self.assertEqual(world.decision_options(actor), before)


class GameMeaningContracts(unittest.TestCase):
    def test_attachment_action_can_address_an_object_instead_of_a_person(self):
        world = create_world(seed="review-object-attachment", population=2)
        actor = sorted(world.persons)[0]
        before = world.persons[actor]["extension"]["object_attachment"]["home"]
        world.run(1, actions=[{"tick": 0, "actor": actor, "kind": "extension.support",
                               "target": "home", "value": 0}])
        self.assertLess(world.persons[actor]["extension"]["object_attachment"]["home"], before)
        self.assertEqual(world.book[-1]["target"], "home")

    def test_player_action_changes_later_body_and_production(self):
        rest = create_world(seed="review-impact", population=2)
        work = create_world(seed="review-impact", population=2)
        actor = sorted(rest.persons)[0]
        rest.run(4, actions=[{"tick": 0, "actor": actor, "kind": "assign", "activity": "rest"}])
        work.run(4, actions=[{"tick": 0, "actor": actor, "kind": "assign", "activity": "work"}])
        self.assertLess(rest.persons[actor]["body"]["fatigue"], work.persons[actor]["body"]["fatigue"])
        self.assertGreater(work.environment["service_stock"], rest.environment["service_stock"])
        self.assertGreater(work.accounts[actor], rest.accounts[actor])

    def test_display_name_does_not_change_mechanical_decisions(self):
        original = create_world(seed="review-rename", population=2)
        renamed = GameWorld.from_snapshot(original.snapshot())
        actor = sorted(original.persons)[0]
        renamed.persons[actor]["name"] = "Autre texte affiché"
        self.assertEqual(original.decision_options(actor), renamed.decision_options(actor))
        original.run(4)
        renamed.run(4)
        self.assertEqual(original.accounts, renamed.accounts)
        self.assertEqual(original.persons[actor]["body"], renamed.persons[actor]["body"])

    def test_same_rule_reaches_costly_help_and_betrayal_by_persistent_weights(self):
        help_world = create_world(seed="demo", population=2, scenario="attachment")
        # This pair tests attachment/duty at a fixed normative context. The
        # old fixture accidentally weakened property norms at ordinary thirst
        # through survival_emergency. Make the common weak norm explicit;
        # the distinct ordinary-need/critical-state contract is tested in
        # test_game_theft, rather than relying on that former semantic bug.
        help_world.persons["person-0000"]["extension"]["norms"]["do_not_steal"]["strength"] = 0
        betray_world = GameWorld.from_snapshot(help_world.snapshot())
        actor, target = sorted(help_world.persons)
        betray_world.persons[actor]["traits"]["weights"].update(attachment=50, duty=50)
        before_help_weights = copy.deepcopy(help_world.persons[actor]["traits"]["weights"])
        before_betray_weights = copy.deepcopy(betray_world.persons[actor]["traits"]["weights"])
        help_world.run(4)
        betray_world.run(4)
        help_decision = next(event for event in help_world.events if event["kind"] == "decision" and event["actor"] == actor)
        betray_decision = next(event for event in betray_world.events if event["kind"] == "decision" and event["actor"] == actor)
        self.assertEqual(help_decision["facts"]["action"], "care")
        self.assertLess(help_decision["facts"]["courses"]["survival"], 0)
        self.assertEqual(betray_decision["facts"]["action"], "steal")
        thefts = [event for event in betray_world.events if event["kind"] == "action_completed"
                  and event["actor"] == actor and event["facts"]["action"] == "steal"]
        self.assertTrue(thefts)
        self.assertGreater(thefts[0]["facts"]["amount"], 0)
        self.assertTrue(thefts[0]["facts"]["betrayal"])
        self.assertEqual(help_world.persons[actor]["traits"]["weights"], before_help_weights)
        self.assertEqual(betray_world.persons[actor]["traits"]["weights"], before_betray_weights)

    def test_drinking_has_two_independently_effective_state_factors(self):
        def emitted_amount(body_water, inventory_water):
            world = create_world(seed="review-drink-arity", population=2,
                                 parameters={"initial": {"water_ml": body_water,
                                                         "inventory_water_ml": inventory_water}})
            actor = sorted(world.persons)[0]
            # This is the real local operator, not a surrogate or mock.  The
            # transport and player-entry chains have separate integration tests.
            world._finish_action(actor, "drink", None)
            return world.events[-1]["facts"]["amount"]

        baseline = emitted_amount(41000, 600)
        changed_inventory = emitted_amount(41000, 100)
        changed_body_reserve = emitted_amount(41900, 600)
        self.assertEqual(baseline, 600)
        self.assertNotEqual(baseline, changed_inventory)
        self.assertNotEqual(baseline, changed_body_reserve)

    def test_recovery_has_two_independently_effective_state_factors(self):
        def emitted_recovery(fatigue, integrity):
            world = create_world(seed="review-rest-arity", population=2)
            actor = sorted(world.persons)[0]
            world.persons[actor]["body"].update(fatigue=fatigue, integrity=integrity)
            world._finish_action(actor, "rest", None)
            return world.events[-1]["facts"]["recovered"]

        baseline = emitted_recovery(200, 900)
        self.assertNotEqual(baseline, emitted_recovery(40, 900))
        self.assertNotEqual(baseline, emitted_recovery(200, 400))

    def test_one_seed_parent_or_duplicate_parent_paths_cannot_emit(self):
        world = create_world(seed="review-reject-arity", population=2)
        parent = {"path": "addressed_sample.fake", "value": 12, "category": "seed"}
        for parents in ([parent], [parent, copy.deepcopy(parent)]):
            with self.subTest(parents=parents), self.assertRaises(AssertionError):
                world.emit("invalid_event", parents=parents)
        self.assertEqual(world.events, [])


if __name__ == "__main__":
    unittest.main()
