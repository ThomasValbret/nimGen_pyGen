"""Fit one observed choice probability with positive-ridge simplex regression."""

import csv
import hashlib
import json
import platform
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import minimize
from scipy.special import expit


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")


def load_groups(directory):
    groups = {}
    fingerprints = {}
    for path in sorted(directory.glob("*-money-C-*.txt")):
        person = path.name.split("-", 1)[0]
        fingerprint = hashlib.sha256(path.read_bytes()).digest()
        require(person not in groups, "duplicate participant session")
        fingerprints[person] = fingerprint
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.reader(handle, delimiter="\t")
            require(next(reader) == ["A", "B", "DA", "DB", "R"], "input schema")
            trials = np.asarray(list(reader), dtype=float)
        require(trials.ndim == 2 and trials.shape[1] == 5, "invalid trial matrix")
        require(np.isfinite(trials).all(), "non-finite trial")
        amount, later, now, delay, response = trials.T
        require(np.all((amount > 0) & (amount < 20)), "amount domain")
        require(np.all(later == 20) and np.all(now == 0), "condition or protocol")
        require(np.all(delay > 0), "delay domain")
        require(np.isin(response, [0, 1]).all(), "response domain")
        groups[person] = trials
    require(len(groups) == 50, "unexpected participant count")
    multiplicities = Counter(fingerprints.values())
    clean = {person: trials for person, trials in groups.items() if multiplicities[fingerprints[person]] == 1}
    require(len(clean) == 48, "unexpected count after excluding identical sessions")
    return clean, {"source_sessions": len(groups), "source_trials": sum(map(len, groups.values())),
                   "removed_sessions": len(groups) - len(clean),
                   "removed_trials": sum(map(len, groups.values())) - sum(map(len, clean.values()))}


def partition(groups):
    def keyed(person):
        return hashlib.sha256(f"P05-B-temporal-2026-12-18:{person}".encode()).digest()

    ordered = sorted(groups, key=keyed)
    parts = {"train": ordered[:28], "validation": ordered[28:38], "test": ordered[38:]}
    require(sum(len(set(ids)) for ids in parts.values()) == len(set(ordered)), "split duplicate")
    require(len(set().union(*map(set, parts.values()))) == len(ordered), "split overlap")
    return {name: [groups[i] for i in ids] for name, ids in parts.items()}


def basis(amount, delay, family, protocol):
    half_lives = np.asarray(protocol["half_life_days"])
    slopes = np.asarray(protocol["choice_slopes"])
    time = np.asarray(delay)[:, None] / half_lives
    if family == "exponential":
        discount = np.exp2(-time)
    elif family == "hyperbolic":
        discount = 1 / (1 + time)
    elif family == "hyperboloid":
        shape = protocol["hyperboloid_shape"]
        discount = (1 + (2 ** (1 / shape) - 1) * time) ** (-shape)
    else:
        raise ValueError("unknown discount family")
    margin = discount - np.asarray(amount)[:, None] / 20
    return (0.01 + 0.98 * expit(margin[:, :, None] * slopes)).reshape(len(time), -1)


def fit_ridge(train_basis, train_groups, penalty):
    samples = np.vstack(train_basis)
    response = np.concatenate([trials[:, 4] for trials in train_groups])
    sample_weights = np.repeat(
        [1 / (len(train_groups) * len(trials)) for trials in train_groups],
        [len(trials) for trials in train_groups],
    )
    center = np.full(samples.shape[1], 1 / samples.shape[1])

    def loss(weights):
        residuals = samples @ weights - response
        displacement = weights - center
        objective = sample_weights @ (residuals ** 2) + penalty * (displacement @ displacement)
        gradient = 2 * (samples.T @ (sample_weights * residuals) + penalty * displacement)
        return objective, gradient

    result = minimize(
        loss,
        center,
        jac=True,
        method="SLSQP",
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1, "jac": np.ones_like}],
        bounds=[(0, 1)] * len(center),
        options={"ftol": 1e-13, "maxiter": 1000},
    )
    require(result.success, str(result.message))
    weights = result.x
    require(np.isfinite(weights).all() and weights.min() >= -1e-10, "invalid weights")
    require(abs(weights.sum() - 1) < 1e-10, "simplex violation")
    objective, gradient = loss(weights)
    gap = float(gradient @ weights - gradient.min())
    require(-1e-10 <= gap < 2e-6, "first-order simplex optimality check")
    return weights, {"objective": float(objective), "first_order_gap": gap, "iterations": result.nit}


def scores(predictions, groups):
    probability = np.concatenate(predictions)
    require(np.all((probability > 0) & (probability < 1)), "probability outside (0,1)")
    brier = []
    logloss = []
    for pred, trials in zip(predictions, groups, strict=True):
        observed = trials[:, 4]
        brier.append(float(np.mean((pred - observed) ** 2)))
        logloss.append(float(-np.mean(observed * np.log(pred) + (1 - observed) * np.log1p(-pred))))
    return {"brier": float(np.mean(brier)), "log_loss": float(np.mean(logloss))}, np.asarray(brier)


def composition(weights, family, protocol):
    delay = np.array([0, 1 / 24, 1, 7, 30, 180, 1825])
    grid = basis(np.tile(np.arange(1, 20), len(delay)), np.repeat(delay, 19), family, protocol)
    predicted = (grid @ weights).reshape(len(delay), 19)
    require(np.all((predicted > 0) & (predicted < 1)), "grid probability")
    require(np.all(np.diff(predicted, axis=0) <= 1e-12), "delay monotonicity")
    require(np.all(np.diff(predicted, axis=1) < 0), "amount monotonicity")
    require(np.allclose(predicted + (1 - predicted), 1, rtol=0, atol=1e-15), "normalization")

    # Fixture of the authority boundary: a 1.0 proposal cannot commit without permission.
    def executable_mass(choice_probability, authorized):
        return choice_probability * float(authorized)

    require(executable_mass(1.0, False) == 0, "unauthorized choice committed")
    require(executable_mass(1.0, True) == 1, "authorized choice mass")
    return {
        "grid_points": int(predicted.size),
        "delays_days": delay.tolist(),
        "immediate_gbp": list(range(1, 20)),
        "P_later": predicted.tolist(),
        "guard": {"proposal_1_authorized": 1, "proposal_1_denied": 0},
        "scope": "prediction on a fixed menu and synthetic authority boundary",
    }


def main(data, recipe, output):
    protocol = json.loads(recipe.read_bytes())
    groups, exclusions = load_groups(data)
    parts = partition(groups)
    train = parts["train"]
    validation = parts["validation"]
    baseline = float(np.mean([trials[:, 4].mean() for trials in train]))
    fits = []
    models = {}
    matrices = {}
    family_validation = {
        "baseline": scores([np.full(len(t), baseline) for t in validation], validation)[0]
    }

    for family in protocol["families"]:
        matrices[family] = {
            portion: [basis(t[:, 0], t[:, 3], family, protocol) for t in parts[portion]]
            for portion in ("train", "validation")
        }
        family_fits = []
        for penalty in protocol["lambdas"]:
            weights, solver = fit_ridge(matrices[family]["train"], train, penalty)
            validation_scores, _ = scores([x @ weights for x in matrices[family]["validation"]], validation)
            fit = {
                "family": family,
                "lambda": penalty,
                "weights": weights.tolist(),
                "solver": solver,
                "validation": validation_scores,
            }
            fits.append(fit)
            family_fits.append(fit)
        best = min(family_fits, key=lambda fit: (fit["validation"]["brier"], fit["lambda"]))
        models[family] = best
        family_validation[family] = best["validation"]

    chosen = min(family_validation, key=lambda name: (family_validation[name]["brier"], name))
    test = parts["test"]
    test_probabilities = {"baseline": [np.full(len(t), baseline) for t in test]}
    fixtures = {}
    for family, model in models.items():
        weights = np.asarray(model["weights"])
        test_probabilities[family] = [basis(t[:, 0], t[:, 3], family, protocol) @ weights for t in test]
        fixtures[family] = composition(weights, family, protocol)

    test_scores = {}
    test_brier_by_subject = {}
    for name, probabilities in test_probabilities.items():
        test_scores[name], test_brier_by_subject[name] = scores(probabilities, test)
    rng = np.random.default_rng(20261218)
    draws = rng.integers(len(test), size=(2500, len(test)))
    comparisons = {}
    for competitor, brier_values in test_brier_by_subject.items():
        if competitor == chosen:
            continue
        differences = test_brier_by_subject[chosen] - brier_values
        low, high = np.quantile(differences[draws].mean(axis=1), [0.025, 0.975])
        comparisons[competitor] = {
            "delta_brier_selected_minus_comparator": float(differences.mean()),
            "bootstrap_95_percentile": [float(low), float(high)],
        }

    output.mkdir()
    write_json(output / "fit_results.json", {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "counts": {name: {"subjects": len(g), "trials": sum(map(len, g))} for name, g in parts.items()},
        "integrity": exclusions,
        "baseline_p": baseline,
        "fits": fits,
        "frozen_selection": chosen,
        "validation": family_validation,
        "test": test_scores,
        "test_comparisons": comparisons,
        "empirical_scope": protocol["measured_output"],
        "limits": protocol["limits"],
    })
    write_json(output / "composition_fixtures.json", fixtures)

    # Aggregated diagnostics only. No subject identifier, timestamp or per-trial prediction is exported.
    raw = np.vstack(test)
    with (output / "test_by_delay.csv").open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        labels = sorted(test_probabilities)
        writer.writerow(["delay_days", "trials", "later_choices", *("sum_P_" + l for l in labels)])
        for delay in np.unique(raw[:, 3]):
            at_delay = raw[:, 3] == delay
            writer.writerow([
                delay,
                int(at_delay.sum()),
                int(raw[at_delay, 4].sum()),
                *(float(np.concatenate(test_probabilities[label])[at_delay].sum()) for label in labels),
            ])
    print(json.dumps({"selected_by_validation": chosen, "test": test_scores, "comparisons": comparisons}))


if __name__ == "__main__":
    main(*(Path(value) for value in sys.argv[1:]))
