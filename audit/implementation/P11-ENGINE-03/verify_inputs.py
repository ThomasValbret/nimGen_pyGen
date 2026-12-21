"""Verify the sealed inputs, predecessor receipts and EXP-09A gate at the pinned refs."""

import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path("audit/implementation/P11-ENGINE-03")
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
G5_RECEIPT = Path("audit/orchestrator-receipts/P11-v1-2026-12-21")
SEALED = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
PUBLISHED = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
BASE = "56495500d10a96e55eb1a3aec86676d25e330a04"
EXP09_BRANCH = "audit/lh-run-P07-EXP-09-v1-2026-12-21"
EXP09 = Path("audit/evidence/lh-run-P07-EXP-09-v1-2026-12-21")
EXP09_RECEIPT = Path("audit/orchestrator-receipts/P07-EXP-09-v1-2026-12-21")
TASK = "P11-ENGINE-03"


def git(*args):
    return subprocess.check_output(["git", *map(str, args)])


def blob(ref, path):
    return git("show", f"{ref}:{path}")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError(label)


def verified(entries, read):
    for entry in entries:
        raw = read(entry)
        require(len(raw) == entry["bytes"] and digest(raw) == entry["sha256"], entry["path"])
    return len(entries)


def jsonl(path):
    with path.open() as stream:
        yield from map(json.loads, stream)


def engine_receipts(refs):
    previous = PUBLISHED
    result = {}
    for number in ("00", "01", "02"):
        name = f"P11-ENGINE-{number}"
        path = HERE.with_name(name)
        head = refs[f"refs/heads/audit/lh-impl-{name}-v1"]
        pub = json.loads(blob(head, path / "publication-verification.json"))
        payload = pub.get("verified_payload", pub.get("verified_commit"))
        require(pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT", name)
        require(git("rev-parse", head + "^").decode().strip() == payload, name)
        require(git("rev-parse", payload + "^").decode().strip() == previous, name)
        git("merge-base", "--is-ancestor", head, "HEAD")
        git("diff", "--exit-code", head, "--", path)
        receipt = "replay_receipt.json" if number == "02" else "receipt.json"
        accepted = json.loads(blob(head, path / receipt))
        require(accepted["status"] == "ACCEPTED_REFERENCE_PROFILE", name)
        manifest = blob(head, path / "manifest.sha256").decode().splitlines()
        for line in manifest:
            sha, filename = line.split(maxsplit=1)
            require(digest(blob(head, filename)) == sha, filename)
        result[name] = {"head": head, "payload": payload, "receipt": str(path / receipt),
                        "manifest_entries": len(manifest), "status": accepted["status"]}
        previous = head
    require(previous == BASE, "ENGINE-02 base")
    return result


def exp09_gate(refs, task):
    head = refs["refs/heads/" + EXP09_BRANCH]
    pub = json.loads(blob(head, EXP09_RECEIPT / "verification_receipt.json"))
    manifest_raw = blob(head, EXP09 / "manifest.json")
    require(pub["manifest_sha256"] == digest(manifest_raw), "EXP-09 manifest")
    require(pub["publication_receipt_sha256"] == digest(blob(head, EXP09_RECEIPT / "publication_receipt.json")),
            "EXP-09 publication receipt")
    require(git("rev-parse", head + "^").decode().strip() == pub["payload"], "EXP-09 payload")
    entries = json.loads(manifest_raw)["files"]
    require(verified(entries, lambda e: blob(head, EXP09 / e["path"])) == pub["manifest_entries"],
            "EXP-09 manifest coverage")
    for entry in entries:
        if "source_commit" in entry and entry["provenance"] == "copie historique exacte":
            require(digest(blob(entry["source_commit"], entry["source_path"])) == entry["sha256"], entry["path"])
    for entry in task["evidence"]:
        if isinstance(entry, dict):
            verified([entry], lambda e: blob(e["commit"], e["path"]))
    gate = json.loads(blob(head, EXP09 / "gate_receipt.json"))
    handoff = json.loads(blob(head, EXP09 / "handoffs/P11.json"))
    paths = git("ls-tree", "-r", "--name-only", head, "--", *task["files"]).decode().splitlines()
    require("refs/heads/" + task["git"] not in refs and not paths, "recheck EXP-09A delivery")
    require(gate["experiment_execution"] == pub["experiment_execution"], "EXP-09 receipt divergence")
    require(gate["experiment_execution"]["EXP-09A"] == "NOT_RUN" and
            handoff["openings"]["EXP-09A"]["activation"] == "DEFERRED", "EXP-09A must be reevaluated")
    require(TASK in handoff["openings"]["EXP-09B"]["confirmatory_integrated_circuit_dependencies"],
            "EXP-09B downstream handoff")
    return {"head": head, "branch": EXP09_BRANCH, "status": gate["status"],
            "experiment_execution": gate["experiment_execution"], "expected": task,
            "delivery_branch_found": False, "expected_files_at_documentary_head": paths,
            "downstream": handoff["openings"], "manifest_entries": len(entries)}


def main():
    refs = {ref: sha for sha, ref in (line.split() for line in (HERE / "remote-refs-before.tsv").read_text().splitlines())}
    require(refs["refs/heads/audit/lh-run-P11-v1-2026-12-21"] == PUBLISHED, "G5 publication ref")
    git("diff", "--exit-code", SEALED, "--", G5)
    git("diff", "--exit-code", PUBLISHED, "--", G5_RECEIPT)
    pub = json.loads((G5_RECEIPT / "verification_receipt.json").read_bytes())
    entries = json.loads((G5 / "manifest.json").read_bytes())["files"]
    require(pub["payload_commit"] == SEALED and verified(entries, lambda e: (G5 / e["path"]).read_bytes())
            == pub["manifest_entries"], "G5 payload")
    lock = json.loads((G5 / "input_lock.json").read_bytes())
    pins_checked = verified(lock["files"], lambda e: blob(e["commit"], e["path"]))
    tasks = {item["id"]: item for item in json.loads((G5 / "implementation_dag.json").read_bytes())["tasks"]}
    task = tasks[TASK]
    require(task["requires"] == ["P11-ENGINE-02", "EXP-09A"], "predecessors")
    require("refs/heads/" + task["git"] not in refs, "check existing ENGINE-03")
    uids = set(task["uids"])
    catalog = {row["uid"]: row for row in jsonl(G5 / "catalogue_selected.version.jsonl")}
    protected = {row["uid"] for row in jsonl(G5 / "protected_individual_baseline.jsonl")}
    require(len(protected) == 158 and protected <= catalog.keys(), "protected catalogue")
    decisions = {row["record_id"]: row for row in jsonl(G5 / "decisions.jsonl")}
    require(decisions["P10/v1:G4-D05"]["disposition"] == "RATIFIED_SCOPED", "G4-D05 evidence separation")
    ports = {uid: [] for uid in task["uids"]}
    for row in jsonl(G5 / "ports.jsonl"):
        uid = row["definition"].get("uid")
        if uid in uids:
            ports[uid].append({name: row[name] for name in ("id", "qualification", "production_commit")})
    source = lock["pins"]["p07_actions"]
    instrument_file = json.loads((G5 / "instruments.json").read_bytes())["instruments"]
    require([row["id"] for row in instrument_file] == [f"I{i}" for i in range(1, 11)], "I1–I10")
    report = {
        "integration_base": BASE, "task": task, "protected_records": len(protected),
        "predecessors": engine_receipts(refs), "EXP-09A": exp09_gate(refs, tasks["EXP-09A"]),
        "g5": {"payload": SEALED, "receipt": PUBLISHED, "manifest_entries": len(entries),
               "input_lock_entries_verified": pins_checked, "locked_p07_actions": source,
               "input_files_sha256": {name: digest((G5 / name).read_bytes()) for name in (
                   "input_lock.json", "catalogue_selected.version.jsonl", "ports.jsonl", "decisions.jsonl",
                   "manifest.json", "implementation_dag.json", "instruments.json")}},
        "contracts": [{"uid": uid, "label": catalog[uid]["label"], "catalogue_ports": catalog[uid]["ports"],
                       "port_rows": ports[uid], "decisions": catalog[uid]["decisions_applied_in_scope"]}
                      for uid in task["uids"]],
        "instruments": {row["id"]: row["g2_uid"] for row in instrument_file},
        "reference_sources": {path: digest(blob(BASE, path)) for path in (
            "worldfit/social_life.py", "worldfit/world_boundary.py", "worldfit/world_ports.py",
            "worldfit/world_circuits.py", "data/game/social_household.json", "data/game/social_parameters.json")},
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
