"""Verify the sealed inputs, predecessor publications, and evidence reused by EXP-08."""
import hashlib
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
PREFLIGHT = "lh-run-P03-P08-P07-EXP-08-v1-2026-12-21"
RECEIPTS = Path("audit/orchestrator-receipts")
NATIVE_PACKAGE = "lh-run-P08-v2-2026-12-19"


def git(*args):
    return subprocess.check_output(["git", *args])


def require(condition, label):
    if not condition:
        raise ValueError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def at(commit, path):
    return git("show", f"{commit}:{path}")


def load(path):
    return json.loads(path.read_bytes())


def rows(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def verify_manifest(entries, read):
    for entry in entries:
        blob = read(entry["path"])
        require((len(blob), sha(blob)) == (entry["bytes"], entry["sha256"]), entry["path"])
    return len(entries)


def verify_predecessors(base):
    heads = {ref: commit for commit, ref in [line.split() for line in
             (HERE / "evidence/remote-refs-before.tsv").read_text().splitlines()]}
    result = {}
    for number in ("00", "01", "02"):
        task = f"P11-ENGINE-{number}"
        path = Path("audit/implementation") / task
        head = heads[f"refs/heads/audit/lh-impl-{task}-v1"]
        git("merge-base", "--is-ancestor", head, base)
        publication = json.loads(at(head, path / "publication-verification.json"))
        payload = publication.get("verified_payload", publication.get("verified_commit"))
        require(git("rev-parse", head + "^").decode().strip() == payload, task)
        require(publication["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT", task)
        receipt_name = "replay_receipt.json" if number == "02" else "receipt.json"
        receipt = json.loads(at(head, path / receipt_name))
        require(receipt["status"] == "ACCEPTED_REFERENCE_PROFILE", task)
        entries = at(head, path / "manifest.sha256").decode().splitlines()
        for line in entries:
            digest, file = line.split(maxsplit=1)
            require(digest == sha(at(head, file)), file)
        result[task] = {"head": head, "payload": payload, "manifest_entries": len(entries),
                        "receipt": str(path / receipt_name), "status": receipt["status"]}
    require(result["P11-ENGINE-02"]["head"] == base, "integration base")
    git("diff", "--exit-code", base, "--", "worldfit", "tests",
        "audit/implementation/P11-ENGINE-0[012]", "audit/orchestrator-receipts", str(G5),
        ":(exclude)tests/test_g5_portable_reference.py")
    return result


def main():
    contract = load(HERE / "contracts.json")
    g5, publication, base = [contract[key] for key in ("g5", "g5_publication", "integration_base")]
    predecessors = verify_predecessors(base)
    git("merge-base", "--is-ancestor", publication, base)
    git("merge-base", "--is-ancestor", g5, publication)
    git("diff", "--exit-code", g5, "--", str(G5))
    g5_receipt = json.loads(at(publication, RECEIPTS / "P11-v1-2026-12-21/publication_receipt.json"))
    require((g5_receipt["commit"], g5_receipt["path"]) == (g5, str(G5)), "G5 receipt")
    manifest = load(G5 / "manifest.json")
    require(manifest["files"], "G5 manifest")
    manifest_count = verify_manifest(manifest["files"], lambda path: (G5 / path).read_bytes())
    published_count = verify_manifest(g5_receipt["files"], lambda path: at(g5, G5 / path))
    require({item["path"] for item in g5_receipt["files"]} ==
            {item["path"] for item in manifest["files"]} | {"manifest.json"}, "G5 publication coverage")
    protected = rows(G5 / "protected_individual_baseline.jsonl")
    require(len(protected) == 158, "protected G5 records")

    dag = load(G5 / "implementation_dag.json")
    task = next(item for item in dag["tasks"] if item["id"] == contract["task"])
    require(task["requires"] == ["P11-ENGINE-02"] and task["git"] == contract["branch"] and
            task["uids"] == list(contract["uids"].values()), "EXP-08 DAG bindings")
    catalog = {row["uid"]: row for row in rows(G5 / "catalogue_selected.version.jsonl")}
    ports = rows(G5 / "ports.jsonl")
    bindings = []
    for uid in task["uids"]:
        row = catalog[uid]
        linked = [port["id"] for port in ports if port["definition"].get("uid") == uid
                  or uid in port["definition"].get("uid_anchors", [])]
        bindings.append({"uid": uid, "label": row["label"], "selection": row["selection"]["status"],
                         "ports": sorted(linked)})
    decision_ids = {"P10/v1:G4-D01", "P10/v1:G4-D03", "P10/v1:G4-D04", "P10/v1:G4-D05"}
    decisions = [{"id": row["record_id"], "disposition": row["disposition"], "scope": row["scope"]}
                 for row in rows(G5 / "decisions.jsonl") if row["record_id"] in decision_ids]
    require({row["id"] for row in decisions} == decision_ids, "G4 decisions")

    lock = load(G5 / "input_lock.json")
    review = {item["path"]: item for item in lock["files"]}
    for item in task["evidence"]:
        if isinstance(item, dict):
            if pinned := review.get(item["path"]):
                require((pinned["commit"], pinned["sha256"]) == (item["commit"], item["sha256"]),
                        item["path"])
            else:
                commit, root = lock["pins"]["g1r"]
                require(item["commit"] == commit and item["path"] == root + "handoff/P09-P11.json",
                        item["path"])
            verify_manifest([item], lambda path: at(item["commit"], path))
    history = contract["history"]
    p07, p07_path = lock["pins"]["p07"]
    p07_gate = json.loads(at(p07, p07_path + "gate_receipt.json"))
    p08, p08_path = lock["pins"]["p08"]
    contention = history["p08_contention"]
    require((p08, p08_path + "evidence/raw/contention.json") ==
            (contention["commit"], contention["path"]), "P08 pin")
    upstream = {}
    for name in ("p08_contention", "p08_native"):
        entry = history[name]
        blob = at(entry["commit"], entry["path"])
        require(sha(blob) == entry["sha256"], name)
        upstream[name] = entry
    source = history["p08_native"]
    native_pub = json.loads(at(source["commit"], RECEIPTS / "P08-v2-2026-12-19/publication_receipt.json"))
    native_entry = next(item for item in native_pub["files"] if item["path"] == "scripts/native.nim")
    require(source["path"] == f"audit/evidence/{NATIVE_PACKAGE}/scripts/native.nim", "native source path")
    require(native_pub["path"] == f"audit/evidence/{NATIVE_PACKAGE}" and
            native_entry["sha256"] == source["sha256"] and
            at(native_pub["commit"], source["path"]) == at(source["commit"], source["path"]),
            "P08 Nim publication")
    historical = json.loads(at(contention["commit"], contention["path"]))
    declared = contract["reference"]["contention"]
    batch = historical["semantic_batch"]
    winner = batch["orders"][declared["admitted"][0]]
    require(historical["priority"] == declared["priority"] and batch["goods_total"]["food"] ==
            declared["stock_food"] and batch["money"]["b|X"] == batch["money"]["c|X"] ==
            declared["buyer_cash_X"] and winner["price"] == declared["price_X"] and
            winner["qty"] == declared["order_food"], "declared P08 contention")

    preflight = history["preflight"]
    old_receipt = json.loads(at(preflight, RECEIPTS / f"{PREFLIGHT.removeprefix('lh-run-')}/publication_receipt.json"))
    require(old_receipt["path"] == f"audit/evidence/{PREFLIGHT}", "EXP-08 preflight path")
    old_count = verify_manifest(old_receipt["files"], lambda path: at(preflight, old_receipt["path"] + "/" + path))
    prereg = at(old_receipt["commit"], f"audit/evidence/{PREFLIGHT}/preregistration.md")
    require(sha(prereg) == history["preregistration_sha256"], "EXP-08 preregistration")
    report = {
        "g5": g5, "publication": publication, "manifest_entries": manifest_count,
        "published_entries": published_count, "protected": len(protected), "base": base,
        "predecessors": predecessors,
        "g5_input_sha256": {name: sha((G5 / name).read_bytes()) for name in (
            "input_lock.json", "manifest.json", "ports.jsonl", "decisions.jsonl",
            "catalogue_selected.version.jsonl", "protected_individual_baseline.jsonl", "implementation_dag.json")},
        "dag": task, "bindings": bindings, "decisions": decisions, "upstream": upstream,
        "preflight": {"head": preflight, "payload": old_receipt["commit"], "entries": old_count},
        "p07": {"pin": p07, "status": p07_gate["status"]},
        "direct_consumers": [item["id"] for item in dag["tasks"] if task["id"] in item["requires"]],
    }
    print(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
