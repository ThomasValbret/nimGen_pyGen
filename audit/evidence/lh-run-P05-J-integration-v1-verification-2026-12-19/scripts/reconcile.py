"""Reconcile immutable sources into the P05-J overlay. Requires a clone with pinned objects."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FUNCTIONS = {
    "A": ["function_registry.jsonl"], "B": ["function_registry.jsonl"],
    "Crec": ["function_registry.jsonl"], "D": ["function_registry.jsonl"],
    "E": ["function_registry.jsonl", "recovery/zip_original/function_registry.jsonl"],
    "F": ["function_registry.jsonl", "extension_2026-12-18/function_registry_supplement.jsonl"],
    "F19": ["function_registry.jsonl"], "Grec": ["function_registry.jsonl"],
    "H": ["function_registry.jsonl"], "Ir": ["function_registry.jsonl"],
    "Icomp": ["function_registry.jsonl"], "Xp": ["function_registry.jsonl"], "Xw": ["function_registry.jsonl"],
}
LOT = {"Crec": "C", "Cadd": "C", "Badd": "B", "F19": "F", "Grec": "G", "Ir": "I", "Icomp": "I", "Iadd": "I"}
UID_RE = re.compile(r"p02:[a-f0-9]{16}\Z")
FUNCTION_UID_FIELDS = ("item_uid", "uid", "uid_refs", "output_uid", "canonical_output_uid", "schema_or_mechanism_uid", "uids", "output_uid_existing", "g2_uid")
RUNTIME_INPUTS = {
    "a.py": ("A", "models/physiology.py"),
    "b.py": ("B", "scripts/campaign.py"),
    "c.py": ("C", "functions.py"),
    "c_delta.py": ("Cadd", "2026-12-18/functions_delta.py"),
    "d.py": ("D", "src/p05d.py"),
    "e.py": ("E", "src/reference.py"),
    "market_fixture.py": ("F", "completion_2026-12-18/market_fixture.py"),
    "g.py": ("Grec", "scripts/reference.py"),
    "h.py": ("H", "scripts/domain.py"),
    "i.py": ("Ir", "scripts/reference.py"),
    "i_complement.py": ("Icomp", "scripts/operators.py"),
    "xp.py": ("Xp", "scripts/composition.py"),
    "xw.py": ("Xw", "models/pilot.py"),
}
CONTROL_LOTS = ("A", "B", "Badd", "C", "Crec", "Cadd", "D", "E", "F", "F19", "Grec", "H", "I", "Ir", "Icomp", "Xp", "Xw", "Xwf")


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n")


def write_lines(path, rows):
    path.write_text("".join(compact(row) + "\n" for row in rows))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class Sources:
    def __init__(self, repo):
        self.repo = repo
        self.refs = {}
        self.read = {}
        for line in (ROOT / "data/input_refs.tsv").read_text().splitlines():
            key, commit, prefix, tree = line.split("\t")
            self.refs[key] = {"commit": commit, "path": prefix, "git_tree_oid": tree}
        self.trees = {}
        for key, ref in self.refs.items():
            raw = self.git("ls-tree", "-r", "-z", ref["commit"], "--", ref["path"] + "/")
            rows = {}
            for entry in raw.decode().split("\0"):
                if not entry:
                    continue
                meta, path = entry.split("\t", 1)
                _, kind, oid = meta.split()
                if kind == "blob":
                    rows[path.removeprefix(ref["path"] + "/")] = oid
            self.trees[key] = rows

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args])

    def get(self, key, path):
        ref = self.refs[key]
        oid = self.trees[key][path]
        full = ref["path"] + "/" + path
        raw = self.git("cat-file", "blob", oid)
        self.read[key, path] = {"source": key, "commit": ref["commit"], "path": full,
                                "git_blob_oid": oid, "sha256": digest(raw), "bytes": len(raw)}
        return raw

    def j(self, key, path):
        return json.loads(self.get(key, path))

    def lines(self, key, path):
        for number, line in enumerate(self.get(key, path).splitlines(), 1):
            if line.strip():
                yield number, json.loads(line), self.read[key, path] | {"line": number, "line_sha256": digest(line)}

    def find(self, key, paths):
        return [path for path in paths if path in self.trees[key]]


def uid_values(row):
    values = []
    for field in FUNCTION_UID_FIELDS:
        value = row.get(field)
        for v in value if isinstance(value, list) else [value]:
            if isinstance(v, dict):
                v = v.get("uid")
            if isinstance(v, str) and UID_RE.fullmatch(v):
                values.append(v)
    return list(dict.fromkeys(values))


def maturity(row):
    state = str(row.get("status") or row.get("reference_status") or row.get("disposition") or row.get("mode") or "")
    mode = state.upper()
    if "OPEN" in mode or "BLOCK" in mode or "NONE" in mode or "NOT_TREATED" in mode:
        return state, "BLOCKED_OR_INPUT"
    if "EMPIRIC" in mode or "DESCRIPT" in mode:
        return state, "EMPIRICAL_SCOPED"
    if "SYNTH" in mode or mode in ("PARTIAL_FIXTURE", "PARTIAL_FIXTURE_RATE", "R_FIXTURE"):
        return state, "SYNTHETIC"
    if "EXACT" in mode:
        return state, "EXACT_CONDITIONAL"
    if "KEEP" in mode:
        return state, "HISTORICAL_KEEP_SCOPED"
    return state, "CONDITIONAL_OR_UNQUALIFIED"


def port_index(m40, by_label):
    result = defaultdict(lambda: defaultdict(list))
    for mech in m40:
        for field in ("read_schema_ids", "write_schema_ids", "projection_schema_ids"):
            for name in mech[field]:
                uid = by_label[name]
                result[uid][field].append(mech["id"])
    return result


def normalized_registry(sources, candidates, contracts, ports):
    groups = {}
    crosswalk = []
    for source, files in FUNCTIONS.items():
        for path in files:
            for number, row, origin in sources.lines(source, path):
                lot = LOT.get(source, source)
                uids = uid_values(row)
                for uid in uids:
                    if uid not in candidates:
                        raise ValueError(f"Unknown UID {uid} in {source}:{path}:{number}")
                status, evidence = maturity(row)
                if source == "Crec" and row.get("validation") == "OPEN" and row.get("scope") == "OWNED":
                    status, evidence = "OPEN", "BLOCKED_OR_INPUT"
                key = "p05j:record:" + digest(compact(row).encode())[:24]
                label = (row.get("label") or row.get("schema_id") or row.get("local_symbol")
                         or row.get("function_id") or row.get("output") or row.get("function") or row.get("form"))
                if not isinstance(label, str):
                    label = path
                record = groups.setdefault(key, {
                    "record_id": key, "canonical_uids": uids,
                    "uid_relation": "SOURCE_CANDIDATE_MAPPING" if uids else "LOCAL_ONLY_NO_G2_IDENTITY",
                    "lot": lot, "source_status": status, "evidence_class": evidence, "label": label,
                    "ports": {uid: dict(ports.get(uid, {})) for uid in uids},
                    "canonical_context": {uid: {f: contracts.get(uid, {}).get(f) for f in
                                               ("domain", "dimension_candidate", "authority_candidate",
                                                "owner_candidate", "index_tokens", "horizon")} for uid in uids},
                    "source_entry": row, "source_references": [],
                    "executable_binding": "see bound_ports.json for the scoped executable adapters"
                })
                if record["source_entry"] != row:
                    raise ValueError(f"Registry identity collision {key}")
                record["source_references"].append(origin)
                for uid in uids or [""]:
                    crosswalk.append({"record_id": key, "lot": lot, "uid": uid,
                                      "source": source, "commit": origin["commit"],
                                      "path": origin["path"], "line": number, "role": record["uid_relation"],
                                      "evidence_class": evidence, "label": label})
    for source, expected in (("Badd", "B"), ("H", "H")):
        path = "model_receipts.jsonl"
        for number, row, origin in sources.lines(source, path):
            if source == "H" and row.get("evidence") != "EMPIRICAL_DESCRIPTIVE":
                continue
            uids = uid_values(row)
            fit = row.get("fit") or row["model"]
            key = "p05j:record:" + digest(compact(row).encode())[:24]
            group = {"record_id": key, "canonical_uids": uids,
                     "uid_relation": "OBSERVABLE_PROXY_ONLY" if uids else "LOCAL_STATION_OBSERVABLE",
                     "lot": expected, "source_status": row.get("evidence") or "PROTOCOL_SPECIFIC_PROXY_INTERNAL_VALIDATION",
                     "evidence_class": "EMPIRICAL_SCOPED", "label": fit,
                     "source_entry": row, "source_references": [origin], "executable_binding": "EMPIRICAL_DOMAIN_ONLY"}
            groups[key] = group
            crosswalk.append({"record_id": key, "lot": expected, "uid": uids[0] if uids else "",
                              "source": source, "commit": origin["commit"], "path": origin["path"],
                              "line": number, "role": group["uid_relation"], "evidence_class": group["evidence_class"],
                              "label": fit})
    return groups, crosswalk


def authority_matrix(ports, candidates, contracts, bindings):
    with (ROOT / "data/authority_rules.tsv").open() as stream:
        rules = {row["schema"]: row for row in csv.DictReader(stream, delimiter="\t")}
    rows = []
    for uid, roles in sorted(ports.items()):
        for role, mechanisms in sorted(roles.items()):
            if role == "read_schema_ids" or len(mechanisms) < 2:
                continue
            schema = candidates[uid]["label"]
            rule = rules.pop(schema)
            instances = [b for b in bindings if uid in b.get("uid_anchors", [])]
            rows.append(rule | {"uid": uid, "mechanisms": mechanisms,
                "role": "PROPOSAL" if role == "write_schema_ids" else "READ_ONLY_PROJECTION",
                "unit_candidate": contracts[uid].get("dimension_candidate"),
                "domain": contracts[uid].get("domain"),
                "time": contracts[uid].get("horizon"),
                "instance_bindings": [b["node"] for b in instances],
                "production_owner": None,
                "production_status": "OPEN_INSTANCE_OR_PROJECTION_POLICY",
                "fixture_scope": "relevant bounded adapter exists" if instances else "documentary contract only",
            })
    if rules or Counter(r["role"] for r in rows) != {"PROPOSAL": 28, "READ_ONLY_PROJECTION": 8}:
        raise ValueError("Mismatch in multi-producer review")
    return rows


def enrich_blocked(sources, authority, groups, owners):
    rows = []
    for row in authority:
        rows.append({"lot": row["lot"], "uid": row["uid"], "port": row["schema"],
                     "missing": row["production_status"], "discriminator": row["missing_or_test"],
                     "consumer": ["P08", "P09"], "evidence": "authority_matrix.jsonl"})
    for _, row, origin in sources.lines("G1R", "adapter_worklist.jsonl"):
        for port in row["port_roles"]:
            if port["role"] != "TRANSITION_ADAPTER_INPUT":
                continue
            uid = row["target_uid"]
            next_test = f"Faire varier {port['source_id']} à état préalable et version fixés. Puis invalider cette lecture avant commit et comparer les traces."
            rows.append({"lot": owners.get(uid, ["lot propriétaire à arbitrer"]), "uid": uid,
                         "item": row["target_id"], "port": port["port"],
                         "input_uid": port["source_uid"], "input": port["source_id"],
                         "missing": row.get("blockers", []), "discriminator": next_test,
                         "consumer": ["P09"], "source": origin})
    for key, row in sorted(groups.items()):
        if row["evidence_class"] != "BLOCKED_OR_INPUT":
            continue
        entry = row["source_entry"]
        status = row["source_status"]
        if status in {"NOT_TREATED", "OPEN_OR_INPUT_ONLY", "CONSUME_ONLY_OPEN_BINDING"}:
            continue
        why = (entry.get("blockers") or entry.get("next_required") or entry.get("limitations")
               or entry.get("conditions") or "Loi d’instance, limites de domaine, unités et provenance à qualifier.")
        discriminator = (entry.get("refutation") or entry.get("revision_criterion")
                         or f"Identifier un témoin positif et un refus sur {row['label']} avec le lot propriétaire.")
        for uid in row["canonical_uids"] or [None]:
            rows.append({"lot": row["lot"], "uid": uid, "port": row["label"], "record_id": key,
                         "missing": why, "discriminator": discriminator, "consumer": ["P09"]})
    for key in CONTROL_LOTS:
        files = sources.find(key, ["empirical_gaps.csv", "extension_2026-12-18/empirical_gaps.csv"])
        for path in files:
            text = sources.get(key, path).decode("utf-8-sig")
            for number, row in enumerate(csv.DictReader(io.StringIO(text)), 2):
                uids = uid_values(row)
                port = next((row.get(f) for f in ("label", "output_or_contract", "topic", "output", "family", "id") if row.get(f)), "source row")
                rows.append({"lot": LOT.get(key, key), "uid": uids[0] if uids else None, "port": port,
                             "missing": row, "discriminator": row.get("discriminator") or row.get("next_discriminator")
                             or row.get("impact") or row.get("needed") or row.get("data_or_binding_needed")
                             or "Tester le témoin conditionnel du registre source quand la mesure ou le port est disponible.",
                             "consumer": [row.get("consumer") or "P09"], "source": sources.read[key, path] | {"line": number}})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    sources = Sources(args.repo)
    candidates = {row["uid"]: row for _, row, _ in sources.lines("G2", "candidate_items.jsonl")}
    by_label = {row["label"]: uid for uid, row in candidates.items() if row.get("source_id", "").startswith(("35a:variables:", "extension:"))}
    contracts = {}
    for path in sources.trees["G2"]:
        if path.startswith("item_contracts/"):
            for _, row, _ in sources.lines("G2", path):
                if row["uid"] not in contracts:
                    contracts[row["uid"]] = row
                sid = row.get("source_id", "")
                if sid.startswith("35a:variables:"):
                    by_label[sid.removeprefix("35a:variables:")] = row["uid"]
    for row in candidates.values():
        if row["label"].startswith("extension."):
            by_label[row["label"]] = row["uid"]
    m40 = sources.j("G2", "M40_port_spec.json")["contracts"]
    ports = port_index(m40, by_label)
    groups, crosswalk = normalized_registry(sources, candidates, contracts, ports)
    owners = defaultdict(set)
    for row in groups.values():
        entry = row["source_entry"]
        if "OWNED" in [entry.get("scope"), entry.get("scope_role")]:
            for uid in row["canonical_uids"]:
                owners[uid].add(row["lot"])
    bindings = json.loads((ROOT / "data/adapter_contracts.json").read_text())
    for item in bindings:
        item["uid_anchors"] = [by_label[name] for name in item.get("schema_anchors", [])]
    authority = authority_matrix(ports, candidates, contracts, bindings)
    decisions = {}
    decision_paths = ["decision_register.jsonl", "decisions.jsonl", "recovery/zip_original/decision_register.jsonl",
                      "completion_2026-12-18/decision_supplement.jsonl", "extension_2026-12-18/decision_supplement.jsonl"]
    deltas = []
    for key in ("G1R",) + CONTROL_LOTS:
        for path in sources.find(key, decision_paths):
            for _, row, origin in sources.lines(key, path):
                entry = decisions.setdefault(digest(compact(row).encode()), {"source_decision": row, "references": []})
                entry["references"].append(origin)
        for path in sources.find(key, ["g2_delta.jsonl", "extension_2026-12-18/g2_delta.jsonl"]):
            raw = sources.get(key, path)
            deltas.append({"file": sources.read[key, path], "records": [json.loads(line) for line in raw.splitlines() if line.strip()],
                           "application": "PRESERVE_G2_PARENT"})
        for path in sources.find(key, ["gate_receipt.json", "manifest.json", "manifest_local_execution.json",
                                        "publication_manifest.json", "port_bindings.jsonl", "model_receipts.jsonl"]):
            sources.get(key, path)
    for key, paths in {
        "I": ["scope.json", "publication_receipt.json", "evidence/composition_summary.json"],
        "Ir": ["recovery/receipt_2026-12-18_03.json"],
        "P04v1": ["routing_receipt.json"], "P04": ["gate_receipt.json", "decision_P04.md"],
        "P04completion": ["multi_key_receipt.json"], "P04archives": ["publication_receipt.json"],
        "P04x": ["validation_2026-12-18/gate_receipt.json"],
        "G1R": ["contracts/execution_contract.json", "contracts/time_contract.json", "contracts/numeric_contract.json",
                "contracts/resolution_handoff.json", "contracts/coupling_contract.json", "temporal_overlay.jsonl"],
        "Ireceipt": ["publication_receipt.json", "notion_sync_receipt.json"],
    }.items():
        for path in paths:
            sources.get(key, path)
    runtime = ROOT / "data/reference"
    runtime.mkdir(exist_ok=True)
    for name, (key, path) in RUNTIME_INPUTS.items():
        (runtime / name).write_bytes(sources.get(key, path))
    blocked = enrich_blocked(sources, authority, groups, {u: sorted(tags) for u, tags in owners.items()})
    coverage = defaultdict(list)
    for record in groups.values():
        for uid in record["canonical_uids"]:
            coverage[uid].append(record["record_id"])
    routed = defaultdict(set)
    for binding in bindings:
        for uid in binding["uid_anchors"]:
            routed[uid].add(binding["node"])
    rows = []
    for uid, keys in sorted(coverage.items()):
        entries = [groups[key] for key in keys]
        classes = sorted({entry["evidence_class"] for entry in entries})
        rows.append({"uid":uid,"label":candidates[uid]["label"],"variants":keys,
                     "lots":sorted({entry["lot"] for entry in entries}),
                     "roles":dict(ports.get(uid, {})), "classes":classes,
                     "runtime_fixture_anchors":sorted(routed[uid]),
                     "canonical_production_commit":None,
                     "admission":"READ_OBSERVABLE_ONLY" if "EMPIRICAL_SCOPED" in classes else
                     "CONTRACT_CONDITIONAL" if set(classes)&{"EXACT_CONDITIONAL","HISTORICAL_KEEP_SCOPED"}
                     else "OPEN_OR_PROFILED_SYNTHETIC",
                     "domain":contracts.get(uid,{}).get("domain"),
                     "unit":contracts.get(uid,{}).get("dimension_candidate")})
    write_lines(ROOT / "uid_reconciliation.jsonl",rows)
    write_lines(ROOT / "function_registry.jsonl", groups.values())
    with (ROOT / "function_crosswalk.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=crosswalk[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(crosswalk)
    write_lines(ROOT / "authority_matrix.jsonl", authority)
    dump(ROOT / "bound_ports.json", bindings)
    write_lines(ROOT / "open_ports.jsonl", blocked)
    write_lines(ROOT / "decisions_upstream.jsonl", decisions.values())
    dump(ROOT / "g2_delta_index.json", {"parent": sources.refs["G2"], "sources": deltas,
         "overlay": [{"uid": "p02:3f39616a4b90fca7", "status": "TYPED_SEQUENCE_IN_FIXTURE_SOURCE_DIMENSION_REVIEW_OPEN"},
                     {"uid": "p02:08a96af393fe8de0", "status": "JURISDICTION_BINDING_CANDIDATE_OPEN"}],
         "upstream_modified": False})
    dump(ROOT / "lot_index.json", [{**ref, "source": k, "tree_files": len(sources.trees[k]),
                                    "files_opened_in_reconciliation": sum(source == k for source, _ in sources.read)}
                                   for k, ref in sources.refs.items()])
    dump(ROOT / "input_manifest.json", {"sources": sources.refs, "opened_files": list(sources.read.values()),
         "report": {"path": "analysis_pass1.md", "bytes": (ROOT / "analysis_pass1.md").stat().st_size,
                    "sha256": digest((ROOT / "analysis_pass1.md").read_bytes()),
                    "provenance": "Texte intégral recollé par Quentin dans ce fil. UTF-8, LF, contenu du message sans terminaison ajoutée.",
                    "native_export_file_attached": False}})
    dump(ROOT / "registry_receipt.json", {"G2": len(candidates), "function_rows": len(groups),
         "source_uid_rows": len(crosswalk), "canonical_uids_covered": len({r["uid"] for r in crosswalk if r["uid"]}),
         "evidence_classes": Counter(r["evidence_class"] for r in groups.values()),
         "multi_proposal_reviewed": 28, "multi_projection_reviewed": 8,
         "open_rows": len(blocked), "open_adapter_inputs": sum("input_uid" in r for r in blocked),
         "upstream_decision_variants": len(decisions), "runtime_reference_files": len(RUNTIME_INPUTS)})


if __name__ == "__main__":
    main()
