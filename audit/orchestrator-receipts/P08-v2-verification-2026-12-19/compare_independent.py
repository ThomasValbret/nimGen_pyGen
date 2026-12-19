"""Reconcile two independent runs without comparing timing or scheduler arrival order."""
import json
from pathlib import Path
import sys

first, second = map(Path, sys.argv[1:3])


def read(root, name):
    return json.loads((root / name).read_bytes())


def rows(root):
    identity = ("state_hash", "prefix_hash", "query_hash", "rows", "suffix_rows", "counts",
                "logical_journal_payload", "logical_facts", "logical_checkpoints")
    return {(r["shape"]["name"], r["variant"], r["seed"], r["block"]):
            [r[k] for k in identity] + [r["storage_before"]["file_bytes"], r["storage_after_compaction"]["file_bytes"]]
            for r in read(root, "storage_raw.json")}


def native(root):
    raw = read(root, "native_runs.json")
    assert len(raw["builds"]) == 8 and all(x["exit"] == 0 for x in raw["builds"])
    return {(r["target"], r["repetition"]): (r["normalized_hash"],r["expected"]) for r in raw["runs"]}


def market(root):
    raw = read(root, "contention.json")
    trials = raw["local_trials"]
    assert len(trials) == 14
    for sample in trials:
        winner = sample["winner"]
        assert sample["outcomes"][winner] == "committed"
        assert sorted(sample["outcomes"].values()) == ["committed", "stale state or commit date"]
        assert sample["head"][0] == 1
    return raw["semantic_batch"], [r["winner"] for r in trials]


a = rows(first)
assert len(a) == 192 and a == rows(second)
b = native(first)
assert len(b) == 19 and b == native(second)
codes = [[(r["test"],r["pass"]) for r in read(c, "checks.json")] for c in (first,second)]
assert len(codes[0]) == 264 and codes[0] == codes[1] and all(ok for _,ok in codes[0])
old, old_winners = market(first)
new, new_winners = market(second)
assert old == new and old_winners[:2] == new_winners[:2]
print(json.dumps({"independent_checks":len(codes[0]),"paired_storage_executions_matching":len(a),
                  "matching_native_results":len(b),"local_winners_first":old_winners,
                  "local_winners_independent":new_winners,"market_semantic_batch_exact":True,
                  "timing_identity_asserted":False,"scientific_status":"PARTIAL"}, indent=2))
