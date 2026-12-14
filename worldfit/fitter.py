"""Local, convex, regularized least-squares fitting with numerical KKT checks.

This module adjusts one supplied coefficient vector. It does not choose causal
parents, split data, fit other outputs, or validate an empirical interpretation.

Objective: sum(weights * (design @ theta - targets)**2)
           + regularization * ||theta - reference||**2.

Malformed arguments raise ValueError. Infeasibility or numerical failure returns
success=False and coefficients=None. A candidate is exported in ``coefficients``
only after primal feasibility, stationarity, dual feasibility and complementary
slackness pass explicit numerical tolerances. This is not an exact arithmetic
certificate. In particular, a SciPy success flag alone never authorizes export.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import scipy
from scipy.linalg import qr
from scipy.optimize import LinearConstraint, linprog, lsq_linear, minimize


PRIMAL_ATOL = 1e-8
PRIMAL_RTOL = 1e-9
KKT_ATOL = 1e-7
KKT_RTOL = 1e-7
ACTIVE_FACTOR = 10.0
LP_TOL = 1e-9
SLSQP_FTOL = 1e-12
SLSQP_MAXITER = 2000


def _array(value: Any, name: str, ndim: int) -> np.ndarray:
    try:
        result = np.array(value, dtype=float, copy=True)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a rectangular numeric array") from exc
    if result.ndim != ndim or not np.all(np.isfinite(result)):
        raise ValueError(f"{name} must be a finite {ndim}-dimensional array")
    return result


def _bound(value: Any, name: str) -> float | None:
    if value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite number or None") from exc
    if not np.isfinite(result):
        raise ValueError(f"{name} must be a finite number or None")
    return result


@dataclass
class _Constraints:
    # Inequality convention: A_ub @ theta <= b_ub.
    A_ub: np.ndarray
    b_ub: np.ndarray
    A_eq: np.ndarray
    b_eq: np.ndarray
    ub_info: list[dict]
    eq_info: list[dict]
    conflicts: list[dict]


def _constraints(items: Any, p: int) -> _Constraints:
    if items is None:
        items = []
    if not isinstance(items, (list, tuple)):
        raise ValueError("constraints must be a list or tuple of dictionaries")
    ub, bv, eq, ev, ui, ei, conflicts = [], [], [], [], [], [], []
    for index, row in enumerate(items):
        if not isinstance(row, dict) or "coefficients" not in row:
            raise ValueError(f"constraint {index} needs coefficients")
        a = _array(row["coefficients"], f"constraint {index} coefficients", 1)
        if a.shape != (p,):
            raise ValueError(f"constraint {index} coefficients must have length {p}")
        lower = _bound(row.get("lower"), f"constraint {index} lower")
        upper = _bound(row.get("upper"), f"constraint {index} upper")
        label = str(row.get("label", f"constraint_{index}"))
        if lower is not None and upper is not None and lower > upper:
            conflicts.append({"label": label, "kind": "lower_exceeds_upper",
                              "lower": lower, "upper": upper})
            continue
        if lower is None and upper is None:
            continue  # Explicitly unconstrained row; no causal meaning is inferred.
        scale = float(np.max(np.abs(a)))
        if scale == 0:
            if (lower is not None and lower > 0) or (upper is not None and upper < 0):
                conflicts.append({"label": label, "kind": "impossible_zero_row",
                                  "lower": lower, "upper": upper})
            continue
        a = a / scale
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            try:
                lo = None if lower is None else float(np.float64(lower) / scale)
                hi = None if upper is None else float(np.float64(upper) / scale)
            except FloatingPointError as exc:
                raise ValueError(f"constraint {label} cannot be normalized finitely") from exc
        info = {"label": label, "input_index": index, "normalization_scale": scale}
        if lo is not None and hi is not None and lo == hi:
            eq.append(a); ev.append(lo); ei.append({**info, "bound": "equality"})
        else:
            if lo is not None:
                ub.append(-a); bv.append(-lo); ui.append({**info, "bound": "lower"})
            if hi is not None:
                ub.append(a); bv.append(hi); ui.append({**info, "bound": "upper"})
    return _Constraints(
        np.array(ub, dtype=float).reshape(-1, p), np.array(bv, dtype=float),
        np.array(eq, dtype=float).reshape(-1, p), np.array(ev, dtype=float),
        ui, ei, conflicts,
    )


def _feasibility(theta: np.ndarray, c: _Constraints) -> dict:
    details = []
    for A, b, info, equality in (
        (c.A_ub, c.b_ub, c.ub_info, False),
        (c.A_eq, c.b_eq, c.eq_info, True),
    ):
        activity = A @ theta
        for value, bound, item in zip(activity, b, info):
            violation = abs(value - bound) if equality else max(0.0, value - bound)
            tolerance = PRIMAL_ATOL + PRIMAL_RTOL * max(abs(value), abs(bound))
            details.append({**item, "normalized_activity": float(value),
                            "normalized_bound": float(bound),
                            "violation": float(violation), "tolerance": float(tolerance),
                            "violation_to_tolerance": float(violation / tolerance)})
    ratios = [r["violation_to_tolerance"] for r in details]
    finite = bool(np.all(np.isfinite(theta)) and
                  all(np.isfinite(v) for v in ratios))
    return {"passed": finite and all(v <= 1.0 for v in ratios),
            "max_violation": max((r["violation"] for r in details), default=0.0),
            "max_violation_to_tolerance": max(ratios, default=0.0),
            "normalization": "each nonzero constraint row divided by its maximum absolute coefficient",
            "absolute_tolerance": PRIMAL_ATOL, "relative_tolerance": PRIMAL_RTOL,
            "constraints": details}


def _objective(theta, X, y, w, lam, reference):
    with np.errstate(over="raise", invalid="raise"):
        residual = X @ theta - y
        displacement = theta - reference
        data = float(np.dot(w * residual, residual))
        ridge = float(lam * np.dot(displacement, displacement))
        data_gradient = 2.0 * (X.T @ (w * residual))
        ridge_gradient = 2.0 * lam * displacement
        total = data + ridge
    if not (np.isfinite(total) and np.all(np.isfinite(data_gradient))
            and np.all(np.isfinite(ridge_gradient))):
        raise FloatingPointError("nonfinite objective or gradient")
    return total, data, ridge, data_gradient, ridge_gradient


def _multiplier_record(info, value):
    # A perfectly finite normalized multiplier can overflow when converted back
    # to the units of an extremely small original row. Keep the ratio available
    # without emitting Infinity into an otherwise usable JSON result.
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        original = float(np.divide(float(value), info["normalization_scale"]))
    representable = bool(np.isfinite(original))
    return {**info, "value_for_normalized_constraint": float(value),
            "value_for_original_constraint": original if representable else None,
            "original_multiplier_representable_in_float64": representable,
            "original_multiplier_ratio": {"numerator": float(value),
                                          "denominator": info["normalization_scale"]}}


def _kkt(theta, X, y, w, lam, reference, c, feasibility) -> dict:
    total, data, ridge, gd, gr = _objective(theta, X, y, w, lam, reference)
    gradient = gd + gr
    activity = c.A_ub @ theta
    slack = c.b_ub - activity
    near = ACTIVE_FACTOR * (PRIMAL_ATOL + PRIMAL_RTOL *
                             np.maximum(np.abs(activity), np.abs(c.b_ub)))
    active = np.flatnonzero(np.abs(slack) <= near)
    A_active = c.A_ub[active]
    dual_matrix = np.column_stack((A_active.T, c.A_eq.T))
    ni, ne = len(active), len(c.b_eq)
    dual_solver = {"name": "none", "success": True, "message": "no active constraints"}
    if ni + ne:
        # Inequality multipliers must be nonnegative; equality multipliers are free.
        lower = np.concatenate((np.zeros(ni), np.full(ne, -np.inf)))
        magnitude = max(1.0, float(np.max(np.abs(gradient))))
        dual_fit = lsq_linear(dual_matrix, -gradient / magnitude,
                             bounds=(lower, np.full(ni + ne, np.inf)),
                             method="bvls", tol=1e-12, max_iter=1000)
        duals = dual_fit.x * magnitude
        dual_solver = {"name": "scipy.optimize.lsq_linear/bvls",
                       "success": bool(dual_fit.success), "status": int(dual_fit.status),
                       "message": str(dual_fit.message)}
    else:
        duals = np.zeros(0)
    mu, nu = duals[:ni], duals[ni:]
    dual_term = dual_matrix @ duals
    stationarity = gradient + dual_term
    gradient_scale = max(1.0, float(np.max(np.abs(gd))), float(np.max(np.abs(gr))),
                         float(np.max(np.abs(dual_term))))
    stationarity_norm = float(np.max(np.abs(stationarity)))
    stationarity_tolerance = KKT_ATOL + KKT_RTOL * gradient_scale
    complementarity = mu * slack[active]
    comp_norm = float(np.max(np.abs(complementarity))) if ni else 0.0
    comp_tolerance = KKT_ATOL + KKT_RTOL * max(1.0, abs(total))
    finite = bool(np.all(np.isfinite(duals)) and np.isfinite(stationarity_norm)
                  and np.isfinite(comp_norm))
    dual_feasible = bool(np.all(mu >= 0.0))
    passed = bool(finite and feasibility["passed"] and dual_feasible
                  and stationarity_norm <= stationarity_tolerance
                  and comp_norm <= comp_tolerance)
    multipliers = []
    for idx, value in zip(active, mu):
        info = c.ub_info[int(idx)]
        multipliers.append(_multiplier_record(info, value))
    for info, value in zip(c.eq_info, nu):
        multipliers.append(_multiplier_record(info, value))
    return {"kind": "numerical_KKT", "passed": passed, "is_exact_proof": False,
            "strict_convexity_parameter": float(2.0 * lam),
            "primal_feasible": feasibility["passed"], "dual_feasible": dual_feasible,
            "stationarity_inf_norm": stationarity_norm,
            "stationarity_tolerance": stationarity_tolerance,
            "gradient_scale": gradient_scale,
            "complementarity_inf_norm": comp_norm,
            "complementarity_tolerance": comp_tolerance,
            "active_inequality_count": ni, "equality_count": ne,
            "multipliers": multipliers, "dual_solver": dual_solver,
            "objective_data_fit": data, "objective_regularization": ridge,
            "interpretation": "Numerical first-order optimality check for this convex problem; not empirical, causal, or statistical validation."}


def _failure(status, message, solver=None, **extra):
    result = {"success": False, "status": status, "coefficients": None,
              "objective": None, "solver": solver or {},
              "message": message, "feasibility": {"passed": False},
              "certificate": {"passed": False, "is_exact_proof": False}}
    result.update(extra)
    return result


def fit_constrained(design, targets, weights=None, *, regularization: float,
                    reference=None, constraints=None) -> dict:
    """Fit one coefficient vector subject to finite linear constraints.

    ``design`` has shape (n,p), ``targets`` and optional nonnegative ``weights``
    have shape (n,), and ``reference`` has shape (p,). At least one row must have
    positive weight. No intercept is added: include a constant column explicitly.
    Each constraint has coefficients of length p, optional finite lower/upper
    bounds, and an optional label. ``regularization`` must be strictly positive.

    Successful status is ``optimal_within_tolerance``. Returned multipliers use
    A_ub @ theta <= b_ub and grad(f) + A_ub.T @ mu + A_eq.T @ nu = 0.
    """
    X = _array(design, "design", 2)
    y = _array(targets, "targets", 1)
    n, p = X.shape
    if n == 0 or p == 0 or y.shape != (n,):
        raise ValueError("design must be nonempty and targets must have one value per row")
    w = np.ones(n) if weights is None else _array(weights, "weights", 1)
    if w.shape != (n,) or np.any(w < 0) or not np.any(w > 0):
        raise ValueError("weights must have length n, be nonnegative, and include a positive value")
    lam = _bound(regularization, "regularization")
    if isinstance(regularization, (bool, np.bool_)) or lam is None or lam <= 0:
        raise ValueError("regularization must be a finite strictly positive number")
    ref = np.zeros(p) if reference is None else _array(reference, "reference", 1)
    if ref.shape != (p,):
        raise ValueError("reference must have one value per coefficient")
    c = _constraints(constraints, p)
    version = {"numpy": np.__version__, "scipy": scipy.__version__}
    if c.conflicts:
        return _failure("infeasible", "Contradictory bounds in the supplied constraints",
                        {"name": "analytic_constraint_check", "versions": version},
                        certificate={"kind": "direct_constraint_contradiction", "passed": False,
                                     "is_exact_proof": True, "conflicts": c.conflicts})
    lp_info = {"name": "not_needed", "success": True}
    start = ref.copy()
    if len(c.b_ub) or len(c.b_eq):
        lp = linprog(np.zeros(p), A_ub=c.A_ub if len(c.b_ub) else None,
                     b_ub=c.b_ub if len(c.b_ub) else None,
                     A_eq=c.A_eq if len(c.b_eq) else None,
                     b_eq=c.b_eq if len(c.b_eq) else None,
                     bounds=[(None, None)] * p, method="highs",
                     options={"primal_feasibility_tolerance": LP_TOL,
                              "dual_feasibility_tolerance": LP_TOL})
        lp_info = {"name": "scipy.optimize.linprog/highs", "success": bool(lp.success),
                   "status": int(lp.status), "message": str(lp.message)}
        if not lp.success:
            status = "infeasible" if lp.status == 2 else "numerical_failure"
            return _failure(status, "Linear feasibility solve did not produce a feasible point",
                            {"name": "feasibility_only", "feasibility_solver": lp_info,
                             "versions": version},
                            certificate={"kind": "numerical_LP_infeasibility_report" if lp.status == 2
                                         else "no_certificate", "passed": False,
                                         "is_exact_proof": False, "farkas_certificate_available": False})
        start = np.array(lp.x, copy=True)
        if not _feasibility(start, c)["passed"]:
            return _failure("numerical_failure", "LP success failed independent primal residual checks",
                            {"name": "feasibility_only", "feasibility_solver": lp_info,
                             "versions": version}, feasibility=_feasibility(start, c))
    try:
        # Augmented least squares avoids explicitly squaring the condition number
        # in normal equations. Ridge remains part of the stated objective.
        with np.errstate(over="raise", invalid="raise"):
            root_w = np.sqrt(w)
            augmented = np.vstack((root_w[:, None] * X, np.sqrt(lam) * np.eye(p)))
            rhs = np.concatenate((root_w * y, np.sqrt(lam) * ref))
        direct, _, augmented_rank, _ = np.linalg.lstsq(augmented, rhs, rcond=None)
        solver = {"name": "numpy.linalg.lstsq/augmented_ridge", "success": True,
                  "augmented_rank": int(augmented_rank), "iterations": 0,
                  "feasibility_solver": lp_info, "versions": version}
        feasible = _feasibility(direct, c)
        if feasible["passed"]:
            candidate = direct
        else:
            scipy_constraints = []
            # SLSQP rejects redundant equality rows. Keep independent rows for
            # its solve, but retain EVERY original equality in final checks.
            if len(c.b_eq):
                _, R, pivots = qr(c.A_eq.T, pivoting=True, mode="economic")
                rank = int(np.linalg.matrix_rank(R))
                keep = np.asarray(pivots[:rank], dtype=int)
                scipy_constraints.append(LinearConstraint(c.A_eq[keep], c.b_eq[keep], c.b_eq[keep]))
            if len(c.b_ub):
                scipy_constraints.append(LinearConstraint(c.A_ub, -np.inf, c.b_ub))
            objective_scale = max(1.0, _objective(start, X, y, w, lam, ref)[0])

            def fun(theta):
                return _objective(theta, X, y, w, lam, ref)[0] / objective_scale

            def jac(theta):
                values = _objective(theta, X, y, w, lam, ref)
                return (values[3] + values[4]) / objective_scale

            fit = minimize(fun, start, jac=jac, method="SLSQP", constraints=scipy_constraints,
                           options={"ftol": SLSQP_FTOL, "maxiter": SLSQP_MAXITER, "disp": False})
            candidate = np.array(fit.x, dtype=float, copy=True)
            solver = {"name": "scipy.optimize.minimize/SLSQP", "success": bool(fit.success),
                      "status": int(fit.status), "message": str(fit.message),
                      "iterations": int(fit.nit), "objective_scale": objective_scale,
                      "feasibility_solver": lp_info, "versions": version}
        feasibility = _feasibility(candidate, c)
        certificate = _kkt(candidate, X, y, w, lam, ref, c, feasibility)
        objective = _objective(candidate, X, y, w, lam, ref)[0]
    except (FloatingPointError, np.linalg.LinAlgError, ValueError, RuntimeError) as exc:
        return _failure("numerical_failure", f"Numerical solve/check failed: {exc}",
                        {"name": "numeric_failure", "feasibility_solver": lp_info,
                         "versions": version})
    accepted = bool(certificate["passed"])
    diagnostics = {"rows": n, "parameters": p, "positive_weight_rows": int(np.count_nonzero(w > 0)),
                   "weighted_design_rank": int(np.linalg.matrix_rank(root_w[:, None] * X)),
                   "regularization": lam,
                   "empirical_validation_performed": False,
                   "causal_identification_performed": False}
    return {"success": accepted,
            "status": "optimal_within_tolerance" if accepted else "uncertified",
            "coefficients": candidate.tolist() if accepted else None,
            "candidate_coefficients": candidate.tolist(),
            "objective": float(objective), "solver": solver,
            "feasibility": feasibility, "certificate": certificate,
            "diagnostics": diagnostics,
            "message": "Accepted by independent numerical KKT checks" if accepted
            else "Candidate rejected by independent primal/KKT checks"}
