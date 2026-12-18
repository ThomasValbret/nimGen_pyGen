"""Replay the two historical P05-G fixtures in an isolated work directory."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    work = Path(__file__).resolve().parent
    inputs = work.parent / "inputs"
    historical = inputs / "p05g"
    for path in (
        "scripts/reference.py",
        "scripts/calibrate.py",
        "tests/run_reference.py",
        "inputs/scoped_historical_contracts.jsonl",
    ):
        destination = work / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(historical / path, destination)
    for path in ("evidence", "fixtures", "models"):
        (work / path).mkdir()
    shutil.copytree(inputs / "worldfit", work / "worldfit")
    environment = {
        "LANG": "C.UTF-8",
        "PYTHONPATH": str(work),
        "OPENBLAS_NUM_THREADS": "1",
    }
    scenarios = [
        ("tests/run_reference.py", "evidence/reference_raw.json", "reference"),
        ("scripts/calibrate.py", "evidence/calibration_stdout.json", "calibration"),
    ]
    for script, output, label in scenarios:
        print(f"Replay {label}: {script}", flush=True)
        with (work / output).open("wb") as result:
            subprocess.run(
                [sys.executable, "-B", script],
                cwd=work,
                env=environment,
                stdout=result,
                check=True,
                timeout=60,
            )
    reference = json.loads((work / "evidence/reference_raw.json").read_bytes())
    calibration = json.loads((work / "evidence/calibration_stdout.json").read_bytes())
    if reference["passed"] != 224 or reference["total"] != 224:
        raise ValueError("Unexpected count of reference assertions")
    if len(calibration["models"]) != 8 or any(
        model["status"] != "SYNTHETIC_FIT_ONLY" for model in calibration["models"]
    ):
        raise ValueError("Unexpected count or status of synthetic fits")
    print(f"Python {sys.version}")
    print(f"Reference: {reference['passed']}/{reference['total']}")
    print(f"Synthetic fits: {len(calibration['models'])}/8")


if __name__ == "__main__":
    main()
