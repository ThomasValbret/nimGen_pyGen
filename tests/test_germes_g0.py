"""Synthetic tests of the G0 gate, not evidence of human enjoyment."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from germfit import audit as gate


class TreeContracts(unittest.TestCase):
    def test_git_empty_tree_vector(self):
        self.assertEqual(gate.tree_id([]), "4b825dc642cb6eb9a060e54bf8d69288fbee4904")

    def test_complete_real_reference_matches(self):
        report = gate.check_legacy()
        self.assertEqual(report["status"], "PASS", report)
        self.assertEqual(report["actual_legacy_tree"], gate.BASE_TREE)
        self.assertTrue(all(row["status"] == "KEEP" for row in report["roots"]))

    def test_tree_order_is_input_independent(self):
        rows = [("100644", "a.c", gate.object_id("blob", b"c")),
                ("40000", "a", gate.tree_id([]))]
        self.assertEqual(gate.tree_id(rows), gate.tree_id(list(reversed(rows))))

    def test_changed_file_is_not_keep(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "example").write_bytes(b"new")
            expected = gate.object_id("blob", b"old")
            tree = gate.tree_id([("100644", "example", expected)])
            with patch.object(gate, "BASE_ROOTS", {"example": expected}), patch.object(gate, "BASE_TREE", tree):
                report = gate.check_legacy(root)
            self.assertEqual(report["status"], "FAIL")
            self.assertEqual(report["roots"][0]["status"], "CHANGED")

    def test_missing_file_is_not_keep(self):
        with tempfile.TemporaryDirectory() as d, patch.object(gate, "BASE_ROOTS", {"absent": "0" * 40}):
            self.assertEqual(gate.check_legacy(Path(d))["roots"][0]["status"], "UNAVAILABLE")

    def test_symlink_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "target").write_bytes(b"sample")
            try:
                (root / "alias").symlink_to(root / "target")
            except OSError as error:
                self.skipTest(str(error))
            with self.assertRaises(ValueError):
                gate._legacy_object(root / "alias", root)

    def test_only_declared_new_test_and_cache_are_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tests = root / "tests"
            tests.mkdir()
            (tests / "legacy.py").write_text("# fixture\n")
            baseline = gate._legacy_object(tests, root)
            (tests / "test_germes_g0.py").write_text("# new test\n")
            (tests / "__pycache__").mkdir()
            (tests / "__pycache__/legacy.pyc").write_bytes(b"cache")
            self.assertEqual(gate._legacy_object(tests, root), baseline)
            (tests / "unexpected.py").write_text("# additional source\n")
            self.assertNotEqual(gate._legacy_object(tests, root), baseline)

    def test_directory_mutation_changes_tree(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            folder = root / "legacy"
            folder.mkdir()
            a = gate._legacy_object(folder, root)
            (folder / "new.py").write_bytes(b"new")
            self.assertNotEqual(gate._legacy_object(folder, root), a)


class QualificationContracts(unittest.TestCase):
    def test_historical_campaign_is_reused_and_sources_match(self):
        report = gate.check_historical_campaign()
        self.assertEqual(report["status"], "KEEP", report)
        self.assertEqual(report["execution"], "REUSED_NOT_RERUN")
        self.assertEqual(report["source_mismatches"], [])

    def test_missing_historical_report_fails(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(gate.check_historical_campaign(Path(d))["status"], "FAIL")

    def test_empty_historical_manifest_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / "results/social/release/campaign/campaign.json"
            p.parent.mkdir(parents=True)
            p.write_text(json.dumps({"status": "PASS", "source_files": {}}))
            self.assertEqual(gate.check_historical_campaign(root)["status"], "FAIL")

    def test_no_smoke_on_source_failure(self):
        with patch.object(gate, "check_legacy", return_value={"status": "FAIL"}), \
             patch.object(gate, "check_historical_campaign", return_value={"status": "KEEP"}), \
             patch.object(gate, "compatibility_smoke") as smoke:
            report = gate.audit(smoke=True)
        smoke.assert_not_called()
        self.assertEqual(report["qualification"], "BLOCKED_SOURCE_MISMATCH")
        self.assertEqual(gate.exit_code(report), 1)

    def test_other_execution_root_is_refused(self):
        with tempfile.TemporaryDirectory() as d, \
             patch.object(gate, "check_legacy", return_value={"status": "PASS"}), \
             patch.object(gate, "check_historical_campaign", return_value={"status": "KEEP"}), \
             patch.object(gate, "compatibility_smoke") as smoke:
            report = gate.audit(smoke=True, root=Path(d))
        smoke.assert_not_called()
        self.assertEqual(report["qualification"], "BLOCKED_WRONG_EXECUTION_ROOT")

    def test_smoke_exception_does_not_pass(self):
        with patch.object(gate, "check_legacy", return_value={"status": "PASS"}), \
             patch.object(gate, "check_historical_campaign", return_value={"status": "KEEP"}), \
             patch.object(gate, "compatibility_smoke", side_effect=AssertionError("fixture failure")):
            report = gate.audit(smoke=True)
        self.assertEqual(report["qualification"], "BLOCKED_SMOKE_FAILURE")
        self.assertEqual(report["new_smoke"]["status"], "FAIL")

    def test_source_mutation_during_smoke_blocks(self):
        with patch.object(gate, "check_legacy", side_effect=[{"status": "PASS"}, {"status": "FAIL"}]), \
             patch.object(gate, "check_historical_campaign", return_value={"status": "KEEP"}), \
             patch.object(gate, "compatibility_smoke", return_value={"status": "PASS"}):
            report = gate.audit(smoke=True)
        self.assertEqual(report["qualification"], "BLOCKED_SOURCE_MUTATION")

    def test_real_smoke_does_not_close_g0_or_prove_fun(self):
        report = gate.audit(smoke=True, seed="germes-g0-tests")
        self.assertEqual(report["new_smoke"]["status"], "PASS", report)
        self.assertEqual(report["qualification"], "G0_PARTIAL")
        self.assertEqual(report["fun"], "HUMAN_NOT_TESTED")
        self.assertTrue(report["open_gates"])
        self.assertEqual(gate.exit_code(report), 2)

    def test_audit_without_smoke_does_not_simulate(self):
        with patch.object(gate, "compatibility_smoke") as smoke:
            report = gate.audit()
        smoke.assert_not_called()
        self.assertEqual(report["new_smoke"]["status"], "NOT_RUN")
        self.assertEqual(report["qualification"], "G0_PARTIAL")

    def test_cli_writes_new_receipt_and_reports_partial(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            output = Path(d) / "receipt.json"
            self.assertEqual(gate.main(["--output", str(output)]), 2)
            self.assertEqual(json.loads(output.read_text())["qualification"], "G0_PARTIAL")

    def test_cli_never_overwrites_receipt(self):
        with tempfile.TemporaryDirectory() as d, redirect_stderr(io.StringIO()):
            output = Path(d) / "receipt.json"
            output.write_text("KEEP")
            with self.assertRaises(SystemExit), patch.object(gate, "audit") as audit:
                gate.main(["--output", str(output), "--smoke"])
            audit.assert_not_called()
            self.assertEqual(output.read_text(), "KEEP")

    def test_entrypoint_runs_without_site_packages(self):
        result = subprocess.run([sys.executable, "-S", "audit_monde.py"], cwd=gate.ROOT,
                                capture_output=True, text=True, timeout=30, check=False)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(json.loads(result.stdout)["qualification"], "G0_PARTIAL")


if __name__ == "__main__":
    unittest.main()
