"""Synthetic numerical tests; these do not validate a physiological model."""

import copy
import json
import unittest
from unittest.mock import patch

import numpy as np
from scipy.optimize import OptimizeResult

import worldfit.fitter as fitter
from worldfit.fitter import fit_constrained


class FitterTests(unittest.TestCase):
    def assertAccepted(self, result):
        self.assertTrue(result["success"], result)
        self.assertEqual(result["status"], "optimal_within_tolerance")
        self.assertTrue(result["feasibility"]["passed"])
        self.assertTrue(result["certificate"]["passed"])
        self.assertFalse(result["certificate"]["is_exact_proof"])
        json.dumps(result, allow_nan=False)

    def test_known_affine_function(self):
        x = np.array([-2., -1., 0., 1., 2.])
        X = np.column_stack((np.ones(len(x)), x))
        result = fit_constrained(X, 3. + 2. * x, regularization=1e-9)
        self.assertAccepted(result)
        np.testing.assert_allclose(result["coefficients"], [3., 2.], atol=1e-7, rtol=0)

    def test_weighted_reference_objective_matches_closed_form(self):
        X = np.array([[1., -1.], [1., 1.], [1., 2.]])
        y = np.array([3., 1., -1.])
        w = np.array([1., 2., 4.])
        ref = np.array([1., -1.])
        lam = .7
        expected = np.linalg.solve(X.T @ (w[:, None] * X) + lam * np.eye(2),
                                   X.T @ (w * y) + lam * ref)
        result = fit_constrained(X, y, w, regularization=lam, reference=ref)
        self.assertAccepted(result)
        np.testing.assert_allclose(result["coefficients"], expected, atol=1e-10)
        theta = np.array(result["coefficients"])
        expected_objective = np.sum(w * (X @ theta - y) ** 2) + lam * np.sum((theta - ref) ** 2)
        self.assertAlmostEqual(result["objective"], expected_objective, places=12)

    def test_positive_ridge_defines_underidentified_fit_without_claiming_identification(self):
        result = fit_constrained([[1., 1.]], [2.], regularization=1.)
        self.assertAccepted(result)
        np.testing.assert_allclose(result["coefficients"], [2./3., 2./3.], atol=1e-10)
        self.assertEqual(result["diagnostics"]["weighted_design_rank"], 1)
        self.assertFalse(result["diagnostics"]["causal_identification_performed"])

    def test_infeasible_different_rows(self):
        result = fit_constrained([[1.]], [0.], regularization=1., constraints=[
            {"coefficients": [1.], "lower": 1., "label": "at_least_one"},
            {"coefficients": [1.], "upper": 0., "label": "at_most_zero"}])
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], "infeasible")
        self.assertIsNone(result["coefficients"])

    def test_direct_contradiction_and_zero_row(self):
        for constraint in [
            {"coefficients": [1.], "lower": 1., "upper": 0.},
            {"coefficients": [0.], "lower": 1e-100},
        ]:
            with self.subTest(constraint=constraint):
                result = fit_constrained([[1.]], [0.], regularization=1., constraints=[constraint])
                self.assertEqual(result["status"], "infeasible")
                self.assertIsNone(result["coefficients"])
                self.assertTrue(result["certificate"]["is_exact_proof"])

    def test_bound_optimum_and_nonnegative_dual(self):
        result = fit_constrained([[1.]], [0.], regularization=1., constraints=[
            {"coefficients": [1.], "lower": 1., "label": "floor"}])
        self.assertAccepted(result)
        np.testing.assert_allclose(result["coefficients"], [1.], atol=1e-7)
        self.assertEqual(result["solver"]["name"], "scipy.optimize.minimize/SLSQP")
        self.assertAlmostEqual(result["certificate"]["multipliers"][0]
                               ["value_for_original_constraint"], 4., places=6)

    def test_equality_and_redundant_equality_rows(self):
        result = fit_constrained(np.eye(2), [0., 0.], regularization=1., constraints=[
            {"coefficients": [1., 1.], "lower": 1., "upper": 1., "label": "sum"},
            {"coefficients": [2., 2.], "lower": 2., "upper": 2., "label": "same_sum"}])
        self.assertAccepted(result)
        np.testing.assert_allclose(result["coefficients"], [.5, .5], atol=1e-7)
        self.assertEqual(result["certificate"]["equality_count"], 2)

    def test_tiny_constraint_scale_never_emits_infinite_diagnostics(self):
        result = fit_constrained([[1.]], [0.], regularization=1., constraints=[
            {"coefficients": [1e-320], "lower": 1e-320, "label": "scaled_floor"}])
        self.assertAccepted(result)
        np.testing.assert_allclose(result["coefficients"], [1.], atol=1e-7)
        multiplier = result["certificate"]["multipliers"][0]
        self.assertIsNone(multiplier["value_for_original_constraint"])
        self.assertFalse(multiplier["original_multiplier_representable_in_float64"])
        self.assertEqual(multiplier["original_multiplier_ratio"]["denominator"], 1e-320)

    def test_incidence_constraints_survive_strong_regularization(self):
        X = np.array([[1., x, y] for x, y in [(0, 0), (0, 1), (1, 0), (1, 1)]])
        constraints = [
            {"coefficients": [1., 0., 1.], "upper": .4, "label": "x_absent"},
            {"coefficients": [1., 1., 0.], "upper": .4, "label": "y_absent"},
            {"coefficients": [1., 1., 1.], "lower": .6, "label": "both_present"},
        ] + [{"coefficients": row.tolist(), "lower": 0., "upper": 1., "label": f"domain_{i}"}
             for i, row in enumerate(X)]
        result = fit_constrained(X, np.zeros(4), regularization=100., constraints=constraints)
        self.assertAccepted(result)
        prediction = X @ result["coefficients"]
        self.assertLess(prediction[1], .5)
        self.assertLess(prediction[2], .5)
        self.assertGreater(prediction[3], .5)
        self.assertGreaterEqual(prediction[3] - prediction[1], .2 - 1e-7)
        self.assertGreaterEqual(prediction[3] - prediction[2], .2 - 1e-7)

    def test_solver_success_alone_does_not_authorize_coefficients(self):
        for fake_x in [0., 2.]:
            with self.subTest(fake_x=fake_x):
                fake = OptimizeResult(x=np.array([fake_x]), success=True, status=0,
                                      message="synthetic misleading solver success", nit=1)
                with patch.object(fitter, "minimize", return_value=fake):
                    result = fit_constrained([[1.]], [0.], regularization=1., constraints=[
                        {"coefficients": [1.], "lower": 1.}])
                self.assertFalse(result["success"])
                self.assertIsNone(result["coefficients"])
                self.assertEqual(result["status"], "uncertified")
                self.assertTrue(result["solver"]["success"])

    def test_fitting_does_not_mutate_supplied_arrays_or_constraints(self):
        X = np.array([[1., 0.], [1., 1.]])
        y, w, ref = np.array([0., 2.]), np.array([1., 2.]), np.array([.1, .2])
        constraints = [{"coefficients": [0., 1.], "lower": 1., "label": "slope"}]
        before = [a.copy() for a in (X, y, w, ref)]
        before_constraints = copy.deepcopy(constraints)
        result = fit_constrained(X, y, w, regularization=1., reference=ref, constraints=constraints)
        self.assertAccepted(result)
        for original, prior in zip((X, y, w, ref), before):
            np.testing.assert_array_equal(original, prior)
        self.assertEqual(constraints, before_constraints)

    def test_invalid_regularization(self):
        for value in [0., -1., float("nan"), float("inf"), None, True]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                fit_constrained([[1.]], [0.], regularization=value)

    def test_invalid_shapes_finiteness_and_weights(self):
        cases = [
            {"design": [[1., 2.], [3.]], "targets": [1., 2.]},
            {"design": [[float("nan")]], "targets": [1.]},
            {"design": [[1.]], "targets": [float("inf")]},
            {"design": [[1.]], "targets": [1., 2.]},
            {"design": [[1.]], "targets": [1.], "weights": [-1.]},
            {"design": [[1.]], "targets": [1.], "weights": [0.]},
            {"design": [[1.]], "targets": [1.], "reference": [1., 2.]},
            {"design": [[1.]], "targets": [1.],
             "constraints": [{"coefficients": [1., 2.], "upper": 1.}]},
            {"design": [[1.]], "targets": [1.],
             "constraints": [{"coefficients": [1.], "upper": float("inf")}]},
        ]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                fit_constrained(**kwargs, regularization=1.)


if __name__ == "__main__":
    unittest.main()
