"""Off-line output-by-output synthetic calibration and held-out comparisons."""
import csv
import json
from pathlib import Path
import numpy as np


def outputs(x):
    a, b, c = x.T
    return {
        "research_intensity": (0.25 * np.minimum(a, b) * c, 0.0, 0.25, np.minimum(a, b) * c),
        "replication_latency": (1 + 6 * (1 - np.minimum(a, b)), 1.0, 7.0, 1 - np.minimum(a, b)),
        "local_adoption": (np.minimum(a, b) * c, 0.0, 1.0, np.minimum(a, b) * c),
        "maintenance_availability": (a * b * c, 0.0, 1.0, a * b * c),
    }


def fit(spec, out):
    settings = spec["fits"]
    n, m = settings["training_rows"], settings["holdout_rows"]
    rng = np.random.default_rng(settings["rng_seed"])
    x = rng.integers(0, 21, size=(n + m, 3)) / 20
    # Holdout includes boundary controls forced independently of model selection.
    x[n:n + 4] = [[0, 1, 1], [1, 0, 1], [1, 1, 0], [1, 1, 1]]
    report = {}
    dataset = []
    predictions = []
    for name, (y, floor, ceiling, structured) in outputs(x).items():
        candidates = []
        designs = {
            "constante": np.ones((n + m, 1)),
            "affine": np.column_stack((np.ones(n + m), x)),
            "forme structurée bornée": np.column_stack((np.ones(n + m), structured)),
        }
        for form, matrix in designs.items():
            coef = np.linalg.lstsq(matrix[:n], y[:n], rcond=None)[0]
            raw = matrix @ coef
            estimate = np.clip(raw, floor, ceiling)
            error = np.abs(estimate - y)
            candidates.append(dict(form=form, coefficients=coef.tolist(), bounded=[floor, ceiling],
                                   train_mae=float(error[:n].mean()), holdout_mae=float(error[n:].mean()),
                                   holdout_max_error=float(error[n:].max()),
                                   extrapolation="hors domaine [0,1]^3 interdite",
                                   clipped_holdout=int(np.count_nonzero(raw[n:] != estimate[n:]))))
            for idx, (raw_value, value) in enumerate(zip(raw, estimate)):
                predictions.append([name, form, idx, raw_value, value])
        selected = min(candidates, key=lambda row: (row["holdout_mae"], len(row["coefficients"])))
        report[name] = dict(unit=settings["outputs"][name], selected=selected["form"], candidates=candidates,
                            status="SYNTHETIC_KNOWN_FORM_RECOVERY", empirical="OPEN", runtime_consumed=False,
                            scale_sensitivity_mae={str(scale): float(np.mean(np.abs(y[n:] -
                                np.clip(floor + scale * (y[n:] - floor), floor, ceiling))))
                                for scale in (0.5, 1, 1.5)})
        for idx, (features, target) in enumerate(zip(x, y)):
            dataset.append([name, idx, "train" if idx < n else "holdout", *features, target])
    for name, rows, header in (
        ("calibration_data.csv", dataset, ["output", "row", "split", "x1", "x2", "x3", "target"]),
        ("calibration_predictions.csv", predictions, ["output", "form", "row", "raw", "bounded"]),
    ):
        with (out / name).open("w", newline="", encoding="utf-8") as file:
            csv.writer(file, lineterminator="\n").writerows([header, *rows])
    return report
