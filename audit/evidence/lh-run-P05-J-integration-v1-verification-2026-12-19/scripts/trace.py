"""Trace typed data dependencies in the executed circuits and recompute SCC."""
from dataclasses import dataclass
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from ledger import canonical, require, sha, stamp


@dataclass(frozen=True)
class Occurrence:
    node: str
    tick: int
    occurrence: str


class Trace:
    def __init__(self, scenario, contracts):
        self.scenario = scenario
        self.contracts = contracts
        self.rows = []
        self.edges = []

    def node(self, node, tick, value, *inputs, reconsidered=None):
        require(node in self.contracts, f"undeclared adapter: {node}")
        output = Occurrence(node, tick, f"{self.scenario}/{len(self.rows)}")
        for parent in inputs:
            require(parent.tick <= tick, "future input")
            self.edges.append({"source": parent.node, "target": node,
                               "source_occurrence": parent.occurrence, "target_occurrence": output.occurrence,
                               "source_time_us": stamp(parent.tick)[0], "target_time_us": stamp(tick)[0],
                               "kind": "SAME_TIME" if parent.tick == tick else "PREVIOUS_OR_DELIVERED",
                               "source_port": self.contracts[parent.node]["output"],
                               "target_port": self.contracts[node]["inputs"]})
        self.rows.append({"node": node, "time_us": stamp(tick)[0], "occurrence": output.occurrence,
                          "observed": value, "reconsidered": reconsidered})
        return output


def load_references(root):
    modules = {}
    manifest = json.loads((root / "input_manifest.json").read_text())
    root_paths = {row["sha256"] for row in manifest["opened_files"]}
    for path in sorted((root / "data/reference").glob("*.py")):
        require(hashlib.sha256(path.read_bytes()).hexdigest() in root_paths, f"reference changed: {path.name}")
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        modules[path.stem] = mod
    return modules


def graph(traces):
    nodes = set()
    edges = [edge for trace in traces for edge in trace.edges]
    for trace in traces:
        nodes.update(row["node"] for row in trace.rows)

    def compute(subset):
        out = {node: set() for node in nodes}
        for source, target in subset:
            out[source].add(target)

        def reachable(start):
            visited, pending = {start}, [start]
            while pending:
                node = pending.pop()
                for neighbor in sorted(out[node] - visited):
                    visited.add(neighbor)
                    pending.append(neighbor)
            return visited

        closure = {node: reachable(node) for node in out}
        pending = set(nodes)
        groups = []
        while pending:
            node = min(pending)
            group = sorted(q for q in closure[node] if node in closure[q])
            pending.difference_update(group)
            if len(group) > 1 or node in out[node]:
                groups.append(group)
        return groups

    all_pairs = {(edge["source"], edge["target"]) for edge in edges}
    instantaneous = {(edge["source"], edge["target"]) for edge in edges if edge["kind"] == "SAME_TIME"}
    return {"scope": "dependencies actually observed on the bounded circuits, aggregated by port adapter",
            "nodes": sorted(nodes), "edges": edges, "all_dependencies_scc": compute(all_pairs),
            "same_physical_time_scc": compute(instantaneous), "digest": sha(edges)}
