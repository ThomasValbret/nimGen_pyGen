"""Verify ENGINE-01 input pins, G5 identities and predecessor publication."""
import hashlib
import json
from pathlib import Path
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args])


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def rows(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def verify_file(entry):
    raw = blob(entry["commit"], entry["path"])
    require((len(raw), digest(raw)) == (entry["bytes"], entry["sha256"]), entry["path"])
    if "copy" in entry:
        require(Path(entry["copy"]).read_bytes() == raw, entry["copy"])
    return raw


def verify_publication(entry):
    receipt = json.loads(verify_file(entry))
    for file in receipt["files"]:
        verify_file(file | {"commit": receipt["commit"], "path": f'{receipt["path"]}/{file["path"]}'})
    return receipt, len(receipt["files"])


def main():
    directory = Path(__file__).resolve().parent
    locked = read(directory / "sources.json")
    contracts = read(directory / "instance_contracts.json")
    root = Path(locked["g5_directory"])
    for ancestor in (locked["integration_base"], locked["g5_publication"], locked["g5"]):
        subprocess.run(["git", "merge-base", "--is-ancestor", ancestor, "HEAD"], check=True)
    for entry in locked["sealed"]:
        require(Path(entry["path"]).read_bytes() == verify_file(entry), entry["path"])
    g5_publication, g5_count = verify_publication(locked["g5_publication_receipt"])
    require(g5_publication["commit"] == locked["g5"], "publication addresses the sealed G5")
    for entry in locked["predecessor"]:
        require(Path(entry["path"]).read_bytes() == verify_file(entry), entry["path"])
    predecessor = Path(locked["predecessor"][0]["path"])
    require(read(predecessor)["status"] == "ACCEPTED_REFERENCE_PROFILE", predecessor)
    subprocess.run(["sha256sum", "--quiet", "-c", str(predecessor.with_name("manifest.sha256"))], check=True)

    input_lock = read(root / "input_lock.json")
    owner_files = 0
    for lot, owned in locked["owner_sources"].items():
        pin = owned["tree"]
        require(pin in input_lock["p05_lot_tree_pins"] and pin["source"] == lot, lot)
        tree = git("rev-parse", f'{pin["commit"]}:{pin["path"]}').decode().strip()
        require(tree == pin["git_tree_oid"], lot)
        for entry in owned["files"]:
            verify_file(entry)
            owner_files += 1
    for entry in locked["reference"]:
        verify_file(entry)

    published = {}
    for task, entries in locked["experiment_receipts"].items():
        receipt, count = verify_publication(entries["publication"])
        verify_file(entries["verification"])
        gate = json.loads(verify_file(entries["gate"]))
        verify_file(entries["handoff"])
        require(receipt["commit"] == entries["gate"]["commit"] and count == entries["payload_files_verified"], task)
        require(gate.get("experiment_execution", gate.get("execution", gate.get("scientific_execution")))
                in {"NOT_RUN", "NOT_STARTED"}, task)
        published[task] = count

    dag = read(root / "implementation_dag.json")
    task = next(item for item in dag["tasks"] if item["id"] == "P11-ENGINE-01")
    require(task == contracts["dag"] and task["requires"] == ["P11-ENGINE-00"], "ENGINE-01 DAG task")
    selected = {row["uid"]: row for row in rows(root / "catalogue_selected.version.jsonl")}
    bindings = {row["uid"]: row for row in rows(root / "authority_contracts.jsonl")}
    ports = rows(root / "ports.jsonl")
    decisions = {row["record_id"]: row for row in rows(root / "decisions.jsonl")}
    protected = rows(root / "protected_individual_baseline.jsonl")
    require(len(protected) == contracts["protected_G5_records"] == 158, "protected records")
    require(task["uids"] == [row["uid"] for row in contracts["contracts"]], "canonical UID sequence")
    for row in contracts["contracts"]:
        uid = row["uid"]
        require(row["label"] == selected[uid]["label"], uid)
        require(row["g5_selection"] == selected[uid]["selection"]["status"], uid)
        require(row["g5_production_owner"] is bindings[uid]["production_owner"] is None, uid)
        require(row["g5_production_status"] == bindings[uid]["production_status"], uid)
        require(row["p05j_bounded_ports"] == bindings[uid]["instance_bindings"], uid)
        require(row["g5_port_ids"] == sorted(port["id"] for port in ports
                if port["definition"].get("uid") == uid), uid)
    for decision in contracts["scoped_decisions"]:
        original = decisions[decision["record_id"]]
        require(decision["disposition"] == original.get("disposition") and
                decision["application"] == original.get("g5_application"), decision["record_id"])
    print(json.dumps({"status": "PASS", "g5_publication_files": g5_count,
                      "protected_G5_records": len(protected), "verified_owner_files": owner_files,
                      "reference_files": len(locked["reference"]), "experiment_publication_files": published,
                      "dag_uids": len(task["uids"]), "g5_linked_ports": sum(len(r["g5_port_ids"])
                          for r in contracts["contracts"]), "scoped_decisions": len(contracts["scoped_decisions"])},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
