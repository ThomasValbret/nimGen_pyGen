#!/usr/bin/env python3
"""Compile the deterministic P11 payload from exact Git objects."""
import argparse
import collections
import shutil
from pathlib import Path

from common import GitInputs, json_text, read_json, require, sha256, write_csv, write_json, write_jsonl
from graph import build_graph
from inputs import Inputs
from plan import build_plan
from registers import CROSSWALK_COLUMNS, DOCUMENTARY_REFS, Registry, material_register, reference_id


ROOT = Path(__file__).resolve().parents[1]
TABLES = {
    "selection_diff.csv": ("uid", "source_status", "disposition", "decision_status", "basis", "reason",
                           "uid_change", "authority_change", "overlay", "source"),
    "blocked_items.csv": ("id", "uid", "block_kind", "selection", "owner", "premise", "test", "next_task", "source"),
    "validation_matrix.csv": ("uid", "source_id", "layer", "selection", "selection_status", "implementation",
                              "instance_binding", "execution_scope", "functional_evidence_classes",
                              "scientific", "human", "temporal_tests", "authority", "unit_status", "evidence"),
}


def source_ref(family, path, source, index):
    return source.ref(family, path, data_row=index)


def supplementary_registries(reg, outputs):
    source = reg.source
    r = reg.inputs
    cross = reg.main_crosswalk()
    extras = {}

    def add_cross(namespace, identity, ref, kind, canon, related, mapping, code, status, motivation):
        cross.append(reg.cross_row(namespace, identity, ref, kind, canon, related, mapping,
                                   {"code": code, "status": status, "motivation": motivation}))

    def catalogue_overlay(family, path, key, file, namespace):
        rows = []
        for number, row in enumerate(source.get(family, path, "jsonl"), 1):
            uid = key(row)
            target = reg.catalogue[uid]
            ref = source_ref(family, path, source, number)
            require(row.get("g2", r["items"][uid]) == r["items"][uid], f"Payload G2 divergent {uid}")
            rows.append({**row, "uid": uid, "g5_version": "P11.v1", "g5_selection": target["selection"],
                         "canonical_source": ref, "runtime_production": "OPEN_INSTANCE"})
            add_cross(namespace, uid, ref, file, uid, [], "QUALIFICATION_OF_EXISTING_UID",
                      target["selection"]["code"], target["selection"]["status"], target["selection"]["motivation"])
        outputs[file] = rows

    catalogue_overlay("p07_actions", "action_registry_candidates.jsonl", lambda x: x["g2"]["uid"],
                      "actions_selected.jsonl", "P07_ACTION")
    catalogue_overlay("p07_actions", "event_class_candidates.jsonl", lambda x: x["g2"]["uid"],
                      "events_selected.jsonl", "P07_EVENT")
    catalogue_overlay("p06", "technology_candidates.jsonl", lambda x: x["uid"],
                      "technologies_selected.jsonl", "P06_TECHNOLOGY")

    def resources(family, path, file, namespace, code, description, anchors):
        records = []
        for number, row in enumerate(source.get(family, path, "jsonl"), 1):
            ref = source_ref(family, path, source, number)
            stable_digest = sha256(source.get(family, path, "contents"))
            identifier = reference_id(namespace.lower(), ref["path"], stable_digest, number)
            uids = anchors(row)
            require(set(uids) <= reg.uids, f"Source {namespace}/{number} avec UID inconnu")
            records.append({"uid": identifier, "record": row, "source": ref, "related_g2_uids": uids,
                            "selection": code, "production_binding": "OPEN"})
            add_cross(namespace, identifier, ref, file, identifier, uids, "SUPPORT_RECORD_NO_G2_IDENTITY_CHANGE",
                      code, "SOURCE_SCOPE_ONLY", description)
        outputs[file] = records

    resources("p07_actions", "worldfit_primitives.jsonl", "fixture_actions.jsonl", "P07_FIXTURE", "DEPENDENCY",
              "Conserver le témoin d'action du profil de référence et ses ancrages.", lambda x: x["related_g2_anchors"])
    resources("p07_actions", "observation_contracts.jsonl", "observation_contracts.jsonl", "P07_OBSERVATION", "DERIVED",
              "Conserver le contrat d'audience et de lecture du profil.", lambda _: [])
    resources("p06", "research_actor_contracts.jsonl", "research_actor_contracts.jsonl", "P06_ACTOR", "OPTIONAL",
              "Conserver le contrat d'acteur sous conditions et mandat.", lambda x: x["existing_uids"])
    resources("p06", "policy_acts.jsonl", "policy_actions.jsonl", "P06_POLICY_ACT", "OPTIONAL",
              "Conserver la proposition de politique avec l'autorité d'instance ouverte.", lambda x: x["contexts"])
    resources("p06", "adoption_effects.jsonl", "technology_effects.jsonl", "P06_EFFECT", "DEFERRED",
              "Conserver l'effet proposé. Le propriétaire et le test d'adoption restent ouverts.", lambda x: [x["technology_uid"]])

    function_rows = []
    for number, row in enumerate(reg.functions, 1):
        ref = source_ref("p05j", "function_registry.jsonl", source, number)
        evidence = row["evidence_class"]
        code = "DEFERRED" if evidence in {"BLOCKED_OR_INPUT", "CONDITIONAL_OR_UNQUALIFIED"} else "DEPENDENCY"
        motivation = ("Préserver l'entrée ou variante à instruire, avec sa loi, son port et son domaine source."
                      if code == "DEFERRED" else "Conserver la fonction dans sa classe de preuve source et son profil.")
        function_rows.append({**row, "uid": row["record_id"], "version": "P11.v1",
                              "g5_disposition": code, "selection_reason": motivation, "source_locator": ref,
                              "availability": "EVIDENCE_CLASS_ONLY", "production_binding": "OPEN",
                              "human_validation": "NOT_TESTED"})
        add_cross("P05J_FUNCTION", row["record_id"], ref, "function_variant", row["record_id"],
                  row["canonical_uids"], "VARIANT_NOT_CANONICAL_LAW", code, "KEEP_SCOPE_OF_SOURCE", motivation)
    outputs["functions_selected.jsonl"] = function_rows

    parameters, recipes, delta_files = material_register(reg)
    for namespace, rows in (("P05_PARAMETER", parameters), ("P05_RECIPE", recipes)):
        for row in rows:
            add_cross(namespace, row["uid"], row["references"][0], row["kind"], row["uid"], row["g2_related_uids"],
                      "VERSIONED_SOURCE_RECORD", **{
                          "code": row["selection"]["code"], "status": row["selection"]["status"],
                          "motivation": row["selection"]["motivation"],
                      })
    outputs["parameters_selected.jsonl"] = parameters
    outputs["recipes_selected.jsonl"] = recipes
    extras["upstream_deltas.json"] = {
        "p05_files": delta_files, "p05j_index": source.get("p05j", "g2_delta_index.json"),
        "p06": source.get("p06", "g2_delta.jsonl", "jsonl"),
        "p06_complement_status": source.get("p06_complement", "gate_receipt.json")["g2_delta"],
        "p07": source.get("p07_actions", "g2_delta.jsonl", "jsonl"),
        "historical_mutation": "NONE",
    }
    outputs["technology_contexts.jsonl"] = [
        {"uid": row["uid"], "type": row["type"], "definition": row["definition"],
         "selection": row["selection"], "source": row["sources"][0], "runtime_production": "OPEN_INSTANCE"}
        for row in reg.catalogue.values()
        if reg.items[row["uid"]]["kind"] in {"technology_context_candidate", "technology_or_arc_candidate",
                                           "technology_prerequisite_port"}
        and row["uid"] not in reg.technology
    ]
    extras["technology_crosswalk.csv"] = source.get("p06", "tech_crosswalk.csv", "contents")
    extras["technology_prerequisite_edges.csv"] = source.get("p06", "prerequisites_edges.csv", "contents")
    extras["instruments.json"] = source.get("p07_actions", "instruments_spec.json")
    extras["g1r_invariants.json"] = source.get("g1r", "G1R/invariants.json")
    extras["p04_profiles.json"] = source.get("p04", "representation_profiles.json")
    extras["arbitration_register.csv"] = source.get("p10", "arbitration_register.csv", "contents")
    extras["g4_openings.csv"] = source.get("p10", "unresolved_experiments.csv", "contents")
    extras["g4_handoff.json"] = source.get("p10", "handoffs/P11.json")
    return cross, extras


def mechanisms_and_ports(reg, tables):
    src = reg.source
    r = reg.inputs
    scheduler = {x["uid"]: x for x in src.get("g1r", "mechanism_scheduler_matrix.jsonl", "jsonl")}
    boundary = {x["uid"]: x for x in src.get("p04", "boundary_routes.jsonl", "jsonl")}
    require(set(scheduler) == set(boundary) == set(r["mechanisms"]), "Matrices de mécanismes incomplètes")
    core = {x["id"]: x for x in src.get("g2", "M40_port_spec.json")["contracts"]}
    mechan, ports = [], []
    for uid, mechanism in r["mechanisms"].items():
        sch = scheduler[uid]
        m = {**mechanism, "schedule": sch, "boundary_routes": boundary[uid],
             "core_contract": core.get(mechanism.get("id")), "selection": reg.catalogue[uid]["selection"],
             "version": "P11.v1", "production_binding": "OPEN_INSTANCE"}
        mechan.append(m)
        for key in ("reads", "writes", "projections", "events", "actions", "open_ports"):
            for index, port in enumerate(sch["ports"].get(key, []), 1):
                target = port.get("uid") if isinstance(port, dict) else port
                if isinstance(target, str) and target.startswith("p02:"):
                    require(target in reg.uids, f"Port de mécanisme orphelin {target}")
                ports.append({
                    "id": f"{uid}:{key}:{index}", "mechanism_uid": uid, "role": key,
                    "definition": port, "qualification": "DECLARED_CANDIDATE",
                    "owner_candidate": sch["authority_candidate"], "instance_binding": "OPEN",
                    "production_commit": None, "evidence": src.ref("g1r", "mechanism_scheduler_matrix.jsonl", key=uid),
                })
    for index, row in enumerate(reg.fixture_ports, 1):
        ports.append({"id": "p05j:fixture:" + row["node"], "role": "BOUND_REFERENCE_ADAPTER",
                      "definition": row, "qualification": "FIXTURE_ONLY",
                      "instance_binding": "OPEN_PRODUCTION", "production_commit": None,
                      "evidence": source_ref("p05j", "bound_ports.json", src, index)})
    for family, path, namespace in [("p05j", "open_ports.jsonl", "P05J"),
                                    ("p06", "open_ports.jsonl", "P06"),
                                    ("g1r", "adapter_worklist.jsonl", "G1R_ADAPTER")]:
        for index, row in enumerate(src.get(family, path, "jsonl"), 1):
            ports.append({"id": f"{namespace}:{index}", "role": "OWNER_OR_INPUT_OPEN",
                          "definition": row, "qualification": "DOCUMENTED_OPEN",
                          "instance_binding": "OPEN", "production_commit": None,
                          "evidence": source_ref(family, path, src, index)})
    tables["mechanisms_selected.jsonl"] = mechan
    tables["ports.jsonl"] = ports
    tables["authority_contracts.jsonl"] = [row for rows in reg.authority.values() for row in rows]


def overlays(reg):
    source = reg.source
    qualified = {
        "p02:3f39616a4b90fca7": {
            "id": "META-01", "field": "domain.g5_overlay", "previous_dimension_candidate": "area",
            "qualification": "ORDERED_CASE_SEQUENCE_WITHOUT_PHYSICAL_UNIT",
            "activation_block": "PENDING_OWNER_WIRE_FORMAT_AND_ROUNDTRIP",
        },
        "p02:08a96af393fe8de0": {
            "id": "META-02", "field": "scope.g5_overlay",
            "qualification": "DATED_RELATION_WITH_JURISDICTION_OR_MANDATE_REQUIRED",
            "activation_block": "PENDING_EFFECTIVE_JURISDICTION_OR_MANDATE_PROOF",
        },
    }
    records = []
    for uid, delta in qualified.items():
        row = reg.catalogue[uid]
        overlay = {**delta, "source": source.ref("p10", "unresolved_experiments.csv", key=delta["id"])}
        if delta["id"] == "META-01":
            require(row["domain"]["dimension_candidate"] == delta["previous_dimension_candidate"], "Prémisse META-01")
            row["domain"]["g5_overlay"] = overlay
        else:
            row["scope"]["g5_overlay"] = overlay
        records.append({"uid": uid, **overlay, "change_scope": "P11_ONLY", "g2_mutation": False})
    for uid in sorted(DOCUMENTARY_REFS):
        records.append({"id": "SOURCE_CROSSWALK_ADD", "uid": uid, "change_scope": "P11_ONLY",
                        "source_id": reg.items[uid]["source_id"], "field": "source_crosswalk.csv",
                        "qualification": "PROVENANCE_ADDED_REFERENCE_REMAINS_OPEN", "g2_mutation": False})
    return records


def write_outputs(out, reg, journal, graph, extras, cross, tables, changes, plan):
    src = reg.source
    tables["catalogue_selected.version.jsonl"] = list(reg.catalogue.values())
    tables["decisions.jsonl"] = reg.decisions
    tables["protected_individual_baseline.jsonl"] = list(reg.inputs["protected"].values())
    tables["historical_schemas.jsonl"] = list(reg.inputs["historical"].values())
    tables["historical_declarations.jsonl"] = reg.inputs["declarations"]
    tables["historical_additions.jsonl"] = list(reg.inputs["additions"].values())
    tables["representations.jsonl"] = list(reg.inputs["routes"].values())
    tables["objects_selected.jsonl"] = [
        {"uid": row["uid"], "type": row["type"], "definition": row["definition"],
         "carrier_and_authority": row["scope"], "selection": row["selection"], "source": row["sources"][0],
         "qualification": "SCHEMA_IDENTITY_OR_REFERENCE"} for row in reg.catalogue.values()
        if reg.items[row["uid"]]["type"] in {"entity", "identity_or_entity_ref"}
    ]
    tables["dependencies.jsonl"] = journal
    tables["temporal_overlay.jsonl"] = changes
    tables["deltas.jsonl"] = extras.pop("g5_deltas")
    delta_ids = {row["uid"]: row["id"] for row in tables["deltas.jsonl"]}
    tables["aliases.jsonl"] = []
    tables["rejections.jsonl"] = []
    tables["alias_candidates.jsonl"] = src.get("g2", "semantic_review_pairs.jsonl", "jsonl")

    selections, validation, blocked = [], [], []
    for uid, row in reg.catalogue.items():
        s = row["selection"]
        v = row["validation"]
        p = row["ports"]
        h = row["blockages"]
        selections.append({
            "uid": uid, "source_status": s["source_status"], "disposition": s["code"],
            "decision_status": s["status"], "basis": s["basis"], "reason": s["motivation"],
            "uid_change": "KEEP", "authority_change": "KEEP_DECLARED", "overlay": delta_ids.get(uid, ""),
            "source": json_text(row["sources"][0], indent=None),
        })
        validation.append({
            "uid": uid, "source_id": row["source_identity"], "layer": row["scope"]["layer"] or "layer_unspecified",
            "selection": s["code"], "selection_status": s["status"], "implementation": v["implementation"],
            "instance_binding": p["binding"], "execution_scope": v["execution"],
            "functional_evidence_classes": "|".join(v["functional_evidence_classes"]),
            "scientific": v["scientific"], "human": v["human"],
            "temporal_tests": json_text(v["tests"], indent=None), "authority": row["scope"]["authority"] or "OPEN",
            "unit_status": row["domain"]["unit_admission"], "evidence": json_text(row["sources"], indent=None),
        })
        if s["code"] == "DEFERRED" or uid in graph["vertical_candidate"]["open_items"] or h["g4_tracking"]:
            documented = h["documented_gaps"]
            premise = " | ".join(x["issue"] for x in documented) or s["motivation"]
            blocked.append({
                "id": uid, "uid": uid, "block_kind": s["basis"] if s["code"] == "DEFERRED" else "PRODUCTION_BOUNDARY_OPEN",
                "selection": s["code"], "owner": row["scope"]["carrier_candidate"] or "OPEN",
                "premise": premise, "test": json_text(h["discriminant"], indent=None),
                "next_task": "|".join(h["g4_tracking"]) or "OWNER_PORT_REVIEW",
                "source": json_text(row["sources"][1], indent=None),
            })
    for task in plan["tasks"]:
        if task["definition_source"].startswith("P10 G4"):
            tracked = next(r for r in reg.openings if r["id"] == task["id"])
            blocked.append({"id": task["id"], "uid": "|".join(task["uids"]), "block_kind": "|".join(task["classes_g4"]),
                            "selection": "SCOPED_" + task["stage"], "owner": task["owner"],
                            "premise": tracked["missing_evidence"], "test": tracked["minimal_test"],
                            "next_task": task["id"],
                            "source": json_text(src.ref("p10", "unresolved_experiments.csv", key=task["id"]), indent=None)})
    for k, v in tables.items():
        write_jsonl(out / k, v)
    for k, v in extras.items():
        if isinstance(v, bytes):
            (out / k).write_bytes(v)
        else:
            write_json(out / k, v)
    write_csv(out / "source_crosswalk.csv", cross, CROSSWALK_COLUMNS)
    for filename, rows in zip(TABLES, (selections, blocked, validation)):
        write_csv(out / filename, rows, TABLES[filename])
    write_json(out / "dependency_analysis.json", graph)
    write_json(out / "implementation_dag.json", plan)
    return {
        "canonical_uids": len(reg.catalogue),
        "dispositions": dict(collections.Counter(r["selection"]["code"] for r in reg.catalogue.values())),
        "source_crosswalk": len(cross),
        "source_crosswalk_by_namespace": dict(collections.Counter(r["source_namespace"] for r in cross)),
        "mechanisms": len(tables["mechanisms_selected.jsonl"]), "functions": len(reg.functions),
        "historical_schemas": len(reg.inputs["historical"]), "historical_declarations": len(reg.inputs["declarations"]),
        "protected": len(reg.inputs["protected"]), "historical_additions": len(reg.inputs["additions"]),
        "edges": len(journal), "ports": len(tables["ports.jsonl"]), "parameters": len(tables["parameters_selected.jsonl"]),
        "recipes": len(tables["recipes_selected.jsonl"]), "blocked_rows": len(blocked),
        "implementation_tasks": len(plan["tasks"]), "implemented_in_this_pass": 0,
    }


def copy_static(out):
    for directory in ("scripts", "schemas", "spec", "implementation"):
        shutil.copytree(ROOT / directory, out / directory, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("README.md", "implementation_plan.md", "migration.md", "analysis_pass1.md", "analysis_pass1.provenance.json"):
        shutil.copyfile(ROOT / name, out / name)
    receipt = read_json(ROOT / "analysis_pass1.provenance.json")
    canonical = receipt["canonical"]
    report = (ROOT / canonical).read_bytes()
    require(report == (ROOT / "analysis_pass1.md").read_bytes()
            and sha256(report) == receipt["sha256"] and len(report) == receipt["bytes"], "Rapport de passe 1 incompatible")
    (out / canonical).write_bytes(report)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Checkout Git qui contient les objets épinglés")
    parser.add_argument("--out", type=Path, required=True, help="Destination neuve")
    parser.add_argument("--lock", type=Path, help="Verrou déjà publié à comparer octet pour octet")
    args = parser.parse_args()
    require(not args.out.exists(), f"Destination déjà présente {args.out}")
    source = Inputs(GitInputs(args.repo), read_json(ROOT / "spec/inputs.json"))
    source.verify_upstream()
    reg = Registry(source)
    overlay_rows = overlays(reg)
    roots = [uid for uid, row in reg.catalogue.items() if row["selection"]["code"] == "INDISPENSABLE"]
    edges, temporal, graph = build_graph(source, reg.items, roots)
    selected_closure = graph["vertical_candidate"]["members"]
    graph["vertical_candidate"]["open_items"] = [
        uid for uid in selected_closure if reg.catalogue[uid]["ports"]["binding"] == "OPEN_PRODUCTION_INSTANCE"]
    graph["vertical_candidate"]["verification_profile"] = "Design roots for a proposed v1 world, closure of candidate edges."
    graph["vertical_candidate"]["g4_fixture_port_anchors"] = sum(
        reg.catalogue[uid]["validation"]["execution"] == "FIXTURE_PORT_ANCHOR_ONLY" for uid in selected_closure)
    graph["g2_protected_and_M"]["open_items"] = [
        uid for uid in graph["g2_protected_and_M"]["members"]
        if reg.catalogue[uid]["ports"]["binding"] == "OPEN_PRODUCTION_INSTANCE"]
    plan = build_plan(reg, read_json(ROOT / "spec/implementation.json"), graph)
    tables = {}
    cross, extra = supplementary_registries(reg, tables)
    mechanisms_and_ports(reg, tables)
    extra["g5_deltas"] = overlay_rows
    args.out.mkdir(parents=True)
    report = copy_static(args.out)
    counts = write_outputs(args.out, reg, edges, graph, extra, cross, tables, temporal, plan)
    lock = source.upstream_lock()
    if args.lock:
        require(lock == read_json(args.lock), "Les entrées relues divergent du verrou publié")
    write_json(args.out / "input_lock.json", lock)
    artifacts = sorted(p for p in args.out.rglob("*") if p.is_file())
    write_json(args.out / "compilation_receipt.json", {
        "schema": "LH.P11.compilation_receipt.v1", "version": "v1", "date_utc": source.spec["date_utc"],
        "counts": counts, "upstream_checks": source.checks,
        "hash_algorithm": "SHA-256", "analysis_pass1_sha256": report["sha256"],
        "decisions": {"inherited_applied_records": sum(map(len, reg.applicable.values())),
                      "new_ratifications": 0, "selection_blocks": source.checks["p10_handoff_selection_blocks"]},
        "joins": {"all_candidate_contracts": True, "all_candidate_dispositions": True,
                  "all_typed_edge_endpoints": True, "g2_protected_and_M_closure": len(graph["g2_protected_and_M"]["members"]),
                  "production_bindings_proven_here": 0},
        "files": [{"path": p.relative_to(args.out).as_posix(), "bytes": p.stat().st_size,
                   "sha256": sha256(p.read_bytes())} for p in artifacts],
    })
    print(json_text(counts))


if __name__ == "__main__":
    main()
