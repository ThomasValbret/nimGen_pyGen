"""Independent contracts for situated social life in the game prototype.

All fixture values are explicit game conventions.  These contracts test
causation, knowledge boundaries and replay, not human psychology and not
the obligation for a particular cast to enact a predetermined plot.
"""

import copy
import json
from pathlib import Path
import unittest

from worldfit.social_life import SocialWorld, create_social_world


ROOT = Path(__file__).resolve().parents[1]
F, H, A, C, E1, E2 = [f"person-{index:04d}" for index in range(6)]


def fixture():
    return json.loads((ROOT / "data/game/social_household.json").read_text())


def events(world, kind, actor=None, target=None):
    return [event for event in world.events
            if event["type"] == "social_" + kind
            and (actor is None or event["actor"] == actor)
            and (target is None or event["target"] == target)]


def pair_events(world, kind, first, second):
    return [event for event in events(world, kind)
            if {event["actor"], event["target"]} == {first, second}]


def canonical(value):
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


class SocialReplayContracts(unittest.TestCase):
    def test_seed_and_no_input_replay_exactly(self):
        first = create_social_world(seed="social-review-replay")
        second = create_social_world(seed="social-review-replay")
        first.run(48)
        second.run(48)
        self.assertEqual(canonical(first.snapshot()), canonical(second.snapshot()))

    def test_checkpoint_roundtrip_preserves_future(self):
        whole = create_social_world(seed="social-review-checkpoint")
        segmented = create_social_world(seed="social-review-checkpoint")
        whole.run(48)
        segmented.run(19)
        restored = SocialWorld.from_snapshot(json.loads(canonical(segmented.snapshot())))
        restored.run(29)
        self.assertEqual(canonical(whole.snapshot()), canonical(restored.snapshot()))

    def test_snapshot_is_detached_and_json_serializable(self):
        world = create_social_world(seed="social-review-snapshot")
        world.run(3)
        before = canonical(world.snapshot())
        snapshot = world.snapshot()
        snapshot.clear()
        self.assertEqual(canonical(world.snapshot()), before)
        self.assertEqual(json.loads(before), world.snapshot())

    def test_runtime_state_has_no_binary_floats(self):
        world = create_social_world(seed="social-review-numbers")
        world.run(12)
        offenders = [path for path, value in walk(world.snapshot())
                     if isinstance(value, float)]
        self.assertEqual(offenders, [])

    def test_pov_and_summary_reads_do_not_change_the_future(self):
        plain = create_social_world(seed="social-review-observation")
        inspected = create_social_world(seed="social-review-observation")
        plain.run(72)
        for _ in range(72):
            inspected.observer_events()
            inspected.observer_events(H)
            inspected.social_summary()
            inspected.run(1)
        self.assertEqual(canonical(plain.snapshot()), canonical(inspected.snapshot()))


class SocialContactContracts(unittest.TestCase):
    def test_absence_of_contact_prevents_pair_progression(self):
        cfg = fixture()
        cfg["initial_inputs"] = []
        world = create_social_world(seed="social-review-no-contact", config=cfg)
        initial = copy.deepcopy(world.persons[F]["relations"][A])
        world.run(24 * 20)
        self.assertEqual(pair_events(world, "shared_task", F, A), [])
        self.assertEqual(pair_events(world, "private_meeting", F, A), [])
        for field in ("familiarity", "attraction", "intimacy", "contact_hours", "romance"):
            self.assertEqual(world.persons[F]["relations"][A][field], initial[field], field)

    def test_refusal_prevents_reciprocal_relationship_despite_opportunities(self):
        baseline = create_social_world(seed="social-review-consent")
        refused = create_social_world(seed="social-review-consent")
        baseline.run(24 * 20)
        refused.run(24 * 20, actions=[{"tick": 0, "kind": "social.consent",
                                       "actor": A, "target": F, "allowed": False}])
        self.assertTrue(pair_events(baseline, "private_meeting", F, A),
                        "Positive control must actually reach the relevant mechanism")
        self.assertTrue(pair_events(refused, "shared_task", F, A))
        self.assertFalse(refused.persons[A]["relations"][F]["consent"])
        self.assertEqual(pair_events(refused, "private_meeting", F, A), [])
        self.assertFalse(refused.persons[F]["relations"][A]["romance"])
        self.assertFalse(refused.persons[A]["relations"][F]["romance"])

    def test_revocation_after_acceptance_prevents_execution(self):
        world = create_social_world(seed="social-review-revoke")
        for _ in range(24 * 20):
            world.run(1)
            if pair_events(world, "meeting_agreed", F, A):
                break
        self.assertTrue(pair_events(world, "meeting_agreed", F, A))
        self.assertEqual(pair_events(world, "private_meeting", F, A), [])
        world.run(8, actions=[{"tick": world.tick, "kind": "social.consent",
                               "actor": A, "target": F, "allowed": False}])
        self.assertEqual(pair_events(world, "private_meeting", F, A), [])
        self.assertFalse(world.persons[F]["relations"][A]["romance"])

    def test_children_are_not_candidates_for_intimate_meetings(self):
        world = create_social_world(seed="social-review-ages")
        world.run(24 * 20)
        for event in events(world, "meeting_agreed") + events(world, "private_meeting"):
            self.assertGreaterEqual(world.persons[event["actor"]]["age_years"], 18)
            self.assertGreaterEqual(world.persons[event["target"]]["age_years"], 18)

    def test_completed_appointment_does_not_reserve_people_forever(self):
        world = create_social_world(seed="social-review-release")
        world.run(24 * 20)
        completed = [meeting for meeting in world.social["appointments"]
                     if meeting["end"] < world.tick]
        self.assertTrue(completed)
        self.assertTrue(all(meeting["status"] != "planned" for meeting in completed),
                        "An expired reservation must release its participants")

    def test_arrival_timing_changes_encounters_and_relationship_timing(self):
        earlier_cfg = fixture()
        for action in earlier_cfg["initial_inputs"]:
            if action["kind"] == "social.job_join" and action["actor"] == A:
                action["tick"] = 0
        normal = create_social_world(seed="social-review-no-story-date")
        earlier = create_social_world(seed="social-review-no-story-date", config=earlier_cfg)
        normal.run(24 * 30)
        earlier.run(24 * 30)
        normal_contacts = pair_events(normal, "shared_task", F, A)
        earlier_contacts = pair_events(earlier, "shared_task", F, A)
        normal_meetings = pair_events(normal, "private_meeting", F, A)
        earlier_meetings = pair_events(earlier, "private_meeting", F, A)
        self.assertTrue(normal_meetings)
        self.assertTrue(earlier_meetings)
        self.assertLess(earlier_contacts[0]["tick"], normal_contacts[0]["tick"])
        self.assertNotEqual(earlier_meetings[0]["tick"], normal_meetings[0]["tick"],
                            "The liaison date must follow encounters rather than a fixed plot date")

    def test_visit_to_another_workplace_is_not_a_shared_work_task(self):
        cfg = fixture()
        cfg["initial_inputs"] = []
        next(person for person in cfg["persons"] if person["id"] == F)["work"]["end"] = 14
        world = create_social_world(seed="social-review-visitor", config=cfg)
        world.run(15, actions=[{"tick": 0, "kind": "social.check_exit", "actor": H, "target": F}])
        self.assertEqual(world.persons[H]["position"], world.profile(F)["work"]["place"])
        self.assertNotEqual(world.profile(H)["work"]["place"], world.profile(F)["work"]["place"])
        self.assertEqual(pair_events(world, "shared_task", F, H), [],
                         "A visitor may interact, but does not become a coworker by co-presence alone")


class SocialKnowledgeContracts(unittest.TestCase):
    def test_hidden_relationship_alone_does_not_change_spouses_beliefs(self):
        plain = create_social_world(seed="social-review-secret")
        hidden = create_social_world(seed="social-review-secret")
        # A controlled hidden-state perturbation before any encounter, message
        # or observable deviation: it is not an allowed way to create a liaison
        # in ordinary gameplay.  This isolates the epistemic boundary.
        hidden.persons[F]["relations"][A]["romance"] = True
        hidden.persons[A]["relations"][F]["romance"] = True
        plain.run(8)
        hidden.run(8)
        self.assertEqual(plain.social["knowledge"][H], hidden.social["knowledge"][H])
        self.assertEqual(plain.persons[H]["mind"]["beliefs"],
                         hidden.persons[H]["mind"]["beliefs"])
        self.assertEqual(events(plain, "investigation_choice", H),
                         events(hidden, "investigation_choice", H))

    def test_question_and_answer_have_transport_delay(self):
        world = create_social_world(seed="social-review-delay")
        world.run(1, actions=[{"tick": 0, "kind": "social.ask", "actor": H, "target": F}])
        self.assertEqual(world.social["knowledge"][H], [])
        world.run(1)
        self.assertEqual(world.social["knowledge"][H], [])
        world.run(1)
        answers = [obs for obs in world.social["knowledge"][H]
                   if obs["proposition"] == "declared_schedule"]
        self.assertEqual(len(answers), 1)
        self.assertGreaterEqual(answers[0]["tick"], 2 * world.social_parameters["message_hours"])

    def test_pov_hides_private_decisions_and_deception_flags(self):
        world = create_social_world(seed="social-review-pov")
        world.run(24 * 20)
        private_meetings = pair_events(world, "private_meeting", F, A)
        self.assertTrue(private_meetings)
        visible = world.observer_events(H)
        visible_ids = {event["id"] for event in visible}
        for event in visible:
            self.assertNotIn("parents", event)
            self.assertNotIn("causes", event)
            self.assertNotIn("lie", event["facts"])
            self.assertNotIn("attraction", event["facts"])
            self.assertTrue(set(event["facts"].get("causal_event_ids", [])) <= visible_ids)
        for event in events(world, "household_choice", F) + events(world, "meeting_choice", F):
            self.assertNotIn(event["id"], visible_ids)

    def test_late_work_creates_uncertainty_without_an_adultery_fact(self):
        cfg = fixture()
        cfg["initial_inputs"] = []
        world = create_social_world(seed="social-review-innocent", config=cfg)
        world.run(24 * 3, actions=[{"tick": 0, "kind": "social.change_schedule",
                                    "actor": F, "end": 20}])
        late = [obs for obs in world.social["knowledge"][H]
                if obs["subject"] == F and obs["proposition"] == "late_return"]
        self.assertTrue(late)
        self.assertGreater(world.persons[H]["mind"]["beliefs"].get("inconsistency:" + F, 0), 0)
        self.assertEqual(world.persons[H]["mind"]["beliefs"].get("infidelity:" + F, 0), 0)
        self.assertFalse(any(obs["proposition"] in {"intimate_contact_seen", "confession_received"}
                             for obs in world.social["knowledge"][H]))
        self.assertEqual(pair_events(world, "private_meeting", F, A), [])

    def test_unannounced_workplace_change_does_not_update_spouses_map(self):
        cfg = fixture()
        cfg["initial_inputs"] = []
        world = create_social_world(seed="social-review-secret-workplace", config=cfg)
        known_workplace = world.profile(F)["work"]["place"]
        world.run(18, actions=[
            {"tick": 0, "kind": "social.change_schedule", "actor": F, "place": "flat_a"},
            {"tick": 0, "kind": "social.check_exit", "actor": H, "target": F},
        ])
        departures = [event for event in events(world, "departure", H)
                      if event["facts"].get("purpose") == "personal"]
        self.assertTrue(departures)
        plans = world.social["investigations"]
        self.assertIn(H, plans)
        self.assertEqual(plans[H]["workplace"], known_workplace,
                         "Private changes must not rewrite another person's map")

    def test_testimony_has_a_real_witness_source_and_does_not_reveal_destination(self):
        world = create_social_world(seed="social-review-testimony")
        report = None
        for _ in range(24 * 30):
            world.run(1)
            report = next((obs for obs in world.social["knowledge"][H]
                           if obs["proposition"] == "departure_time_report"), None)
            if report:
                break
        self.assertIsNotNone(report, "Positive control must reach a testimony")
        by_id = {event["id"]: event for event in world.events}
        sent = by_id[report["source_event"]]
        self.assertEqual(sent["type"], "social_testimony_sent")
        sources = [by_id[identifier] for identifier in sent["facts"]["causal_event_ids"]
                   if by_id[identifier]["type"] == "social_departure"]
        self.assertEqual(len(sources), 1)
        departure = sources[0]
        self.assertEqual(departure["actor"], report["subject"])
        self.assertIn(sent["actor"], departure["facts"]["observers"])
        self.assertEqual(report["value"]["hour"], departure["tick"] % 24)
        self.assertEqual(report["value"]["place"], departure["facts"]["origin"])
        self.assertEqual(set(report["value"]), {"hour", "day", "place"})
        self.assertGreaterEqual(report["tick"] - sent["tick"],
                                world.social_parameters["message_hours"])
        self.assertEqual(world.persons[H]["mind"]["beliefs"].get("infidelity:" + F, 0), 0,
                         "An observed departure time is not proof of an intimate relationship")

    def test_absence_of_witness_prevents_invented_departure_testimony(self):
        cfg = fixture()
        next(person for person in cfg["persons"] if person["id"] == C)["work"]["active"] = False
        world = create_social_world(seed="social-review-no-witness", config=cfg)
        world.run(24 * 30)
        self.assertTrue(events(world, "exit_checked", H),
                        "The test must actually reach the question at the exit")
        self.assertTrue(events(world, "no_witness", H))
        self.assertEqual(events(world, "testimony_sent"), [])
        self.assertFalse(any(obs["proposition"] == "departure_time_report"
                             for obs in world.social["knowledge"][H]))

    def test_causal_references_point_to_prior_executed_events(self):
        world = create_social_world(seed="social-review-causal-dag")
        world.run(24 * 20)
        seen = set()
        referenced = 0
        for event in world.events:
            for source_id in event.get("facts", {}).get("causal_event_ids", []):
                self.assertIn(source_id, seen,
                              "A displayed cause must already exist in the executed history")
                referenced += 1
            seen.add(event["id"])
        self.assertGreater(referenced, 0)


class SocialPhysicalContracts(unittest.TestCase):
    def test_every_arrival_respects_travel_delay(self):
        world = create_social_world(seed="social-review-travel", parameters={"travel_hours": 2})
        world.run(72)
        by_id = {event["id"]: event for event in world.events}
        arrivals = events(world, "arrival")
        self.assertTrue(arrivals)
        for arrival in arrivals:
            departures = [by_id[identifier] for identifier in arrival["facts"]["causal_event_ids"]
                          if identifier in by_id and by_id[identifier]["type"] == "social_departure"]
            self.assertEqual(len(departures), 1)
            self.assertEqual(arrival["actor"], departures[0]["actor"])
            self.assertGreaterEqual(arrival["tick"] - departures[0]["tick"], 2)

    def test_childcare_spends_real_money_and_balances_accounts(self):
        baseline = create_social_world(seed="social-review-childcare")
        world = create_social_world(seed="social-review-childcare")
        # Routine provisions also have a price.  Compare the same simulated
        # hour so their legitimate payments are not mistaken for care costs.
        baseline.run(1)
        world.run(1, actions=[{"tick": 0, "kind": "social.childcare", "actor": H, "hours": 3}])
        cost = 3 * world.social_parameters["childcare_cost_per_hour"]
        self.assertEqual(world.accounts[H], baseline.accounts[H] - cost)
        self.assertEqual(world.accounts["institution"], baseline.accounts["institution"] + cost)
        self.assertTrue(world.conservation_report()["ok"])
        self.assertEqual(world.social["childcare_until"][world.persons[H]["home"]], 3)

    def test_absent_parents_change_children_and_paid_care_can_cover_them(self):
        cfg = fixture()
        cfg["initial_inputs"] = []
        for person in cfg["persons"]:
            if person["id"] in {F, H}:
                person["work"]["end"] = 21
        uncovered = create_social_world(seed="social-review-child-absence", config=cfg)
        covered = create_social_world(seed="social-review-child-absence", config=cfg)
        uncovered.run(22)
        covered.run(22, actions=[{"tick": 18, "kind": "social.childcare", "actor": H, "hours": 4}])
        self.assertTrue(events(uncovered, "care_missing", E1))
        self.assertTrue(events(uncovered, "care_missing", E2))
        self.assertEqual(events(covered, "care_missing", E1), [])
        self.assertEqual(events(covered, "care_missing", E2), [])
        self.assertGreater(uncovered.persons[E1]["mind"]["stress"],
                           covered.persons[E1]["mind"]["stress"])
        self.assertLess(covered.accounts[H], uncovered.accounts[H])
        self.assertTrue(uncovered.conservation_report()["ok"])
        self.assertTrue(covered.conservation_report()["ok"])

    def test_display_names_do_not_change_mechanics(self):
        cfg = fixture()
        for index, person in enumerate(cfg["persons"]):
            person["name"] = "Personnage " + str(index)
        original = create_social_world(seed="social-review-names")
        renamed = create_social_world(seed="social-review-names", config=cfg)
        original.run(24 * 12)
        renamed.run(24 * 12)
        self.assertEqual(original.social_summary(), renamed.social_summary())
        for uid in original.persons:
            self.assertEqual(original.persons[uid]["relations"], renamed.persons[uid]["relations"])


class SocialInputContracts(unittest.TestCase):
    def test_invalid_batch_cannot_commit_a_valid_prefix(self):
        world = create_social_world(seed="social-review-inputs")
        before = canonical(world.snapshot())
        with self.assertRaises(ValueError):
            world.run(1, actions=[
                {"tick": 0, "kind": "social.consent", "actor": A, "target": F, "allowed": False},
                {"tick": 0, "kind": "social.childcare", "actor": H, "hours": -3},
            ])
        self.assertEqual(canonical(world.snapshot()), before)


class SocialFoundationContracts(unittest.TestCase):
    def test_existing_activity_preference_controls_experienced_attraction(self):
        baseline = create_social_world(seed="social-review-foundation-preference")
        changed = create_social_world(seed="social-review-foundation-preference")
        # Mutate the original catalogue's canonical activity-preference store,
        # not a second social profile or a precomputed romance score.
        changed.persons[F]["extension"]["preferences"]["romantic_contact"] = -250
        baseline.run(24 * 20)
        changed.run(24 * 20)
        self.assertTrue(pair_events(changed, "shared_task", F, A))
        self.assertGreater(baseline.persons[F]["relations"][A]["attraction"], 0)
        self.assertEqual(changed.persons[F]["relations"][A]["attraction"], 0)
        self.assertEqual(pair_events(changed, "private_meeting", F, A), [])

    def test_employment_request_requires_a_vacancy(self):
        cfg = fixture()
        cfg["jobs"]["studio"]["vacancies"] = 0
        world = create_social_world(seed="social-review-job-vacancy", config=cfg)
        world.run(72)
        self.assertFalse(world.profile(A)["work"]["active"])
        self.assertEqual(events(world, "employment_started", A), [])
        self.assertTrue(events(world, "application_rejected", A))
        self.assertEqual(pair_events(world, "shared_task", F, A), [])

    def test_employment_request_requires_employer_means(self):
        world = create_social_world(seed="social-review-job-budget",
                                    parameters={"initial_treasury": 0})
        world.run(72)
        self.assertFalse(world.profile(A)["work"]["active"])
        self.assertEqual(events(world, "employment_started", A), [])
        self.assertTrue(events(world, "application_rejected", A))
        self.assertEqual(pair_events(world, "shared_task", F, A), [])

    def test_cast_roles_can_be_assigned_to_other_existing_identities(self):
        cfg = fixture()
        mapping = {F: C, C: F, H: A, A: H, E1: E1, E2: E2}
        for person in cfg["persons"]:
            person["id"] = mapping[person["id"]]
            if person.get("spouse"):
                person["spouse"] = mapping[person["spouse"]]
            for field in ("children", "parents"):
                person[field] = [mapping[uid] for uid in person.get(field, [])]
        cfg["persons"].sort(key=lambda person: person["id"])
        for action in cfg["initial_inputs"]:
            action["actor"] = mapping[action["actor"]]
        world = create_social_world(seed="social-review-cast", config=cfg)
        world.run(24 * 20)
        self.assertTrue(pair_events(world, "shared_task", mapping[F], mapping[A]))
        self.assertTrue(pair_events(world, "private_meeting", mapping[F], mapping[A]))
        self.assertEqual(world.profile(mapping[F])["spouse"], mapping[H])
        self.assertTrue(events(world, "employment_started", mapping[A]))


if __name__ == "__main__":
    unittest.main()
