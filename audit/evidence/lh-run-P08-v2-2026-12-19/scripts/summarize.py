"""Produce the delivery table and scope-aware cost model from frozen run outputs."""
import argparse
import csv
import json
from pathlib import Path
import statistics

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("raw",type=Path)
parser.add_argument("out",type=Path)
opts=parser.parse_args()

def read(name):
    return json.loads((opts.raw/name).read_bytes())

def median(values):
    return statistics.median(values)

def value(text):
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text

with (opts.raw/"benchmark_P08.csv").open() as source:
    storage=[{"domain":"p05j_sqlite",**{k:value(v) for k,v in row.items()}} for row in csv.DictReader(source)]
player_raw=read("p07_benchmark_raw.json")
players=[]
for action in sorted({p["action"] for p in player_raw}):
    for variant in sorted({p["variant"] for p in player_raw}):
        rows=[p for p in player_raw if p["action"]==action and p["variant"]==variant]
        item={"domain":"p07_real_action","shape":action,"variant":variant,"repetitions":len(rows),
              "storage_after_compaction_allocated_median":None,
              "p07_db_allocated_after_close_median":median(p["allocated_bytes"] for p in rows),
              "rss_peak_kib_median":median(p["process_peak_rss_kib"] for p in rows)}
        for meter in ("action_time","commit_time","view_time","warm_reopen"):
            for clock in ("wall_ns","cpu_ns"):
                values=[p[meter][clock] for p in rows]
                item[f"{meter}_{clock}_p50"]=median(values)
                item[f"{meter}_{clock}_max"]=max(values)
        players.append(item)
long=read("horizon_runs.json")
horizons=[]
for year in sorted({r["years"] for r in long}):
    refs=[r for r in long if r["years"]==year]
    horizons.append({"domain":"p03_executed_horizon","shape":"hybrid_two_entities","variant":"python",
                  "p03_horizon_years":year,"repetitions":len(refs),"detail":2,
                  "cpu_ns_median":round(10**9*median(r["cpu_s"] for r in refs)),
                  "wall_ns_median":round(10**9*median(r["wall_s"] for r in refs)),
                  "rss_peak_kib_median":median(r["peak_rss_kib"] for r in refs),
                  "p03_cpu_ns_per_model_year":round(10**9*median(r["cpu_per_365d"] for r in refs)),
                  "p03_rounds_total":refs[0]["counts"]["scheduler_round"],
                  "p03_logical_trace_bytes":refs[0]["trace_bytes"],
                  "distinct_state_hashes":len({r["state_hash"] for r in refs}),
                  "p03_counts_per_model_year":{k:x/year for k,x in refs[0]["counts"].items()}})
native=[]
payload=read("native_runs.json")
for target in sorted({p["target"] for p in payload["runs"]}):
    trial=[p["run"] for p in payload["runs"] if p["target"]==target]
    native.append({"domain":"native_boundary","shape":"p05j_circuit_or_patch","variant":target,
                   "repetitions":len(trial),"wall_ns_median":median(p["wall_ns"] for p in trial),
                   "cpu_ns_median":round(10**9*median(p["cpu_user_s"]+p["cpu_sys_s"] for p in trial)),
                   "rss_peak_kib_median":median(p["maxrss_kib"] for p in trial)})
p06_raw=read("p06v2.json")
p06=[]
for label in ("full","diff"):
    samples=[r for r in p06_raw["samples"] if r["method"]==label]
    p06.append({"domain":"p06_joint_fh_checkpoint","shape":"funds_and_inflight_trip","variant":label,
                "repetitions":len(samples),
                "p06_checkpoint_create_wall_ns":median(r["create_full_anchor_checkpoint_ns"] for r in samples),
                "p06_reopen_validate_wall_ns":median(r["reopen_and_owner_pending_hash_ns"] for r in samples),
                "p06_physical_bytes_median":median(r["physical_bytes"] for r in samples)})
rows=storage+players+horizons+native+p06
with (opts.out/"benchmark_P08.csv").open("w",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
    writer.writeheader()
    writer.writerows(rows)
ratios=[]
for shape in sorted({x["shape"] for x in storage}):
    ref={p["variant"]:p for p in storage if p["shape"]==shape}
    business,diff,full,scan=[ref[k] for k in ("business-indexed","diff-indexed","full-indexed","business-scan")]
    ratios.append({"shape":shape,"commits":business["commits_per_run"],
        "diff_over_business_producer_cpu_p50":diff["delta_cpu_ns_p50"]/business["delta_cpu_ns_p50"],
        "business_over_diff_total_cpu":business["cpu_ns_median"]/diff["cpu_ns_median"],
        "business_over_full_physical_bytes":business["storage_before_allocated_median"]/full["storage_before_allocated_median"],
        "business_over_full_total_cpu":business["cpu_ns_median"]/full["cpu_ns_median"],
        "business_indexed_over_scan_query_p50":business["query_wall_ns_p50"]/scan["query_wall_ns_p50"],
        "business_compacted_over_previous_physical_bytes":business["storage_after_compaction_allocated_median"]/business["storage_before_allocated_median"],
        "business_journal_delta_bytes_per_commit":business["logical_journal_payload_median"]/business["commits_per_run"],
        "diff_journal_delta_bytes_per_commit":diff["logical_journal_payload_median"]/diff["commits_per_run"]})
model={"instructions_version":"0.0.6","job":"P08","version":"v2",
 "resource_model":{
   "state_bytes":"sum(Nd times measured detailed bytes, Na times anchor marginal bytes, Nc times cohort bytes, E_f times typed edge bytes, obligations, indices and caches); overlapping entities charged once",
   "work_cpu":"sum over families of executed event and guard counts times measured cost at workload density + proposal resolution + delta production + validation + persistence + authorized history",
   "work_wall":"critical path through proposals, resolver, store commit and synchronous or deferred receipt; measure trajectory separately from user I/O",
   "throughput":"durable commits divided by wall time in the stated measured window",
   "peak_memory":"live working set plus snapshots, conversion, workers, SQLite and OS accounting; starting and high-water measurements are distinct",
   "persistence_bytes":"checkpoint sizes and cadence, logical deltas and facts, index pages, WAL and physical amplification; retain roots across archive versions",
   "reopen":"open + validate + read checkpoint + replay suffix + authorized projection; compared at seven or zero suffix records",
   "frequency_unit":"mechanism-specific count per physical interval or per model-year; P03 horizon file has executed counts plus trace and state digests"
 },
 "production_coefficients":None,"production_budgets":None,
 "measured_fixture_costs":storage,"ratios_from_measured_cells":ratios,"player_actions":players,
 "horizon_profile":horizons,"native_profile":native,"p06_joint_checkpoint":p06,
 "conditional_production_extrapolation":{"status":"OPEN","reason":"four mixed storage shapes and P03 reduced two-subject model do not determine separate coefficients or production frequencies"},
 "limitations":["P07 timings are local program calls, not human UI timings. Each cell has twelve warm repetitions.",
    "P05-J benchmark replays captured original commits, with synthetic detail/anchors/cohort/degree padding. No full regional population trend.",
    "Report empirical p99 only when at least 1000 samples were pooled in the same cell. The three seeds are not 1000 independent experimental repetitions.",
    "Process peak RSS is coarse; compare the starting RSS and process allocations before interpreting constant peaks.",
    "The direct producer picks whole declared ledger cells, while the diff can encode finer changes. Byte sizes of their journals can therefore differ.",
    "Measured compaction replaces checkpoints and retains facts; filesystem pages may remain allocated. Reopen is warm, SQLite FULL, mono-host.",
    "Native and Python patch timings include startup and input/output; no claim about whole-engine language speed.",
    "No new world coefficients fitted. The model describes software costs in the measured workloads."]
}
(opts.out/"cost_model.json").write_text(json.dumps(model,ensure_ascii=False,indent=2)+"\n")
