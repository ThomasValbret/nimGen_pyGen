"""Contrôle des sources et projection du périmètre P05-X à partir des UID exacts."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

BASE = "9307df90f0258ccb39aae0e8c9f38f76b7b0dd29"
G2 = "94fd654febe73f0c54c094fbd17e37aec80f8662"
G2_RECOVERY = "5a8e38a785671aabd915be4a15ca24a38d850f3c"
G1R = "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa"
P04v1 = "2e7a104349191e543ad5aaa5e89c81e4b0774319"
P04v2 = "9fb1c032d4410293086d6b88a503efb9ea2cad97"
P04_NEW = "a22de0eb6690e049ff467db19ffaed181b50a38c"
P04X = "d3c89f733f34b146bc9c8cc07e311892833206f0"
P04X_NEW = "863ec1b56637db68c6e3e6758bcc4c2c2b74df61"
ORCH = "ba70ba3ffc697fbdaaebcec69f54d598b99a8665"
LAUNCHER = "5da4f35eb87cd9b96a2a8b29f97def93e92b687c"
TRANSFER = "993c6492f0ab64ec49436b9f5926b1f1db3db879"
G2_PATH = "audit/P02/v2"
G1R_PATH = "audit/P03_reconciliation/v1"
P04_PATH = "audit/P04"
P04X_PATH = "audit/P04x"
TRANSFER_JOB = "P05-X-passions-criminalites-tabous-et-chatiments"
TRANSFER_PATH = f"audit/transfer/{TRANSFER_JOB}/{TRANSFER_JOB}-v1-2026-12-17"
P04X_ZIP = "Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip"
P04X_HASH = "6690eb4e81c3b85cfbb9e4fb3de36df2068aa488e2b069fe95cac897462d60f6"

SPECS = {
    BASE: ["worldfit/", "data/catalogue/", "data/game/", "data/tobacco/path_edwards2020_table3_cigarette_relapse.csv",
           "data/tobacco/manifest_evidence.json", "data/SOURCES.md", "data/evidence_bindings.json",
           "recipes/empirical/", "tests/", "results/theft/", "results/social/release/verification.json",
           "pyproject.toml", "docs/causalite_sociale.md"],
    G2: [f"{G2_PATH}/{name}" for name in (
        "candidate_items.jsonl", "crosswalk.csv", "item_contracts/", "M40_port_spec.json",
        "mechanism_contracts_candidates.jsonl", "functional_hierarchy.json", "historical_schema_fields.json",
        "producer_role_rules.json", "historical_producer_routes.jsonl", "specialized_mechanism_review.jsonl",
        "dependency_edges.csv", "scc_plan.json", "gaps.csv", "gate_receipt.json",
        "source_manifest.json", "review_receipt.json")],
    G2_RECOVERY: [f"{G2_PATH}/recovery/2026-12-18/gate_receipt.json"],
    G1R: [f"{G1R_PATH}/{name}" for name in (
        "G1R/", "decision_register.jsonl", "contracts/", "mechanism_scheduler_matrix.jsonl",
        "temporal_overlay.jsonl", "adapter_worklist.jsonl", "P04_port_diff.jsonl", "handoff/",
        "gate_receipt.json", "manifest.json")],
    P04v1: [f"{P04_PATH}/{name}" for name in (
        "representation_profiles.json", "representation_routes.jsonl", "historical_family_routes.jsonl",
        "boundary_routes.jsonl", "routing_receipt.json", "reported_results_receipt.json")],
    P04v2: [f"{P04_PATH}/v2/{name}" for name in (
        "analysis_pass1.md", "research_P04.md", "representation_contracts.jsonl", "boundary_ports.json",
        "initial_world_schema.json", "data_inventory.csv", "refine_tests.json", "benchmark_P04.csv",
        "decision_P04.md", "handoff.json", "manifest.json", "gate_receipt.json", "scripts/", "evidence/",
        "recovery/local_2026-12-16/")],
    P04_NEW: [f"{P04_PATH}/v2/publication_2026-12-18/", f"{P04_PATH}/v2/completion_2026-12-17/",
              f"{P04_PATH}/v2/gate_receipt.json"],
    P04X: [f"{P04X_PATH}/README.md", f"{P04X_PATH}/delivery_receipt.json"],
    P04X_NEW: [f"{P04X_PATH}/{name}" for name in (
        "provenance_2026-12-18/README.md", "verification_2026-12-18/", "gate_receipt.json",
        "reconstruction_G1R_2026-12-15/representation_contracts.jsonl",
        "reconstruction_G1R_2026-12-15/boundary_ports.json", "archives/" + P04X_ZIP)],
    "863bf786976ecef813c54020dc92df74aff0a341": [
        "audit/evidence/lh-run-P05-B-v1-actualisation-20261218/gate_receipt.json",
        "audit/evidence/lh-run-P05-B-v1-actualisation-20261218/handoff.json"],
    "850143a1a38ce4acaa528bff7e1c0add000d6ff0": ["audit/P05-C/v1/handoff.json"],
    "dd7a797424ef811451219a5c419b15bd8b7ca685": [
        "audit/P05-C/v1/recovery/2026-12-17/gate_receipt.json",
        "audit/transfer/P05-C/P05-C-v1-2026-12-17/P05C/handoff.json"],
    "581bd2ed2cb22ae321a51f27fda6fc123234a65b": [
        "audit/P05/P05-D/v1/recovery/2026-12-18/gate_receipt.json"],
    "8ad791e28dfc2532237c088ec631b90ae9491958": ["audit/P05/P05-F/v1/handoff.json"],
    "642da461572f7628398c925a966db5f451339efe": ["audit/P05/P05-G/v1/gate_receipt.json"],
    ORCH: ["audit/orchestrator/lh.py", "audit/orchestrator/core.py", "audit/orchestrator/transfer.py",
           "audit/orchestrator/delivery.py", "audit/orchestrator/README.md"],
    LAUNCHER: ["audit/launcher/v2/README.md", "audit/launcher/v2/launch_catalog.json"],
}
MECHS = {
    "M10": "d435977a55df01eb", "M11": "d435967a55df0038", "M12": "d435997a55df0551",
    "M13": "d435987a55df039e", "M14": "d4359b7a55df08b7", "M18": "d4358f7a55def453",
    "M19": "d4358e7a55def2a0", "M22": "d42b877a55d69236", "M26": "d42b8b7a55d69902",
    "M30": "d42e8b7a55d8ced9", "M33": "d42e887a55d8c9c0", "M34": "d42e8f7a55d8d5a5",
    "M38": "d42e937a55d8dc71",
}
GROUPS = {
    "OWNED": "1cecf1e9a4302b11",
    "SHARED_PORT": """5dac14da5b3426d2 f270d8c30422eb47 3fc4c3fa1b91de28 62bda8e283b2d2d3
        a94ad1735174b7c8 ff71acba8c06a85c 5852ed78de58093a 02c383b375be6d3f
        af7f0ad9872919ae 82ebeee0068e4859 f594b2ac0c3c38c8 2f8aba856cb1e7a0
        8a23ef7ca692f234 3e4c8ca9c5538d55""",
    "KEEP": "1ec40e040c798896 b2a5fa4779f8289f cab3c559380fb08e a32bf249c7b75542 fc8f33bf67ac3feb",
    "CONTEXT": "aad1dc5d1585cdeb 9c396be328ee701a a40af20480fa6b88",
    "OPEN": """3f39616a4b90fca7 08a96af393fe8de0 2453c60ca227457f 2457450ca22a5323 2457530ca22a6aed
        59b42e09ad9c72eb 62d7df09b2ec2994 ad13920486333d96 b99dd2b106b4c6b0 b9a155b106b7db20
        bd6463048f280639 da5fe4572bd83e43 e7fddf4e15cb889d 6ecc4275ee9b8421 80df5d0963a414d5""",
    "OUT_OF_SCOPE": "97cbcb9da5b5de14 d33546cc2b1b4e5d",
}


def git(*args):
    return subprocess.check_output(["git", *args])


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(out, name, obj):
    (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_lines(out, name, rows):
    (out / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def lines(commit, path):
    return [json.loads(row) for row in blob(commit, path).splitlines() if row.strip()]


def read_json(commit, path):
    return json.loads(blob(commit, path))


def table(out, name, columns, rows):
    with (out / name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def inventory():
    manifest = []
    missing = []
    for commit, specs in SPECS.items():
        listing = git("ls-tree", "-r", "-z", commit, "--", *specs).split(b"\0")
        found = set()
        for row in filter(None, listing):
            meta, fileref = row.decode().split("\t", 1)
            _, kind, oid = meta.split()
            if kind != "blob":
                raise ValueError(fileref)
            data = git("cat-file", "blob", oid)
            manifest.append({"commit": commit, "path": fileref, "git_blob_sha": oid, "sha256": sha(data),
                             "bytes": len(data), "role": "pinned_input"})
            found.add(fileref)
        missing.extend({"commit": commit, "path": spec} for spec in specs
                       if not any(path == spec or spec.endswith("/") and path.startswith(spec) for path in found))
    return manifest, missing


def check_transfer(out):
    manifest_path = f"{TRANSFER_PATH}/LH_{TRANSFER_JOB}_input_manifest_v1.json"
    manifest_blob = blob(TRANSFER, manifest_path)
    manifest = json.loads(manifest_blob)
    lock_path = f"{TRANSFER_PATH}/{manifest['lock']}"
    lock = blob(TRANSFER, lock_path)
    checks = []
    for row in manifest["attachments"]:
        data = blob(TRANSFER, row["git_transfer_path"])
        object_id = git("rev-parse", f"{TRANSFER}:{row['git_transfer_path']}").decode().strip()
        verified = len(data) == row["size_bytes"] and sha(data) == row["sha256"]
        if "git_blob_sha" in row:
            verified = verified and row["git_blob_sha"] == object_id
        checks.append({"path": row["git_transfer_path"], "sha256": sha(data), "bytes": len(data),
                       "git_blob_sha": object_id, "checks_pass": verified})
    tree_count = len(git("ls-tree", "-r", "--name-only", TRANSFER, "--", TRANSFER_PATH).splitlines())
    write_json(out, "transfer_integrity.json", {"commit": TRANSFER, "manifest": manifest_path,
               "manifest_sha256": sha(manifest_blob), "lock_sha256": sha(lock),
               "lock_matches": sha(lock) == manifest["lock_sha256"], "tree_count": tree_count,
               "verified": sum(row["checks_pass"] for row in checks), "attachments": checks,
               "scope": "Contrôle des octets Git au Prompt 3. L'attestation de la session native de Prompt 2 demeure INPUTS_UNVERIFIED."})


def scope(out):
    uids = {"p02:" + suffix: group for group, values in GROUPS.items() for suffix in values.split()}
    mechanisms = {name: "p02:" + suffix for name, suffix in MECHS.items()}
    roles = {**uids, **dict.fromkeys(mechanisms.values(), "SHARED_PORT")}
    candidates = lines(G2, f"{G2_PATH}/candidate_items.jsonl")
    items = {row["uid"]: row for row in candidates}
    selected = {uid: items[uid] for uid in roles}
    contracts = {}
    paths = git("ls-tree", "-r", "--name-only", G2, "--", f"{G2_PATH}/item_contracts/").decode().splitlines()
    for path in paths:
        if path.endswith(".jsonl"):
            contracts.update({row["uid"]: (row, path) for row in lines(G2, path) if row["uid"] in selected})
    ports = read_json(G2, f"{G2_PATH}/M40_port_spec.json")["contracts"]
    by_schema = {row["label"]: row["uid"] for row in candidates
                 if row["kind"] in {"schema_variable", "extension_candidate"}}
    bindings = []
    for port in ports:
        if port["id"] not in mechanisms:
            continue
        for direction in ("read", "write", "projection", "review_write", "review_projection"):
            for name in port[f"{direction}_schema_ids" if not direction.startswith("review") else f"{direction}_ids"]:
                bindings.append({"mechanism": port["id"], "mechanism_uid": mechanisms[port["id"]],
                                 "direction": direction, "source_schema_id": name, "exact_item_uid": by_schema.get(name),
                                 "scope_relation": roles.get(by_schema.get(name), "boundary"),
                                 "authority_instance": "OPEN", "binding": "DOCUMENTARY_ONLY",
                                 "g2_commit": G2, "path": f"{G2_PATH}/M40_port_spec.json"})
    write_lines(out, "port_bindings.jsonl", bindings)
    routes = {row["uid"]: row for row in lines(P04v1, f"{P04_PATH}/representation_routes.jsonl")}
    overlays = [row for row in lines(G1R, f"{G1R_PATH}/temporal_overlay.jsonl")
                if row["to_uid"] in selected or row["from_uid"] in selected]
    adapters = [row for row in lines(G1R, f"{G1R_PATH}/adapter_worklist.jsonl") if row["target_uid"] in selected]
    write_lines(out, "temporal_overlay_scoped.jsonl", overlays)
    write_lines(out, "adapter_worklist_scoped.jsonl", adapters)
    scc = read_json(G2, f"{G2_PATH}/scc_plan.json")
    closure = {name: [{"index": n, "members_in_scope": sorted(selected.keys() & set(component)),
                       "members_outside": len(set(component) - selected.keys())}
                      for n, component in enumerate(rank["components"]) if selected.keys() & set(component)]
               for name, rank in scc.items() if isinstance(rank, dict) and "components" in rank}
    dependency_path = f"{G2_PATH}/dependency_edges.csv"
    dependency_table = csv.DictReader(io.StringIO(blob(G2, dependency_path).decode()))
    edges = list(dependency_table)
    table(out, "dependencies_scoped.csv", dependency_table.fieldnames,
          [row for row in edges if row["from_uid"] in selected or row["to_uid"] in selected])
    aliases = list(csv.DictReader(io.StringIO(blob(G2, f"{G2_PATH}/crosswalk.csv").decode())))
    write_lines(out, "crosswalk_scoped.jsonl", [row for row in aliases if row["candidate_uid"] in selected])
    records = []
    for uid, item in sorted(selected.items()):
        contract, path = contracts.get(uid, ({}, None))
        port_roles = " ".join(sorted({f"{row['mechanism']}/{row['direction']}" for row in bindings
                                     if row["exact_item_uid"] == uid}))
        records.append({"uid": uid, "label": item["label"], "layer": item["layer"], "kind": item["kind"],
                        "type": item["type"], "scope": roles[uid], "g2_status": item["status"],
                        "authority_candidate": item["authority"], "owner_candidate": contract.get("owner_candidate"),
                        "semantic_ref": item["semantic_ref"], "contract_path": path,
                        "domain": contract.get("domain"), "horizon": contract.get("horizon"),
                        "parents_documented": " ".join(sorted(set(contract.get("parents", [])))),
                        "p04_profile": routes.get(uid, {}).get("profile"), "m40_roles": port_roles,
                        "instance_binding": "OPEN", "selection_final": False})
    table(out, "scope_items.csv", records[0].keys(), records)
    m18_m26 = [row for row in bindings if row["source_schema_id"] == "commun.affaires_en_instance"
               and row["direction"] == "write"]
    write_json(out, "scope.json", {"instructions_version": "0.0.6",
               "lot": "P05-X-passions-criminalite-tabous-et-chatiments",
               "purpose": ["simulation", "jeu"], "G2_commit": G2, "selected_count": len(records),
               "status": "PARTIAL", "scope_counts": dict(sorted((key, sum(r["scope"] == key for r in records))
               for key in GROUPS)), "G2_counts_independent": {"candidates": len(candidates),
               "mechanisms": len(lines(G2, f"{G2_PATH}/mechanism_contracts_candidates.jsonl")),
               "edges": len(edges), "protected_baseline": sum(r["status"] == "R_PROTECTED_BASELINE" for r in candidates)},
               "scc_documentary": closure, "open_overlap_example": m18_m26,
               "selection_rule": "UID repérés dans l'original, puis compléments exacts du contrat M40; parents hors tranche en dépendances plutôt qu'en implémentation."})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    records, missing = inventory()
    archive = blob(P04X_NEW, f"{P04X_PATH}/archives/{P04X_ZIP}")
    with zipfile.ZipFile(io.BytesIO(archive)) as zipped:
        crc = zipped.testzip()
        members = len(zipped.namelist())
    if sha(archive) != P04X_HASH or crc is not None:
        raise ValueError("Échec du contrôle P04x")
    archive_receipt = read_json(P04_NEW, f"{P04_PATH}/v2/publication_2026-12-18/coverage_recheck.json")
    p04_checks = []
    for row in archive_receipt["archives"]:
        if not row.get("path", "").startswith(f"{P04_PATH}/v2/publication_2026-12-18/archives/"):
            continue
        data = blob(P04_NEW, row["path"])
        with zipfile.ZipFile(io.BytesIO(data)) as archive_p04:
            p04_crc = archive_p04.testzip()
        if sha(data) != row["sha256"] or len(data) != row["bytes"] or p04_crc is not None:
            raise ValueError(f"Échec du contrôle P04: {row['path']}")
        p04_checks.append({"path": row["path"], "sha256": sha(data), "crc_ok": True})
    if len(p04_checks) != 2:
        raise ValueError("Deux ZIP de P04 attendus")
    write_json(args.out, "source_manifest.json", {"instructions_version": "0.0.6",
               "git": records, "requested_paths_missing": missing, "p04_archives": p04_checks,
               "p04x_archive": {"sha256": sha(archive), "members": members, "crc_ok": crc is None},
               "qualification": "Empreintes des arbres verrouillés et lecture ciblée. Le contrôle n'atteste pas l'applicabilité métier de tous les éléments."})
    check_transfer(args.out)
    scope(args.out)


if __name__ == "__main__":
    main()
