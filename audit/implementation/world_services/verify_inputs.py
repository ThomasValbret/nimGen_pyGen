"""Verify the sealed inputs, source scope and integrated predecessor releases."""

import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
G5_COMMIT = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
G5_RECEIPT = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
RELEASE = Path("audit/orchestrator-receipts/P11-v1-2026-12-21")
BASE = "0af88b741cb44f0a2bd0597bc92176a44bcdd879"
TASK = "IMP-02"
IMPLEMENTATION = Path("audit/implementation")
PREDECESSORS = {
    "P11-ENGINE-00": ("P11-ENGINE-00", "receipt.json", "ACCEPTED_REFERENCE_PROFILE"),
    "P11-ENGINE-01": ("P11-ENGINE-01", "receipt.json", "ACCEPTED_REFERENCE_PROFILE"),
    "P11-ENGINE-02": ("P11-ENGINE-02", "replay_receipt.json", "ACCEPTED_REFERENCE_PROFILE"),
    "EXP-04": ("mobility_presence", "acceptance_receipt.json", "PARTIAL_BOUNDED_REFERENCE_VERIFIED"),
    "EXP-09A": ("shared_agenda", "acceptance_receipt.json", "PARTIAL_ACCEPTED_REFERENCE_PROFILE"),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def read(path):
    return (ROOT / path).read_bytes()


def blob(rev, path):
    return git("show", f"{rev}:{path}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError(label)


def check(data, entry):
    require(len(data) == entry["bytes"] and sha(data) == entry["sha256"], entry["path"])


def rows(path):
    return (json.loads(row) for row in read(path).splitlines())


def verify_predecessors(refs):
    result = {}
    for task, (directory, filename, status) in PREDECESSORS.items():
        path = IMPLEMENTATION / directory
        head = refs[f"refs/heads/audit/lh-impl-P11-{task.removeprefix('P11-')}-v1"]
        git("merge-base", "--is-ancestor", head, BASE)
        git("diff", "--exit-code", head, "--", str(path))
        publication = json.loads(blob(head, path / "publication-verification.json"))
        payload = publication.get("verified_payload", publication.get("verified_commit"))
        require(publication["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT"
                and git("rev-parse", head + "^").decode().strip() == payload, task)
        receipt = blob(head, path / filename)
        require(json.loads(receipt)["status"] == status, task)
        manifests = [path / "manifest.sha256"]
        if task == "EXP-09A":
            manifests.append(path / "publication-manifest.sha256")
        counts = {}
        for manifest in manifests:
            entries = blob(head, manifest).decode().splitlines()
            for line in entries:
                digest, name = line.split(maxsplit=1)
                file = Path(name)
                require(sha(blob(head, file)) == digest, file)
                # Earlier manifests can pin files advanced by a later predecessor.
                # The merged base must still carry the latest applicable version.
                if task in ("EXP-04", "EXP-09A") or str(file).startswith(str(path) + "/"):
                    require(sha(read(file)) == digest, file)
            counts[manifest.name] = len(entries)
        result[task] = {"head": head, "payload": payload, "status": status, "manifest_entries": counts,
                        "receipt": str(path / filename), "receipt_sha256": sha(receipt)}
    for file in ("worldfit/world_circuits.py", "tests/test_world_circuits.py"):
        require(read(file) == blob(result["P11-ENGINE-02"]["head"], file), file)
    return result


def main():
    refs = {ref: rev for rev, ref in (line.split() for line in
            (HERE / "remote-refs-before.tsv").read_text().splitlines())}
    git("merge-base", "--is-ancestor", BASE, "HEAD")
    git("merge-base", "--is-ancestor", G5_RECEIPT, BASE)
    git("diff", "--exit-code", G5_COMMIT, "--", str(G5))
    git("diff", "--exit-code", G5_RECEIPT, "--", str(RELEASE))
    release = json.loads(blob(G5_RECEIPT, RELEASE / "publication_receipt.json"))
    verification = json.loads(blob(G5_RECEIPT, RELEASE / "verification_receipt.json"))
    require(release["commit"] == G5_COMMIT and release["path"] == str(G5)
            and verification["status"] == "VERIFIED_REMOTE_PUBLICATION_AND_INDEPENDENT_COMPILATION"
            and verification["payload_commit"] == G5_COMMIT, "G5 publication")
    for entry in release["files"]:
        check(blob(G5_COMMIT, G5 / entry["path"]), entry)
    for entry in json.loads(read(RELEASE / "manifest.json"))["files"]:
        check(read(RELEASE / entry["path"]), entry)
    sealed = json.loads(read(G5 / "manifest.json"))["files"]
    for entry in sealed:
        check(read(G5 / entry["path"]), entry)
    lock = json.loads(read(G5 / "input_lock.json"))
    for entry in lock["files"]:
        check(blob(entry["commit"], entry["path"]), entry)

    dag = json.loads(read(G5 / "implementation_dag.json"))
    task = next(item for item in dag["tasks"] if item["id"] == TASK)
    require(set(task["requires"]) == {"P11-ENGINE-02", "EXP-04", "EXP-09A"}, "DAG requirements")
    require("refs/heads/" + task["git"] not in refs, "IMP-02 destination already existed")
    selected = {row["uid"]: row for row in rows(G5 / "catalogue_selected.version.jsonl")}
    protected = {row["uid"]: row["baseline"] for row in rows(G5 / "protected_individual_baseline.jsonl")}
    require(len(protected) == 158, "protected record count")
    for uid, entry in protected.items():
        row = selected[uid]
        require(row["selection"]["authority_contract_preserved"]
                and row["scope"]["authority"] == entry["selected_authority"]
                and row["definition"]["historical_output_semantics"] == entry["output_semantics"], uid)
    definitions = {uid: selected[uid] for uid in task["uids"]}
    port_rows = [row for row in rows(G5 / "ports.jsonl") if row["definition"].get("uid") in definitions]
    require(all(row["instance_binding"] == "OPEN" and row["production_commit"] is None
                for row in port_rows), "G5 port scope")
    decision_ids = {key for row in definitions.values() for key in row["decisions_applied_in_scope"]}
    decisions = {row["record_id"]: row for row in rows(G5 / "decisions.jsonl")
                 if row["record_id"] in decision_ids}
    require(decisions.keys() == decision_ids, "decision links")
    sources = [entry for entry in task["evidence"] if isinstance(entry, dict)]
    for entry in sources:
        check(blob(entry["commit"], entry["path"]), entry)
    p05j, prefix = lock["pins"]["p05j"]
    for runtime, name in (("worldfit/_p05j_h.py", "h"), ("worldfit/_p05j_g.py", "g")):
        path = prefix + f"data/reference/{name}.py"
        raw = blob(p05j, path)
        require(read(runtime) == raw, runtime)
        sources.append({"commit": p05j, "path": path, "bytes": len(raw), "sha256": sha(raw)})
    result = {
        "task": task, "consumers": sorted(edge["to"] for edge in dag["hard_precedence"] if edge["from"] == TASK),
        "integration_base": BASE, "predecessors": verify_predecessors(refs),
        "sealed_commit": G5_COMMIT, "publication_receipt_commit": G5_RECEIPT,
        "sealed_files_verified": len(sealed), "publication_files_verified": len(release["files"]),
        "locked_inputs_verified": len(lock["files"]), "protected_records_verified": len(protected),
        "sealed": {name: sha(read(G5 / name)) for name in (
            "implementation_dag.json", "input_lock.json", "catalogue_selected.version.jsonl",
            "ports.jsonl", "decisions.jsonl", "manifest.json", "protected_individual_baseline.jsonl")},
        "anchors": [{"uid": uid, "label": row["label"], "selection": row["selection"],
                     "catalogue_blockages": row["blockages"], "ports": [p for p in port_rows
                     if p["definition"]["uid"] == uid]} for uid, row in definitions.items()],
        "decisions": {key: {"application": row["g5_application"], "scope": row["scope"]}
                      for key, row in decisions.items()},
        "source_evidence": sources,
    }
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
