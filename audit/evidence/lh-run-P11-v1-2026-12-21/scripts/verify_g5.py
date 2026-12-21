#!/usr/bin/env python3
"""Read back and test the compiled catalogue without running the future engine lot."""
import argparse
import collections
import json
from pathlib import Path, PurePosixPath

from common import indexed, json_text, read_csv, read_json, read_jsonl, require, sha256
from graph import STRUCTURAL, check_dag, predecessors


def digests(root, files):
    result = {}
    for entry in files:
        p = PurePosixPath(entry["path"])
        require(not p.is_absolute() and ".." not in p.parts, f"Chemin de reçu invalide {p}")
        data = (root / p).read_bytes()
        digest = sha256(data)
        require(len(data) == entry["bytes"] and digest == entry["sha256"], f"Empreinte invalide {p}")
        result[entry["path"]] = digest
    require(len(result) == len(files), "Doublon dans le reçu")
    return result


def ensure_schema(bundle, rows_by_file, plan):
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        return "DOMAIN_CHECKS_ONLY_OPTIONAL_JSONSCHEMA_UNAVAILABLE"
    catalogue = read_json(bundle / "schemas/catalogue.schema.json")
    dag = read_json(bundle / "schemas/implementation_dag.schema.json")
    specialist = read_json(bundle / "schemas/registry_records.schema.json")
    for filename, rows in rows_by_file.items():
        spec = catalogue if filename == "catalogue_selected.version.jsonl" else {
            "$schema": specialist["$schema"], "$defs": specialist["$defs"], "$ref": "#/$defs/" + filename,
        }
        Draft202012Validator.check_schema(spec)
        validator = Draft202012Validator(spec)
        for row in rows:
            validator.validate(row)
    Draft202012Validator(dag).validate(plan)
    return "PASS_DRAFT_2020_12"


def verify(root, expected):
    checks = []
    receipt = read_json(root / "compilation_receipt.json")
    generated = digests(root, receipt["files"])
    checks.append("compilation_receipt_file_coverage_and_hashes")
    if (root / "manifest.json").is_file():
        sealed = digests(root, read_json(root / "manifest.json")["files"])
        unsealed = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} - {"manifest.json"}
        require(set(sealed) == unsealed, "Fichier absent du manifeste scellé")
        checks.append("sealed_manifest_exact")
    if expected:
        template = read_json(expected / "compilation_receipt.json")
        require(receipt == template and generated == digests(expected, template["files"]),
                "La compilation indépendante diverge du paquet attendu")
        checks.append("independent_compilation_byte_identical")

    files = ("catalogue_selected.version.jsonl", "mechanisms_selected.jsonl", "functions_selected.jsonl",
             "technologies_selected.jsonl", "actions_selected.jsonl", "events_selected.jsonl", "objects_selected.jsonl",
             "dependencies.jsonl", "ports.jsonl", "parameters_selected.jsonl", "recipes_selected.jsonl",
             "representations.jsonl", "decisions.jsonl", "deltas.jsonl")
    tables = {name: read_jsonl(root / name) for name in files}
    cat = indexed(tables["catalogue_selected.version.jsonl"], "uid")
    prot = indexed(read_jsonl(root / "protected_individual_baseline.jsonl"), "uid")
    historic = indexed(read_jsonl(root / "historical_schemas.jsonl"), "uid")
    added = indexed(read_jsonl(root / "historical_additions.jsonl"), "uid")
    decl = indexed(read_jsonl(root / "historical_declarations.jsonl"), "source_item_id")
    uid_sets = (prot, historic, added)
    require(len(cat) == 3632 and len(prot) == 158 and len(historic) == 693 and len(decl) == 197
            and len(added) == 696 and all(set(i) <= set(cat) for i in uid_sets), "Conservation du corpus")
    require(collections.Counter(x["baseline"]["selected_authority"] for x in prot.values()) ==
            {"canonique": 60, "vue": 93, "parametre": 3, "instrument": 2}, "Autorités protégées")
    for uid, row in prot.items():
        require(cat[uid]["scope"]["authority"] == row["baseline"]["selected_authority"]
                and cat[uid]["definition"]["historical_output_semantics"] == row["baseline"]["output_semantics"]
                and cat[uid]["selection"]["authority_contract_preserved"], f"Contrat protégé {uid}")
    src_ids = {row["source_identity"] for row in cat.values()}
    require(len(src_ids) == len(cat) and set(decl) <= src_ids, "Identités historiques des déclarations")
    require(sum(row["kind"] == "technology_or_arc_candidate" and row["label"].startswith("ARC-")
                for row in cat.values()) == 12, "Occurrences ARC")
    checks.append("all_protected_and_historical_records_preserved")

    source_rows = read_csv(root / "source_crosswalk.csv")
    differ = indexed(read_csv(root / "selection_diff.csv"), "uid")
    mat = indexed(read_csv(root / "validation_matrix.csv"), "uid")
    blocked = indexed(read_csv(root / "blocked_items.csv"), "id")
    require(len(source_rows) == len({(x["source_namespace"], x["source_id"]) for x in source_rows}),
            "Une occurrence source a plusieurs dispositions")
    g2 = [x for x in source_rows if x["source_namespace"] == "G2"]
    require(len(g2) == 4244 and {x["canonical_id"] for x in g2} == set(cat), "Table de passage G2 incomplète")
    require(sum(x["mapping_status"] == "PROVENANCE_ROW_ADDED_REFERENCE_OPEN" for x in g2) == 5,
            "Références ajoutées G2")
    require(set(differ) == set(mat) == set(cat), "Matrice canonique incomplète")
    target_ids = {
        *cat, *(row["uid"] for name in ("functions_selected.jsonl", "parameters_selected.jsonl", "recipes_selected.jsonl")
                for row in tables[name]),
        *(row["uid"] for name in ("fixture_actions.jsonl", "observation_contracts.jsonl", "research_actor_contracts.jsonl",
                                  "policy_actions.jsonl", "technology_effects.jsonl") for row in read_jsonl(root / name)),
    }
    for row in source_rows:
        require(row["reason"] and row["source_ref"] and row["disposition"], "Occurrence sans sort")
        anchors = set(filter(None, row["related_g2_uids"].split("|")))
        require(anchors <= set(cat) and row["canonical_id"] in target_ids,
                "Ancrage ou entrée supplémentaire orpheline")
    for row in g2:
        uid = row["canonical_id"]
        require(row["disposition"] == differ[uid]["disposition"] == mat[uid]["selection"] == cat[uid]["selection"]["code"],
                f"Disposition non concordante {uid}")
        if row["disposition"] == "DEFERRED":
            require(uid in blocked and blocked[uid]["test"], f"Report sans test {uid}")
    require(len(read_jsonl(root / "alias_candidates.jsonl")) == 2410
            and not read_jsonl(root / "aliases.jsonl") and not read_jsonl(root / "rejections.jsonl"),
            "Fusion ou rejet hors preuve dans v1")
    checks.append("source_dispositions_and_variant_retention")

    enabled = {x["record_id"] for x in tables["decisions.jsonl"] if x["g5_application"] == "APPLY_INHERITED_SCOPE"}
    source_g4 = read_json(root / "g4_handoff.json")
    require(enabled == set(source_g4["applicable"]) and len(enabled) == 56, "Application du relais G4")
    for row in cat.values():
        require(set(row["decisions_applied_in_scope"]) <= enabled, f"Décision hors portée {row['uid']}")
        require(row["simulation"]["contribution"] and row["game"]["contribution"] and row["validation"]["tests"],
                f"Double justification ou témoin absent {row['uid']}")
    require(len(tables["deltas.jsonl"]) == 7 and all(not row["g2_mutation"] for row in tables["deltas.jsonl"]),
            "Version des deltas")
    checks.append("scoped_decisions_and_explicit_versioned_deltas")

    mechanisms = indexed(tables["mechanisms_selected.jsonl"], "uid")
    functions = indexed(tables["functions_selected.jsonl"], "uid")
    require(len(mechanisms) == 234 and len(functions) == 1222 and set(mechanisms) <= set(cat), "Registres source incomplets")
    require(all(set(row["canonical_uids"]) <= set(cat) for row in functions.values()), "Fonctions orphelines")
    require(all(set(row["functions"]) <= set(functions) for row in cat.values()), "Fonction référencée absente")
    for row in functions.values():
        if row["evidence_class"] == "SYNTHETIC":
            require(row["availability"] == "EVIDENCE_CLASS_ONLY" and row["production_binding"] == "OPEN",
                    "Fixture promue à tort")
    for name, count in (("actions_selected.jsonl", 245), ("events_selected.jsonl", 240),
                        ("technologies_selected.jsonl", 16), ("representations.jsonl", 3632)):
        subset = indexed(tables[name], "uid")
        require(len(subset) == count and set(subset) <= set(cat), f"Conservation spécialisée {name}")
    checks.append("owner_ports_fixtures_and_function_provenance")

    edges = indexed(tables["dependencies.jsonl"], "edge_id")
    require(len(edges) == 12587 and all(x["causal_validated"] == "false" for x in edges.values()), "Arêtes G2")
    require(all(x["from_uid"] in cat and x["to_uid"] in cat for x in edges.values()), "Arêtes orphelines")
    proj_edges = {(x["from_uid"], x["to_uid"]) for x in edges.values() if x["phase_g5"] == "PROJECTION_CANDIDATE"}
    require(len(proj_edges) == 377, "Projection G1R")
    check_dag(cat, proj_edges)
    structural = {(x["from_uid"], x["to_uid"]) for x in edges.values() if x["type"] in STRUCTURAL}
    closure = read_json(root / "dependency_analysis.json")
    for track in ("vertical_candidate", "g2_protected_and_M"):
        section = closure[track]
        reachable = predecessors(section["roots"], structural)
        require(set(section["members"]) == reachable and set(section["open_items"]) == reachable,
                f"Fermeture ou blocages {track}")
    require(len(closure["g2_protected_and_M"]["members"]) == 649, "Ancienne fermeture structurelle")
    require(all(x["production_commit"] is None for x in tables["ports.jsonl"]), "Port promu sans preuve d'instance")
    require(sum(x["qualification"] == "FIXTURE_ONLY" for x in tables["ports.jsonl"]) == 22,
            "Nombre de ports fixture de référence")

    for uid, row in cat.items():
        authority = row["scope"]["authority"]
        require(row["scope"]["production_owner"] is None and row["ports"]["binding"] == "OPEN_PRODUCTION_INSTANCE",
                f"Autorité promue sans preuve {uid}")
        require(row["domain"]["unit_admission"] == "ONLY_IN_VERSIONED_OWNER_CONTRACT", f"Unité promue {uid}")
        for link in row["ports"]["reads_candidate"] + row["ports"]["writes_proposed"]:
            require(link["uid"] in cat and link["temporal"], f"Port candidat invalide {uid}")
        if authority in {"vue", "instrument", "audit_only"}:
            require(row["validation"]["implementation"] != "BOUND", f"Vue ou instrument écrivain {uid}")
    for uid, row in mechanisms.items():
        if row.get("core_contract"):
            for target in row["writes"]:
                require(cat[target]["scope"]["authority"] not in {"vue", "vue_candidate", "instrument", "audit_only"},
                        f"Proposition de commit M sur vue ou instrument {uid}/{target}")
    require(sum(r["execution_scope"] == "FIXTURE_PORT_ANCHOR_ONLY" for r in mat.values()) == 19,
            "Promotion au-delà de la fixture historique")
    checks.append("closure_scc_references_units_authority_and_projection_scope")

    plan = read_json(root / "implementation_dag.json")
    tasks = indexed(plan["tasks"], "id")
    known_open = {x["id"] for x in read_csv(root / "g4_openings.csv")}
    require(known_open <= set(tasks) and known_open <= set(blocked), "Ouverture G4 sans tâche ou sans blocage")
    require(all(set(t["uids"]) <= set(cat) and t["execution"] == "NOT_EXECUTED_IN_P11" for t in tasks.values()),
            "Tâche orpheline ou implémentée dans P11")
    check_dag(tasks, [(r, t["id"]) for t in tasks.values() for r in t["requires"]])
    require(read_json(root / "analysis_pass1.provenance.json")["sha256"] == receipt["analysis_pass1_sha256"],
            "Provenance du rapport")
    checks.append("all_targeted_work_and_reproducible_report")
    return {"status": "PASS_DOCUMENTARY", "checks": checks, "schema_verification": ensure_schema(root, tables, plan),
            "compiled_files": len(generated), "counts": receipt["counts"],
            "production_certification": "OPEN", "human_participants": 0, "implementation_started": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--expected", type=Path)
    args = parser.parse_args()
    print(json_text(verify(args.package, args.expected)))


if __name__ == "__main__":
    main()
