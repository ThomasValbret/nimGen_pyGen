"""Verrouiller les pièces Git et contrôler l'existence des références P07."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess


WORLDFIT = "9307df90f0258ccb39aae0e8c9f38f76b7b0dd29"
G2 = "94fd654febe73f0c54c094fbd17e37aec80f8662"
P02_RECOVERY = "5a8e38a785671aabd915be4a15ca24a38d850f3c"
G1R = "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa"
P04_RECOVERY = "9fb1c032d4410293086d6b88a503efb9ea2cad97"
P04 = "11a878030fc014c88da94111d4274db0ded78acf"
P04_ARCHIVES = "c3f43cfdfd2dd89fd1ec4604e12b6f1a4b9fcd7e"
P04X = "432b6629727075314d3c171910e23dd19ebcdd40"
P05J = "45e3160ad9150a6cc13e38a496fcdda0c208414d"
P06 = "67754e5ec315bcc160043956ded2169b82761628"
P06_RECEIPT = "167e68e0bdd8010a79fa369b00226672bfc29aff"
LAUNCHER = "5da4f35eb87cd9b96a2a8b29f97def93e92b687c"
ORCH = "7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab"
ORCH_BASE = "ba70ba3ffc697fbdaaebcec69f54d598b99a8665"

G2_DIR = "audit/P02/v2/"
G1R_DIR = "audit/P03_reconciliation/v1/"
P04_DIR = "audit/P04/v2/"
P05J_DIR = "audit/evidence/lh-run-P05-J-integration-v1-2026-12-18/"
P06_DIR = "audit/evidence/lh-run-P06-v1-2026-12-18-production/"
P05J_RECEIPT = "audit/orchestrator-receipts/P05-J-integration-v1-2026-12-18/publication_receipt.json"
P06_RECEIPT_FILE = "audit/evidence/lh-run-P06-v1-2026-12-18-production-publication/publication_receipt.json"

SOURCES = {
    "worldfit": (WORLDFIT, "", ("worldfit/", "data/catalogue/", "data/game/", "data/SOURCES.md",
                "data/evidence_bindings.json", "recipes/empirical/", "tests/", "results/",
                "pyproject.toml", "docs/causalite_sociale.md")),
    "G2_v2": (G2, G2_DIR, ("candidate_items.jsonl", "crosswalk.csv", "item_contracts/", "M40_port_spec.json",
               "mechanism_contracts_candidates.jsonl", "functional_hierarchy.json", "historical_schema_fields.json",
               "producer_role_rules.json", "historical_producer_routes.jsonl", "specialized_mechanism_review.jsonl",
               "layer_mechanism_matrix.csv", "dependency_edges.csv", "scc_plan.json", "gaps.csv",
               "gate_receipt.json", "source_manifest.json", "review_receipt.json")),
    "P02_recovery": (P02_RECOVERY, G2_DIR + "recovery/2026-12-18/",
                     ("README.md", "gate_receipt.json", "publication_receipt.json", "manifest.json")),
    "G1R": (G1R, G1R_DIR, ("G1R/", "decision_register.jsonl", "contracts/", "mechanism_scheduler_matrix.jsonl",
            "temporal_overlay.jsonl", "adapter_worklist.jsonl", "P04_port_diff.jsonl", "handoff/",
            "gate_receipt.json", "manifest.json")),
    "P04_recovery": (P04_RECOVERY, P04_DIR, ("recovery/local_2026-12-16/",)),
    "P04_v2": (P04, P04_DIR, ("analysis_pass1.md", "research_P04.md", "representation_contracts.jsonl",
               "boundary_ports.json", "initial_world_schema.json", "data_inventory.csv", "refine_tests.json",
               "benchmark_P04.csv", "decision_P04.md", "handoff.json", "manifest.json", "scripts/", "evidence/",
               "completion_2026-12-17/", "gate_receipt.json")),
    "P04_archives": (P04_ARCHIVES, P04_DIR + "publication_2026-12-18/",
                     ("publication_receipt.json",)),
    "P04x_P07": (P04X, "audit/P04x/", ("reconstruction_G1R_2026-12-15/interfaces/P07_interface.json",
                 "validation_2026-12-18/publication_receipt.json")),
    "P05_J": (P05J, P05J_DIR, ("README.md", "function_registry.jsonl", "function_crosswalk.csv",
              "composition_receipt.json", "open_ports.jsonl", "g2_delta_index.json", "bound_ports.json",
              "handoffs/P07.json", "gate_receipt.json", "manifest.json", "data/fixture_policy.json")),
    "P05_J_receipt": (P05J, "", (P05J_RECEIPT,)),
    "P06": (P06, P06_DIR, ("README.md", "tech_crosswalk.csv", "technology_candidates.jsonl",
             "prerequisites_edges.csv", "research_actor_contracts.jsonl", "policy_acts.jsonl", "adoption_effects.jsonl",
             "tech_campaign_specs/", "decision_P06.md", "decision_register.jsonl", "handoff.json",
             "gate_receipt.json", "manifest.json")),
    "P06_receipt": (P06_RECEIPT, "", (P06_RECEIPT_FILE,)),
    "lanceur": (LAUNCHER, "audit/launcher/v2/", ("README.md", "launch_catalog.json")),
    "orchestrateur_demande": (ORCH_BASE, "audit/orchestrator/", ("README.md", "lh.py", "delivery.py")),
    "orchestrateur_utilise": (ORCH, "audit/orchestrator/", ("README.md", "lh.py", "delivery.py", "core.py", "dependencies.lock")),
}


def git(repo, *args, data=None):
    return subprocess.check_output(["git", "-C", repo, *args], input=data)


def read_at(repo, sha, path):
    return git(repo, "show", f"{sha}:{path}")


def jsonl_at(repo, sha, path):
    return [json.loads(row) for row in read_at(repo, sha, path).splitlines()]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def inventory(repo, sha, prefix, names):
    requested = [prefix + name for name in names]
    tree = git(repo, "ls-tree", "-rz", sha, "--", *requested)
    entries = {}
    for record in tree.split(b"\0"):
        if not record:
            continue
        meta, name = record.decode().split("\t", 1)
        mode, kind, oid = meta.split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise ValueError(f"Arbre ou lien inattendu: {name}")
        entries[name] = oid
    missing = [name for name in requested if not any(
        p.startswith(name) if name.endswith("/") else p == name for p in entries)]
    return entries, missing


def digest_blobs(repo, blobs):
    with subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        for oid in sorted(blobs):
            proc.stdin.write((oid + "\n").encode())
            proc.stdin.flush()
            key, kind, size = proc.stdout.readline().decode().split()
            if key != oid or kind != "blob":
                raise ValueError(f"Blob inattendu: {key}")
            binary = proc.stdout.read(int(size))
            if len(binary) != int(size) or proc.stdout.read(1) != b"\n":
                raise ValueError(f"Trame incomplète: {oid}")
            blobs[oid] = {"bytes": len(binary), "sha256": hashlib.sha256(binary).hexdigest()}
        proc.stdin.close()
        if proc.wait():
            raise ValueError("Échec de lecture Git")


def lock(repo, out):
    blobs, sources = {}, {}
    for name, (sha, dir_path, required) in SOURCES.items():
        resolved = git(repo, "rev-parse", sha + "^{commit}").decode().strip()
        if resolved != sha:
            raise ValueError(f"Révision inattendue: {sha}")
        entries, missing = inventory(repo, sha, dir_path, required)
        sources[name] = {"commit": sha, "path": dir_path, "entries": entries, "missing_requested": missing}
        blobs.update(dict.fromkeys(entries.values()))
    digest_blobs(repo, blobs)
    for source in sources.values():
        source["entries"] = [{"path": p, "git_blob_sha": oid, **blobs[oid]}
                             for p, oid in sorted(source["entries"].items())]

    report = {"expected_name": "LH_P07_incarnation-et-jouabilite_analysis_pass1_v1_2026-12-17.md",
              "expected_compatibility_path": "analysis_pass1.md", "status": "NOT_LOCATED",
              "producer": "Prompt 1 du parcours P07, selon le mandat", "sha256": None}
    write_json(out / "input_lock.json", {"job": "P07", "instructions_version": "0.0.6",
               "scope": "Contrôles indépendants. Entrées historiques de la passe 1 à confirmer.",
               "pass1": report, "sources": sources, "unique_git_blobs": len(blobs)})
    return sources


def bindings(repo, out, sources):
    items = jsonl_at(repo, G2, G2_DIR + "candidate_items.jsonl")
    by_uid = {row["uid"]: row for row in items}
    keep = [row for row in items if row["status"] == "R_PROTECTED_BASELINE"]
    candidates = [row for row in items if row["kind"] in {"act_primitive_candidate", "action_candidate"}]
    ports = json.loads(read_at(repo, P05J, P05J_DIR + "bound_ports.json"))
    handoff = json.loads(read_at(repo, P05J, P05J_DIR + "handoffs/P07.json"))
    relevant = [row for row in ports if row["node"] in set(handoff["adapters"])]
    acts = jsonl_at(repo, P06, P06_DIR + "policy_acts.jsonl")
    roles = jsonl_at(repo, P06, P06_DIR + "research_actor_contracts.jsonl")
    names = {row["node"] for row in relevant}

    def unresolved(rows, field):
        return sorted({uid for row in rows for uid in row[field] if uid not in by_uid})

    unchanged = not git(repo, "diff", "--name-only", G2, P02_RECOVERY, "--", *[
        G2_DIR + name for name in SOURCES["G2_v2"][2]
    ]).strip()
    receipt = {"g2_items": len(items), "g2_unique_uids": len(by_uid), "g2_protected": len(keep),
               "g2_unchanged_in_recovery": unchanged,
               "g2_action_rows_by_kind": dict(Counter(row["kind"] for row in candidates)),
               "missing_p05j_adapters": sorted(set(handoff["adapters"]) - names),
               "p05j_missing_g2_uids": unresolved(relevant, "uid_anchors"),
               "p06_policy_missing_g2_uids": unresolved(acts, "contexts"),
               "p06_actors_missing_g2_uids": unresolved(roles, "existing_uids"),
               "missing_requested": {name: src["missing_requested"] for name, src in sources.items()
                                     if src["missing_requested"]},
               "p05j_adapters": relevant, "p06_policy_acts": len(acts), "p06_research_roles": len(roles)}
    write_json(out / "results/upstream_bindings.json", receipt)
    if len(by_uid) != len(items) or not unchanged or any(
        receipt[field] for field in ("missing_p05j_adapters", "p05j_missing_g2_uids",
                                     "p06_policy_missing_g2_uids", "p06_actors_missing_g2_uids",
                                     "missing_requested")
    ):
        raise ValueError("Raccord documentaire incomplet; voir results/upstream_bindings.json")

    with (out / "action_registry_candidates.jsonl").open("w", encoding="utf-8") as file:
        for row in candidates:
            entry = {"g2": row, "source": {"commit": G2, "path": G2_DIR + "candidate_items.jsonl"},
                     "status_P07": "R_RETAIN_UPSTREAM",
                     "worldfit_binding": None, "authority_binding": None,
                     "causal_witness": None, "human_validation": "NOT_EXECUTED"}
            file.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    bindings(args.repo.resolve(), args.output.resolve(), lock(args.repo.resolve(), args.output.resolve()))
