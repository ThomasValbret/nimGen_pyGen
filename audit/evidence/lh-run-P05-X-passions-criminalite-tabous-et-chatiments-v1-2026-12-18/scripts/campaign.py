"""Campagne locale de P05-X, sur profils synthétiques et entrées Git épinglées."""

import csv
import importlib.metadata
import json
import math
import platform
import subprocess
import sys
from pathlib import Path

from composition import experiment_rows

ROOT = Path(__file__).resolve().parents[1]
SUITES = (
    "test_game_admission", "test_game_contracts", "test_game_plasticity",
    "test_game_theft", "test_social_contracts", "test_social_material", "test_social_revision",
)


def write_json(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2, allow_nan=False)
        file.write("\n")


def fit(rows):
    def slope(partition):
        numerator = sum((signal - prior) * (target - prior) for prior, signal, target in partition)
        denominator = sum((signal - prior) ** 2 for prior, signal, _ in partition)
        if denominator == 0:
            raise ValueError("Pente non identifiable dans cette tranche")
        return max(0.0, min(1.0, numerator / denominator))

    up = [row for row in rows if row[1] > row[0]]
    down = [row for row in rows if row[1] < row[0]]
    symmetric = slope(rows)
    return {
        "inertie": (0.0, 0.0),
        "relaxation symétrique": (symmetric, symmetric),
        "relaxation asymétrique": (slope(up), slope(down)),
    }


def predict(prior, signal, coefficients):
    coefficient = coefficients[0] if signal >= prior else coefficients[1]
    return prior + coefficient * (signal - prior)


def calibrate(out, recipe):
    with (ROOT / recipe["profiles"]).open(encoding="utf-8", newline="") as file:
        profiles = list(csv.DictReader(file))
    design = recipe["design_thresholds"]
    artifacts = {}
    for output, contract in recipe["outputs"].items():
        selected_profiles = [row for row in profiles if row["output"] == output]
        vectors = {row["profile"]: tuple(float(row[k]) for k in ("prior", "signal", "target"))
                   for row in selected_profiles}
        calibration = [vectors[row["profile"]] for row in selected_profiles if row["partition"] == "calibration"]
        readings = []
        for family, coefficients in fit(calibration).items():
            predictions = []
            for row in selected_profiles:
                prior, signal, target = vectors[row["profile"]]
                predicted = predict(prior, signal, coefficients)
                predictions.append(dict(row, prediction=predicted, residual=predicted - target))
            scores = {partition: math.sqrt(math.fsum(
                row["residual"] ** 2 for row in predictions if row["partition"] == partition
            ) / sum(row["partition"] == partition for row in predictions))
                      for partition in ("calibration", "validation")}
            readings.append({"family": family, "coefficients": coefficients, "rmse": scores, "predictions": predictions})
        best_error = min(row["rmse"]["calibration"] for row in readings)
        retained = next(row for row in readings if row["rmse"]["calibration"] <= best_error + design["tie_rmse"])
        lower, upper = contract["domain"]
        bounded = all(lower <= row["prediction"] <= upper for row in retained["predictions"])
        artifacts[output] = {
            "contract": contract, "fit_profiles": len(calibration),
            "holdout_profiles": len(selected_profiles) - len(calibration), "models": readings,
            "retained": retained["family"],
            "validation": bounded and retained["rmse"]["validation"] <= design["validation_rmse_max"],
            "single_anchor_rank": 1, "asymmetric_unknowns": 2,
        }
    write_json(out / "calibration.json", artifacts)
    return artifacts


def empirical_control(base, out):
    with (base / "data/tobacco/path_edwards2020_table3_cigarette_relapse.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        rows = [row for row in csv.DictReader(file)
                if row["context_variable"] == "time_since_last_cigarette_use"]
    if len(rows) < 3:
        raise ValueError("Trois strates PATH attendues")
    lower = max(float(row["ci95_low_probability"]) for row in rows)
    upper = min(float(row["ci95_high_probability"]) for row in rows)
    write_json(out / "path_control.json", {
        "rows_exact_fields": rows, "common_interval": [lower, upper],
        "intersection_nonempty": lower <= upper,
        "interpretation": "Diagnostic d'intersection des IC; aucun test simultané ni effet causal",
    })


def regression(base, out):
    argv = [sys.executable, "-B", "-m", "unittest"]
    with (out / "worldfit_unittest.log").open("xb") as file:
        for suite in SUITES:
            run = subprocess.run([*argv, "discover", "-v", "-s", "tests", "-p", suite + ".py"],
                                 cwd=base, stdout=file, stderr=subprocess.STDOUT, check=False)
            if run.returncode:
                raise RuntimeError(f"Régression ou erreur d'environnement: {suite}")


def main():
    base, out = (Path(arg).resolve() for arg in sys.argv[1:])
    out.mkdir()
    recipe = json.loads((ROOT / "recipes/preregistration.json").read_text(encoding="utf-8"))
    write_json(out / "environment.json", {"python": platform.python_version(),
               "numpy": importlib.metadata.version("numpy"), "scipy": importlib.metadata.version("scipy"),
               "system": platform.system(), "machine": platform.machine()})
    calibration = calibrate(out, recipe)
    effects = experiment_rows(calibration)
    write_json(out / "composition.json", effects)
    empirical_control(base, out)
    with (out / "p05_unittest.log").open("xb") as file:
        subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-v", "-s", "tests"],
                       cwd=ROOT, stdout=file, stderr=subprocess.STDOUT, check=True)
    regression(base, out)
    failed = [row["id"] for row in effects if row["result"] == "FAIL"]
    print(json.dumps({"composition": len(effects), "failed": failed,
                      "fits_accepted_in_fixture": sum(item["validation"] for item in calibration.values())}))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
