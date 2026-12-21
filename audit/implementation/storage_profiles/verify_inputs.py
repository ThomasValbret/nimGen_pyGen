"""Contrôle des sources scellées et des reçus propres à IMP-01."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).parent
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
SEALED = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
PUBLICATION = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
RECEIPTS = Path("audit/orchestrator-receipts/P11-v1-2026-12-21")
BASE = "56495500d10a96e55eb1a3aec86676d25e330a04"
TASK = "IMP-01"


def git(*args):
    return subprocess.check_output(["git", *args])


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def rows(name):
    with (G5 / (name + ".jsonl")).open() as stream:
        return list(map(json.loads, stream))


def check(raw, entry):
    require(len(raw) == entry["bytes"] and sha(raw) == entry["sha256"], entry["path"])


def predecessors():
    refs = {ref: commit for commit, ref in
            map(str.split, (HERE / "remote-refs-before.tsv").read_text().splitlines())}
    result = {}
    parent = PUBLICATION
    for number in ("00", "01", "02"):
        task = f"P11-ENGINE-{number}"
        branch = f"audit/lh-impl-{task}-v1"
        head = refs[f"refs/heads/{branch}"]
        root = HERE.with_name(task)
        pub = read(root / "publication-verification.json")
        payload = pub.get("verified_payload", pub.get("verified_commit"))
        require(pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT" and pub["branch"] == branch, task)
        require(git("rev-parse", head + "^").decode().strip() == payload, task)
        git("merge-base", "--is-ancestor", parent, payload)
        git("merge-base", "--is-ancestor", head, "HEAD")
        git("diff", "--exit-code", head, "--", str(root))
        acceptance = root / ("replay_receipt.json" if number == "02" else "receipt.json")
        require(read(acceptance)["status"] == "ACCEPTED_REFERENCE_PROFILE", str(acceptance))
        entries = (root / "manifest.sha256").read_text().splitlines()
        for checksum, path in (line.split(maxsplit=1) for line in entries):
            require(sha(git("show", head + ":" + path)) == checksum, path)
        result[task] = {"branch": branch, "head": head, "payload": payload, "entries": len(entries),
                        "receipt_sha256": sha(acceptance.read_bytes())}
        parent = head
    require(parent == BASE, "integration base")
    return result


def main():
    git("diff", "--exit-code", SEALED, "--", str(G5))
    git("diff", "--exit-code", PUBLICATION, "--", str(RECEIPTS))
    publication = read(RECEIPTS / "publication_receipt.json")
    require(publication["commit"] == SEALED and publication["path"] == str(G5), "publication")
    for entry in publication["files"]:
        check((G5 / entry["path"]).read_bytes(), entry)
    for entry in read(RECEIPTS / "manifest.json")["files"]:
        check((RECEIPTS / entry["path"]).read_bytes(), entry)
    manifest = read(G5 / "manifest.json")
    for entry in manifest["files"]:
        check((G5 / entry["path"]).read_bytes(), entry)

    lock = read(G5 / "input_lock.json")
    locked = {(r["commit"], r["path"]): r for r in lock["files"]}
    dag = read(G5 / "implementation_dag.json")
    task = next(t for t in dag["tasks"] if t["id"] == TASK)
    require(task["requires"] == ["P11-ENGINE-01", "P11-ENGINE-02"], "DAG requirements")
    require(task["git"] == "audit/lh-impl-P11-IMP-01-v1", "DAG branch")
    pref = next(p for p in dag["preferences"] if p["id"] == "PREF-03")
    category = {row["uid"]: row for row in rows("catalogue_selected.version")}
    protected = rows("protected_individual_baseline")
    require(len(protected) == 158 and all(row["uid"] in category for row in protected), "catalogue")
    ports, decisions = rows("ports"), rows("decisions")
    anchors = []
    decision_ids = {d["record_id"] for d in decisions}
    for uid in task["uids"]:
        item = category[uid]
        inherited = item["decisions_applied_in_scope"]
        require(set(inherited) <= decision_ids, uid)
        anchors.append({"uid": uid, "label": item["label"], "selection": item["selection"]["status"],
                        "binding": item["ports"]["binding"], "decisions": inherited,
                        "ports": [p["id"] for p in ports if p["definition"].get("uid") == uid]})
    governing = {r["local_id"]: r for r in decisions
                 if r["local_id"] in {"P08-V1-D01", "P08-V1-D02", "P08-V2-D01", "G4-D05"}}
    require(len(governing) == 4 and all(r["g5_application"] == "APPLY_INHERITED_SCOPE"
                                        for r in governing.values()), "P08 and G4 decisions")

    sources = {}
    named = [("p08", "persistence_contract.md"), ("p08", "evidence/raw/storage_raw.json"),
             ("p10", "ratification_packet.md")]
    for pin, file in named:
        commit, prefix = lock["pins"][pin]
        entry = locked[commit, prefix + file]
        check(git("show", f"{commit}:{prefix}{file}"), entry)
        sources[file] = entry
    for entry in task["evidence"]:
        if isinstance(entry, dict):
            check(git("show", f"{entry['commit']}:{entry['path']}"), entry)
            require(entry == locked[entry["commit"], entry["path"]], entry["path"])
            sources[Path(entry["path"]).name] = entry
    source_files = ("input_lock.json", "manifest.json", "implementation_dag.json", "catalogue_selected.version.jsonl",
                    "ports.jsonl", "decisions.jsonl", "protected_individual_baseline.jsonl")
    report = {"task": task, "preference": pref, "base": BASE, "g5": SEALED, "publication": PUBLICATION,
              "predecessors": predecessors(), "g5_manifest_files": len(manifest["files"]),
              "g5_receipt_files": len(publication["files"]), "protected_records": len(protected),
              "sealed": {name: sha((G5 / name).read_bytes()) for name in source_files},
              "anchors": anchors, "decisions": {key: value["record_id"] for key, value in governing.items()},
              "sources": sources, "consumers": [t["id"] for t in dag["tasks"] if TASK in t["requires"]]}
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
