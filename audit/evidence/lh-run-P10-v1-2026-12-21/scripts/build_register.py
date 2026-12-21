"""Compile the G4 register from immutable Git sources. No simulator is executed."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
DATE = "2026-12-21"
NOTION = "https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3"
EVIDENCE = "audit/evidence/lh-run-"
SPECS = {
    "base": ("9307df9", ""),
    "g0": ("d46ff75", "audit/P00/"),
    "g1": ("0588e04", "audit/P01/"),
    "g1r": ("6cffe91", "audit/P03_reconciliation/v1/"),
    "g2": ("94fd654", "audit/P02/v2/"),
    "g2_recovery": ("5a8e38a", "audit/P02/v2/recovery/2026-12-18/"),
    "p03": ("e0bfb5a", "audit/P03/v2/"),
    "p03b_historical": ("080ee48", "audit/P03_b/"),
    "p03b": ("87e3a63", "audit/P03_b/b2_4/recovery/2026-12-18/"),
    "p04_original": ("2e7a104", "audit/P04/"),
    "p04": ("a22de0e", "audit/P04/v2/"),
    "p04x": ("432b662", "audit/P04x/"),
    "p05j_original": ("45e3160", EVIDENCE + "P05-J-integration-v1-2026-12-18/"),
    "p05j": ("68cf4ae", EVIDENCE + "P05-J-integration-v1-verification-2026-12-19/"),
    "p05j_payload": ("75a0973", EVIDENCE + "P05-J-integration-v1-verification-2026-12-19/"),
    "p05j_receipts": ("68cf4ae", "audit/orchestrator-receipts/P05-J-integration-v1-verification-2026-12-19/"),
    "p05i": ("5d0958a", EVIDENCE + "P05-I-v1-complement-20261218/"),
    "p05f": ("12e94f4", EVIDENCE + "P05-F-v1-2026-12-18-export19-publication/"),
    "p06": ("13af752", EVIDENCE + "P06-v2-2026-12-19/"),
    "p06_payload": ("d76c1fb", EVIDENCE + "P06-v2-2026-12-19/"),
    "p06c": ("81b95cd", EVIDENCE + "P06-v2-complement-2026-12-20/"),
    "p06c_payload": ("9408385", EVIDENCE + "P06-v2-complement-2026-12-20/"),
    "p07v1": ("65ee466", EVIDENCE + "P07-v1-2026-12-18-production/"),
    "p07_qualification": ("e5f50af", EVIDENCE + "P07-v1-2026-12-19-qualification/"),
    "p07v2": ("0dc7093", EVIDENCE + "P07-v2-consolidation-2026-12-20/"),
    "p07": ("fbc6118", EVIDENCE + "P07-v2-reprise-codex-2026-12-20/"),
    "p08v1": ("0ebdec1", EVIDENCE + "P08-v1-2026-12-18/"),
    "p08v2": ("f03a36b", EVIDENCE + "P08-v2-2026-12-19/"),
    "p08": ("eb6d22b", EVIDENCE + "P08-v2-verification-2026-12-19/"),
    "p08_receipts": ("eb6d22b", "audit/orchestrator-receipts/P08-v2-verification-2026-12-19/"),
    "p09": ("edfc153", EVIDENCE + "P09-v1-2026-12-20/"),
    "p09_receipts": ("edfc153", "audit/orchestrator-receipts/P09-v1-2026-12-20/"),
    "orchestrator": ("7eca9bb", "audit/orchestrator/"),
}
DECISION_FILE = re.compile(
    r"^audit/(?:P0[1-9][^/]*|evidence/lh-run-P0[1-9][^/]*)/"
    r".*(?:decision[^/]*|arbitration_register)\.(?:jsonl|csv|md|json)$", re.I
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jsonl(data):
    return [json.loads(line) for line in data.splitlines() if line.strip()]


def save_csv(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
                             for k, v in row.items()})


def provenance(commit, path, data):
    return {"commit": commit, "path": path, "bytes": len(data), "sha256": digest(data)}


def inherited_mode(raw):
    value = raw.get("decision_mode") or raw.get("mode")
    if value == "AUTHOR_EXPLICIT":
        return value
    if isinstance(value, str) and value.startswith("LOGICAL_DELEGATION"):
        return "LOGICAL_DELEGATION"
    return None


def source_rows(path, data):
    if path.endswith(".jsonl"):
        return [(index, json.loads(line)) for index, line in enumerate(data.splitlines(), 1) if line.strip()]
    if path.endswith(".csv"):
        stream = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
        return [(index, row) for index, row in enumerate(stream, 1)]
    if path.endswith(".json"):
        obj = json.loads(data)
        records = obj.get("decisions") if isinstance(obj, dict) else obj
        return list(enumerate(records, 1)) if isinstance(records, list) else [(1, obj)]
    # Retain exact Markdown in the source Git blob and index each heading section.
    lines = data.decode("utf-8-sig").splitlines()
    starts = [0, *[i for i, line in enumerate(lines) if i and line.startswith(("## ", "### "))], len(lines)]
    return [(first + 1, {"subject": lines[first].lstrip("# "), "markdown": "\n".join(lines[first:last])})
            for first, last in zip(starts, starts[1:]) if first < last]


def source_row(commit, path, blob, data, index, raw, refs):
    if not isinstance(raw, dict):
        raw = {"value": raw}
    parent = raw.get("source_decision", raw)
    local_id = parent.get("id") or parent.get("decision_id") or parent.get("uid")
    return {
        "record_id": f"src:{path}@{blob}:{index}",
        "local_id": local_id,
        "subject": parent.get("subject") or parent.get("question") or parent.get("decision") or path.rsplit("/", 1)[-1],
        "status": parent.get("status", "SOURCE_TEXT"),
        "decision_mode": inherited_mode(parent),
        "disposition": "HISTORICAL_REFERENCE",
        "scope": parent.get("scope"),
        "origin": {**provenance(commit, path, data), "git_blob": blob, "index": index,
                   "index_kind": ("markdown_line" if path.endswith(".md") else
                                  "csv_data_row" if path.endswith(".csv") else
                                  "json_array_index_1based" if path.endswith(".json") else "line"),
                   "same_path_and_blob_commits": sorted(refs)},
        "source_record": raw,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Git repository with pinned original objects")
    parser.add_argument("--out", type=Path, default=PACKAGE)
    args = parser.parse_args()
    out = args.out.resolve()

    def git(*args):
        return subprocess.check_output(["git", "-C", str(args_root), *args])

    args_root = args.repo.resolve()

    @lru_cache(maxsize=None)
    def blob(commit, path):
        return git("show", f"{commit}:{path}")

    def listing(commit):
        for line in git("ls-tree", "-r", "-z", commit, "--", "audit/").split(b"\0"):
            if line:
                meta, path = line.decode().split("\t", 1)
                yield path, meta.split()[-1]

    refs = dict(line.split()[::-1] for line in (out / "evidence/remote_heads_before.tsv").read_text().splitlines())
    pins = {k: (git("rev-parse", c + "^{commit}").decode().strip(), prefix)
            for k, (c, prefix) in SPECS.items()}

    def ref(key, file):
        commit, prefix = pins[key]
        return provenance(commit, prefix + file, blob(commit, prefix + file))

    def get(key, file):
        commit, prefix = pins[key]
        return blob(commit, prefix + file)

    commits = {c for c, _ in pins.values()}
    commits.update(c for name, c in refs.items() if re.search(r"/audit/(?:lh-run-)?p0[1-9]", name, re.I))
    files = {}
    for commit in sorted(commits):
        for path, oid in listing(commit):
            if DECISION_FILE.search(path):
                files.setdefault((path, oid), set()).add(commit)
    for key, path in (("p09", "handoffs/P10.json"), ("g2", "selection_diff.json")):
        commit, prefix = pins[key]
        path = prefix + path
        oid = git("rev-parse", f"{commit}:{path}").decode().strip()
        files[(path, oid)] = {commit}

    active = {
        ("g1r", "decision_register.jsonl"): (r"^P(?:01-(?:A\d\d|D0[12])|03R-D0[1-5])$", "APPLY_NORMATIVE"),
        ("p05j", "decision_register.jsonl"): (r"^P05-J-D0[1-8]$", "APPLY_SCOPED"),
        ("p06", "decision_register.jsonl"): (r"^P06-D0[1-6]$", "APPLY_SCOPED"),
        ("p07", "decision_register.jsonl"): (r"^P07-V2-D01$", "APPLY_SCOPED"),
        ("p05i", "decision_register.jsonl"): (r"^P05-I-C1-D01$", "APPLY_SCOPED"),
    }
    by_active_path = {
        (pins[k][0], pins[k][1] + p): (re.compile(regex), disposition)
        for (k, p), (regex, disposition) in active.items()
    }
    historic = []
    for (path, oid), locations in sorted(files.items()):
        preferred = [c for c in locations if (c, path) in by_active_path]
        commit = min(preferred or locations)
        data = blob(commit, path)
        for index, row in source_rows(path, data):
            entry = source_row(commit, path, oid, data, index, row, locations)
            local_id = entry["local_id"] or ""
            if (path == pins["p05j"][1] + "decision_register.jsonl"
                    and isinstance(row, dict) and row.get("disposition") == "KEEP_PARENT_WITH_SCOPE"):
                entry["disposition"] = "KEEP_PARENT_WITH_SCOPE"
            rule = by_active_path.get((commit, path))
            if rule and entry["status"] == "D" and rule[0].fullmatch(local_id):
                entry["disposition"] = rule[1]
            if path == pins["p05j"][1] + "decision_register.jsonl" and local_id.startswith("P05-J-A"):
                entry["disposition"] = "MAINTAIN_OPEN"
            if path == pins["p09"][1] + "handoffs/P10.json":
                entry["disposition"] = {"R": "MAINTAIN_CANDIDATE", "A": "MAINTAIN_OPEN",
                                         "D": "SOURCE_D_QUALIFIED_BY_G4", "KEEP": "HISTORICAL_REFERENCE"}[entry["status"]]
            historic.append(entry)

    # These decisions were stated in prose. Preserve their precise source and scope.
    prose = [
        ("p04", "decision_P04.md", "P04-V2-D01", "Admission par classe d’intervention",
         "Admettre une représentation compacte par intervention, observables joints, domaine et preuve ou budget préenregistré. R2 production ouvert."),
        ("p04", "decision_P04.md", "P04-V2-D02", "Initialisation et contraintes incompatibles",
         "Retourner INFEASIBLE si les contraintes dures sont incompatibles. Toute réconciliation exige provenance et autorisation explicite."),
        ("p07v1", "decision_P07.md", "P07-v1-admission", "Intention incarnée",
         "Profil P07 v1. L’acteur, le droit de l’acte et la connaissance accessible sont vérifiés. Refus sans mutation."),
        ("p07v1", "decision_P07.md", "P07-v1-observation", "Observation passive",
         "Profil fixe P07 v1. Lire et changer de point de vue préserve livre et état. La session ne confère pas d’autorité."),
        ("p07v1", "decision_P07.md", "P07-v1-reception", "Projection d’une réception",
         "Profil P07 v1. Conserver la date, attribution et unicité de la réception. Refuser l’anticipation."),
        ("p08v1", "decision_P08.md", "P08-V1-D01", "Frontière durable SQLite",
         "Profil SQLite local éprouvé. Préfixe complet, état et avis au commit, occurrence idempotente et refus des conflits."),
        ("p08v1", "decision_P08.md", "P08-V1-D02", "Compaction et réceptions",
         "Compaction des checkpoints et rappel de pièce du banc. Préserver engagements et réception autorisée. Lecture passive neutre."),
        ("p08", "decision_P08.md", "P08-V2-D01", "Admission du delta produit à la frontière",
         "Quatre circuits de référence. Delta admissible si reconstruction exacte, tête attendue, autorité et obligations conservées."),
    ]
    for key, path, local_id, subject, scope in prose:
        doc = get(key, path).decode("utf-8")
        marker = {"P07-v1-admission": "Une intention incarnée porte",
                  "P07-v1-observation": "Lire et changer de point de vue",
                  "P07-v1-reception": "Projection d’une réception datée"}.get(local_id, local_id)
        line = next(i for i, content in enumerate(doc.splitlines(), 1)
                    if marker.replace("’", "'") in content.replace("’", "'"))
        origin = ref(key, path) | {"index": line, "index_kind": "markdown_line"}
        historic.append({
            "record_id": f"prose:{origin['commit']}:{origin['path']}:{line}",
            "local_id": local_id, "subject": subject, "scope": scope, "status": "D",
            "decision_mode": "LOGICAL_DELEGATION", "disposition": "APPLY_SCOPED",
            "origin": origin, "source_record": {"encoding": "reference_to_original_prose", "locator": marker},
            "id_note": "Repère G4 pour une décision sans ID source." if key == "p07v1" else None,
        })

    delta = read_json(out / "decision_records/g4_ratifications.json")
    for record in delta:
        record.update({
            "record_id": "P10/v1:" + record["local_id"], "status": "D",
            "decision_mode": "LOGICAL_DELEGATION", "date": DATE,
            "disposition": "RATIFIED_SCOPED", "migration": "Overlay G4, parents et variantes sources conservés.",
            "origin": {"path": "decision_records/g4_ratifications.json", "approval": "P10 — Prompt 2/2"},
            "proof": [ref(k, p) for k, p in record["proof"]],
        })
    records = historic + delta
    with (out / "decision_register.jsonl").open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    def index_row(record):
        src = record.get("source_record", {})
        parent = src.get("source_decision", src)
        row = {k: record.get(k) for k in ("record_id", "local_id", "alias", "subject", "status",
                "decision_mode", "disposition", "scope")}
        for field in ("requirement", "decision", "alternatives", "criteria", "result", "limits", "revision",
                      "reversibility", "simulation", "game", "parents", "uids", "ports"):
            row[field] = record.get(field) or parent.get(field)
        row["criteria"] = row["criteria"] or parent.get("threshold_or_gate") or parent.get("decision_criteria")
        row["revision"] = row["revision"] or parent.get("minimal_refutation")
        row["proof"] = record.get("proof") or record["origin"]
        return row

    save_csv(out / "arbitration_register.csv", [index_row(record) for record in records])
    opening_rows = read_json(out / "decision_records/openings.json")
    for row in opening_rows:
        row["proof_refs"] = [ref(*part.split(":", 1)) for part in row["proof"].split("|")]
        row["audit_id"] = "EXP-09" if row["id"].startswith("EXP-09") else row["id"]
        row["execution"] = "PREMISE_STATICALLY_VERIFIED_RUNTIME_DEFERRED" if row["id"].startswith("META-") else "FUTURE_TEST"
    save_csv(out / "unresolved_experiments.csv", opening_rows)

    candidates = jsonl(get("g2", "candidate_items.jsonl"))
    coverage = {r["uid"]: r for r in csv.DictReader(io.StringIO(get("p09", "coverage_by_item.csv").decode()))}
    assert set(coverage) == {r["uid"] for r in candidates}
    tracked = {}
    for row in opening_rows:
        for uid in row["uids"].split("|"):
            if uid:
                assert uid in coverage, uid
                tracked.setdefault(uid, []).append(row["id"])
    matrix = []
    for row in candidates:
        uid = row["uid"]
        evidence = coverage[uid]
        protected = row["status"] == "R_PROTECTED_BASELINE"
        matrix.append({"kind": "G2_UID", "id": uid, "source_id": row["source_id"],
            "layer": evidence["layer"], "catalogue": "KEEP_PROTECTED" if protected else row["status"],
            "selection_final": row["selection_final"], "execution": evidence["p09_status"],
            "scientific": "SEE_SCOPED_PARENT_EVIDENCE", "human": "NOT_TESTED_IN_P07_P09",
            "ports": evidence["scoped_fixture_ports"], "tracking": "|".join(tracked.get(uid, [])),
            "g2_ref": pins["g2"][0], "p09_ref": pins["p09"][0]})
    for name, status in {"D1": "PASS_SCOPED", "D2": "PARTIAL", "D3": "OPEN",
                         "R0": "PASS_SCOPED", "R1": "PASS_SCOPED", "R2": "OPEN",
                         "G3": "PARTIAL", "G4": "OPERATIONAL_FOR_P11"}.items():
        matrix.append({"kind": "AXIS", "id": name, "execution": status, "p09_ref": pins["p09"][0]})
    crosscheck = [
        ("Q1 Q4 Q7", "E4 E10", "G4-D03", "Exact en profil P03 borné", "EXP-01|EXP-08"),
        ("Q2 Q3 Q8 Q15", "E1 E6 E7 E8", "G4-D02|G4-D05", "Interfaces et représentations bornées",
         "EXP-02|EXP-03|EXP-04|EXP-07|META-01|META-02|SEL-01"),
        ("Q5 Q11", "E2 E3 E9 E10", "G4-D04|G4-D05", "Témoins de fixture, zéro participant", "EXP-09A|EXP-09B"),
        ("Q6 Q9 Q10 Q12", "E4 E8 E10 E11", "G4-D01", "Préfixes SQLite locaux et comparaison de charge", "IMP-01|IMP-02"),
        ("Q13 Q14", "E1 E5 E10 E11 E12", "G4-D02|G4-D05", "Émergence conditionnelle et décisions de portée", "EXP-05|IMP-02"),
    ]
    for questions, requirements, decisions, scope, openings in crosscheck:
        matrix.append({"kind": "MANDATE", "id": questions, "requirement": requirements,
                       "decisions": decisions, "scientific": scope, "tracking": openings})
    save_csv(out / "validation_matrix.csv", matrix)

    anchors = sum(r["p09_status"] == "FIXTURE_PORT_ANCHOR_ONLY" for r in coverage.values())
    protected = sum(r["status"] == "R_PROTECTED_BASELINE" for r in candidates)
    pack = read_json(out / "analysis_pass1.provenance.json")
    assert len(coverage) == 3632 and protected == 158 and anchors == 19
    assert all(not row["selection_final"] for row in candidates)
    assert all(digest((out / f).read_bytes()) == pack["sha256"] for f in pack["files"])
    decisions_parent = jsonl(get("p05j", "decisions_upstream.jsonl"))
    checked = 0
    for row in decisions_parent:
        for origin in row["references"]:
            data = blob(origin["commit"], origin["path"])
            assert digest(data) == origin["sha256"] and len(data) == origin["bytes"]
            assert digest(data.splitlines()[origin["line"] - 1]) == origin["line_sha256"]
            checked += 1
    assert (len(decisions_parent), checked) == (264, 345)

    manifest_refs = []
    important = {
        "g1r": ["decision_register.jsonl", "G1R/KEEP.json", "gate_receipt.json"],
        "g2": ["gate_receipt.json", "candidate_items.jsonl", "dependency_edges.csv", "scc_plan.json",
               "mechanism_contracts_candidates.jsonl", "M40_port_spec.json", "crosswalk.csv", "gaps.csv",
               "historical_schema_fields.json", "selection_diff.json"],
        "g2_recovery": ["gate_receipt.json", "publication_receipt.json"],
        "p05j": ["g2_delta_index.json", "decisions_upstream.jsonl", "composition_receipt.json"],
        "p06c": ["gate_receipt.json", "composition_report.md"],
        "p07": ["analysis_P07-R_pass1.md", "gate_receipt.json", "handoffs/P09.json", "playtest_protocol.md"],
        "p08": ["gate_receipt.json", "benchmark_P08.csv", "evidence/raw/paired_inference.json"],
        "p09": ["handoffs/P10.json", "input_lock.json", "experiment_manifest.json", "gate_receipt.json",
                "invariant_receipts.json", "coverage_by_item.csv", "coverage_by_layer.csv", "counterexamples.jsonl",
                "benchmark_summary.md", "unresolved.md", "manifest.json", "evidence/harness.bundle",
                "evidence/attempts/run-01/run.log", "evidence/attempts/run-02/inventory-error.json",
                "evidence/attempts/run-03/invariant_receipts.json"],
        "p09_receipts": ["independent_replay.json", "verification_receipt.json"],
    }
    for key, names in important.items():
        manifest_refs.extend(ref(key, name) for name in names)
    for (path, oid), locations in sorted(files.items()):
        commit = min(locations)
        manifest_refs.append(provenance(commit, path, blob(commit, path)) | {"git_blob": oid})
    save_json(out / "input_lock.json", {
        "schema": "LH.P10.G4.input_lock.v1", "date": DATE, "mandate": NOTION,
        "mandate_verified_edit": "2026-12-20T21:51:32.843Z", "pass1": pack,
        "pins": {k: {"commit": c, "directory": prefix.rstrip("/")} for k, (c, prefix) in pins.items()},
        "P09_executed_inputs": json.loads(get("p09", "experiment_manifest.json"))["executed_inputs"],
        "remote_observation": {"file": "evidence/remote_heads_before.tsv", "sha256":
            digest((out / "evidence/remote_heads_before.tsv").read_bytes()),
            "findings": "Aucun écart avec les têtes de la passe 1, avant dépôt P10."},
        "source_files": manifest_refs,
    })
    modes = Counter(record["disposition"] for record in records)
    applies = {r["record_id"]: {"local_id": r["local_id"], "scope": r["scope"], "disposition": r["disposition"]}
               for r in records if r["disposition"] in {"APPLY_NORMATIVE", "APPLY_SCOPED", "RATIFIED_SCOPED"}}
    save_json(out / "handoffs/P11.json", {
        "schema": "LH.P10.G4.handoff.v1", "producer": "P10", "consumer": "P11",
        "operational": "READY_FOR_VERSIONED_SELECTION", "scientific_G3": "PARTIAL",
        "selection_started": False, "parent_catalogue": {"commit": pins["g2"][0], "path": "audit/P02/v2"},
        "additional_inputs": ["input_lock.json", "decision_register.jsonl", "arbitration_register.csv",
            "decision_records/g4_ratifications.json", "validation_matrix.csv", "unresolved_experiments.csv",
            "ratification_packet.md", "pareto_report.md", "gate_receipt.json", "manifest.json"],
        "verified_pins": {k: c for k, (c, _) in pins.items()},
        "applicable": applies,
        "conditional_candidates": [
            "Moteurs par famille avec référence fine et hybride borné.",
            "C8/C9 par mécanisme, C6/C7 sous neutralité, IPF limité aux domaines éprouvés.",
            "Snapshot oracle, diff et delta métier sous contrôle exact.",
            "Arcs technologie de G2/P06 et profils d’action/instruments P07.",
            "META-01/META-02 en overlay proposé, propriétaire et sérialisation ouverts."
        ],
        "selection_blocks": [{"id": r["id"], "scope": r["selection_impact"]}
                             for r in opening_rows if "BLOCKS_SELECTION" in r["classes"]],
        "global_selection_block": False,
        "deferred_work": {r["id"]: r["classes"].split("|") for r in opening_rows},
        "required_selection_controls": [
            "Préserver 158 fiches protégées, 693 schémas, 197 déclarations historiques, variantes et ARC via table de passage.",
            "Attribuer une disposition motivée par UID. Garder les alternatives, rejets et références immuables.",
            "Distinguer arêtes documentaires, producteurs effectifs, SCC causales et projections.",
            "Appliquer les D à leur domaine. Reporter les ouvertures dans le registre des blocages et le DAG.",
            "Établir la double justification simulation et jeu. Exiger un témoin incarné pour chaque revendication jouable."
        ],
        "authorization": "Le lancement de P11 requiert son propre mandat.",
    })
    save_json(out / "gate_receipt.json", {
        "schema": "LH.P10.G4.gate.v1", "date": DATE, "job": "P10", "version": "v1",
        "G4": "PARTIAL_WITH_SCOPED_RATIFICATIONS", "operational_for_P11": "READY_FOR_VERSIONED_SELECTION",
        "G3_scientific": "PARTIAL", "decision_counts_by_disposition": modes,
        "new_scoped_ratifications": [r["record_id"] for r in delta],
        "new_scientific_experiments": [], "new_structural_checks": "see evidence/validation.json",
        "catalogue": {"uids": len(coverage), "protected": protected, "fixture_anchors": anchors,
                      "selection_started": False, "g2_parent": pins["g2"][0]},
        "scientific_axes": {"D1": "PASS_SCOPED", "D2": "PARTIAL", "D3": "OPEN",
                           "R0": "PASS_SCOPED", "R1": "PASS_SCOPED", "R2": "OPEN", "human_n": 0},
        "open_essential_for_activation_or_validation": [r["id"] for r in opening_rows],
        "publication": "Le reçu post-publication est déposé dans audit/orchestrator-receipts sur la même branche.",
        "handoff": "handoffs/P11.json",
        "report_provenance_limit": pack["byte_comparison_to_platform_export"],
    })
    print(json.dumps({"register": len(records), "source_documents": len(files), "dispositions": modes,
         "g2": len(coverage), "protected": protected, "fixture_anchors": anchors, "openings": len(opening_rows)},
         ensure_ascii=False))


if __name__ == "__main__":
    main()
