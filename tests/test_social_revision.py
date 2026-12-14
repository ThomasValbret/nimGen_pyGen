"""Received schedule claims alter expectations, without a truth oracle."""
import unittest

from worldfit.social_life import create_social_world


F, H, A = "person-0000", "person-0001", "person-0002"


class SocialRoutineRevisionContracts(unittest.TestCase):
    def test_credible_received_declaration_changes_expected_return(self):
        world = create_social_world(seed="schedule-revision")
        world.run(3, actions=[
            {"tick": 0, "kind": "social.change_schedule", "actor": F, "end": 20},
            {"tick": 0, "kind": "social.ask", "actor": H, "target": F},
        ])
        self.assertEqual(world.social["known_routines"][H][F]["end"], 20)
        revision = world.social["routine_revisions"][H][-1]
        self.assertEqual((revision["before"], revision["after"]), (17, 20))
        self.assertEqual(revision["source"], F)
        self.assertEqual(revision["status"], "received_claim_not_verified_fact")
        self.assertTrue(any(o["id"] == revision["observation_id"] and o["proposition"] == "declared_schedule"
                            for o in world.social["knowledge"][H]))
        world.run(19)
        late = [o for o in world.social["knowledge"][H] if o["subject"] == F and o["proposition"] == "late_return"]
        self.assertEqual(late, [], "H must not keep waiting at 18 h after believing a 20 h work end")
        self.assertEqual(world.persons[H]["mind"]["beliefs"].get("infidelity:" + F, 0), 0)

    def test_unreceived_declaration_cannot_revise_another_persons_routine(self):
        world = create_social_world(seed="schedule-delivery")
        world.run(1, actions=[
            {"tick": 0, "kind": "social.change_schedule", "actor": F, "end": 20},
            {"tick": 0, "kind": "social.ask", "actor": H, "target": F},
        ])
        self.assertEqual(world.social["known_routines"][H][F]["end"], 17)
        world.run(1)  # F has sent the answer; H has not received it yet.
        self.assertTrue(any(e["type"] == "social_statement_sent" and e["actor"] == F for e in world.events))
        self.assertEqual(world.social["known_routines"][H][F]["end"], 17)
        self.assertEqual(world.social["routine_revisions"][H], [])
        world.run(1)
        self.assertEqual(world.social["known_routines"][H][F]["end"], 20)

    def test_a_credible_lie_can_change_expectation_just_like_an_honest_claim(self):
        honest = create_social_world(seed="schedule-truth-boundary")
        lying = create_social_world(seed="schedule-truth-boundary")
        # A controlled hidden-state fixture, not an in-game way of creating a
        # liaison. The hearer receives the same claimed hour in both worlds.
        lying.persons[F]["relations"][A]["romance"] = True
        lying.persons[A]["relations"][F]["romance"] = True
        lying.profile(F)["conceal"] = True
        honest.run(3, actions=[
            {"tick": 0, "kind": "social.change_schedule", "actor": F, "end": 18},
            {"tick": 0, "kind": "social.ask", "actor": H, "target": F},
        ])
        lying.run(3, actions=[{"tick": 0, "kind": "social.ask", "actor": H, "target": F}])
        self.assertTrue(any(e["facts"].get("lie") for e in lying.events if e["type"] == "social_statement_sent"))
        self.assertFalse(any(e["facts"].get("lie") for e in honest.events if e["type"] == "social_statement_sent"))
        self.assertEqual(honest.social["known_routines"][H][F]["end"], 18)
        self.assertEqual(lying.social["known_routines"][H][F]["end"], 18)
        self.assertEqual(lying.persons[H]["mind"]["beliefs"].get("infidelity:" + F, 0), 0)

    def test_low_credibility_claim_is_recorded_without_replacing_the_routine(self):
        world = create_social_world(seed="schedule-untrusted")
        world.persons[H]["relations"][F]["trust"] = 100
        world.run(3, actions=[
            {"tick": 0, "kind": "social.change_schedule", "actor": F, "end": 20},
            {"tick": 0, "kind": "social.ask", "actor": H, "target": F},
        ])
        self.assertTrue(any(o["proposition"] == "declared_schedule" for o in world.social["knowledge"][H]))
        self.assertEqual(world.social["known_routines"][H][F]["end"], 17)

    def test_dated_departure_testimony_does_not_become_a_future_routine(self):
        world = create_social_world(seed="schedule-dated-fact").run(30 * 24)
        reports = [o for o in world.social["knowledge"][H] if o["proposition"] == "departure_time_report" and o["subject"] == F]
        self.assertTrue(reports)
        departure_hour = reports[0]["value"]["hour"]
        self.assertNotEqual(world.social["known_routines"][H][F]["end"], departure_hour)
        self.assertFalse(any(r["after"] == departure_hour for r in world.social["routine_revisions"][H]),
                         "A departure yesterday is a lead, not a declaration of the current daily schedule")


if __name__ == "__main__":
    unittest.main()
