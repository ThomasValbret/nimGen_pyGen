import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import core
import delivery
import transfer
from core import digest, git, read, save


class Cases(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "run1"
        self.file = self.root / "deep-research-report.md"
        self.title = "# Lost Humanity — P05-A — Besoins et santé — Analyse passe 1 — v1 — 2026-12-17"
        self.file.write_bytes((self.title + "\r\nCorps").encode())
        self.origin = {
            "source": "session-test",
            "producer": "fixture",
            "job": "P05-A",
            "version": "v1",
        }

    def test_plan(self):
        self.assertEqual(core.plan("P04"), [])
        self.assertEqual(core.plan("P05-A"), [])
        self.assertEqual(len(core.plan("P05-F")), 3)
        self.assertEqual(core.plan("P05-B"), [])
        source = core.plan("P05-J")[0]["sources"]["B"]
        self.assertEqual(source["sha"], core.B)
        self.assertIn("VERIFIED_COMPLETE", source["status"])
        self.assertIn("PARTIAL", source["status"])
        self.assertIsNone(core.CAT["sources"]["B"]["sha"])
        self.assertEqual(len(core.plan("P05-B", "report")), 1)
        self.assertEqual(core.plan("P05-B", "pending"), [])
        for job in core.JOBS:
            self.assertIn("Socle commun", transfer.mandate(job, "test", "v1"))

    def report(self):
        return transfer.import_report(self.file, self.origin, self.out)

    def test_generic_duplicate_collision_versions(self):
        r = self.report()
        self.assertEqual(r, self.report())
        self.assertEqual(
            r["canonical"], "LH_P05-A_besoins-et-sante_analysis_pass1_v1_2026-12-17.md"
        )
        path = self.out / "P05-A/v1/analysis_pass1.md"
        original = self.file.read_bytes()
        self.file.write_text(self.title + "\nDifférent")
        with self.assertRaises(ValueError):
            self.report()
        self.file.write_text(self.title.replace("v1", "v2"))
        self.origin["version"] = "v2"
        self.assertIn("_v2_", self.report()["canonical"])
        self.assertEqual(path.read_bytes(), original)

    def test_ambiguity_and_origin(self):
        for text in (
            "Générique",
            self.title + "\n" + self.title,
            self.title.replace("P05-A", "P05-B"),
        ):
            self.file.write_text(text)
            with self.assertRaises(ValueError):
                self.report()

    def packet(self):
        archive = self.root / "historique.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("sélection.jsonl", '{"a":"é"}\n' * 20000)
            z.writestr("ignoré.txt", "privé")
        spec = {
            "job": "P05-A",
            "scope": "Test",
            "version": "v1",
            "limit": 32000,
            "inputs": [
                {
                    "source": "archive",
                    "file": str(archive),
                    "path": "sélection.jsonl",
                    "sha256": digest(archive.read_bytes()),
                    "producer": "fixture",
                }
            ],
        }
        with patch.object(transfer, "check_catalog"):
            self.assertEqual(
                transfer.prepare(spec, self.out)["status"], "INPUTS_UNVERIFIED"
            )
        self.assertFalse(list(self.out.glob("*.zip")))
        self.assertGreater(len(list(self.out.glob("*.txt"))), 1)
        return next(self.out.glob("*manifest*"))

    def test_confirmation(self):
        m = self.packet()
        proof = {
            "session": "fixture",
            "manifest_sha256": digest(m.read_bytes()),
            "opened": {},
        }
        with self.assertRaises(ValueError):
            transfer.verify_inputs(self.out, proof)
        proof["opened"] = {
            r["attachment_name"]: r["sha256"] for r in read(m)["attachments"]
        }
        self.assertEqual(
            transfer.verify_inputs(self.out, proof)["status"], "READY_FOR_RESEARCH"
        )

    def test_missing(self):
        self.packet()
        next(self.out.glob("*.txt")).unlink()
        with self.assertRaises(ValueError):
            transfer.verify_inputs(self.out)

    def test_empty_manifest(self):
        path = self.packet()
        path.write_text('{"attachments":[]}')
        with self.assertRaises(ValueError):
            transfer.verify_inputs(self.out)

    def test_zip_only(self):
        self.out.mkdir()
        archive = self.out / "unique.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("test.md", "test")
        with self.assertRaises(ValueError):
            transfer.verify_inputs(self.out)
        with self.assertRaises(ValueError):
            transfer.readable("fake.md", archive.read_bytes())

    def test_tamper(self):
        self.packet()
        next(self.out.glob("*.txt")).write_text("altéré")
        with self.assertRaises(ValueError):
            transfer.verify_inputs(self.out)

    def test_provenance(self):
        manifest = self.packet()
        data = read(manifest)
        data["attachments"][0]["source_commit_or_version"] = "autre"
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "verrou"):
            transfer.verify_inputs(self.out)

    def test_no_local_substitution(self):
        item = {"source": "G2", "file": str(self.file), "path": self.file.name,
                "producer": "fixture", "sha256": digest(self.file.read_bytes())}
        with self.assertRaises(ValueError):
            transfer.source_bytes(item, "P05-A")

    def test_unpublished(self):
        with self.assertRaisesRegex(ValueError, "sans livraison"):
            transfer.source_bytes({"source": "F", "path": "manifest.json"}, "P05-J")

    def test_missing_git_directory(self):
        repo, sha = self.fixture()
        with patch.object(core, "ROOT", repo), patch.object(
            core, "git", lambda *args: git(*args, cwd=repo)
        ):
            with self.assertRaisesRegex(ValueError, "Source absente"):
                core.checkout(sha, "absent/", self.out)

    def test_report_not_executable(self):
        save(self.root / "recipe.json", {"job": "P05-A", "script": self.file.name})
        spec = self.root / "recipe.json"
        with self.assertRaisesRegex(ValueError, "Recette invalide"):
            delivery.run(spec, digest(spec.read_bytes()), self.out)
        self.assertFalse(self.out.exists())

    def test_block(self):
        for name in ("../escape", "/root", "a/../../b", ".git/config"):
            with self.assertRaises(ValueError):
                core.safe(name)
        with self.assertRaises(ValueError):
            delivery.publish(self.out, "main", "")
        with self.assertRaises(ValueError):
            delivery.run(self.file, "", self.out)

    def fixture(self):
        repo = self.root / "repo"
        repo.mkdir()
        git("init", "-q", cwd=repo)
        src = repo / "scripts"
        src.mkdir()
        (src / "test.py").write_text("print(6*7)")
        (src / "test.nim").write_text("echo 6*7")
        (src / "fail.py").write_text("raise SystemExit(3)")
        git("add", "scripts", cwd=repo)
        git("commit", "-qm", "fixture", cwd=repo)
        return repo, git("rev-parse", "HEAD", cwd=repo).decode().strip()

    def execute(self, script):
        repo, sha = self.fixture()
        spec = self.root / "recipe.json"
        save(
            spec,
            {
                "job": "P05-A",
                "script": script,
                "commit": sha,
                "directory": "scripts",
                "timeout": 30,
                "args": [],
            },
        )
        with (
            patch.object(core, "ROOT", repo),
            patch.object(core, "git", lambda *args: git(*args, cwd=repo)),
        ):
            delivery.run(spec, digest(spec.read_bytes()), self.out)
        self.assertIn("42", (self.out / "run.log").read_text())
        delivery.validate(self.out)

    def test_python(self):
        self.execute("test.py")

    @unittest.skipUnless(shutil.which("nim"), "Nim absent")
    def test_nim(self):
        self.execute("test.nim")

    def test_failure_logs(self):
        with self.assertRaises(ValueError):
            self.execute("fail.py")
        self.assertEqual(read(self.out / "gate_receipt.json")["exit_code"], 3)
        delivery.validate(self.out)

    def test_publication(self):
        repo, sha = self.fixture()
        self.out.mkdir()
        (self.out / "sample.txt").write_text("test")
        delivery.handoff(self.out, "fixture", "PASS")
        approved = delivery.bundle_hash(core.inventory(self.out))
        with (
            patch.object(delivery, "URL", repo.as_uri()),
            patch.object(delivery, "BOOT", sha),
        ):
            result = delivery.publish(self.out, "audit/lh-run-test", approved)
            self.assertEqual(result["verified"], 3)
            with self.assertRaises(ValueError):
                delivery.publish(self.out, "audit/lh-run-test", approved)
            self.assertEqual(git("rev-parse", "HEAD", cwd=repo).decode().strip(), sha)
