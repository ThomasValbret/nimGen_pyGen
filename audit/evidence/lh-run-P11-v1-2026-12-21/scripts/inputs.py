"""Immutable inputs and source receipts used by the compiler."""
import re
from collections import defaultdict
from fractions import Fraction

from common import require, sha256


class Inputs:
    def __init__(self, git, spec):
        self.git = git
        self.spec = spec
        self.pins = spec["pins"]
        self.checks = {}
        self.extra_sources = {}

    def get(self, family, path, mode="json"):
        commit, root = self.pins[family]
        return getattr(self.git, mode)(commit, root + path)

    def ref(self, family, path, **locators):
        commit, root = self.pins[family]
        return {"commit": commit, "path": root + path, **locators}

    def ref_from_blob(self, commit, path, **locators):
        data = self.git.contents(commit, path)
        return {"commit": commit, "path": path, "sha256": sha256(data), **locators}

    def verify_upstream(self):
        p10, folder = self.pins["p10"]
        readback, _ = self.pins["p10_receipts"]
        published = self.get("p10_receipts", "publication_receipt.json")
        independently = self.get("p10_receipts", "verification_receipt.json")
        require(published["commit"] == p10 == independently["payload"], "P10 publié")
        require(published["path"] == folder.rstrip("/") and published["branch"] == "audit/lh-run-P10-v1-2026-12-21",
                "Chemin P10 publié")
        sealed_tree = self.git.git("rev-parse", f"{p10}:{folder.rstrip('/')}")
        remote_tree = self.git.git("rev-parse", f"{readback}:{folder.rstrip('/')}")
        require(sealed_tree == remote_tree, "La tête des reçus P10 ne désigne pas le même arbre métier")
        self.git.verify_files(published["files"], p10, folder)
        self.checks["p10_sealed_tree"] = sealed_tree.decode().strip()

        for family in ("p05j", "p06_complement", "p07", "p08", "p09", "p10", "p10_receipts"):
            commit, root = self.pins[family]
            manifest = self.get(family, "manifest.json")["files"]
            self.git.verify_files(manifest, commit, root)
            self.checks[f"{family}_manifest"] = len(manifest)

        g4 = self.get("p10", "input_lock.json")
        self.git.verify_files(g4["source_files"])
        self.checks["p10_input_files"] = len(g4["source_files"])
        handoff = self.get("p10", "handoffs/P11.json")
        require(handoff["parent_catalogue"]["commit"] == self.pins["g2"][0]
                and handoff["operational"] == "READY_FOR_VERSIONED_SELECTION", "Relais G4")
        for family, key in (("g1r", "g1r"), ("g2_history", "g2_recovery"), ("p04", "p04"),
                            ("p04x", "p04x"), ("p05j", "p05j"), ("p06_complement", "p06c"),
                            ("p07", "p07"), ("p08", "p08"), ("p09", "p09"),
                            ("orchestrator", "orchestrator"), ("main", "base")):
            require(handoff["verified_pins"][key] == self.pins[family][0], f"Relais G4 {family}")
        self.checks["p10_handoff_selection_blocks"] = [row["id"] for row in handoff["selection_blocks"]]

        j = self.get("p05j", "input_manifest.json")
        self.git.verify_files(j["opened_files"])
        self.checks["p05j_input_files"] = len(j["opened_files"])
        lots = self.get("p05j", "lot_index.json")
        for row in lots:
            if "git_tree_oid" not in row:
                continue
            tree = self.git.git("rev-parse", f"{row['commit']}:{row['path']}").decode().strip()
            require(tree == row["git_tree_oid"], f"Arbre P05-J {row['source']}")
            self.extra_sources[row["source"]] = row
        self.checks["p05j_source_trees"] = len(self.extra_sources)

        for family, path in (("p04", "v2/publication_2026-12-18/coverage_recheck.json"),
                             ("p04x", "validation_2026-12-18/gate_receipt.json"),
                             ("g2_history", "evidence/archive_and_manifest_verification.json"),
                             ("g1r", "gate_receipt.json"), ("p06", "handoffs/P11.json"),
                             ("p07", "decision_P07.md"), ("p08", "handoffs/P09.json"),
                             ("p09", "handoffs/P10.json"), ("p10", "arbitration_register.csv"),
                             ("orchestrator", "gate_receipt.json")):
            self.get(family, path, "contents")

        self.get("p09", "scripts/verify_campaign.py", "contents")
        predicates = [entry for section in self.get("p09", "invariant_receipts.json").values() for entry in section]
        require(len(predicates) == 3005 and all(row["pass"] and self.p09_operands_match(row) for row in predicates),
                "Prédicats terminaux G3")
        self.checks["p09_terminal_predicates_verified"] = len(predicates)

    @staticmethod
    def p09_operands_match(row):
        # The published P09 verifier interprets this one serialized quantity as a rational.
        if row["test"] == "care/1111/stock_conservation":
            return Fraction(row["actual"]) == row["expected"]
        return row["actual"] == row["expected"]

    def lot_material(self):
        """Read parameter sets, recipes and deltas from the verified P05 trees."""
        wanted = {"A", "B", "Bver", "Badd", "C", "Crec", "Cadd", "D", "E", "F", "F19", "Fparent",
                  "Fcomp", "G", "Grec", "Gproof", "H", "I", "Ir", "Iadd", "Icomp", "Xp", "Xw", "Xwf"}
        selected = defaultdict(list)
        pattern = re.compile(r"(?:^|/)(?:parameter_registry[^/]*|parameters?|recipe[^/]*|g2_delta)"
                             r"\.(?:jsonl?|csv|ya?ml|toml)$|(?:^|/)recipes/.+\.(?:jsonl?|csv|ya?ml|toml)$")
        for lot in sorted(wanted):
            entry = self.extra_sources[lot]
            commit, root = entry["commit"], entry["path"]
            for path in self.git.tree(commit, root):
                if not pattern.search(path.removeprefix(root + "/")):
                    continue
                ref = self.ref_from_blob(commit, path, lot=lot)
                selected[(path, ref["sha256"])].append(ref)
        return selected

    def upstream_lock(self):
        return {"schema": "LH.P11.input_lock.v1", "repository": self.spec["repository"],
                "mandate": self.spec["mandate"], "pins": self.pins,
                "p05_lot_tree_pins": list(self.extra_sources.values()), "upstream_checks": self.checks,
                "files": self.git.lock_rows()}
