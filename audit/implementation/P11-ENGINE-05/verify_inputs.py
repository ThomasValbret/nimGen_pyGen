"""Verify ENGINE-05's sealed inputs, integration ancestry and evidence boundaries."""

from importlib import import_module
import json
from pathlib import Path
import subprocess
import sys

from audit.implementation.capability_ports import discriminators as exp05

previous = import_module("audit.implementation.P11-ENGINE-04.verify_inputs")
G5, IMPLEMENTATION = previous.G5, previous.IMPLEMENTATION
TASK = "P11-ENGINE-05"
HERE = IMPLEMENTATION / TASK
ROOT = Path(__file__).resolve().parents[3]
BASE = "bf52800e044b793b8820c84b20c5a1b0515f381f"
REGISTRATION = "99cfb3bf44241f8bcd6aa746b95e952789f88ea6"
blob, check, git, require, rows, sha = (previous.blob, previous.check, previous.git, previous.require,
                                       previous.rows, previous.sha)


def read(path):
    return (ROOT / path).read_bytes()


def load(path):
    return json.loads(read(path))


def refs(path):
    return {ref: commit for commit, ref in (line.split() for line in read(path).decode().splitlines())}


def verify_publication(head, branch, folder, receipt, *, integrated):
    data = blob(head, folder / receipt)
    publication = blob(head, folder / "publication-verification.json")
    pub = json.loads(publication)
    payload = pub["verified_payload"]
    require(pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT" and pub["branch"] == branch
            and payload == git("rev-parse", head + "^").decode().strip()
            and (pub.get("tree") or pub.get("verified_tree")) == git("rev-parse", payload + "^{tree}").decode().strip(), branch)
    if integrated:
        git("merge-base", "--is-ancestor", head, BASE)
        git("diff", "--exit-code", head, BASE, "--", str(folder))
    counts = {}
    for filename in git("ls-tree", "-r", "--name-only", head, str(folder)).decode().splitlines():
        path = Path(filename)
        if path.parent == folder and path.name.endswith("manifest.sha256"):
            entries = blob(head, path).decode().splitlines()
            for entry in entries:
                digest, target = entry.split(maxsplit=1)
                require(sha(blob(head, Path(target))) == digest, target)
            counts[path.name] = len(entries)
    require("manifest.sha256" in counts, branch)
    return {"branch": branch, "head": head, "payload": payload, "receipt": str(folder / receipt),
            "status": json.loads(data)["status"], "receipt_sha256": sha(data),
            "publication_sha256": sha(publication), "manifest_entries": counts}


def verify():
    reference = refs(HERE / "remote-refs-before.tsv")
    dag = load(G5 / "implementation_dag.json")
    tasks = {item["id"]: item for item in dag["tasks"]}
    task = tasks[TASK]
    require("refs/heads/" + task["git"] not in reference, "target existed at registration")
    require(reference["refs/heads/main"] == dag["base"], "main in G5")
    require(reference["refs/heads/audit/lh-run-P11-v1-2026-12-21"] == previous.G5_RECEIPT, "G5 release")
    git("merge-base", "--is-ancestor", REGISTRATION, "HEAD")
    require(read(HERE / "profiles.json") == blob(REGISTRATION, HERE / "profiles.json"), "registered profiles")
    require(git("rev-parse", REGISTRATION + "^").decode().strip() == BASE, "registration base")
    git("diff", "--exit-code", previous.G5_COMMIT, "--", str(G5))
    git("diff", "--exit-code", previous.G5_RECEIPT, "--", str(previous.RELEASE))

    # ENGINE-04 already checks all 774 locked blobs, both manifests, the 158
    # historical records and the nine transitive predecessor publications.
    old = subprocess.check_output(
        [sys.executable, "-B", "-m", "audit.implementation.P11-ENGINE-04.verify_inputs"], cwd=ROOT,
    )
    require(old == read(IMPLEMENTATION / "P11-ENGINE-04/inputs-verified.json"), "ENGINE-04 source verification")
    upstream = json.loads(old)
    require(len(upstream["predecessors"]) == 9, "ENGINE-04 transitive closure")
    for item in upstream["predecessors"].values():
        git("merge-base", "--is-ancestor", item["head"], BASE)
    direct = {"P11-ENGINE-04": "P11-ENGINE-04", "EXP-05": "capability_ports"}
    require(set(task["requires"]) == direct.keys(), "DAG prerequisites")
    expected = {reference["refs/heads/" + tasks[uid]["git"]] for uid in direct}
    require(expected == set(git("rev-parse", BASE + "^1", BASE + "^2").decode().split()), "integration parents")
    predecessors = {}
    for uid, folder in (direct | {"EXP-07": "resolution"}).items():
        branch = tasks[uid]["git"]
        predecessors[uid] = verify_publication(reference["refs/heads/" + branch], branch, IMPLEMENTATION / folder,
                                               "acceptance_receipt.json", integrated=uid in direct)

    resolution = json.loads(blob(predecessors["EXP-07"]["head"], IMPLEMENTATION / "resolution/acceptance_receipt.json"))
    require(resolution["target_operational_disposition"] == "KEEP_DETAIL_DEFER_COMPACT"
            and resolution["target_trials"] == 0, "resolution precedent")
    exp = load(IMPLEMENTATION / "capability_ports/handoff.json")
    require(exp["dag_consumers"] == [TASK] and exp["status"] == "KEEP_UNPROVEN_ARC_DOCUMENTARY"
            and exp["binding"] is None and exp["edge_role"] is None, "EXP-05 documentary edge")
    engine = load(IMPLEMENTATION / "P11-ENGINE-04/junctions.json")
    require(engine["consumers"] == [TASK], "ENGINE-04 relay")
    require(read(Path("worldfit/institutional_services.py")) ==
            blob(predecessors["P11-ENGINE-04"]["head"], Path("worldfit/institutional_services.py")),
            "delivered institutional services interface")

    definitions = {row["uid"]: row for row in rows(G5 / "catalogue_selected.version.jsonl")
                   if row["uid"] in task["uids"]}
    require(definitions.keys() == set(task["uids"]) == set(load(HERE / "profiles.json")["g5_uids"].values()),
            "G5 identity list")
    port_rows = [row for row in rows(G5 / "ports.jsonl") if row["definition"].get("uid") in definitions]
    decisions = {row["record_id"]: row for row in rows(G5 / "decisions.jsonl")}
    scoped = {key for definition in definitions.values() for key in definition["decisions_applied_in_scope"]}
    require(scoped <= decisions.keys() and decisions["P10/v1:G4-D02"]["disposition"] == "RATIFIED_SCOPED"
            and decisions["P10/v1:G4-D05"]["disposition"] == "RATIFIED_SCOPED", "catalogued decisions")
    lock = load(G5 / "input_lock.json")
    commit, prefix = lock["pins"]["p09"]
    horizon = next(entry for entry in lock["files"]
                   if entry["commit"] == commit and entry["path"] == prefix + "evidence/raw/horizons.json")
    horizon_data = blob(commit, Path(horizon["path"]))
    check(horizon_data, horizon)
    p03 = json.loads(horizon_data)
    require([run["years"] for run in p03["runs"]] == [100, 200]
            and p03["common_prefix_events"] == [p03["runs"][0]["events"]] * 2, "P03/G3 horizon criterion")
    commit, prefix = lock["pins"]["p05j"]
    for file in ("e", "h"):
        require(read(Path(f"worldfit/_p05j_{file}.py")) == blob(commit, Path(prefix + f"data/reference/{file}.py")),
                f"P05-J {file.upper()} operator")
    for name in ("p06_parent_spec", "p06_complement_spec", "p06_parent_corpus", "p06_trajectories"):
        exp05.verify_blob(exp05.PINS[name])
    return {"task": task, "g5": previous.G5_COMMIT, "g5_publication": previous.G5_RECEIPT,
            "consumers": [edge["to"] for edge in dag["hard_precedence"] if edge["from"] == TASK],
            "integration_base": BASE, "registration_commit": REGISTRATION,
            "locked_files_verified": upstream["locked_inputs_verified"],
            "sealed_files_verified": upstream["sealed_files_verified"],
            "protected_records_verified": upstream["protected_records_verified"],
            "predecessors": predecessors, "transitive_predecessors": upstream["predecessors"],
            "active_changes_to_g5": 0, "resolution": resolution["target_operational_disposition"],
            "definitions": {key: {"label": value["definition"]["label"], "selection": value["selection"]["code"],
                                  "ports": {row["id"]: row["instance_binding"] for row in port_rows
                                            if row["definition"]["uid"] == key},
                                  "decisions": value["decisions_applied_in_scope"]}
                            for key, value in definitions.items()},
            "exp05_relay": exp, "p03_g3": horizon | {"common_prefix_events": p03["common_prefix_events"]}}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True, ensure_ascii=False))
