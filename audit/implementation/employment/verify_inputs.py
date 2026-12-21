"""Verify the sealed EXP-01 inputs and their scoped claims from the repo root."""

import json
from pathlib import Path
from runpy import run_path
import subprocess


def manifest_matches(publication, entries):
    listed = {row["path"]: (row["bytes"], row["sha256"]) for row in publication["files"]
              if row["path"] != "manifest.json"}
    return (len(entries) == publication["verified"] == len(listed)
            and listed == {row["path"]: (row["bytes"], row["sha256"]) for row in entries})


def main():
    directory = Path(__file__).resolve().parent
    helpers = run_path("audit/implementation/P11-ENGINE-01/verify_inputs.py")
    git, require, read, rows = (helpers[key] for key in ("git", "require", "read", "rows"))
    blob, digest = helpers["blob"], helpers["digest"]
    verify_file, verify_publication = helpers["verify_file"], helpers["verify_publication"]
    contract = read(directory / "contracts.json")
    g5 = contract["g5"]
    root = Path(g5["path"])

    git("merge-base", "--is-ancestor", contract["integration_base"], "HEAD")
    git("diff", "--exit-code", g5["commit"], "HEAD", "--", g5["path"])
    publication, g5_count = verify_publication(g5["publication"])
    require(publication["commit"] == g5["commit"] and g5_count == publication["verified"] + 1
            and manifest_matches(publication, read(root / "manifest.json")["files"]), "G5 publication")
    git("diff", "--exit-code", g5["publication"]["commit"], "HEAD", "--",
        str(Path(g5["publication"]["path"]).parent))
    for entry in g5["inputs"]:
        require(verify_file(entry) == Path(entry["path"]).read_bytes(), entry["path"])

    predecessors = {}
    for engine in contract["predecessors"]:
        git("merge-base", "--is-ancestor", engine["payload"], engine["head"])
        git("merge-base", "--is-ancestor", engine["head"], "HEAD")
        git("diff", "--exit-code", engine["head"], "HEAD", "--", engine["path"])
        receipt, verification = (json.loads(verify_file(entry)) for entry in engine["receipts"])
        require(receipt["status"] == "ACCEPTED_REFERENCE_PROFILE"
                and verification["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT"
                and verification[engine["payload_field"]] == engine["payload"]
                and verification["branch"] == engine["branch"], engine["task"])
        subprocess.run(["sha256sum", "--quiet", "-c", f'{engine["path"]}/manifest.sha256'], check=True)
        predecessors[engine["task"]] = engine["head"]

    history = contract["historical_preflight"]
    preflight, preflight_count = verify_publication(history["publication"])
    remote = json.loads(verify_file(history["verification"]))
    manifest = blob(preflight["commit"], f'{preflight["path"]}/manifest.json')
    require(preflight["commit"] == remote["payload"] and remote["experiment_execution"] == history["execution"]
            and preflight_count == remote["remote_files"] == remote["manifest_entries"] + 1
            and manifest_matches(preflight, json.loads(manifest)["files"])
            and digest(manifest) == remote["manifest_sha256"], "P07 EXP-01 preflight")
    git("merge-base", "--is-ancestor", preflight["commit"], history["head"])
    verify_file(contract["historical_guard"])

    dag = read(root / "implementation_dag.json")
    task = next(item for item in dag["tasks"] if item["id"] == "EXP-01")
    require(task == contract["dag"] and task["git"] == contract["branch"], "DAG scope and destination")
    require(task["requires"] == ["P11-ENGINE-01"] and
            predecessors["P11-ENGINE-01"] == contract["integration_base"], "DAG integration base")
    require([anchor["uid"] for anchor in contract["anchors"]] == task["uids"], "DAG UIDs")
    protected = rows(root / "protected_individual_baseline.jsonl")
    catalogue = {item["uid"]: item for item in rows(root / "catalogue_selected.version.jsonl")}
    ports = rows(root / "ports.jsonl")
    require(len(protected) == g5["protected_records"] == 158, "G5 protected records")
    for anchor in contract["anchors"]:
        uid = anchor["uid"]
        item = catalogue[uid]
        links = [port for port in ports if port["definition"].get("uid") == uid]
        require(anchor["label"] == item["label"] and anchor["source_identity"] == item["source_identity"]
                and anchor["selection"] == item["selection"]["code"]
                and anchor["binding"] == item["ports"]["binding"]
                and anchor["port_ids"] == sorted(port["id"] for port in links)
                and all(port["production_commit"] is None for port in links), uid)

    fixture = contract["fixture_action"]
    require(fixture in rows(root / "fixture_actions.jsonl") and fixture["production_binding"] == "OPEN"
            and fixture["record"]["g2_action_uid"] is None, "P07 fixture versus instance action")
    decision = contract["ratification"]
    sealed = next(row for row in rows(root / "decisions.jsonl") if row["record_id"] == decision["record_id"])
    require(decision["disposition"] == sealed["disposition"] and decision["application"] == sealed["g5_application"]
            and decision["proof"] == sealed["proof"], "G4-D04 scoped ratification")
    lock = read(root / "input_lock.json")
    task_evidence = [item for item in task["evidence"] if isinstance(item, dict)]
    for entry in task_evidence:
        require(entry in lock["files"], entry["path"])
    for entry in task_evidence + decision["proof"]:
        verify_file(entry)

    current = [item for item in rows(directory / "witnesses.jsonl") if item["case"] == "contested_vacancy"]
    legacy = rows(directory / "legacy-witnesses.jsonl")
    expected_axes = {(False, False), (False, True), (True, False), (True, True)}
    for group in (current, legacy):
        require(len(group) == 4 and {(x["reversed_order"], x["renamed"]) for x in group} == expected_axes,
                "independent permutation and renaming axes")
    for old in legacy:
        new = next(item for item in current if item["inputs"] == old["inputs"])
        require(old["before_sha256"] == new["before"]["sha256"] and new["before"] == new["after"]
                and old["after_sha256"] != old["before_sha256"], "legacy and current fixture comparison")
    require(len({x["employment"][0]["employee"] for x in legacy}) == 2, "legacy winner changes")

    print(json.dumps({"status": "PASS", "g5_publication_files": g5_count, "protected_records": len(protected),
                      "verified_predecessors": predecessors, "p07_preflight_files": preflight_count,
                      "dag_evidence_pins": len(task_evidence), "g4_proof_pins": len(decision["proof"]),
                      "anchors": task["uids"], "fixture_action_uid": fixture["uid"],
                      "legacy_and_guard_pairs": len(legacy)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
