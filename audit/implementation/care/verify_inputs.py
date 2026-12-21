"""Verify sealed inputs and predecessor receipts from a clone with the pinned Git objects."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
SEALED = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
PUBLICATION = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
PREFLIGHT_RECEIPT = "c893687e8210e1886c5092f0f9552681143dc4b5"
PREDECESSORS = {
    "00": ("247f159925ceb5580f72d96f09c116f49b7ad8a7", "receipt.json"),
    "01": ("6e7de2d4e9dc362142926db4a9a338eafb815977", "receipt.json"),
    "02": ("56495500d10a96e55eb1a3aec86676d25e330a04", "replay_receipt.json"),
}
BASE = PREDECESSORS["02"][0]
RUN = "P05-AD-EXP-02-v1-2026-12-21"
PREFLIGHT_RECEIPT_PATH = f"audit/orchestrator-receipts/{RUN}/publication_receipt.json"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def require(condition, label):
    if not condition:
        raise ValueError(label)


def checked(raw, entry):
    require(len(raw) == entry["bytes"] and sha256(raw).hexdigest() == entry["sha256"], entry["path"])
    return raw


def rows(raw):
    return [json.loads(line) for line in raw.splitlines()]


def care_tasks_ast(source):
    return ast.dump(next(node for node in ast.parse(source).body
                         if isinstance(node, ast.FunctionDef) and node.name == "care_tasks"))


def main():
    git("merge-base", "--is-ancestor", PUBLICATION, BASE)
    git("merge-base", "--is-ancestor", BASE, "HEAD")
    git("diff", "--exit-code", SEALED, "--", str(G5))
    git("diff", "--exit-code", BASE, "--", "audit/implementation/P11-ENGINE-00",
        "audit/implementation/P11-ENGINE-01", "audit/implementation/P11-ENGINE-02",
        "audit/orchestrator-receipts", "worldfit/world_boundary.py", "worldfit/world_ports.py",
        "worldfit/world_circuits.py", "worldfit/_p05j_d.py")

    pub = json.loads(blob(PUBLICATION, "audit/orchestrator-receipts/P11-v1-2026-12-21/publication_receipt.json"))
    require(pub["commit"] == SEALED and pub["path"] == str(G5), "G5 publication target")
    sealed = {entry["path"]: checked((ROOT / G5 / entry["path"]).read_bytes(), entry)
              for entry in pub["files"]}
    manifest = json.loads(sealed["manifest.json"])
    for entry in manifest["files"]:
        checked(sealed[entry["path"]], entry)
    dag = json.loads(sealed["implementation_dag.json"])
    task = next(item for item in dag["tasks"] if item["id"] == "EXP-02")
    require(task["requires"] == ["P11-ENGINE-01", "P11-ENGINE-02"], "DAG requirements")
    need, organ, register = task["uids"]
    ids = set(task["uids"])
    catalogue = {item["uid"]: item for item in rows(sealed["catalogue_selected.version.jsonl"])
                 if item["uid"] in ids}
    require({uid: item["scope"]["authority"] for uid, item in catalogue.items()}
            == {need: "vue", organ: "canonique", register: "canonique"}, "G5 authority kinds")
    require(all(item["scope"]["production_owner"] is None and not item["ports"]["writes_proposed"]
                for item in catalogue.values()), "sealed G5 production status")
    protected = rows(sealed["protected_individual_baseline.jsonl"])
    require(len({item["uid"] for item in protected}) == len(protected) == 158, "protected G5 records")
    require({need, organ} <= {item["uid"] for item in protected}, "protected care anchors")
    ports = {row["id"]: row for row in rows(sealed["ports.jsonl"])}
    care_port_ids = ["p05j:fixture:D.care", "p05j:fixture:A.effect", "P05J:1450"]
    require([ports[key]["instance_binding"] for key in care_port_ids]
            == ["OPEN_PRODUCTION", "OPEN_PRODUCTION", "OPEN"], "sealed G5 port status")
    decision = next(row for row in rows(sealed["decisions.jsonl"]) if row["record_id"] == "P10/v1:G4-D05")
    require(decision["g5_application"] == "APPLY_INHERITED_SCOPE" and decision["status"] == "D", "G4-D05")

    predecessors = {}
    for number, (head, receipt_name) in PREDECESSORS.items():
        name = f"P11-ENGINE-{number}"
        directory = Path("audit/implementation") / name
        git("merge-base", "--is-ancestor", head, BASE)
        receipt = json.loads(blob(head, directory / receipt_name))
        publication = json.loads(blob(head, directory / "publication-verification.json"))
        payload = publication.get("verified_payload", publication.get("verified_commit"))
        require(publication["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT"
                and git("rev-parse", f"{head}^").decode().strip() == payload
                and receipt["status"] == "ACCEPTED_REFERENCE_PROFILE", name)
        checksum_rows = blob(head, directory / "manifest.sha256").decode().splitlines()
        for line in checksum_rows:
            digest, path = line.split(maxsplit=1)
            require(sha256(blob(head, path)).hexdigest() == digest, f"{name} {path}")
        predecessors[name] = {"head": head, "payload": payload, "manifest_entries": len(checksum_rows),
                              "status": receipt["status"]}
    require(blob(BASE, "worldfit/world_circuits.py") and blob(BASE, "worldfit/world_ports.py"), "interfaces")
    engine01 = json.loads(blob(BASE, "audit/implementation/P11-ENGINE-01/instance_contracts.json"))
    care_contract = next(row for row in engine01["contracts"] if row["uid"] == register)
    require(care_contract["status"] == "OPEN_CARE_LOOP", "ENGINE-01 care activation")

    pre_pub = json.loads(blob(PREFLIGHT_RECEIPT, PREFLIGHT_RECEIPT_PATH))
    preflight = {entry["path"]: checked(blob(pre_pub["commit"], f"{pre_pub['path']}/{entry['path']}"), entry)
                 for entry in pre_pub["files"]}
    pre_verification = json.loads(blob(PREFLIGHT_RECEIPT, Path(PREFLIGHT_RECEIPT_PATH).with_name(
        "verification_receipt.json")))
    require(pre_verification["status"] == "VERIFIED_INDEPENDENT_GITHUB_CHECKOUT"
            and pre_verification["publication_commit"] == pre_pub["commit"], "preflight publication")
    pre_decision = json.loads(preflight["decision.json"])
    require(pre_decision["disposition"] == "MAINTAIN_OPEN" and pre_decision["uids"] == task["uids"],
            "preflight scope")
    lock = json.loads(preflight["input_lock.json"])["references"]
    sources = {key: checked(blob(entry["commit"], entry["path"]), entry) for key, entry in lock.items()}
    g5_lock = {entry["path"]: entry for entry in json.loads(sealed["input_lock.json"])["files"]}
    for key in ("p05j_open_ports", "p09_care_raw", "a_registry", "d_registry"):
        entry = g5_lock[lock[key]["path"]]
        require(entry["commit"] == lock[key]["commit"], key)
        checked(sources[key], entry)
    for entry in task["evidence"]:
        if isinstance(entry, dict):
            checked(blob(entry["commit"], entry["path"]), entry)
    open_port = next(row for row in rows(sources["p05j_open_ports"]) if row.get("id") == "P05-J-OPEN-CARE-RETURN")
    require(open_port["uid"] == organ and ports["P05J:1450"]["definition"] == open_port, "P05-J care return")
    require(care_tasks_ast(sources["d_care_tasks"]) == care_tasks_ast(blob(BASE, "worldfit/_p05j_d.py")),
            "reference task recipe implementation")
    history = json.loads(sources["p09_care_raw"])
    require(sources["p09_care_raw"] == preflight["evidence/p09_care_historical_raw.json"], "historical raw")

    print(json.dumps({
        "base": BASE, "dag_task": task, "protected_records": len(protected), "predecessors": predecessors,
        "g5": {"commit": SEALED, "publication": PUBLICATION, "verified_files": len(sealed),
               "required_inputs": {name: sha256(sealed[name]).hexdigest() for name in (
                   "input_lock.json", "catalogue_selected.version.jsonl", "ports.jsonl", "decisions.jsonl",
                   "manifest.json")},
               "decision": decision["record_id"], "ports": care_port_ids},
        "preflight": {"commit": pre_pub["commit"], "publication": PREFLIGHT_RECEIPT,
                      "verified_files": len(preflight), "verified_locked_sources": len(sources)},
        "open_port": open_port,
        "historical_p09": [{"variant": row["variant"], "effect_parents": row["effect_parents"],
                            "slot": row["proposal"]["assigned"][0],
                            "independent_demand": row["retained_unrelated_need"]}
                           for row in history["new_window"]],
    }, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
