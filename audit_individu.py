"""Run the connected individual-game automaton and its independent contracts.

This adapter is local to the individual layer. It does not impersonate a
successful six-layer audit, and it does not turn game fixtures into empirical
measurements. Run: python audit_individu.py --output results/game
"""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import sys
import unittest

from worldfit.game_campaign import ROOT, run_campaign, source_manifest, write_json


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append({"id": test.id(), "status": "PASS"})

    def addFailure(self, test, error):
        super().addFailure(test, error)
        self.records.append({"id": test.id(), "status": "FAIL"})

    def addError(self, test, error):
        super().addError(test, error)
        self.records.append({"id": test.id(), "status": "ERROR"})

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.records.append({"id": test.id(), "status": "SKIP", "reason": reason})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "results/game"))
    parser.add_argument("--seeds", default="village-a,village-b,village-c")
    parser.add_argument("--population", type=int, default=40)
    parser.add_argument("--steps", type=int, default=168)
    args = parser.parse_args(argv)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_game*.py")
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2,
                                    resultclass=RecordedResult).run(suite)
    (output / "test_execution.txt").write_text(stream.getvalue(), encoding="utf-8")
    if not result.wasSuccessful():
        print(stream.getvalue(), file=sys.stderr)
        write_json(output / "verification.json", {
            "status": "FAIL", "phase": "independent contracts",
            "tests_run": result.testsRun, "tests": result.records,
            "campaign_executed": False,
        })
        return 1
    campaign = run_campaign(output, [s for s in args.seeds.split(",") if s],
                            args.population, args.steps)
    receipt = {
        "status": campaign["status"],
        "scope": campaign["scope"],
        "individual_adapter": "CONNECTED_AND_EXECUTED",
        "world_status": "INCOMPLETE_OTHER_LAYERS",
        "tests_run": result.testsRun, "tests": result.records,
        "campaign_executed": True,
        "campaign_checks_passed": campaign["checks_passed"],
        "campaign_checks_total": campaign["checks_total"],
        "counterfactual_count": campaign["counterfactual_count"],
        "catalogue_items_exposed": campaign["exposed_item_count"],
        "items_with_change_witness": len(campaign["items_changed_by_player_interventions"]),
        "items_without_change_witness": campaign["items_without_change_witness_in_this_campaign"],
        "change_witness_does_not_certify_every_downstream_mediation": True,
        "scientific_validation": False,
        "player_interest_measured": False,
        "source_files": source_manifest(),
        "campaign_file": "campaign.json",
        "test_log": "test_execution.txt",
    }
    write_json(output / "verification.json", receipt)
    from worldfit.game_report import render_game_report
    render_game_report(output)
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in {"tests", "source_files", "items_without_change_witness"}},
                     ensure_ascii=False, indent=2))
    return 0 if receipt["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
