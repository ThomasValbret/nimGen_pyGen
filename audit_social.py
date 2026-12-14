"""Run the social/game contracts and the focused causal campaign.

Default: standard-library game tests only. --full also runs the historical
fitting workshop tests, which require the pinned scientific dependencies.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import unittest

from worldfit.social_campaign import run_social_campaign, source_hashes


ROOT = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description="Vérifier les interactions sociales situées et leurs conséquences")
    parser.add_argument("--output", default="results/social")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--seeds", default="foyer-a,foyer-b,foyer-c")
    parser.add_argument("--full", action="store_true", help="Inclure aussi les tests historiques de l'atelier empirique")
    parser.add_argument("--reuse-campaign", help="Vérifier les sources d'une campagne déjà exécutée au lieu de la rejouer")
    args = parser.parse_args(argv)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    before = source_hashes()
    suite = unittest.TestSuite()
    patterns = ["test_*.py"] if args.full else ["test_game*.py", "test_social*.py"]
    for pattern in patterns:
        suite.addTests(unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern=pattern))
    with (output / "test_execution.txt").open("w", encoding="utf-8") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    if args.reuse_campaign:
        campaign = json.loads(Path(args.reuse_campaign).read_text(encoding="utf-8"))
    elif result.wasSuccessful():
        campaign = run_social_campaign(output / "campaign", args.seeds.split(","), args.days)
    else:
        campaign = {"status": "NOT_RUN_TEST_FAILURE", "source_files": {}}
    after = source_hashes()
    current = campaign.get("source_files") == after
    passed = result.wasSuccessful() and before == after and current and campaign.get("status") == "PASS"
    receipt = {
        "status": "PASS" if passed else "FAIL_OR_INCOMPLETE",
        "scope": "SOCIAL_GAME_PROTOTYPE_NOT_EMPIRICAL_OR_GLOBAL_WORLD_VALIDATION",
        "tests_run": result.testsRun, "tests_passed": result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped),
        "failures": [{"test": str(t), "traceback": trace} for t, trace in result.failures],
        "errors": [{"test": str(t), "traceback": trace} for t, trace in result.errors],
        "skipped": [{"test": str(t), "reason": why} for t, why in result.skipped],
        "full_historical_workshop_tests_included": args.full,
        "source_files_stable_during_verification": before == after,
        "campaign_sources_current": current,
        "campaign_checks_passed": campaign.get("checks_passed", 0),
        "campaign_checks_total": campaign.get("checks_total", 0),
        "campaign_status": campaign.get("status"),
        "source_files": after,
        "test_output_sha256": hashlib.sha256((output / "test_execution.txt").read_bytes()).hexdigest(),
    }
    (output / "verification.json").write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "source_files"}, ensure_ascii=False, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
