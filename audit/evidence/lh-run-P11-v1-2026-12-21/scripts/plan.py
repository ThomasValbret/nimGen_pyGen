"""Generate the implementation DAG, including every work item from the G4 handoff."""
import json

from common import require
from graph import check_dag


G4_PLAN = {
    "SEL-01": ("SELECT", [], "selection_evidence"),
    "META-01": ("CONTRACTS", ["P11-ENGINE-00"], "civil_sequence"),
    "META-02": ("CONTRACTS", ["P11-ENGINE-00"], "civil_jurisdiction"),
    "EXP-01": ("ACTIVATION", ["P11-ENGINE-01"], "employment"),
    "EXP-02": ("ACTIVATION", ["P11-ENGINE-01", "P11-ENGINE-02"], "care"),
    "EXP-03": ("ACTIVATION", ["P11-ENGINE-01", "P11-ENGINE-02", "META-01", "META-02"], "civil_return"),
    "EXP-04": ("ACTIVATION", ["P11-ENGINE-01"], "mobility_presence"),
    "EXP-05": ("SELECT_AND_ACTIVATE_ARC", ["P11-ENGINE-00"], "capability_ports"),
    "EXP-06": ("VALIDATION_AND_ACTIVATION", ["P11-ENGINE-00"], "relational_feedback"),
    "EXP-07": ("VALIDATION_AND_ACTIVATION", ["P11-ENGINE-01"], "resolution"),
    "EXP-08": ("VALIDATION", ["P11-ENGINE-02"], "portable_reference"),
    "EXP-09A": ("ACTIVATION", ["P11-ENGINE-01", "P11-ENGINE-02"], "shared_agenda"),
    "EXP-09B": ("HUMAN_VALIDATION", [], "human_sessions"),
    "IMP-01": ("DEPLOYMENT", ["P11-ENGINE-01", "P11-ENGINE-02"], "storage_profiles"),
    "IMP-02": ("INTEGRATION", ["P11-ENGINE-02", "EXP-04", "EXP-09A"], "world_services"),
}


def resolve_uids(opening, spec):
    supplied = [x for x in opening["uids"].split("|") if x]
    extras = spec["g4_anchor_uids"].get(opening["id"], [])
    return sorted(set(supplied + extras))


def build_plan(registry, spec, graph):
    tasks = []
    for task in spec["tasks"]:
        tasks.append({**task, "definition_source": "P11.v1 architecture", "execution": "NOT_EXECUTED_IN_P11"})
    for opening in registry.openings:
        identifier = opening["id"]
        stage, parents, area = G4_PLAN[identifier]
        files = [f"audit/implementation/{area}/contracts.json",
                 f"audit/implementation/{area}/acceptance_receipt.json",
                 f"tests/test_g5_{area}.py"]
        if identifier in {"SEL-01", "EXP-05"}:
            files[2] = f"audit/implementation/{area}/test_discriminators.py"
        if identifier == "EXP-09B":
            files = ["audit/implementation/human_sessions/protocol.md",
                     "audit/implementation/human_sessions/anonymized_receipt.json"]
        if identifier == "EXP-08":
            files.append("audit/implementation/portable_reference/native_scope.md")
        tasks.append({
            "id": identifier, "stage": stage, "uids": resolve_uids(opening, spec),
            "uid_selection": ("Par paire ou arc avec décision nécessaire" if identifier in {"SEL-01", "EXP-05"}
                              else "Ancrages G4 et contrats du profil"),
            "objective": opening["decision_enabled"], "owner": opening["owner"],
            "requires": parents, "runtime_premises": opening["missing_evidence"],
            "files": files, "acceptance": [opening["minimal_test"]],
            "evidence": [*json.loads(opening["proof_refs"]), "Reçu du nouveau contraste borné"],
            "blockers": [opening["selection_impact"], opening["missing_evidence"]],
            "classes_g4": opening["classes"].split("|"),
            "parallel": "Branche isolée après ses prérequis, avec des preuves réutilisables par jonction.",
            "git": f"audit/lh-impl-P11-{identifier}-v1",
            "definition_source": "P10 G4 " + identifier, "execution": "NOT_EXECUTED_IN_P11",
        })
    # Acquiring at pilot scope is independent of the confirmation on the composed ordinary world.
    human = next(t for t in tasks if t["id"] == "EXP-09B")
    human["conditional_requirements"] = {"CONFIRMATORY_INTEGRATED_CIRCUIT": ["EXP-09A", "P11-ENGINE-03"],
                                         "PILOT_EXISTING_SCENES": []}
    tech = next(t for t in tasks if t["id"] == "EXP-05")
    tech["conditional_requirements"] = {"RUN_OWNER_PORT_CONTRAST": ["P11-ENGINE-01"],
                                        "KEEP_UNPROVEN_ARC_DOCUMENTARY": []}
    selected = {task["id"] for task in tasks}
    require(len(selected) == len(tasks), "Tâches dupliquées")
    for task in tasks:
        require(set(task["uids"]) <= registry.uids, f"UID de tâche inconnu {task['id']}")
        require(all(task[k] for k in ("objective", "files", "acceptance", "evidence", "parallel", "git")),
                f"Tâche incomplète {task['id']}")
    pairs = [(parent, t["id"]) for t in tasks for parent in t["requires"]]
    all_pairs = pairs + [(parent, t["id"]) for t in tasks for deps in t.get("conditional_requirements", {}).values()
                         for parent in deps]
    topological = check_dag(selected, all_pairs)
    scc = graph["graphs"]
    return {
        "schema": "LH.P11.implementation_dag.v1", "version": "v1",
        "qualification": "Plan proposé pour construction après G5", "base": registry.source.pins["main"][0],
        "domains": spec["domains"], "increments": spec["increments"], "preferences": spec["preferences"],
        "first_launch": "P11-ENGINE-00", "tasks": tasks, "hard_precedence": [{"from": x, "to": y} for x, y in pairs],
        "topological_order_including_conditional": topological,
        "graph_basis": {"source": "dependency_analysis.json",
                        "candidate_structural_components": [len(x) for x in scc["structural_without_init"]["cycles"]],
                        "projection_cycles_after_temporal_review": len(scc["projection_g1r"]["cycles"]),
                        "execution_coupling": "By mechanism and bound instances"},
    }
