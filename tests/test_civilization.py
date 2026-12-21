"""Regression cases for the annual E/B/P06/H junction."""

from importlib import import_module
import unittest

from worldfit.civilization import advance_year, initial_state

campaign = import_module("audit.implementation.P11-ENGINE-05.campaign")
PROFILES = campaign.load(campaign.HERE / "profiles.json")
INSTITUTION = {"institution_uid": "fixture:institution", "instruments": {}}


def allowed(**_scope):
    return True


def source(year, *, seed=24001):
    return {"year": year, "seed": seed, "scenario": "reference",
            "closing": {"projects": {"workshop": {"knowledge": "fixture:proof"}},
                        "workshop_north": {"year": year, "available_service": True}}}


def local_service(archive, skilled, equipment, permission, operational, maintained, demand):
    capacity = bool(archive) and skilled and equipment and permission
    available = capacity and operational and maintained
    reason = "maintenance" if capacity and operational and not maintained else "fixture"
    return {"capacity": capacity, "available_service": available, "adopted": available and demand, "reason": reason}


def fixture(arm):
    return initial_state(PROFILES, arm, 24001, "reference", INSTITUTION)


def step(state, year):
    return advance_year(state, PROFILES, source(year), right=allowed, use=local_service)


class CivilizationTests(unittest.TestCase):
    def test_closed_interval_keeps_future_birth_and_seat_pending(self):
        state = fixture("reference")
        for year in range(100):
            state, row = step(state, year)
        self.assertEqual(row["year"], 99)
        self.assertEqual(row["population"]["births"], 0)
        self.assertEqual(state["seat"]["skill_version"], 1)
        self.assertEqual(state["population"]["people"]["parent"]["gestation"]["id"], "E:conception")
        state, row = step(state, 100)
        self.assertEqual(row["population"]["world"], 4)
        self.assertEqual(row["population"]["births"], 1)
        self.assertEqual(row["population"]["deaths"], 1)
        self.assertEqual(state["population"]["filiation"]["child"], ["parent", "other-parent"])
        self.assertIsNone(state["population"]["people"]["parent"]["gestation"])
        self.assertTrue(row["service"]["interrupted"])
        state, row = step(state, 101)
        self.assertEqual(row["practice"]["status"], "completed")
        self.assertEqual(state["skills"]["successor"]["score"], "2/3")
        self.assertEqual(row["service"]["skilled"], ["successor"])
        self.assertEqual(row["institution"], INSTITUTION)

    def test_stale_enrollment_cannot_convert_archive_into_service(self):
        state = fixture("reference")
        for year in range(101):
            state, _ = step(state, year)
        before = state
        state = state | {"seat": state["seat"] | {"skill_version": 0}}
        state, row = step(state, 101)
        self.assertEqual(row["practice"]["status"], "stale_skill")
        self.assertIsNone(state["practice_receipt"])
        self.assertEqual(state["skills"], before["skills"])
        self.assertEqual(row["service"]["knowledge"], "fixture:proof")
        self.assertFalse(row["service"]["available_service"])
        self.assertEqual(row["ecology"]["withdrawal"], 0)

    def test_resource_shortage_preserves_knowledge_and_capacity_without_use(self):
        state = fixture("ecological_shortage")
        for year in range(105):
            state, row = step(state, year)
        self.assertEqual(row["year"], 104)
        self.assertEqual(row["service"]["reason"], "ecological_stock")
        self.assertEqual(row["service"]["knowledge"], "fixture:proof")
        self.assertTrue(row["service"]["capacity"])
        self.assertFalse(row["service"]["available_service"])
        self.assertEqual(row["ecology"]["opening"], 0)
        self.assertEqual(row["ecology"]["withdrawal"], 0)
        self.assertEqual(row["ecology"]["residual"], 0)

    def test_foreign_time_seed_and_profile_are_refused(self):
        state = fixture("reference")
        for candidate in (source(1), source(0, seed=24002)):
            with self.assertRaisesRegex(ValueError, "foreign or out-of-sequence"):
                advance_year(state, PROFILES, candidate, right=allowed, use=local_service)
        with self.assertRaisesRegex(ValueError, "foreign civilization profile"):
            step(state | {"profile": "other"}, 0)

    def test_invalid_budget_refuses_source_projection(self):
        run = {"seed": 24001, "scenario": "reference", "events": [],
               "budget": [{"year": 0, "allocation": {"workshop": 3}, "education": 2, "unspent": 8}]}
        with self.assertRaisesRegex(ValueError, "budget|research conservation"):
            campaign.source_series(PROFILES, run, [], 12)


if __name__ == "__main__":
    unittest.main()
