"""Verify documentary G4 inputs, scoped decisions and handoff without running P11."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from fractions import Fraction
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def jsonlines(data):
    return [json.loads(line) for line in data.splitlines() if line]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    package = args.package.resolve()
    repo = args.repo.resolve()
    locks = read(package / "input_lock.json")
    pins = locks["pins"]
    checks = []

    def require(name, condition):
        if not condition:
            raise ValueError(name)
        checks.append(name)

    def blob(commit, path):
        return subprocess.check_output(["git", "-C", str(repo), "show", f"{commit}:{path}"])

    def source(key, path):
        pin = pins[key]
        return blob(pin["commit"], pin["directory"] + "/" + path)

    def verify_ref(ref):
        data = blob(ref["commit"], ref["path"])
        return len(data) == ref["bytes"] and digest(data) == ref["sha256"]

    required = {
        "analysis_pass1.md", "analysis_pass1.provenance.json", "arbitration_register.csv",
        "decision_register.jsonl", "pareto_report.md", "unresolved_experiments.csv",
        "ratification_packet.md", "input_lock.json", "validation_matrix.csv",
        "handoffs/P11.json", "gate_receipt.json", "notion_update.md",
    }
    require("required_package_files", all((package / f).is_file() for f in required))
    report = read(package / "analysis_pass1.provenance.json")
    require("report_aliases", len(report["files"]) == 2 and all(
        len(data := (package / f).read_bytes()) == report["bytes"] and digest(data) == report["sha256"]
        for f in report["files"]))
    source_files = locks["source_files"]
    require("all_locked_git_source_bytes", all(map(verify_ref, source_files)))
    require("remote_refs_snapshot", digest((package / locks["remote_observation"]["file"]).read_bytes())
            == locks["remote_observation"]["sha256"])
    require("documentary_and_executed_refs_separate",
            locks["P09_executed_inputs"] == json.loads(source("p09", "experiment_manifest.json"))["executed_inputs"]
            and locks["P09_executed_inputs"]["p05j"]["commit"] == pins["p05j_payload"]["commit"]
            and pins["p05j"]["commit"] != pins["p05j_payload"]["commit"])

    decisions = jsonlines((package / "decision_register.jsonl").read_bytes())
    indexed = rows(package / "arbitration_register.csv")
    ids = {x["record_id"] for x in decisions}
    require("register_unique_stable_identity", len(decisions) == len(ids))
    require("arbitration_csv_matches_jsonl", [x["record_id"] for x in indexed] == [x["record_id"] for x in decisions])
    require("historical_duplicate_labels_preserved", len([x for x in decisions
            if (x["local_id"] or "") == "P01-D01"]) > 1)
    normative = [x for x in decisions if x["disposition"] == "APPLY_NORMATIVE"]
    require("g1r_effective_27_with_two_author_explicit", len(normative) == 27 and {
        x["local_id"] for x in normative if x["decision_mode"] == "AUTHOR_EXPLICIT"} == {"P01-D01", "P01-D02"})
    expected_scoped = {
        "P04-V2-D01", "P04-V2-D02", "P07-V2-D01", "P08-V1-D01", "P08-V1-D02", "P08-V2-D01",
        *[f"P05-J-D{i:02}" for i in range(1, 9)], *[f"P06-D{i:02}" for i in range(1, 7)],
    }
    require("required_historical_scoped_D", expected_scoped <= {
        x["local_id"] for x in decisions if x["disposition"] == "APPLY_SCOPED" and x["status"] == "D"})
    source_p09 = [x for x in decisions if x["disposition"] == "SOURCE_D_QUALIFIED_BY_G4"]
    require("p09_D_source_preserved", {x["local_id"] for x in source_p09} ==
            {"P09-v1-D01", "P09-v1-D02", "P09-v1-D03"})
    ratified = [x for x in decisions if x["disposition"] == "RATIFIED_SCOPED"]
    require("five_scoped_ratifications_and_source_aliases", {x["alias"] for x in ratified} ==
            {"P09-v1-D01", "P09-v1-D02", "P09-v1-D03", "G4-CAND-VAC", "G4-CAND-COUV"}
            and all(x["decision_mode"] == "LOGICAL_DELEGATION" and x["status"] == "D" for x in ratified))
    require("ratification_premises_revision_and_both_purposes", all(
        all(x.get(f) for f in ("scope", "alternatives", "criteria", "result", "limits", "revision",
                                "reversibility", "simulation", "game", "parents", "migration"))
        and all(map(verify_ref, x["proof"])) for x in ratified))
    variants = [x for x in decisions
                if x["origin"].get("path") == pins["p05j"]["directory"] + "/decisions_upstream.jsonl"
                and pins["p05j"]["commit"] in x["origin"].get("same_path_and_blob_commits", [])]
    require("p05j_264_variants_and_345_parent_references", len(variants) == 264
            and sum(len(x["source_record"]["references"]) for x in variants) == 345)

    prior = jsonlines(source("g2", "candidate_items.jsonl"))
    uids = {r["uid"] for r in prior}
    protected_ids = {r["uid"] for r in prior if r["status"] == "R_PROTECTED_BASELINE"}
    matrix = [r for r in rows(package / "validation_matrix.csv") if r["kind"] == "G2_UID"]
    require("g2_full_uid_and_protected_identity", len(matrix) == len(uids) == 3632
            and {r["id"] for r in matrix} == uids and len(protected_ids) == 158
            and {r["id"] for r in matrix if r["catalogue"] == "KEEP_PROTECTED"} == protected_ids)
    require("p11_not_started_and_anchors_documentary", all(r["selection_final"] == "False" for r in matrix)
            and Counter(r["execution"] for r in matrix) ==
            {"NO_NEW_RUNTIME_COVERAGE": 3613, "FIXTURE_PORT_ANCHOR_ONLY": 19})
    openings = rows(package / "unresolved_experiments.csv")
    classes = {"BLOCKS_SELECTION", "BLOCKS_ACTIVATION", "BLOCKS_VALIDATION", "BLOCKS_DEPLOYMENT",
               "DEFERRED_IMPLEMENTATION"}
    require("all_openings_and_required_fields", {"EXP-01", "EXP-02", "EXP-03", "EXP-04", "EXP-05", "EXP-06",
            "EXP-07", "EXP-08", "EXP-09", "IMP-01", "IMP-02", "META-01", "META-02", "SEL-01"}
            == {r["audit_id"] for r in openings} and all(
                all(r[f] for f in ("owner", "ports", "missing_evidence", "minimal_test", "decision_enabled",
                                  "selection_impact", "premises_cost")) and set(r["classes"].split("|")) <= classes
                for r in openings))
    handoff = read(package / "handoffs/P11.json")
    require("handoff_applicability_and_targeted_selection_blocks", not handoff["global_selection_block"]
            and not handoff["selection_started"] and set(handoff["applicable"]) <= ids
            and {r["id"] for r in handoff["selection_blocks"]} == {"EXP-05", "SEL-01"}
            and all((package / f).is_file() or f == "manifest.json" for f in handoff["additional_inputs"]))
    gate = read(package / "gate_receipt.json")
    require("g4_operational_g3_partial", gate["G3_scientific"] == handoff["scientific_G3"] == "PARTIAL"
            and gate["operational_for_P11"] == "READY_FOR_VERSIONED_SELECTION"
            and gate["scientific_axes"]["human_n"] == 0 and not gate["new_scientific_experiments"])

    original_affairs = next(r for r in jsonlines(source("g2", "item_contracts/commun.jsonl"))
                            if r["uid"] == "p02:3f39616a4b90fca7")
    original_sanction = next(r for r in jsonlines(source("g2", "item_contracts/village_ilot.jsonl"))
                             if r["uid"] == "p02:08a96af393fe8de0")
    overlay = json.loads(source("p05j", "g2_delta_index.json"))["overlay"]
    require("meta01_sequence_vs_area_premise", original_affairs["shape_candidate"] == "sequence"
            and original_affairs["dimension_candidate"] == "area"
            and "Sequence ordonnee" in original_affairs["original_domain"])
    require("meta02_relation_vs_asset_owner_premise", original_sanction["semantic_type"] == "relation_or_record"
            and "Relation infraction-sanction-procedure" == original_sanction["original_domain"]
            and "lot/asset/compartment" in original_sanction["owner_candidate"]
            and {x["uid"] for x in overlay} == {original_affairs["uid"], original_sanction["uid"]})
    regular = json.loads(source("p09", "invariant_receipts.json"))
    attempt = json.loads(source("p09", "evidence/attempts/run-03/invariant_receipts.json"))
    def valid_operands(row):
        if row["test"] == "care/1111/stock_conservation":
            return Fraction(row["actual"]) == row["expected"]
        return row["actual"] == row["expected"]

    require("p09_terminal_recomputed_operands", 3005 == sum(map(len, regular.values())) and
            all(r["pass"] and valid_operands(r) for group in regular.values() for r in group))
    mismatches = [r["test"] for group in attempt.values() for r in group if not valid_operands(r)]
    require("p09_attempt03_bad_receipts_remain_visible", mismatches ==
            [f"market/1/0/1/0/{i}/pending_across_transfer" for i in (0, 1)])
    vacancy = json.loads(source("p09", "evidence/p07-v2-addendum/p07_recent_receipt.json"))
    refusals = vacancy["same_published_vacancy_refusals"]
    require("vacancy_refusal_and_single_case", len(refusals) == 2 and refusals[0]["actors"] == refusals[1]["actors"][::-1]
            and all(x["before"] == x["after"] and x["tick"] == 0 for x in refusals)
            and bool(vacancy["single_candidate"]["admitted"]))
    if (package / "manifest.json").is_file():
        manifest = read(package / "manifest.json")["files"]
        names = {r["path"] for r in manifest}
        require("sealed_manifest", len(names) == len(manifest) and names == {
            str(f.relative_to(package)) for f in package.rglob("*") if f.is_file()
        } - {"manifest.json"} and all(
            len(data := (package / r["path"]).read_bytes()) == r["bytes"] and digest(data) == r["sha256"]
            for r in manifest))
    receipt = {"status": "PASS_DOCUMENTARY", "checks": checks, "source_files": len(source_files),
               "register_entries": len(decisions), "tracked_openings": len(openings),
               "G3": "PARTIAL", "scientific_campaigns_run": 0, "selection_started": False,
               "raw_observations": {"attempt_03_mismatches": mismatches, "meta01_original": original_affairs,
                                    "meta02_original": original_sanction, "meta_overlays": overlay,
                                    "vacancy_refusals": refusals}}
    result = json.dumps(receipt, ensure_ascii=False, indent=2) + "\n"
    if args.receipt:
        args.receipt.write_text(result, encoding="utf-8")
    print(json.dumps({k: v for k, v in receipt.items() if k != "raw_observations"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
