"""Verify the sealed inputs and the exact scope imported by P11-ENGINE-00."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from worldfit.world_boundary import SCHEMA_UIDS, TIME_PROFILE, Stamp

G5 = "audit/evidence/lh-run-P11-v1-2026-12-21"
RECEIPTS = "audit/orchestrator-receipts"
G5_COMMIT = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
BASE = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
P08_STORE = "scripts/store.py"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def document(commit, path):
    return json.loads(blob(commit, path))


def verify_entries(commit, directory, entries):
    for entry in entries:
        data = blob(commit, f"{directory}/{entry['path']}")
        require(len(data) == entry["bytes"] and digest(data) == entry["sha256"],
                f"sealed file mismatch: {commit}:{directory}/{entry['path']}")
    return len(entries)


def publication(head, name):
    locator = f"{RECEIPTS}/{name}/publication_receipt.json"
    receipt = document(head, locator)
    commit, path = receipt["commit"], receipt["path"]
    git("merge-base", "--is-ancestor", commit, head)
    count = verify_entries(commit, path, receipt["files"])
    names = {entry["path"] for entry in receipt["files"]}
    require("manifest.json" in names and len(names) == count == receipt["verified"] + 1, locator)
    return {
        "ref": "refs/heads/" + receipt["branch"], "head": head, "commit": commit, "path": path,
        "receipt": locator, "receipt_sha256": digest(blob(head, locator)), "verified_files_including_manifest": count,
    }


def json_lines(name):
    with (ROOT / G5 / name).open(encoding="utf-8") as file:
        yield from map(json.loads, file)


def main():
    g5 = publication(BASE, "P11-v1-2026-12-21")
    require(g5["commit"] == G5_COMMIT, "unexpected G5 seal")
    require(not git("diff", "--name-only", G5_COMMIT, "HEAD", "--", G5), "G5 has changed")
    g5_verified = document(BASE, f"{RECEIPTS}/P11-v1-2026-12-21/verification_receipt.json")
    require(g5_verified["payload_commit"] == G5_COMMIT and not g5_verified["engine_lot_executed"],
            "invalid initial engine status")
    input_names = ["input_lock.json", "catalogue_selected.version.jsonl", "ports.jsonl",
                   "decisions.jsonl", "manifest.json", "implementation_dag.json",
                   "protected_individual_baseline.jsonl"]
    inputs = {name: digest((ROOT / G5 / name).read_bytes()) for name in input_names}
    for name in input_names:
        require(inputs[name] == digest(blob(G5_COMMIT, f"{G5}/{name}")), f"working input mismatch: {name}")
    lock = document(G5_COMMIT, f"{G5}/input_lock.json")
    dag = document(G5_COMMIT, f"{G5}/implementation_dag.json")
    task = next(item for item in dag["tasks"] if item["id"] == "P11-ENGINE-00")
    consumers = [edge["to"] for edge in dag["hard_precedence"] if edge["from"] == task["id"]]
    require(tuple(task["uids"]) == SCHEMA_UIDS and task["requires"] == [] and
            not any(edge["to"] == task["id"] for edge in dag["hard_precedence"]), "DAG mismatch")

    catalogue = {row["uid"]: row for row in json_lines("catalogue_selected.version.jsonl")}
    protected = {row["uid"] for row in json_lines("protected_individual_baseline.jsonl")}
    require(len(protected) == 158 and protected <= catalogue.keys(), "protected baseline mismatch")
    ports = {uid: Counter() for uid in task["uids"]}
    for port in json_lines("ports.jsonl"):
        uid = port.get("definition", {}).get("uid")
        if uid in ports:
            ports[uid][port["role"], port["instance_binding"]] += 1
    bindings = []
    for uid in task["uids"]:
        row = catalogue[uid]
        require(row["ports"]["binding"] == "OPEN_PRODUCTION_INSTANCE", uid)
        bindings.append({
            "uid": uid, "label": row["label"], "g5_disposition": row["selection"]["code"],
            "production_binding": row["ports"]["binding"], "source_fixture_ids": row["ports"]["fixtures"],
            "g5_ports": [{"role": role, "binding": binding, "count": count}
                         for (role, binding), count in sorted(ports[uid].items())],
        })
    decision_ids = {"P05-J-D01", "P05-J-D04", "P05-J-D08", "G4-D01", "G4-D05"}
    decisions = [{key: row[key] for key in ("local_id", "record_id", "scope", "disposition")}
                 for row in json_lines("decisions.jsonl")
                 if row["local_id"] in decision_ids and row["disposition"] != "HISTORICAL_REFERENCE"]
    require({row["local_id"] for row in decisions} == decision_ids, "missing decisions in scope")

    pins = lock["pins"]
    references = {
        "P05-J": publication(pins["p05j"][0], "P05-J-integration-v1-verification-2026-12-19"),
        "P08": publication(pins["p08"][0], "P08-v2-verification-2026-12-19"),
        "G4": publication(pins["p10_receipts"][0], "P10-v1-2026-12-21"),
    }
    require(references["G4"]["commit"] == pins["p10"][0], "G4 pin differs from the publication receipt")
    g1_commit, g1 = pins["g1r"]
    g1 = g1.rstrip("/")
    g1_manifest = document(g1_commit, f"{g1}/manifest.json")
    verify_entries(g1_commit, g1, g1_manifest["files"] + g1_manifest["manifest_parts"])
    g1_sources = ["G1R/identity_and_authority.schema.json", "G1R/transition_contract.schema.json",
                  "contracts/execution_contract.json", "contracts/time_contract.json",
                  "contracts/replay_contract.json", "test_vectors.json"]
    time = document(g1_commit, f"{g1}/contracts/time_contract.json")["reference_profile"]
    require(time["uid"] == TIME_PROFILE and time["phases"] == ["snapshot", "propose", "resolve", "commit", "notify"],
            "time profile mismatch")
    vector = document(g1_commit, f"{g1}/test_vectors.json")["vectors"]["timeStamp"]
    require(Stamp(int(vector["tick"]), int(vector["microstep"]), vector["phase"]).wire() == vector,
            "G1R time vector mismatch")

    locked_store = document(references["P08"]["commit"], f'{references["P08"]["path"]}/input_lock.json')
    store_reference = publication(locked_store["p08_v2_receipts"], "P08-v2-2026-12-19")
    require(store_reference["commit"] == locked_store["p08_v2_payload"], "P08 Store payload mismatch")
    store_bytes = blob(store_reference["commit"], f'{store_reference["path"]}/{P08_STORE}')
    require(store_bytes == (ROOT / "worldfit/_p08_store.py").read_bytes(), "vendored Store mismatch")

    for name, reference in references.items():
        path = reference["path"]
        revision = reference["commit"] if name == "G4" else reference["head"]
        matching = [entry for entry in lock["files"]
                    if entry["commit"] == revision and entry["path"].startswith(path + "/")]
        require(matching, f"missing G5-locked files for {name}")
        verify_entries(revision, ".", matching)
        reference["matching_g5_lock_rows"] = len(matching)
        reference["g5_lock_revision"] = revision
        reference["runtime_changes_from_main"] = git(
            "diff", "--name-only", pins["main"][0], reference["head"], "--", "worldfit", "tests",
        ).decode().splitlines()

    refs_before = (Path(__file__).parent / "remote-refs-before.tsv").read_text().splitlines()
    refs = {branch: sha for sha, branch in (line.split() for line in refs_before)}
    require(refs[g5["ref"]] == BASE and refs["refs/heads/main"] == pins["main"][0] and
            f'refs/heads/{task["git"]}' not in refs, "unexpected initial refs")
    require(refs["refs/heads/audit/p03-r-2026-12-15"] == g1_commit, "unexpected G1R head")
    for reference in [*references.values(), store_reference]:
        require(refs[reference["ref"]] == reference["head"], "unexpected input branch head")
    experiment_head = refs["refs/heads/audit/lh-run-P03-P08-P07-EXP-08-v1-2026-12-21"]
    experiment = publication(experiment_head, "P03-P08-P07-EXP-08-v1-2026-12-21")
    gate = document(experiment["commit"], f'{experiment["path"]}/gate_receipt.json')
    require(gate["technical"] == "BLOCKED_PRECONDITIONS" and gate["runs"] == 0, "unexpected EXP-08 status")
    experiment["status"] = gate["technical"]
    experiment["blocking_premises"] = gate["blocking_premises"]

    print(json.dumps({
        "task": task, "consumers": consumers, "base": BASE, "G5": g5, "sealed_working_inputs": inputs,
        "protected_uids": len(protected), "catalogue_uids": len(catalogue), "bindings": bindings,
        "decisions": decisions, "references": references, "EXP-08": experiment,
        "G1R": {"commit": g1_commit, "path": g1, "verified_files": len(g1_manifest["files"]),
                "imported_sources": {path: digest(blob(g1_commit, f"{g1}/{path}")) for path in g1_sources},
                "time_profile": TIME_PROFILE, "time_vector": vector},
        "P08_store": {**store_reference, "file": P08_STORE, "sha256": digest(store_bytes),
                      "local_path": "worldfit/_p08_store.py"},
    }, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
