"""Verify EXP-09A's locked inputs and predecessor receipts from a full Git checkout."""

import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
G5_COMMIT = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
G5_RECEIPT = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
BASE = "56495500d10a96e55eb1a3aec86676d25e330a04"
TASK = "EXP-09A"
HISTORY = Path("audit/evidence/lh-run-P07-EXP-09-v1-2026-12-21")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def read(path):
    return (ROOT / path).read_bytes()


def rows(path):
    return [json.loads(line) for line in read(path).splitlines()]


def require(condition, label):
    if not condition:
        raise ValueError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(rev, path):
    return git("show", f"{rev}:{path}")


def verify_entry(raw, entry):
    require(len(raw) == entry["bytes"] and sha(raw) == entry["sha256"], entry["path"])


def verify_receipt(commit, directory, payload_path, payload_commit):
    receipt = json.loads(blob(commit, directory / "publication_receipt.json"))
    require(receipt["commit"] == payload_commit and receipt["path"] == str(payload_path), directory)
    for entry in receipt["files"]:
        verify_entry(blob(payload_commit, payload_path / entry["path"]), entry)
    return len(receipt["files"])


def verify_predecessors(refs):
    result = {}
    for number in ("00", "01", "02"):
        task = f"P11-ENGINE-{number}"
        path = Path("audit/implementation") / task
        ref = refs[f"refs/heads/audit/lh-impl-{task}-v1"]
        git("merge-base", "--is-ancestor", ref, BASE)
        git("merge-base", "--is-ancestor", ref, "HEAD")
        pub = json.loads(blob(ref, path / "publication-verification.json"))
        payload = pub.get("verified_payload", pub.get("verified_commit"))
        require(pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT"
                and git("rev-parse", ref + "^").decode().strip() == payload, task)
        receipt_path = "replay_receipt.json" if number == "02" else "receipt.json"
        receipt = json.loads(blob(ref, path / receipt_path))
        require(receipt["status"] == "ACCEPTED_REFERENCE_PROFILE", receipt_path)
        entries = blob(ref, path / "manifest.sha256").decode().splitlines()
        for line in entries:
            digest, file = line.split(maxsplit=1)
            require(sha(blob(ref, file)) == digest, file)
        git("diff", "--exit-code", ref, "--", str(path))
        result[task] = {"head": ref, "payload": payload, "manifest_entries": len(entries),
                        "receipt_sha256": sha(blob(ref, path / receipt_path))}
    require(result["P11-ENGINE-02"]["head"] == BASE, "integration base")
    return result


def main():
    refs = {ref: rev for rev, ref in (line.split() for line in
            (HERE / "remote-refs-before.tsv").read_text().splitlines())}
    git("merge-base", "--is-ancestor", BASE, "HEAD")
    git("merge-base", "--is-ancestor", G5_RECEIPT, BASE)
    git("diff", "--exit-code", G5_COMMIT, "--", str(G5))
    receipt_root = Path("audit/orchestrator-receipts/P11-v1-2026-12-21")
    for entry in json.loads(blob(G5_RECEIPT, receipt_root / "manifest.json"))["files"]:
        verify_entry(blob(G5_RECEIPT, receipt_root / entry["path"]), entry)
    status = json.loads(blob(G5_RECEIPT, receipt_root / "verification_receipt.json"))
    require(status["payload_commit"] == G5_COMMIT
            and status["status"] == "VERIFIED_REMOTE_PUBLICATION_AND_INDEPENDENT_COMPILATION", receipt_root)
    released = verify_receipt(G5_RECEIPT, receipt_root, G5, G5_COMMIT)
    for entry in json.loads(read(G5 / "manifest.json"))["files"]:
        verify_entry(read(G5 / entry["path"]), entry)
    lock = json.loads(read(G5 / "input_lock.json"))
    for entry in lock["files"]:
        verify_entry(blob(entry["commit"], entry["path"]), entry)

    dag = json.loads(read(G5 / "implementation_dag.json"))
    task = next(row for row in dag["tasks"] if row["id"] == TASK)
    require(task["requires"] == ["P11-ENGINE-01", "P11-ENGINE-02"], "DAG requirements")
    require("refs/heads/" + task["git"] not in refs, "check existing implementation before a new delta")
    protected = rows(G5 / "protected_individual_baseline.jsonl")
    catalog = {row["uid"]: row for row in rows(G5 / "catalogue_selected.version.jsonl")}
    require(len(protected) == 158 and all(row["uid"] in catalog for row in protected), "protected records")
    ports = rows(G5 / "ports.jsonl")
    authorities = {row["uid"]: row for row in rows(G5 / "authority_contracts.jsonl")}
    decisions = {row["record_id"]: row for row in rows(G5 / "decisions.jsonl")}
    anchors = []
    relevant = {"P10/v1:G4-D04", "P10/v1:G4-D05"}
    for uid in task["uids"]:
        item = catalog[uid]
        current = [p for p in ports if p["definition"].get("uid") == uid]
        require(authorities[uid]["production_owner"] is None
                and all(p["production_commit"] is None for p in current), uid)
        relevant.update(item["decisions_applied_in_scope"])
        anchors.append({"uid": uid, "label": item["label"], "selection": item["selection"]["status"],
                        "ports": [p["id"] for p in current], "authority": authorities[uid]})
    relevant.update(key for key, row in decisions.items() if row.get("local_id") == "P07-V2-D01")

    sources = {}
    for entry in (e for e in task["evidence"] if isinstance(e, dict)):
        verify_entry(blob(entry["commit"], entry["path"]), entry)
        sources[entry["path"]] = entry
    for pin, names in {
        "p07_actions": ["scripts/agenda.py", "evidence/upstream/p05j_d.py", "results/agenda.json"],
        "p07": ["decision_P07.md", "handoffs/P09.json", "scripts/prototype.py"],
        "p05j": ["data/reference/d.py"],
        "p09": ["evidence/p07-v2-addendum/agenda.json", "evidence/p07-v2-addendum/p07_recent_receipt.json"],
    }.items():
        commit, prefix = lock["pins"][pin]
        for name in names:
            path = prefix + name
            raw = blob(commit, path)
            sources[path] = {"commit": commit, "path": path, "bytes": len(raw), "sha256": sha(raw)}
    d_source = lock["pins"]["p05j"][1] + "data/reference/d.py"
    require(sha(read("worldfit/_p05j_d.py")) == sources[d_source]["sha256"], "P05-J D reference identity")
    agenda_p07 = lock["pins"]["p07_actions"][1]
    agenda_p09 = lock["pins"]["p09"][1]
    require(sources[agenda_p07 + "results/agenda.json"]["sha256"] ==
            sources[agenda_p09 + "evidence/p07-v2-addendum/agenda.json"]["sha256"], "P07/P09 agenda")
    history = refs["refs/heads/audit/lh-run-P07-EXP-09-v1-2026-12-21"]
    history_receipt = Path("audit/orchestrator-receipts/P07-EXP-09-v1-2026-12-21")
    historical = json.loads(blob(history, history_receipt / "verification_receipt.json"))
    require(historical["experiment_execution"][TASK] == "NOT_RUN", "historical EXP-09A scope")
    history_entries = verify_receipt(history, history_receipt, HISTORY, historical["payload"])
    for name in ("preregistration.md", "handoffs/P11.json", "decision_register.jsonl"):
        path = HISTORY / name
        raw = blob(history, path)
        sources[str(path)] = {"commit": history, "path": str(path), "bytes": len(raw), "sha256": sha(raw)}

    successor = refs["refs/heads/audit/lh-impl-P11-ENGINE-03-v1"]
    successor_path = Path("audit/implementation/P11-ENGINE-03")
    successor_pub = json.loads(blob(successor, successor_path / "publication-verification.json"))
    successor_acceptance = json.loads(blob(successor, successor_path / "receipt.json"))
    require(successor_pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT"
            and successor_acceptance["integration_base"] == BASE
            and successor_acceptance["status"] == "PARTIAL_REFERENCE_PROFILE_EXP_09A_BLOCKED",
            "existing successor scope")
    consumers = [row["id"] for row in dag["tasks"] if TASK in row["requires"] or
                 any(TASK in reqs for reqs in row.get("conditional_requirements", {}).values())]
    print(json.dumps({
        "task": task, "consumers": consumers, "base": BASE, "predecessors": verify_predecessors(refs),
        "g5": G5_COMMIT, "g5_publication": G5_RECEIPT, "g5_published_entries": released,
        "g5_locked_inputs_verified": len(lock["files"]), "protected_records": len(protected),
        "sealed": {name: sha(read(G5 / name)) for name in (
            "implementation_dag.json", "input_lock.json", "catalogue_selected.version.jsonl",
            "ports.jsonl", "decisions.jsonl", "manifest.json", "protected_individual_baseline.jsonl")},
        "anchors": anchors,
        "scoped_decisions": {key: decisions[key]["g5_application"] for key in sorted(relevant)},
        "sources": sources, "p07_exp09_receipt": {"commit": history, "entries": history_entries},
        "engine03_reference": {"commit": successor, "status": successor_acceptance["status"]},
    }, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
