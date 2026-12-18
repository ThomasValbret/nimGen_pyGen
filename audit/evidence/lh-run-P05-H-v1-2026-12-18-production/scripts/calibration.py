"""Fit isolated outputs, select on validation, evaluate test, then export coefficients."""

import csv
from collections import Counter
from datetime import date
from math import exp, pi

import numpy as np
from scipy.linalg import expm
from scipy.optimize import least_squares


def rmse(actual, expected):
    return float(np.sqrt(np.mean(np.square(np.asarray(actual) - expected))))


def choose(candidates, test_name="test"):
    winner = min(candidates, key=lambda x: (candidates[x]["metrics"]["validation"], x))
    return {"selected": winner, "candidates": candidates, "selection_partition": "validation",
            "final_partition": test_name}


def solve_scalar(inputs, target):
    inputs = np.asarray(inputs)
    return max(0.0, float(inputs @ target / (inputs @ inputs + 1e-8)))


def ecology_fit(config):
    data = {part: np.asarray(config[part]).T for part in ("training", "validation", "test")}
    targets = config["growth_targets"]

    def bases(values):
        stock, capacity, water, nutrient, temperature = values
        potential = stock * (1 - stock / capacity)
        return {
            "logistic": potential,
            "multiplicative": potential * water * nutrient * temperature,
            "minimum": potential * np.minimum.reduce([water, nutrient, temperature]),
        }

    candidates = {}
    for family, feature in bases(data["training"]).items():
        rate = solve_scalar(feature, targets["training"])
        predictions = {part: (rate * bases(values)[family]).tolist()
                       for part, values in data.items()}
        candidates[family] = {
            "parameters": {"growth_per_tick": rate}, "predictions": predictions,
            "metrics": {part: rmse(pred, targets[part]) for part, pred in predictions.items()},
            "training_design_norm": float(np.linalg.norm(feature)),
        }
    return {**choose(candidates), "targets": targets, "evidence": "synthetic_design_targets"}


def maintenance_fit(config):
    ages = {part: np.asarray(values) for part, values in config["ages"].items()}
    targets = config["survival_targets"]
    families = {
        "deterministic_threshold": lambda t, theta: (t < theta[0]).astype(float),
        "ctmc_exponential": lambda t, theta: np.exp(-theta[0] * t),
        "weibull_hazard": lambda t, theta: np.exp(-np.power(t / theta[0], theta[1])),
    }
    starts = {"ctmc_exponential": ([0.1], [1e-6], [3]),
              "weibull_hazard": ([10, 2], [0.1, 0.1], [100, 8])}
    candidates = {}
    for family, predict in families.items():
        design_info = {}
        if family == "deterministic_threshold":
            grid = np.arange(0.25, 30, 0.25)
            rate = min(grid, key=lambda t: rmse(predict(ages["training"], [t]), targets["training"]))
            theta = np.array([rate])
            names = ["threshold_ticks"]
            design_info["equal_training_grid_minima"] = sum(
                rmse(predict(ages["training"], [t]), targets["training"]) ==
                rmse(predict(ages["training"], theta), targets["training"]) for t in grid)
        else:
            start, lower, upper = starts[family]
            fit = least_squares(lambda x: predict(ages["training"], x) - targets["training"],
                                start, bounds=(lower, upper))
            if not fit.success:
                raise RuntimeError(fit.message)
            theta = fit.x
            names = ["transition_per_tick"] if family == "ctmc_exponential" else ["scale_ticks", "shape"]
            design_info["jacobian_singular_values"] = np.linalg.svd(fit.jac, compute_uv=False).tolist()
        predictions = {part: predict(values, theta).tolist() for part, values in ages.items()}
        candidates[family] = {
            "parameters": dict(zip(names, theta.tolist())), "predictions": predictions,
            "metrics": {part: rmse(pred, targets[part]) for part, pred in predictions.items()},
            **design_info,
        }
    return {**choose(candidates), "targets": targets, "evidence": "synthetic_design_targets"}


def weather_rows(path, config):
    days = {p: {} for p in ("train", "validation", "test")}
    exclusions = Counter()
    seen = set()
    with path.open(newline="") as stream:
        for record in csv.DictReader(stream):
            station = record["STATION"]
            day = date.fromisoformat(record["DATE"])
            key = station, day
            if key in seen:
                raise ValueError(f"duplicate observation: {key}")
            seen.add(key)
            if station not in config["stations"]:
                raise ValueError(f"unexpected station {station}")
            if not record["TMIN"] or not record["TMAX"]:
                exclusions["missing_pair"] += 1
                continue
            flags = [record[k].split(",") for k in ("TMIN_ATTRIBUTES", "TMAX_ATTRIBUTES")]
            if any(len(flag) < 2 or flag[1] for flag in flags):
                exclusions["bad_or_missing_quality_flag"] += 1
                continue
            low, high = float(record["TMIN"]), float(record["TMAX"])
            if not np.isfinite([low, high]).all() or low > high:
                exclusions["invalid_range"] += 1
                continue
            part, = [name for name in days if config[name][0] <= day.year <= config[name][1]]
            days[part].setdefault(station, []).append((day, low, high))
    return days, dict(exclusions)


def weather_design(rows, family):
    number = len(rows)
    if family == "monthly":
        design = np.zeros((number, 12))
        design[np.arange(number), [day.month - 1 for day, _, _ in rows]] = 1
        return design
    phase = np.array([
        2 * pi * (day - date(day.year, 1, 1)).days /
        (date(day.year + 1, 1, 1) - date(day.year, 1, 1)).days for day, _, _ in rows
    ])
    columns = [np.ones(number), np.sin(phase), np.cos(phase)]
    if family == "harmonic_2":
        columns.extend([np.sin(2 * phase), np.cos(2 * phase)])
    return np.column_stack(columns)


def weather_fit(path, config):
    days, exclusions = weather_rows(path, config)
    comparisons, raw = {}, []
    for station in config["stations"]:
        rows = {part: sorted(stations[station]) for part, stations in days.items()}
        target = {part: np.array([(low + high) / 2 for _, low, high in group])
                  for part, group in rows.items()}
        candidates = {}
        for family in ("monthly", "harmonic_1", "harmonic_2"):
            design = {part: weather_design(group, family) for part, group in rows.items()}
            x, y = design["train"], target["train"]
            penalty = np.eye(x.shape[1]) * config["ridge"]
            if family != "monthly":
                penalty[0, 0] = 0
            beta = np.linalg.solve(x.T @ x / len(x) + penalty, x.T @ y / len(x))
            predicted = {part: d @ beta for part, d in design.items()}
            candidates[family] = {
                "parameters": beta.tolist(),
                "metrics": {part: rmse(pred, target[part]) for part, pred in predicted.items()},
                "design_rank": int(np.linalg.matrix_rank(x)),
                "design_condition": float(np.linalg.cond(x)),
            }
            for part, group in rows.items():
                for (day, _, _), y, estimate in zip(group, target[part], predicted[part]):
                    raw.append((station, day.isoformat(), part, family, float(y), float(estimate)))
        selected = choose(candidates)
        selected["counts"] = {part: len(group) for part, group in rows.items()}
        selected["test_year_rmse"] = {
            year: rmse([row[-1] for row in raw if row[0] == station and row[2:4] ==
                        ("test", selected["selected"]) and row[1][:4] == str(year)],
                       [row[-2] for row in raw if row[0] == station and row[2:4] ==
                        ("test", selected["selected"]) and row[1][:4] == str(year)])
            for year in range(config["test"][0], config["test"][1] + 1)
        }
        comparisons[station] = selected
    for station, result in comparisons.items():
        train_stations = [s for s in config["stations"] if s != station]
        families = ("monthly", "harmonic_1", "harmonic_2")
        family = min(families, key=lambda f: np.mean([
            comparisons[s]["candidates"][f]["metrics"]["validation"] for s in train_stations]))
        coeffs = np.mean([comparisons[s]["candidates"][family]["parameters"]
                          for s in train_stations], axis=0)
        rows = sorted(days["test"][station])
        result["spatial_transfer"] = {
            "train_stations": train_stations, "family": family, "parameters": coeffs.tolist(),
            "rmse": rmse(weather_design(rows, family) @ coeffs,
                         [(low + high) / 2 for _, low, high in rows]),
        }
    return {"comparisons": comparisons, "excluded_rows": exclusions,
            "evidence": "empirical_descriptive_only"}, raw


def teacher_response(forcing, teacher):
    feedback, surface, deep, exchange = (teacher[k] for k in
        ("feedback", "surface_capacity", "deep_capacity", "exchange"))
    generator = np.array([[-(feedback + exchange) / surface, exchange / surface, 1 / surface],
                          [exchange / deep, -exchange / deep, 0], [0, 0, 0]])
    transition = expm(generator)
    state = np.zeros(2)
    rows = [state.tolist()]
    for drive in forcing:
        state = (transition @ [*state, drive])[:2]
        rows.append(state.tolist())
    return np.array(rows)


def carbon_forcing(emissions, fractions, lifetimes):
    """Dimensionless anomaly fixture with exact bookkeeping of carbon moved to sinks."""
    if len(fractions) != len(lifetimes) or not np.isclose(sum(fractions), 1):
        raise ValueError("invalid carbon partition")
    decay = np.array([1 if life is None else exp(-1 / life) for life in lifetimes])
    storage = np.zeros(len(fractions))
    sink, emitted = 0.0, 0.0
    trace = []
    for amount in emissions:
        emitted += amount
        with_input = storage + amount * np.asarray(fractions)
        storage = with_input * decay
        sink += float(sum(with_input - storage))
        atmospheric = float(sum(storage))
        trace.append((atmospheric, sink, emitted, atmospheric + sink - emitted))
    return np.array(trace)


def thermal_fit(config):
    years = config["years"]
    teacher = config["teacher"]
    train = np.repeat(config["forcing_train"], years)
    validation = np.r_[np.repeat(config["forcing_validation"], years // 2), np.zeros(years - years // 2)]
    profiles = {"training": train, "validation": validation}
    deep_capacity = teacher["deep_capacity"]
    surface, deep = teacher_response(train, teacher).T
    # Deep output uses imposed surface states. Capacity is fixed because only exchange/capacity is identifiable.
    deep_rate = solve_scalar(surface[:-1] - deep[:-1], np.diff(deep))
    # Surface output uses imposed deep states. No objective combines outputs.
    shared_exchange = deep_capacity * deep_rate
    designs = {
        "one_box": np.column_stack((train, -surface[:-1])),
        "two_layer": np.column_stack((train - shared_exchange * (surface[:-1] - deep[:-1]),
                                      -surface[:-1])),
    }
    models = {}
    for name, design in designs.items():
        y = np.diff(surface)
        ridge = 1e-6
        fit = least_squares(
            lambda beta: np.r_[design @ beta - y, np.sqrt(ridge) * beta],
            np.full(design.shape[1], 0.1), bounds=(0, 1),
        )
        if not fit.success:
            raise RuntimeError(fit.message)
        beta = fit.x.tolist()
        models[name] = {
            "surface_coefficients": beta,
            "shared_exchange": shared_exchange if name == "two_layer" else 0.0,
            "deep_exchange_per_year": deep_rate if name == "two_layer" else 0.0,
            "design_singular_values": np.linalg.svd(design, compute_uv=False).tolist(),
            "surface_local_train_rmse": rmse(design @ fit.x, y),
        }
    fractions = config["carbon_fractions"]
    lifetimes = config["carbon_times_years"]
    impulses = {"impulse": np.r_[20, np.zeros(years - 1)], "ramp": np.linspace(0, 0.8, years)}

    def rollout(forcing, name):
        beta = models[name]["surface_coefficients"]
        exchange = models[name]["shared_exchange"]
        storage_residuals = []
        s, d = 0.0, 0.0
        states = [[s, d]]
        for drive in forcing:
            diff = s - d
            new_s = s + beta[0] * (drive - exchange * diff) - beta[1] * s
            new_d = d + models[name]["deep_exchange_per_year"] * diff
            storage_residuals.append((new_s - s) / beta[0] + deep_capacity * (new_d - d)
                                     - (drive - beta[1] / beta[0] * s))
            s, d = new_s, new_d
            states.append([s, d])
        return np.array(states), max(map(abs, storage_residuals))

    rows, comparisons, closure = [], {}, {}
    for profile, forcing in profiles.items():
        reference = teacher_response(forcing, teacher)
        for family in models:
            predicted, closure[f"{profile}/{family}"] = rollout(forcing, family)
            comparisons[f"{profile}/{family}"] = rmse(predicted[:, 0], reference[:, 0])
            rows.extend((profile, family, t, *pair, *ref, 0.0)
                        for t, (pair, ref) in enumerate(zip(predicted, reference)))
    for profile, emissions in impulses.items():
        true_carbon = carbon_forcing(emissions, fractions, lifetimes)
        one_carbon = carbon_forcing(emissions, [1.0], [32.0])
        reference = teacher_response(true_carbon[:, 0] * 0.05, teacher)
        for family, carbon, model in (
            ("single_carbon_one_box", one_carbon, "one_box"),
            ("single_carbon_two_layer", one_carbon, "two_layer"),
            ("multi_carbon_two_layer", true_carbon, "two_layer"),
        ):
            predicted, closure[f"{profile}/{family}"] = rollout(carbon[:, 0] * 0.05, model)
            comparisons[f"{profile}/{family}"] = rmse(predicted[:, 0], reference[:, 0])
            rows.extend((profile, family, t, *pair, *ref, residual)
                        for t, (pair, ref, residual) in enumerate(
                            zip(predicted[1:], reference[1:], carbon[:, 3]), start=1))
    return {
        "models": models, "surface_rmse": comparisons, "thermal_balance_max_residual": closure,
        "deep_local_train_rmse": rmse(deep_rate * (surface[:-1] - deep[:-1]), np.diff(deep)),
        "deep_capacity_fixed": deep_capacity,
        "deep_identified_ratio_only": True, "evidence": "synthetic_teacher",
    }, rows
