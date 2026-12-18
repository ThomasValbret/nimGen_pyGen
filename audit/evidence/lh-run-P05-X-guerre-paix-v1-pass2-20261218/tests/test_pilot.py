from fractions import Fraction
import unittest

from models import pilot
from scripts.campaign import compose, results


class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = results()

    def test_scoped_fits(self):
        for fit in self.result["fits"].values():
            self.assertLessEqual(fit["holdout_rmse"], fit["holdout_threshold"])
            self.assertEqual(fit["calibration_minimizers"], 1)
            self.assertGreater(fit["first_profile_minimizers"], 1)
            self.assertGreater(fit["zero_coefficient_holdout_mse"]["decimal"], fit["holdout_mse"]["decimal"])
            self.assertEqual(len(fit["candidates"]), 3)

    def test_repair_respects_bounds_and_effort(self):
        for shape in ("proportionnelle", "saturante", "seuil"):
            for stock in range(11):
                values = [pilot.restoration(stock, 10, x, shape, Fraction(2)) for x in range(11)]
                self.assertEqual(values, sorted(values))
                self.assertEqual(values[0], 0)
                self.assertLessEqual(max(values), 10 - stock)
        with self.assertRaises(ValueError):
            pilot.restoration(11, 10, 4, "saturante", Fraction(1))

    def test_agreement_observes_prior_and_compliance(self):
        values = self.result["composition"]["diplomacy"]
        self.assertGreater(values["verification_observed"]["decimal"], values["verification_absent"]["decimal"])
        self.assertLess(values["breach_observed"]["decimal"], values["verification_absent"]["decimal"])
        self.assertGreater(values["stronger_prior"]["decimal"], values["verification_observed"]["decimal"])
        for invalid in (-1, 11):
            with self.assertRaises(ValueError):
                pilot.confidence(4, invalid, True, "proportionnelle", Fraction(1))

    def test_fleet_projection_retains_zeros_and_refuses_duplicate_assets(self):
        self.assertEqual(pilot.operational_fleet([("a", "bus", False)]), {"bus": 0})
        with self.assertRaises(ValueError):
            pilot.operational_fleet([("a", "bus", True), ("a", "navette", False)])

    def test_service_composes_without_duplicate_production(self):
        values = self.result["composition"]
        self.assertEqual(values["stock_before"] + values["restored"], values["stock_after"])
        services = values["service"]
        self.assertGreater(services["repair"]["capacity"], services["reference"]["capacity"])
        self.assertEqual(services["repair"]["access_times"], {"quartier-a": 5, "quartier-b": None})
        for case in ("dependency_unavailable", "no_fleet"):
            self.assertEqual(services[case]["capacity"], 0)
            self.assertTrue(all(time is None for time in services[case]["access_times"].values()))
        self.assertEqual(services["link_closed"]["capacity"], services["repair"]["capacity"])
        self.assertIsNone(services["link_closed"]["access_times"]["quartier-a"])

    def test_order_and_unreachable(self):
        edges = [("a", "b", 2), ("b", "c", 1), ("a", "c", 8)]
        expected = {"a": 3, "c": 0, "d": None}
        self.assertEqual(pilot.access_times(edges, ["d", "a", "c"], "c"), expected)
        self.assertEqual(pilot.access_times(edges[::-1], ["c", "a", "d"], "c"), expected)

    def test_replay_and_game_isolation(self):
        first = self.result["composition"]
        second = compose(self.result["fits"])
        self.assertEqual(first, second)
        self.assertEqual(pilot.incident_choice("proposer_mediation", 0, True)["outcome"], "indisponible")
        self.assertEqual(pilot.incident_choice("proposer_mediation", 1, True), {
            "outcome": "mediation_acceptee", "tokens": 0
        })
        self.assertEqual(pilot.incident_choice("maintenir_dialogue", 1, False)["tokens"], 1)
        self.assertEqual(compose(self.result["fits"])["service"], first["service"])
