"""Rebind exact upstream actions to benchmark-only storage namespaces."""
from copy import deepcopy
import json
import random
from time import perf_counter_ns, process_time_ns

from store import apply, canonical, diff


def operation(path, value):
    return ["set", path, value]


def ledger_operations(root, row):
    """Derive writes from the committed business command and its assigned values."""
    out = row["after"]
    fields = [operation(root + ["now"], out["now"])]
    if row["operation"] == "transfer":
        fields.extend(operation(root + ["cells", key], out["cells"][key]) for key in sorted(row["owners"]))
        fields.append(operation(root + ["authority_transfers"], out["authority_transfers"]))
    else:
        fields.extend(operation(root + ["cells", key], out["cells"][key])
                      for key in sorted(row["proposal"]["updates"]))
        occurrence = row["proposal"]["occurrence"]
        fields.append(operation(root + ["committed", occurrence], out["committed"][occurrence]))
        if add := row["keywords"].get("add"):
            fields.append(operation(root + ["pending", add["id"]], out["pending"][add["id"]]))
        if finish := row["keywords"].get("finish"):
            fields.append(["del", root + ["pending", finish]])
    return fields


def clocked(fn):
    before_wall = perf_counter_ns()
    before_cpu = process_time_ns()
    value = fn()
    return value, {"cpu_ns": process_time_ns() - before_cpu, "wall_ns": perf_counter_ns() - before_wall}


def build(cases, shape, seed):
    rng = random.Random(seed)
    n = shape["detail"]
    keys = [str(i) for i in range(n)]
    lanes = [(name, rep, epoch, events)
             for epoch in range(shape["epochs"])
             for rep in range(shape["circuit_lanes"])
             for name, events in sorted(cases.items())]
    initial = {
        "detail": {i: {"edges": rng.sample(keys, shape["degree"]), "amount": rng.randrange(100)} for i in keys},
        "anchors": {str(i): {"existing_anchor": True, "open_quantity": i + 1} for i in range(shape["anchors"])},
        "cohorts": {str(i): {"count": i + 1, "joint_cells": [i, 1]} for i in range(shape["cohorts"])},
        "circuit": {}
    }
    for name, rep, epoch, events in lanes:
        initial["circuit"][f"{name}/{epoch}/{rep}"] = deepcopy(events[0]["before"])
    state = initial
    updates = []
    for name, rep, epoch, events in lanes:
        lane = f"{name}/{epoch}/{rep}"
        for event in events:
            following = state | {"circuit": state["circuit"] | {lane: event["after"]}}
            fact = deepcopy(event["fact"])
            # Wrapper dates order independent fixture lanes. Native source dates remain on the state and raw trace.
            # The linked notice has already been lawfully received in the upstream civil fixture.
            tick = len(updates) + 1
            if audience := fact.get("audience"):
                fact["fixture_audience_native_time"] = audience
                fact["audience"] = {actor: tick + 2 for actor in audience}
                del fact["notice"]
            prefix = ["circuit", lane]
            updates.append({"name": f"{lane}/{event['id']}", "category": name, "tick": tick,
                            "before": state, "after": following, "fact": fact, "event": event, "path": prefix})
            state = following
    return initial, updates


def check_pairs(initial, updates):
    state = initial
    for row in updates:
        business = ledger_operations(row["path"], row["event"])
        generic = diff(row["before"], row["after"])
        wanted = canonical(row["after"])
        if canonical(apply(state, business)) != wanted or canonical(apply(state, generic)) != wanted:
            raise ValueError(f"delta disagreement: {row['name']}")
        state = row["after"]
    return state


def native_packet(initial, updates):
    return {"initial": initial, "transactions":
            [{"operations": ledger_operations(row["path"], row["event"]), "fact": row["fact"]}
             for row in updates], "population": "synthetic wrapper for locked P05-J command stream",
            "reader": "p", "as_of": len(updates)}
