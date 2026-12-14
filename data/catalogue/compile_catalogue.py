"""Mechanically compile explicit semantic choices; do not infer world laws.

All inputs are versioned source files. Outputs contain no wall-clock timestamp
or host-dependent absolute path. No network, world engine or external library
is needed. Invoke with --registry /path/to/registre_individu_arbitre.json.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
COMPILER_VERSION = "catalogue-compiler-v2"


class CompilationError(Exception):
    pass


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    indent=2) + "\n", encoding="utf-8")


def index_unique(rows, label):
    result = {}
    for row in rows:
        ident = row["id"]
        if ident in result:
            raise CompilationError(f"duplicate ID in {label}: {ident}")
        result[ident] = row
    return result


def collect_port_sources(value):
    sources = set()
    if isinstance(value, dict):
        if "source_ids" in value:
            sources.update(value["source_ids"])
        for child in value.values():
            sources.update(collect_port_sources(child))
    elif isinstance(value, list):
        for child in value:
            sources.update(collect_port_sources(child))
    return sources


def parents(row):
    return set(row.get("transition_parents", [])) | set(row.get("view_parents", []))


def strongly_connected_components(graph):
    counter = 0
    indices, low, stack, active, groups = {}, {}, [], set(), []

    def visit(node):
        nonlocal counter
        indices[node] = low[node] = counter
        counter += 1
        stack.append(node)
        active.add(node)
        for target in sorted(graph.get(node, [])):
            if target not in graph:
                continue
            if target not in indices:
                visit(target)
                low[node] = min(low[node], low[target])
            elif target in active:
                low[node] = min(low[node], indices[target])
        if low[node] == indices[node]:
            group = []
            while True:
                member = stack.pop()
                active.remove(member)
                group.append(member)
                if member == node:
                    break
            if len(group) > 1 or node in graph.get(node, []):
                groups.append(sorted(group))

    for node in sorted(graph):
        if node not in indices:
            visit(node)
    return sorted(groups, key=lambda group: (-len(group), group))


def dependency_audit(registry, external, items):
    schemas = index_unique(external["schemas"], "external schema index")
    for key in ("common_schema_interfaces", "new_schema_interfaces",
                "additional_interfaces", "individual_items", "user_example_views"):
        schemas.update(index_unique(registry.get(key, []), key))
    known = set(schemas)
    declared_missing, port_missing = [], []
    direct_self, init_self = [], []
    for ident, row in sorted(schemas.items()):
        for dependency in sorted(parents(row) | set(row.get("initialization_parents", []))
                                 | set(row.get("initialization_context_ids", []))):
            if dependency not in known:
                declared_missing.append({"item": ident, "dependency": dependency})
        if ident in parents(row):
            direct_self.append(ident)
        if ident in row.get("initialization_parents", []):
            init_self.append({"item": ident, "binding": row.get("initialization_binding"),
                              "verdict": "explicit_instance_binding_requires_review"})
    port_edges = []
    additions = []
    for item in items:
        port_sources = collect_port_sources(item.get("input_ports", {}))
        port_sources |= collect_port_sources(item.get("input_schema", {}))
        for dependency in sorted(port_sources):
            port_edges.append({"item": item["id"], "dependency": dependency})
            if dependency not in known:
                port_missing.append({"item": item["id"], "dependency": dependency})
        for dependency in item["compiler_added_dependency_ids"]:
            additions.append({"item": item["id"], "dependency": dependency,
                              "status": "explicit_port_source_added_by_compilation_not_causal_proof"})
    graph = {ident: parents(row) for ident, row in schemas.items()}
    view_ids = {ident for ident, row in schemas.items()
                if row.get("selected_authority", row.get("authority")) == "vue"}
    views = {ident: graph[ident] & view_ids for ident in view_ids}
    result = {
        "registered_schema_count": len(schemas), "individual_count": len(items),
        "missing_declared_dependencies": declared_missing,
        "missing_compiled_port_dependencies": port_missing,
        "direct_schema_self_edges": direct_self,
        "initialization_schema_self_edges": init_self,
        "pure_view_cycles": strongly_connected_components(views),
        "all_dependency_feedback_components": strongly_connected_components(graph),
        "compiled_input_dependency_edges": port_edges,
        "compiler_added_dependencies": additions,
        "previous_state_reads": sorted(item["id"] for item in items if item["previous_self"]),
        "scope": "Declared schema references and declared port sources only. Initialization, transitions, views and previous state are distinct. No individual instances or causal runtime trace were executed.",
        "interpretation": "Feedback components require time ordering or a coupled solver. A same-schema genetic parent is not necessarily the same person's instance. A physical port projection does not close the upstream world processes.",
        "not_a_proof": ["causal incidence", "empirical adequacy", "event emergence depth",
                        "world-engine determinism", "fine/coarse aggregation", "complete dependency closure"]
    }
    result["reference_status"] = "PASS" if not declared_missing and not port_missing else "FAIL"
    return result


def load_kernels(path):
    spec = importlib.util.spec_from_file_location("worldfit_catalogue_kernels", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compile_catalogue(registry_path, choices_path=None, fixtures_path=None,
                      external_index_path=None, kernel_contracts_path=None,
                      out_dir=None, kernel_module_path=None):
    """Compile, audit and execute fixtures; return a portable summary dict.

    Semantic choices are supplied, not inferred. A source-registry hash mismatch
    is rejected so new source meanings cannot silently inherit old queries.
    """
    registry_path = Path(registry_path)
    choices_path = Path(choices_path or HERE / "semantic_choices.json")
    fixtures_path = Path(fixtures_path or HERE / "fixtures_spec.json")
    external_index_path = Path(external_index_path or HERE / "external_schema_index.json")
    kernel_contracts_path = Path(kernel_contracts_path or HERE / "kernel_contracts.json")
    kernel_module_path = Path(kernel_module_path or HERE / "kernels_reference.py")
    out = Path(out_dir or HERE)
    registry, choices, fixture_source = read(registry_path), read(choices_path), read(fixtures_path)
    external, kernel_contracts = read(external_index_path), read(kernel_contracts_path)
    if sha(registry_path) != choices["registry_sha256"]:
        raise CompilationError("registry SHA256 mismatch: review semantic choices against the new source version")
    source_items = index_unique(registry["individual_items"], "registry individuals")
    choice_map = index_unique(choices["items"], "semantic choices")
    if set(source_items) != set(choice_map):
        raise CompilationError("source/choice ID coverage differs: " + json.dumps({
            "without_choice": sorted(set(source_items) - set(choice_map)),
            "unknown_choice": sorted(set(choice_map) - set(source_items))}))
    kernels = load_kernels(kernel_module_path)
    kernel_specs = index_unique(kernel_contracts["kernels"], "kernel contracts")
    if set(kernel_specs) != set(kernels.KERNELS):
        raise CompilationError("kernel implementation and versioned contract IDs differ")
    items = []
    for ident in sorted(source_items):
        source, item = source_items[ident], deepcopy(choice_map[ident])
        item.update({"layer": source.get("layer", "individu"), "family": source["family"],
                     "source_form": source["form"], "authority": source["selected_authority"],
                     "domain": source.get("selected_domain", source["original_domain"]),
                     "source_parent_ids": sorted(parents(source)),
                     "initialization_parent_ids": list(source.get("initialization_parents", [])),
                     "initialization_context_ids": list(source.get("initialization_context_ids", [])),
                     "previous_self": source.get("previous_self", False)})
        used = collect_port_sources(item.get("input_ports", {})) | collect_port_sources(item.get("input_schema", {}))
        declared = set(item["source_parent_ids"]) | set(item["initialization_parent_ids"]) | set(item["initialization_context_ids"])
        item["compiler_added_dependency_ids"] = sorted(used - declared - {ident})
        if item.get("kernel_id") and item["kernel_id"] not in kernels.KERNELS:
            raise CompilationError("unknown kernel for " + ident)
        if item.get("item_executable_from_supplied_ports") is True:
            if not item.get("kernel_id") or "bound_params" not in item:
                raise CompilationError("executable item lacks kernel/bound_params: " + ident)
            if item.get("blockers"):
                raise CompilationError("executable item still has blockers: " + ident)
            description = json.dumps([item.get("input_ports"), item.get("parameter_requirements")])
            if "UNRESOLVED" in description or "remain to be bound" in description:
                raise CompilationError("obsolete unresolved port claim in executable item: " + ident)
        elif not item.get("blockers"):
            raise CompilationError("blocked item has no precise blocker: " + ident)
        items.append(item)
    item_map = {item["id"]: item for item in items}
    fixtures = deepcopy(fixture_source)
    index_unique(fixtures["fixtures"], "fixtures")
    for fixture in fixtures["fixtures"]:
        if fixture.get("synthetic") is not True or fixture.get("empirical_claim") is not False:
            raise CompilationError("fixture must explicitly declare synthetic nonempirical values: " + fixture["id"])
        if fixture.get("item_id"):
            item = item_map.get(fixture["item_id"])
            if not item:
                raise CompilationError("fixture refers to unknown item " + fixture["item_id"])
            fixture["kernel"] = item["kernel_id"]
            fixture["params"] = kernels.resolve_bound_params(item["bound_params"], fixture["inputs"])
            fixture["params_status"] = "generated_snapshot_only; item runner executes bound_params from catalogue"
    execution = kernels.run_fixtures(fixtures["fixtures"], item_map)
    audit = dependency_audit(registry, external, items)
    manifest = {"registry": sha(registry_path), "semantic_choices": sha(choices_path),
                "fixtures_spec": sha(fixtures_path), "external_schema_index": sha(external_index_path),
                "kernel_contracts": sha(kernel_contracts_path), "kernel_code": sha(kernel_module_path),
                "compiler_code": sha(__file__)}
    counts = dict(sorted(Counter(item["compile_status"] for item in items).items()))
    family_coverage = dict(sorted(Counter(item["family"] for item in items).items()))
    bound_ids = sorted({f["item_id"] for f in fixtures["fixtures"] if f.get("item_id")})
    executable_ids = sorted(item["id"] for item in items if item["item_executable_from_supplied_ports"])
    kernel_registry = {
        "version": kernel_contracts["version"], "api": "run_kernel(kernel_id, inputs, params)",
        "item_api": "execute_item(item_record, inputs, params=None)",
        "fixture_api": "run_fixtures(fixtures, items_by_id=None)",
        "kernel_count": len(kernels.KERNELS), "kernels": [kernel_specs[k] for k in sorted(kernel_specs)],
        "code_sha256": manifest["kernel_code"], "empirical_validation": "not_performed",
        "note": "A typed projection, transaction or mathematical identity is not a discovered empirical law."
    }
    compilation = {
        "version": "individual-compilation-v2", "compiler_version": COMPILER_VERSION,
        "source_file": registry_path.name, "source_sha256": manifest["registry"],
        "source_manifest_sha256": manifest,
        "kernel_module": "kernels_reference.py", "api": kernel_registry["api"],
        "item_execution_api": kernel_registry["item_api"], "fixture_api": kernel_registry["fixture_api"],
        "status_semantics": choices["status_semantics"], "counts": counts,
        "family_coverage": family_coverage, "items": items,
        "numeric_contract": "Exact integers or rational/decimal strings. Binary floats rejected. Empty supplied sets may have a mathematical empty sum; absent inputs never receive an invented zero.",
        "empirical_claims": "No empirical coefficients supplied or fitted here. Representation bounds and synthetic fixtures are not empirical estimates. No world engine or causal witness has been executed.",
        "semantic_selection": "Explicit versioned semantic_choices.json; mechanically compiled, not automatically inferred.",
        "normalization_contract": "Item input_schema and input_ports select the typed normalization contract. World rows and observed values are supplied ports, not fetched or fabricated by the library.",
        "synthetic_execution_report": "fixture_execution.json", "dependency_audit": "dependency_audit.json"
    }
    blocked = {"scope": "Items still lacking a complete output function, not zero-valued stand-ins.",
               "count": sum(not item["item_executable_from_supplied_ports"] for item in items),
               "items": [item for item in items if not item["item_executable_from_supplied_ports"]]}
    relational_contracts = {
        "version": "second-pass-contracts-v2",
        "status": "generated_reading_view_not_a_second_semantic_source",
        "source": "semantic_choices.json",
        "items": [item for item in items if item.get("second_pass_decision")
                  or item.get("kernel_id") == "scoped_event_transaction"]
    }
    summary = {
        "compiler_version": COMPILER_VERSION, "item_count": len(items), "kernel_count": len(kernels.KERNELS),
        "counts": counts, "executable_item_count": len(executable_ids), "blocked_item_count": blocked["count"],
        "fixture_count": execution["count"], "fixture_status": execution["status"],
        "item_binding_fixture_count": len(bound_ids),
        "item_bindings_tested": bound_ids,
        "executable_items_without_individual_fixture": sorted(set(executable_ids) - set(bound_ids)),
        "reference_status": audit["reference_status"],
        "source_manifest_sha256": manifest,
        "overall_contract_gate": "PASS" if execution["status"] == "PASS" and audit["reference_status"] == "PASS" else "FAIL",
        "not_validated": ["empirical truth", "causal parents", "world-engine execution", "complete simulation"]
    }
    out.mkdir(parents=True, exist_ok=True)
    artifacts = {"individual_compilation.json": compilation, "blocked_items.json": blocked,
                 "dependency_audit.json": audit, "kernel_registry.json": kernel_registry,
                 "fixtures_synthetiques.json": fixtures, "fixture_execution.json": execution,
                 "compile_summary.json": summary,
                 "second_pass_relational_contracts.json": relational_contracts}
    for name, value in artifacts.items():
        write(out / name, value)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, type=Path)
    parser.add_argument("--choices", type=Path)
    parser.add_argument("--fixtures", type=Path)
    parser.add_argument("--external-index", type=Path)
    parser.add_argument("--kernel-contracts", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    try:
        report = compile_catalogue(args.registry, args.choices, args.fixtures,
                                   args.external_index, args.kernel_contracts, args.out)
    except CompilationError as exc:
        parser.exit(2, "Compilation refused: " + str(exc) + "\n")
    print(json.dumps({key: report[key] for key in ("item_count", "kernel_count", "counts",
                     "executable_item_count", "blocked_item_count", "fixture_count",
                     "fixture_status", "item_binding_fixture_count", "reference_status",
                     "overall_contract_gate")}, ensure_ascii=False, indent=2))
    return 0 if report["overall_contract_gate"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
