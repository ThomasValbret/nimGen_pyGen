"""Reconcile observed dependencies by port and occurrence before computing SCCs."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


INPUT_PORTS = {
    ("A.care", "A.effect"): "pending_care_effect",
    ("A.need", "D.care"): "care_demand",
    ("B.learning", "F/H.use"): "skill_version",
    ("B.learning", "I.capacity"): "prior_skill_for_follow_on_view",
    ("B.option", "D.activity"): "action_proposal",
    ("C.receive", "B.option"): "received_decision_for_option_view",
    ("C.receive", "Xp.report"): "received_activity_evidence",
    ("D.activity", "C.receive"): "activity_message",
    ("D.care", "A.care"): "approved_care_allocation",
    ("D.care", "H.dispatch"): "scheduled_care_for_transport",
    ("E.present", "A.care"): "physical_presence",
    ("F.delivery", "D.consume"): "received_household_quantity",
    ("F.reserve", "F.delivery"): "reservation_terms",
    ("F.reserve", "H.dispatch"): "reserved_cargo",
    ("G.notify", "C.receive"): "decision_message",
    ("G.process", "G.notify"): "normative_decision",
    ("G.right", "D.care"): "care_mandate",
    ("G.right", "F.reserve"): "reservation_mandate",
    ("G.right", "I.capacity"): "admission_right",
    ("H.advance", "A.care"): "physical_custody_of_care_kit",
    ("H.advance", "E.present"): "physical_arrival",
    ("H.advance", "F.delivery"): "authenticated_cargo_arrival",
    ("H.advance", "H.advance"): "prior_progress",
    ("H.advance", "Xw.access"): "civil_observation_context",
    ("H.dispatch", "H.advance"): "dispatch_state",
    ("I.capacity", "I.practice"): "enrolled_place",
    ("I.practice", "B.learning"): "completed_practice",
    ("Xp.report", "G.process"): "case_proposal",
}
OUTPUT_PORTS = {
    "A.care": "care_commitment",
    "A.effect": "body_after_effect",
    "A.need": "declared_assistance_need",
    "B.learning": "updated_skill",
    "D.activity": "scheduled_activity_occurrence",
    "D.care": "allocation_or_uncovered_need",
    "D.consume": "household_ration",
    "E.present": "presence_and_residence_view",
    "F/H.use": "local_capability",
    "F.delivery": "delivery_and_settlement",
    "F.reserve": "cargo_reservation",
    "G.notify": "delivered_notice",
    "G.process": "dated_decision",
    "G.right": "permission_for_declared_act",
    "H.advance": "trip_progress_or_arrival",
    "H.dispatch": "dispatch_or_refusal",
    "I.practice": "completed_practice_receipt",
    "Xp.report": "case_proposal",
    "Xw.access": "civil_service_access_view",
}


def output_port(row):
    node, observed = row["node"], row["observed"]
    if node == "I.capacity":
        return "follow_on_eligibility_view" if "eligible_follow_on" in observed else "enrolment"
    if node == "C.receive":
        return "notice_receipt" if "received_notice" in observed else "activity_evidence_receipt"
    if node == "B.option":
        return "option_view_after_notice" if isinstance(observed, dict) and "new_view" in observed else "action_proposal"
    return OUTPUT_PORTS[node]


def components(vertices, pairs):
    adjacent = {vertex: set() for vertex in vertices}
    for producer, consumer in pairs:
        adjacent[producer].add(consumer)
    seen = set()
    groups = []
    reach = {}
    for vertex in sorted(vertices):
        stack, visited = [vertex], {vertex}
        while stack:
            for neighbor in adjacent[stack.pop()] - visited:
                visited.add(neighbor)
                stack.append(neighbor)
        reach[vertex] = visited
    for vertex in sorted(vertices):
        if vertex not in seen:
            group = sorted(other for other in reach[vertex] if vertex in reach[other])
            seen.update(group)
            if len(group) > 1 or vertex in adjacent[vertex]:
                groups.append(group)
    return groups


def reconstruct(raw):
    traces = json.loads((raw / "traces_raw.json").read_text())
    old_graph = json.loads((raw / "dependency_graph.json").read_text())
    located = {}
    for scenario, occurrences in traces.items():
        for sequence, row in enumerate(occurrences):
            occurrence = row["occurrence"]
            assert occurrence == f"{scenario}/{sequence}" and occurrence not in located
            located[occurrence] = (scenario, sequence, row)

    edges = []
    port_graph = defaultdict(Counter)
    port_same_time = set()
    vertices = {f'{row["node"]}.out.{output_port(row)}' for _, _, row in located.values()}
    for previous in old_graph["edges"]:
        st, si, source = located[previous["source_occurrence"]]
        tt, ti, target = located[previous["target_occurrence"]]
        names = source["node"], target["node"]
        source_time, target_time = source["time_us"], target["time_us"]
        assert names == (previous["source"], previous["target"])
        assert (source_time, target_time) == (previous["source_time_us"], previous["target_time_us"])
        assert st == tt and si < ti and source_time <= target_time
        upstream = f"{names[0]}.out.{output_port(source)}"
        incoming = f"{names[1]}.in.{INPUT_PORTS[names]}"
        downstream = f"{names[1]}.out.{output_port(target)}"
        temporal = "SAME_TIME_ORDERED" if source_time == target_time else "EARLIER_OCCURRENCE"
        role = "READ_ONLY_CONTEXT" if names == ("H.advance", "Xw.access") else "DATA_DEPENDENCY"
        vertices.add(incoming)
        port_graph[(upstream, incoming)][temporal] += 1
        port_graph[(incoming, downstream)]["ADAPTER_EVALUATION"] += 1
        port_same_time.add((incoming, downstream))
        if temporal == "SAME_TIME_ORDERED":
            port_same_time.add((upstream, incoming))
        edges.append({
            "scenario": st, "source_occurrence": source["occurrence"],
            "target_occurrence": target["occurrence"], "source_sequence": si, "target_sequence": ti,
            "source_time_us": source_time, "target_time_us": target_time, "source_port": upstream,
            "target_port": incoming, "target_output": downstream, "type": role, "temporal": temporal,
        })
    assert {tuple((ob["source"], ob["target"])) for ob in old_graph["edges"]} == INPUT_PORTS.keys()
    assert len(edges) == len({(edge["source_occurrence"], edge["target_occurrence"]) for edge in edges})
    return {
        "profile": "P05-J.reference.v1",
        "scope": "dependencies attested by executable benchmark traces, with fixture-local ports",
        "execution_occurrences": len(located),
        "data_dependencies": len(edges),
        "source_adapter_scc": old_graph["all_dependencies_scc"],
        "typed_port_scc": components(vertices, port_graph),
        "typed_same_time_scc": components(vertices, port_same_time),
        "occurrence_graph_has_cycle": False,
        "ports": sorted(vertices),
        "port_arcs": [{"source": pair[0], "target": pair[1], "observations": counts}
                      for pair, counts in sorted(port_graph.items())],
        "observed_edges": edges,
        "limits": [
            "The sequence is trace instrumentation order. It does not record runtime scheduler microsteps.",
            "A later eligibility view was observed without renewed enrollment or practice.",
            "Procedure feedback reached an option view without a subsequent action in the recorded scenarios.",
            "Care follows declared need. There is no observed A.effect to A.need return on these ports.",
            "A civil view reads transport context. There is no reverse transport command from that view.",
            "G2 structural SCC and bindings absent from traces remain open.",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    args = parser.parse_args()
    print(json.dumps(reconstruct(args.raw), indent=2, sort_keys=True))
