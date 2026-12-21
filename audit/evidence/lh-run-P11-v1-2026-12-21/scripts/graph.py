"""Recalculate the candidate graph and expose the boundary of execution evidence."""
from collections import Counter, defaultdict, deque

from common import require, sha256


STRUCTURAL = frozenset("""
transition_read projection previous_state compiled_port_read compiled_dependency read
write_proposal technology_hard_prerequisite_candidate candidate_read candidate_write_proposal
candidate_projection_result candidate_trigger candidate_emits_event candidate_action_request
candidate_event_handoff candidate_follow_up candidate_unresolved_read candidate_prerequisite_port
candidate_accelerator_port initialization initialization_context
""".split())
INIT = {"initialization", "initialization_context"}


def components(nodes, pairs):
    """Iterative Kosaraju, including self-loops in the cycle inventory."""
    forward = {node: [] for node in nodes}
    reverse = {node: [] for node in nodes}
    for left, right in sorted(pairs):
        forward[left].append(right)
        reverse[right].append(left)
    seen = set()
    order = []
    for node in sorted(nodes):
        if node in seen:
            continue
        seen.add(node)
        stack = [(node, iter(forward[node]))]
        while stack:
            cursor, children = stack[-1]
            child = next(children, None)
            if child is None:
                order.append(cursor)
                stack.pop()
            elif child not in seen:
                seen.add(child)
                stack.append((child, iter(forward[child])))
    seen.clear()
    groups = []
    for node in reversed(order):
        if node in seen:
            continue
        linked = []
        work = [node]
        seen.add(node)
        while work:
            cursor = work.pop()
            linked.append(cursor)
            for child in reverse[cursor]:
                if child not in seen:
                    seen.add(child)
                    work.append(child)
        groups.append(sorted(linked))
    return sorted(groups, key=lambda group: (len(group), group))


def SCC_summary(nodes, pairs):
    groups = components(nodes, pairs)
    index = {node: n for n, group in enumerate(groups) for node in group}
    dag = sorted({(index[left], index[right]) for left, right in pairs if index[left] != index[right]})
    check_dag(range(len(groups)), dag)
    return {
        "edges_distinct_pairs": len(pairs),
        "components": len(groups),
        "cycles": [group for group in groups if len(group) > 1],
        "self_dependencies": sorted(left for left, right in pairs if left == right),
        "condensation": {"nodes": list(enumerate(groups)), "edges": dag, "acyclic": True},
    }


def check_dag(nodes, pairs):
    inbound = dict.fromkeys(nodes, 0)
    followers = {node: set() for node in inbound}
    for left, right in pairs:
        require(left in inbound and right in inbound and left != right, f"Arc de DAG invalide {left} {right}")
        if right not in followers[left]:
            followers[left].add(right)
            inbound[right] += 1
    ready = deque(sorted(node for node, degree in inbound.items() if not degree))
    visit = []
    while ready:
        node = ready.popleft()
        visit.append(node)
        for right in sorted(followers[node]):
            inbound[right] -= 1
            if inbound[right] == 0:
                ready.append(right)
    require(len(visit) == len(inbound), "Cycle entre tâches ou composantes")
    return visit


def predecessors(roots, pairs):
    reverse = defaultdict(set)
    for left, right in pairs:
        reverse[right].add(left)
    seen = set(roots)
    work = list(roots)
    while work:
        for parent in reverse[work.pop()]:
            if parent not in seen:
                seen.add(parent)
                work.append(parent)
    return seen


def build_graph(source, items, vertical_roots):
    nodes = set(items)
    edge_rows = source.get("g2", "dependency_edges.csv", "csv")
    old = source.get("g2", "scc_plan.json")
    overlay = source.get("g1r", "temporal_overlay.jsonl", "jsonl")
    temporal_roles = defaultdict(set)
    for row in overlay:
        key = row["from_uid"], row["to_uid"], row["original_edge_type"], row["original_temporal"]
        temporal_roles[key].add(row["temporal_role"])

    edges = []
    ids = set()
    relation_pairs = defaultdict(set)
    for row_number, edge in enumerate(edge_rows, 1):
        left, right, kind, temporal = (edge[k] for k in ("from_uid", "to_uid", "type", "temporal"))
        require(left in nodes and right in nodes, f"Arête orpheline {left} {right}")
        stable = "|".join((left, right, kind, temporal, edge["source"]))
        identity = "g2:edge:" + sha256(stable.encode())[:24]
        require(identity not in ids, f"Arête dupliquée {stable}")
        ids.add(identity)
        roles = sorted(temporal_roles[left, right, kind, temporal])
        phase = "DOCUMENTARY"
        if kind in INIT:
            phase = "INITIALIZATION_CANDIDATE"
            relation_pairs["initialization"].add((left, right))
        elif kind == "projection" or "SAME_INSTANT_VIEW_INPUT" in roles:
            phase = "PROJECTION_CANDIDATE"
            relation_pairs["projection_g1r"].add((left, right))
        elif kind in STRUCTURAL:
            phase = "TEMPORAL_OR_BINDING_CANDIDATE"
        if kind in STRUCTURAL:
            relation_pairs["structural"].add((left, right))
            if kind not in INIT:
                relation_pairs["structural_without_init"].add((left, right))
        if kind == "projection" or (kind == "compiled_port_read" and temporal == "projection"):
            relation_pairs["projection_g2"].add((left, right))
        require(edge["causal_validated"] == "false", f"Qualification G2 inattendue {identity}")
        relation_pairs["all"].add((left, right))
        edges.append({**edge, "edge_id": identity, "phase_g5": phase,
                      "temporal_roles_g1r": roles, "runtime_production": "NOT_PROVEN",
                      "selection_force": "NONE_WITHOUT_SCOPED_OWNER_CONTRACT",
                      "locator": source.ref("g2", "dependency_edges.csv", data_row=row_number)})
    missing_roles = set(temporal_roles) - {
        (edge["from_uid"], edge["to_uid"], edge["type"], edge["temporal"]) for edge in edge_rows}
    require(not missing_roles, f"Rôles G1R sans arête source {sorted(missing_roles)}")
    calc = {name: SCC_summary(nodes, relation_pairs[name])
            for name in ("all", "structural_without_init", "projection_g2", "projection_g1r", "initialization")}
    roots = old["protected_and_M_dependency_closure"]["roots"]
    closure = predecessors(roots, relation_pairs["structural"])
    expected = old["protected_and_M_dependency_closure"]["members"]
    require(closure == set(expected), "Dérive de fermeture du G2 immuable")
    vertical = predecessors(vertical_roots, relation_pairs["structural"])
    return edges, overlay, {
        "scope": "Fermeture de registre candidate. Les arêtes d'exécution de production attendent preuve d'instance.",
        "counts_by_type": dict(Counter(row["type"] for row in edges)),
        "temporal_roles_counts": dict(Counter(row["temporal_role"] for row in overlay)),
        "graphs": calc,
        "g2_protected_and_M": {"roots": roots, "members": sorted(closure)},
        "vertical_candidate": {
            "roots": sorted(vertical_roots), "members": sorted(vertical),
            "open_items": [], "instance_closure": "OPEN_TYPED_BOUNDARIES_REPORTED"
        },
        "certified_production_edges": 0,
    }
