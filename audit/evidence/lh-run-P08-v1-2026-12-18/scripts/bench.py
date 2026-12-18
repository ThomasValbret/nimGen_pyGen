"""Paired, fresh-process microbenchmarks of declared P08 fixture charges."""
import argparse
from copy import deepcopy
import csv
import heapq
import itertools
import math
import json
from pathlib import Path
import random
import resource
import statistics
import subprocess
import sys
import time

from store import Store, canonical, state_hash

SELF = Path(__file__).resolve()


def working_set():
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1])
    return None


def footprint(path):
    files = [path, path.with_name(path.name + "-wal"), path.with_name(path.name + "-shm")]
    stat = [file.stat() if file.exists() else None for file in files]
    return {"main": stat[0].st_size, "wal": stat[1].st_size if stat[1] else 0,
            "shm": stat[2].st_size if stat[2] else 0,
            "allocated": sum(s.st_blocks * 512 for s in stat if s)}


def storage(args, path):
    rng = random.Random(args["seed"])
    persons = {str(i): {"stock": 10, "load": 0, "neighbors": rng.sample(range(args["detailed"]), args["degree"])}
               for i in range(args["detailed"])}
    state = {"people": persons, "anchors": {str(i): {"promise": i % 3} for i in range(args["anchored"])},
             "cohorts": {str(i): 10 for i in range(args["cohorts"])}, "year": 0}
    baseline_rss = working_set()
    db = Store(path, create=True, initial=state, period=args["period"], index=args["index"])
    logical_input = len(canonical(state))
    commit_ns = []
    count = args["commits"]
    # Deliberately reopen at a seven-entry suffix in the delta profile.
    cut = count - (16 - args["target_suffix"])
    reopen_samples = []
    cpu_start, wall_start = time.process_time_ns(), time.perf_counter_ns()
    for iteration in range(count):
        following = deepcopy(state)
        following["people"][str(rng.randrange(args["detailed"]))]["load"] += 1
        if args.get("years"):
            following["year"] = (iteration + 1) // 4
        audience = {"reader": iteration + 9} if iteration % 8 == 0 else {}
        fact = {"audience": audience, "public": {"sequence": iteration}, "kind": "storage-fixture"}
        logical_input += len(canonical(fact))
        start = time.perf_counter_ns()
        db.append(str(iteration), state, following, iteration, fact)
        commit_ns.append(time.perf_counter_ns() - start)
        state = following
        if iteration + 1 == cut:
            db.close()
            start = time.perf_counter_ns()
            db = Store(path)
            reopened = db.restore()
            suffix_reopen_ns = time.perf_counter_ns() - start
            suffix_rows = cut - db.db.execute("SELECT max(seq) FROM checkpoints").fetchone()[0]
            assert suffix_rows == (args["target_suffix"] if args["period"] == 16 else 0)
            assert state_hash(reopened) == state_hash(state)
            reopen_samples.append({"cut": cut, "suffix_rows": suffix_rows, "reopen_ns": suffix_reopen_ns})
    wall, cpu = time.perf_counter_ns() - wall_start, time.process_time_ns() - cpu_start
    size = footprint(path)
    logical_journal = db.db.execute("SELECT sum(length(payload) + length(fact)) FROM journal").fetchone()[0]
    logical_checkpoints = db.db.execute("SELECT sum(length(state)) FROM checkpoints").fetchone()[0]
    suffix = count - db.db.execute("SELECT max(seq) FROM checkpoints").fetchone()[0]
    close_start = time.perf_counter_ns()
    db.close()
    close_ns = time.perf_counter_ns() - close_start
    reopen_start = time.perf_counter_ns()
    db = Store(path)
    restored = db.restore()
    final_reopen_ns = time.perf_counter_ns() - reopen_start
    query_ns = []
    queries = []
    for query in range(24):
        start = time.perf_counter_ns()
        queries.append(db.visible("reader", max(0, count - query)))
        query_ns.append(time.perf_counter_ns() - start)
    assert db.verify_archive() == count
    state_digest = state_hash(state)
    assert state_hash(restored) == state_digest
    prefix = db.head()[1]
    gc_start = time.perf_counter_ns()
    db.compact()
    compact_ns = time.perf_counter_ns() - gc_start
    assert db.restore() == restored and db.verify_archive() == count
    final_size = footprint(path)
    db.close()
    return args | {"cpu_ns": cpu, "wall_ns": wall, "rss_start_kib": baseline_rss,
                   "rss_peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   "size": size, "post_compaction_size": final_size, "logical_journal_payload_fact": logical_journal,
                   "logical_checkpoint_state": logical_checkpoints, "logical_input_state_and_facts": logical_input,
                    "restore_suffix": suffix, "closing_ns": close_ns, "final_reopen_ns": final_reopen_ns,
                   "intermediate_reopen": reopen_samples[0], "reopen_ns": reopen_samples[0]["reopen_ns"],
                   "intermediate_restore_suffix": reopen_samples[0]["suffix_rows"], "compact_ns": compact_ns,
                   "state_hash": state_digest, "prefix_hash": prefix, "query_hash": state_hash(queries),
                   "commit_ns": commit_ns, "query_ns": query_ns,
                   "durability_mode": "WAL/FULL/no-autocheckpoint; close/reopen with warm OS cache"}


def schedules(args):
    rng = random.Random(args["seed"])
    n = args["events"]
    slots = n * 32 if args["distribution"] == "sparse" else max(1, n // 64)
    events = [(rng.randrange(slots), rng.randrange(3), ordinal) for ordinal in range(n)]
    start, cpu = time.perf_counter_ns(), time.process_time_ns()
    if args["method"] == "heap":
        heapq.heapify(events)
        emitted = [heapq.heappop(events) for _ in range(n)]
    else:
        emitted = sorted(events)
    elapsed_wall, elapsed_cpu = time.perf_counter_ns() - start, time.process_time_ns() - cpu
    return args | {"cpu_ns": elapsed_cpu, "wall_ns": elapsed_wall, "state_hash": state_hash(emitted)}


def structures(args):
    n = args["detailed"]
    rng = random.Random(args["seed"])
    rows = [{"stock": rng.randrange(1000), "load": rng.randrange(1000)} for _ in range(n)]
    stocks, loads = [r["stock"] for r in rows], [r["load"] for r in rows]
    start, cpu = time.perf_counter_ns(), time.process_time_ns()
    if args["method"] == "objects":
        for _ in range(120):
            for row in rows:
                row["load"] += row["stock"] // 10
    else:
        for _ in range(120):
            for i, stock in enumerate(stocks):
                loads[i] += stock // 10
    elapsed_wall, elapsed_cpu = time.perf_counter_ns() - start, time.process_time_ns() - cpu
    normalized = rows if args["method"] == "objects" else [dict(stock=s, load=l) for s, l in zip(stocks, loads)]
    return args | {"cpu_ns": elapsed_cpu, "wall_ns": elapsed_wall, "state_hash": state_hash(normalized),
                   "scope": "dense kernel, conversions excluded, no deployed ECS"}


def percentile(samples, ratio):
    ranked = sorted(samples)
    return ranked[min(len(ranked) - 1, max(0, math.ceil(len(ranked) * ratio) - 1))]


def summarized(group):
    shared = ("kind", "label", "method", "detailed", "anchored", "cohorts", "degree", "events", "years",
              "distribution", "commits", "period", "index")
    row = {k: group[0].get(k, "") for k in shared}
    row["repetitions"] = len(group)
    row["seeds"] = ",".join(str(item["seed"]) for item in group)
    for k in ("cpu_ns", "wall_ns", "rss_start_kib", "rss_peak_kib", "logical_journal_payload_fact",
              "logical_checkpoint_state", "reopen_ns", "final_reopen_ns", "compact_ns", "closing_ns", "restore_suffix", "intermediate_restore_suffix"):
        values = [item[k] for item in group if item.get(k) is not None]
        if values:
            row[k + "_median"] = statistics.median(values)
            row[k + "_min"] = min(values)
            row[k + "_max"] = max(values)
    for k in ("main", "wal", "shm", "allocated"):
        if "size" in group[0]:
            row[k + "_bytes_median"] = statistics.median(item["size"][k] for item in group)
            row[k + "_bytes_after_compaction_median"] = statistics.median(item["post_compaction_size"][k] for item in group)
    for k in ("commit_ns", "query_ns"):
        samples = list(itertools.chain.from_iterable(item.get(k, []) for item in group))
        if samples:
            row[k + "_n"] = len(samples)
            row[k + "_p50"] = percentile(samples, 0.5)
            if len(samples) >= 100:
                row[k + "_p95"] = percentile(samples, 0.95)
            row[k + "_max"] = max(samples)
    if row["years"]:
        row["cpu_ns_per_virtual_year_median"] = row["cpu_ns_median"] / row["years"]
    return row


def run(plan, out, scratch):
    prereg = plan["benchmarks"]
    groups = []
    for shape in prereg["fixture_shapes"]:
        for period, index in [(1, True), (16, True), (16, False)]:
            groups.append({"kind": "storage", "method": "snapshot_each" if period == 1 else "delta",
                           **shape, "period": period, "index": index})
    for n, d, method in itertools.product(prereg["scheduler_counts"], prereg["scheduler_distribution"], ("heap", "sort")):
        groups.append({"kind": "scheduling", "label": "preknown_deadlines", "events": n,
                       "distribution": d, "method": method})
    for n, method in itertools.product((256, 4096), ("objects", "columns")):
        groups.append({"kind": "layout", "label": "dense_update_kernel", "detailed": n, "method": method})
    for years in prereg["long_horizon_years"]:
        shape = prereg["fixture_shapes"][0]
        groups.append({"kind": "storage", **shape, "label": "synthetic_calendar",
                       "method": "delta", "period": 16, "index": True, "commits": 4 * years, "years": years})
    raw, summary, comparisons = [], [], {}
    for ordinal, group in enumerate(groups):
        runs = []
        for seed in prereg["seeds"]:
            path = scratch / f"metric-{ordinal}-{seed}.db"
            args = group | {"seed": seed}
            if args["kind"] == "storage":
                args["target_suffix"] = prereg["restore_tail_commits"]
            proc = subprocess.run([sys.executable, "-B", str(SELF), canonical(args).decode(), str(path)],
                                  check=True, capture_output=True, timeout=100)
            result = json.loads(proc.stdout)
            runs.append(result)
            key = canonical({k: v for k, v in args.items() if k not in {"method", "period", "index"}})
            expected = (result["state_hash"], result.get("query_hash"))
            if key in comparisons and comparisons[key] != expected:
                raise ValueError(f"paired benchmark mismatched {args}")
            comparisons[key] = expected
        raw += runs
        summary.append(summarized(runs))
    with (out / "benchmark_raw.json").open("w") as file:
        json.dump(raw, file, indent=2, sort_keys=True)
        file.write("\n")
    with (out / "benchmark_P08.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(dict.fromkeys(k for row in summary for k in row)))
        writer.writeheader()
        writer.writerows(summary)
    return {"executions": len(raw), "comparison_groups": len(comparisons), "summary_rows": len(summary)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("case")
    cli.add_argument("state")
    argv = cli.parse_args()
    args = json.loads(argv.case)
    if args["kind"] == "storage":
        response = storage(args, Path(argv.state))
    elif args["kind"] == "scheduling":
        response = schedules(args)
    else:
        response = structures(args)
    print(canonical(response).decode())
