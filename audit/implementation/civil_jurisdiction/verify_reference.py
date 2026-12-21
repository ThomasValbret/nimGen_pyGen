"""Verify the inputs of META-02 against the sealed inventories and Git pins."""

import ast
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from worldfit.civil_jurisdiction import PORT_UID, PROFILE

ROOT = Path(__file__).resolve().parents[3]
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
SEALED = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
PUBLICATION = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
ENGINE = "247f159925ceb5580f72d96f09c116f49b7ad8a7"
ENGINE_PATH = Path("audit/implementation/P11-ENGINE-00")
G5_RECEIPT = Path("audit/orchestrator-receipts/P11-v1-2026-12-21/publication_receipt.json")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def show(commit, path):
    return git("show", f"{commit}:{path}")


def digest(raw):
    return sha256(raw).hexdigest()


def verify_entry(raw, entry):
    require(len(raw) == entry["bytes"] and digest(raw) == entry["sha256"], entry["path"])
    return raw


def rows(raw):
    return map(json.loads, raw.splitlines())


def verify_reference():
    git("merge-base", "--is-ancestor", SEALED, PUBLICATION)
    git("merge-base", "--is-ancestor", PUBLICATION, ENGINE)
    git("merge-base", "--is-ancestor", ENGINE, "HEAD")
    publication_raw = show(PUBLICATION, G5_RECEIPT)
    publication = json.loads(publication_raw)
    require((publication["commit"], publication["path"]) == (SEALED, str(G5)), "G5 publication mismatch")
    inventory = {row["path"]: row for row in publication["files"]}
    manifest_raw = (ROOT / G5 / "manifest.json").read_bytes()
    require(manifest_raw == show(SEALED, G5 / "manifest.json"), "G5 manifest changed")
    verify_entry(manifest_raw, inventory["manifest.json"])
    manifest = {row["path"]: row for row in json.loads(manifest_raw)["files"]}
    sealed = {"manifest.json": digest(manifest_raw)}

    def read_sealed(name):
        raw = (ROOT / G5 / name).read_bytes()
        require(raw == show(SEALED, G5 / name), f"G5 source changed: {name}")
        verify_entry(verify_entry(raw, manifest[name]), inventory[name])
        sealed[name] = digest(raw)
        return raw

    lock = json.loads(read_sealed("input_lock.json"))
    dag = json.loads(read_sealed("implementation_dag.json"))
    task = next(row for row in dag["tasks"] if row["id"] == "META-02")
    require(task["uids"] == [PORT_UID] and task["requires"] == ["P11-ENGINE-00"], "DAG identity")
    require(task["git"] == "audit/lh-impl-P11-META-02-v1", "DAG branch")
    require(all((ROOT / path).is_file() for path in task["files"]), "DAG deliverables missing")
    edges = dag["hard_precedence"]
    require([edge["from"] for edge in edges if edge["to"] == task["id"]] == task["requires"], "DAG predecessor")
    consumers = [edge["to"] for edge in edges if edge["from"] == task["id"]]
    require(consumers == ["EXP-03"], "DAG consumer")

    catalogue = {item["uid"]: item for item in rows(read_sealed("catalogue_selected.version.jsonl"))}
    item = catalogue[PORT_UID]
    scope = item["scope"]
    overlay = scope["g5_overlay"]
    require(item["type"] == "relation_or_record" and item["domain"]["shape"] == "relation_record", "relation type")
    require(scope["production_owner"] is None and item["ports"]["binding"] == "OPEN_PRODUCTION_INSTANCE",
            "G5 production status")
    require(overlay["id"] == task["id"] and overlay["activation_block"] ==
            "PENDING_EFFECTIVE_JURISDICTION_OR_MANDATE_PROOF", "activation overlay")
    protected = {row["uid"] for row in rows(read_sealed("protected_individual_baseline.jsonl"))}
    require(len(protected) == 158 and protected <= catalogue.keys(), "protected catalogue mismatch")
    port_ids = {"P05J:569", "P05J:1033", "p05j:fixture:G.right", "p05j:fixture:G.process"}
    ports = {row["id"]: row for row in rows(read_sealed("ports.jsonl")) if row["id"] in port_ids}
    require(ports.keys() == port_ids, "G5 ports missing")
    require(all(ports[uid]["definition"]["uid"] == PORT_UID and ports[uid]["instance_binding"] == "OPEN"
                for uid in ("P05J:569", "P05J:1033")), "META-02 ports")
    require(all(ports[uid]["qualification"] == "FIXTURE_ONLY" for uid in port_ids if uid.startswith("p05j:")),
            "G fixture scope")
    refs = item["decisions_applied_in_scope"]
    decisions = {row["record_id"]: row for row in rows(read_sealed("decisions.jsonl")) if row["record_id"] in refs}
    require(decisions.keys() == set(refs) and "P10/v1:G4-D05" in refs and all(
        row["g5_application"] == "APPLY_INHERITED_SCOPE" for row in decisions.values()), "scoped decisions missing")

    by_pin = {(row["commit"], row["path"]): row for row in lock["files"]}
    source_entries = []

    def source(commit, path):
        entry = by_pin[commit, path]
        raw = verify_entry(show(commit, path), entry)
        source_entries.append(entry)
        return raw

    g2, g2_dir = lock["pins"]["g2"]
    p05j, j_dir = lock["pins"]["p05j"]
    p09, p09_dir = lock["pins"]["p09"]
    for evidence in task["evidence"]:
        if isinstance(evidence, dict):
            verify_entry(show(evidence["commit"], evidence["path"]), evidence)
    historical = next(row for row in rows(source(g2, g2_dir + "item_contracts/village_ilot.jsonl"))
                      if row["uid"] == PORT_UID)
    require(historical["original_domain"] == item["domain"]["source_domain"] and
            historical["owner_candidate"] == scope["carrier_candidate"], "G2 domain or owner candidate")
    m40 = json.loads(source(g2, g2_dir + "M40_port_spec.json"))
    m18 = next(row for row in m40["contracts"] if row["id"] == "M18")
    delta = json.loads(source(p05j, j_dir + "g2_delta_index.json"))
    require(delta["upstream_modified"] is False and any(row["uid"] == PORT_UID for row in delta["overlay"]),
            "P05-J candidate overlay missing")
    g4 = overlay["source"]
    g4_row = next(row for row in csv.reader(source(g4["commit"], g4["path"]).decode().splitlines())
                  if row[0] == task["id"])
    require(task["runtime_premises"] in g4_row, "G4 production premise mismatch")
    xp = source(p05j, j_dir + "data/reference/xp.py")
    require(b'"X-A01"' in xp, "P05-X predecessor witness missing")
    p09_civil = json.loads(source(p09, p09_dir + "evidence/raw/civil.json"))
    require(p09_civil["p07_revoked"]["effect"] is None and p09_civil["p07_allowed"]["effect"] is not None,
            "P09 scoped contrast mismatch")

    historical_g = source(p05j, j_dir + "data/reference/g.py")
    upstream = {n.name: n for n in ast.parse(historical_g).body if isinstance(n, ast.FunctionDef)}
    adapter = (ROOT / "worldfit/_p05g_jurisdiction.py").read_bytes()
    names = {"require", "tick", "active", "mandate_valid", "competence", "rights_at", "revoke"}
    local = {n.name: n for n in ast.parse(adapter).body if isinstance(n, ast.FunctionDef)}
    require(local.keys() == names and all(ast.dump(local[name]) == ast.dump(upstream[name]) for name in names),
            "P05-G extracted predicate differs")

    paths = [ENGINE_PATH / name for name in ("receipt.json", "publication-verification.json", "manifest.sha256")]
    paths += [Path("worldfit/world_boundary.py"), Path("worldfit/_p08_store.py")]
    engine = {}
    for path in paths:
        raw = (ROOT / path).read_bytes()
        require(raw == show(ENGINE, path), f"ENGINE-00 file changed: {path}")
        engine[str(path)] = digest(raw)
    require(json.loads((ROOT / paths[0]).read_bytes())["status"] == "ACCEPTED_REFERENCE_PROFILE" and
            json.loads((ROOT / paths[1]).read_bytes())["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT",
            "ENGINE-00 receipts")
    for line in (ROOT / paths[2]).read_text().splitlines():
        checksum, path = line.split(maxsplit=1)
        require(digest((ROOT / path).read_bytes()) == checksum, f"ENGINE-00 manifest: {path}")
    return {"task": task, "reference_profile": PROFILE, "sealed_g5": SEALED, "sealed_inputs": sealed,
            "publication_commit": PUBLICATION, "publication_receipt_sha256": digest(publication_raw),
            "engine_00": ENGINE, "engine_00_files": engine, "protected_records": len(protected),
            "source_entries": source_entries, "scoped_decisions": refs, "g5_ports": ports,
            "m18_discriminator": m18["test"], "g5_production_binding": item["ports"]["binding"],
            "g5_production_owner": scope["production_owner"], "dag_consumers": consumers,
            "p05g_ast_identical": sorted(names)}


if __name__ == "__main__":
    print(json.dumps(verify_reference(), ensure_ascii=False, indent=2, sort_keys=True))
