"""Offline and deterministic campaign. All file outputs stay under the selected folder."""
import argparse
import csv
from dataclasses import asdict
import json
from pathlib import Path
import platform
import sys
import unittest

import numpy as np
import scipy

from calibration import ecology_fit, maintenance_fit, thermal_fit, weather_fit
from domain import energy_balance, resistive_branch, service_projection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

from test_campaign import (  # noqa: E402
    CONFIG, maintenance_counterfactual, network_comparison, traffic_comparison,
    transport_counterfactual,
)


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                    encoding="utf-8")


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    opts = parser.parse_args()
    opts.out.mkdir()
    out = opts.out
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_campaign.py")
    run = unittest.TextTestRunner(verbosity=2).run(suite)
    if not run.wasSuccessful():
        return 1
    ecology = ecology_fit(CONFIG["ecology"])
    maintenance = maintenance_fit(CONFIG["maintenance"])
    thermal, thermal_rows = thermal_fit(CONFIG["thermal"])
    weather, weather_rows = weather_fit(ROOT / "data/daily_summaries.csv", CONFIG["weather"])
    write_json(out / "calibration.json",
               {"ecology": ecology, "maintenance": maintenance, "thermal": thermal, "weather": weather})
    write_csv(out / "weather_predictions.csv",
              ["station", "date", "partition", "family", "observed_midrange_c", "estimated_c"], weather_rows)
    write_csv(out / "thermal_traces.csv",
              ["profile", "family", "year", "surface", "deep", "ref_surface", "ref_deep", "carbon_residual"],
              thermal_rows)
    if max(thermal["thermal_balance_max_residual"].values()) > 1e-10:
        raise AssertionError("thermal balance residual")
    if max(abs(x[-1]) for x in thermal_rows) > 1e-10:
        raise AssertionError("carbon mass residual")
    if thermal["surface_rmse"]["ramp/multi_carbon_two_layer"] >= thermal["surface_rmse"]["ramp/single_carbon_one_box"]:
        raise AssertionError("ramp synthetic teacher discrimination")
    status, traces = transport_counterfactual(CONFIG["transport"])
    write_json(out / "transport_trace.json", {
        "status": status, "trace": [{"case": case, "sample_tick": tick, "state": asdict(state)}
                                    for case, tick, state in traces],
        "traffic_alternatives": traffic_comparison(CONFIG["elastic_traffic"]),
    })
    write_json(out / "maintenance_trace.json", maintenance_counterfactual(CONFIG["maintenance"]))
    write_json(out / "network_trace.json", {
        "electricity_ac_dc_capacitated": network_comparison(CONFIG["network"]),
        "cascade_one_change": [service_projection(6, 5, True), service_projection(0, 5, True),
                                service_projection(6, 5, False)],
    })
    current, heat = resistive_branch(2, 5, 3)
    arrivals = {case: min(t for c, t, state in traces if c == case and
                         state.custody.get("load", ("", 0))[0] == "c")
                for case in ("open", "closed_after_dispatch")}
    write_json(out / "numeric_witness.json",
               {"energy_j": energy_balance(30, 10, 9, 1, 7), "current_a": current, "heat_w": heat,
                "mass_total": traces[0][2].mass(), "arrival_open": arrivals["open"],
                "arrival_reopened": arrivals["closed_after_dispatch"]})
    write_json(out / "campaign_receipt.json",
               {"tests": run.testsRun, "failures": len(run.failures), "errors": len(run.errors),
                "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                "scope": "synthetic R0/R1 fixtures and empirical descriptive station midrange"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
