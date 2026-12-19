"""Estimate scoped paired contrasts. Input durations remain in the raw receipts."""
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(sys.argv[1]).resolve()


def read(name):
    return json.loads((ROOT / name).read_bytes())


def metrics(group):
    return {key: median(fn(row) for row in group) for key, fn in TERMS.items()}


def shape(row):
    return row["shape"]["name"], row["variant"], row["seed"]


TERMS = {
    "cpu_ns": lambda r: r["duration"]["cpu_ns"],
    "wall_ns": lambda r: r["duration"]["wall_ns"],
    "allocated_before_bytes": lambda r: r["storage_before"]["physical_allocated_bytes"],
    "allocated_after_bytes": lambda r: r["storage_after_compaction"]["physical_allocated_bytes"],
    "checkpoint_logical_bytes": lambda r: r["logical_checkpoints"],
    "payload_logical_bytes": lambda r: r["logical_journal_payload"],
    "producer_cpu_ns": lambda r: sum(r["vectors"]["delta_cpu_ns"]),
    "rss_start_kib": lambda r: r["rss_start_kib"],
    "rss_peak_kib": lambda r: r["rss_peak_kib"],
    "commits_per_second": lambda r: r["rows"] * 10**9 / r["duration"]["wall_ns"],
}

storage = read("evidence/raw/storage_raw.json")
groups = defaultdict(list)
for row in storage:
    groups[shape(row)].append(row)
paired = []
for name, variant, seed in sorted(groups):
    if name == "reference":
        continue
    base = metrics(groups["reference", variant, seed])
    changed = metrics(groups[name, variant, seed])
    paired.append((name, variant, {key: changed[key] - base[key] for key in TERMS}))
contrasts = [{"shape": name, "variant": variant,
              "median_change_against_same_seed_reference": {
                  key: median(values[key] for a, b, values in paired if (a, b) == (name, variant))
                  for key in TERMS}}
             for name, variant in sorted({(name, variant) for name, variant, _ in paired})]

# build() in the locked parent orders identical circuit sequences lexicographically
# within each lane. The captured source commands fix the counts per circuit.
commands = read("evidence/parent_replay/p05j_commands.json")
cycle = [family for family in sorted(commands) for _ in commands[family]]
cost = defaultdict(list)
for row in storage:
    if row["shape"]["name"] != "reference":
        continue
    samples = row["vectors"]["delta_cpu_ns"]
    assert len(samples) == row["rows"] and len(samples) % len(cycle) == 0
    for family, duration in zip(cycle * (len(samples) // len(cycle)), samples):
        cost[row["variant"], family].append(duration)
event_medians = [{"variant": variant, "circuit": family, "samples": len(values),
                  "producer_cpu_ns_median": median(values)}
                 for (variant, family), values in sorted(cost.items())]

long_runs = read("evidence/parent_replay/horizon_runs.json")
horizons = []
for year in (100, 200):
    group = [r for r in long_runs if r["years"] == year]
    horizons.append({"years": year, "n": len(group), "agents": 2,
                     "cpu_seconds_median": median(r["cpu_s"] for r in group),
                     "wall_seconds_median": median(r["wall_s"] for r in group),
                     "rss_child_max_kib_median": median(r["exec"]["maxrss_kib"] for r in group),
                     "trace_bytes": group[0]["trace_bytes"], "state_hash": group[0]["state_hash"],
                     "trace_hash": group[0]["trace_hash"]})

actions = read("evidence/parent_replay/p07_benchmark_raw.json")
latencies = []
for variant, action in sorted({(r["variant"], r["action"]) for r in actions}):
    samples = [r for r in actions if (r["variant"], r["action"]) == (variant, action)]
    columns = ("action_time", "commit_time", "warm_reopen", "view_time")
    latencies.append({"variant": variant, "action": action, "n": len(samples),
                      "p50_wall_ns_by_stage": {
                          k: median(r[k]["wall_ns"] for r in samples) for k in columns},
                      "pmax_wall_ns_by_stage": {
                          k: max(r[k]["wall_ns"] for r in samples) for k in columns}})
with (ROOT / "benchmark_P08.csv").open() as stream:
    storage_summary = list(csv.DictReader(stream))

parent = "https://github.com/ThomasValbret/nimGen_pyGen/tree/7dc8988f7d4a9c2351cd52c7734c1c22a1a53d81/audit/evidence/lh-run-P08-v2-2026-12-19"
result = {
    "status": "CONDITIONAL_LOCAL_WORKLOADS",
    "units": "nanoseconds, bytes, KiB and durable engagements per wall second except where named",
    "parent_cost_model": parent + "/cost_model.json",
    "reference_csv": "benchmark_P08.csv",
    "historical_csv": "evidence/parent_replay/published_benchmark_P08.csv",
    "explicit_axes": {
        "detail_at_fixed_arcs": "20 → 40 detailed entities with 40 total arcs; their mean degree falls 2 → 1",
        "anchors": "4 → 45; other axes fixed",
        "cohorts": "4 → 45; other axes fixed",
        "arcs_at_fixed_detail": "40 → 120 arcs, 20 detailed entities",
        "circuit_volume_with_new_lanes": "108 → 180 commits and 24 → 40 initialized lane namespaces; combined contrast"
    },
    "terms": {
        "state": "Nd, Na, Nc, typed edges, lane working sets, in-flight obligations and access indexes",
        "counts": "events by family f = sum over observed windows of per-window counts; conditional projections may set n_f = observed frequency_f * duration for an unchanged workload",
        "cpu": "producer CPU estimated by direct per-family vectors; measured total adds apply/validate, encode, lock, checks, checkpoint and local storage",
        "wall": "measure commit and query critical paths directly; CPU stage times do not identify their I/O or queue wait",
        "storage": "logical facts + operations + checkpoints; physical files also capture index pages, WAL/SHM and allocation",
        "recovery": "warm reopening sampled at a suffix of seven records in the matched comparison",
        "rss": "baseline process RSS and lifetime peak; child peak may inherit the launcher's high-water mark"
    },
    "observations": {"seed_paired_contrasts": contrasts, "producer_by_circuit": event_medians,
                     "paired_ratio": read("evidence/raw/paired_inference.json")["summary"],
                     "reference_samples_per_variant": 3888, "horizons": horizons,
                     "p07_stage_latencies": latencies,
                     "storage_table": storage_summary},
    "limits": [
        "Padded entities, anchors and cohorts describe storage sensitivity; their own world dynamics are absent.",
        "Cycle-position samples and queries are correlated. Per-circuit medians are descriptive.",
        "Per-year runtime event frequencies, end-user latency, production thresholds and six-layer extrapolation require evidence."
    ],
    "production_coefficients": None, "production_budgets": None
}
(ROOT / "cost_model.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
