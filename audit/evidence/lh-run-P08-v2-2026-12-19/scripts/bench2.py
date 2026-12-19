"""Isolated paired store benchmarks for replay of authentic P05-J boundary calls."""
from collections import Counter
import csv
import json
import math
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import time

from store import Store, canonical, diff, state_hash
from workload import build, clocked, ledger_operations

ROOT = Path(__file__).resolve().parent


def rss_now():
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1])
    return None


def footprint(path):
    stat = [p.stat() for p in (path, Path(str(path)+"-wal"), Path(str(path)+"-shm")) if p.exists()]
    return {"physical_allocated_bytes": sum(s.st_blocks * 512 for s in stat),
            "file_bytes": sum(s.st_size for s in stat)}


def storage(args, cases, path):
    initial, work = build(cases, args["shape"], args["seed"])
    name = args["variant"]
    starting_rss = rss_now()
    store = Store(path, create=True, initial=initial, period=1 if name=="full-indexed" else 16,
                  index=name!="business-scan")
    delta_cpu, delta_wall, write_wall, query_wall, reopen_wall = [], [], [], [], []
    counts = Counter(x["category"] for x in work)
    checkpoint_before = time.perf_counter_ns()
    start = time.process_time_ns()
    last_cut = (len(work)-8)//16*16+7
    if not 0 < last_cut < len(work):
        raise ValueError("no preregistered nonempty suffix cut")
    for record in work:
        stamp = record["tick"]
        before, after = record["before"], record["after"]
        raw = None
        if name != "full-indexed":
            maker = (lambda: diff(before, after)) if name=="diff-indexed" else (
                lambda: ledger_operations(record["path"], record["event"]))
            raw, measure = clocked(maker)
            delta_cpu.append(measure["cpu_ns"])
            delta_wall.append(measure["wall_ns"])
        _, measure = clocked(lambda: store.append(record["name"], before, after, stamp, record["fact"], operations=raw))
        write_wall.append(measure["wall_ns"])
        if stamp == last_cut:
            store.close()
            t = time.perf_counter_ns()
            store = Store(path)
            recovered = store.restore()
            reopen_wall.append(time.perf_counter_ns()-t)
            if canonical(recovered)!=canonical(after):
                raise ValueError("midrun restore mismatch")
    cpu_ns, wall_ns = time.process_time_ns()-start, time.perf_counter_ns()-checkpoint_before
    expected = work[-1]["after"]
    final_head = list(store.head())
    visible = []
    for i in range(32):
        t = time.perf_counter_ns()
        visible.append(store.visible("p", max(0,len(work)-i)))
        query_wall.append(time.perf_counter_ns()-t)
    before_storage = footprint(path)
    logical_journal, logical_facts = store.db.execute("SELECT SUM(length(payload)), SUM(length(fact)) FROM journal").fetchone()
    logical_checkpoints = store.db.execute("SELECT SUM(length(state)) FROM checkpoints").fetchone()[0]
    t = time.perf_counter_ns()
    store.compact()
    compact_ns = time.perf_counter_ns() - t
    after_storage = footprint(path)
    if store.verify_archive()!=len(work) or canonical(store.restore())!=canonical(expected):
        raise ValueError("final restore or archive mismatch")
    if visible[0]!=store.visible("p", len(work)):
        raise ValueError("compaction changed actor view")
    store.close()
    return args | {"counts":counts, "duration": {"cpu_ns":cpu_ns,"wall_ns":wall_ns},
                   "vectors":{"delta_cpu_ns":delta_cpu,"delta_wall_ns":delta_wall,"commit_wall_ns":write_wall,
                              "query_wall_ns":query_wall,"suffix_reopen_wall_ns":reopen_wall},
                   "state_hash":state_hash(expected),"prefix_hash":final_head[1],"query_hash":state_hash(visible),
                   "rss_start_kib":starting_rss,"rss_peak_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   "storage_before":before_storage,"storage_after_compaction":after_storage,
                   "logical_journal_payload":logical_journal,"logical_facts":logical_facts,"logical_checkpoints":logical_checkpoints,
                   "suffix_rows":0 if name=="full-indexed" else 7,"compaction_ns":compact_ns,
                   "rows":len(work),"edges":args["shape"]["detail"]*args["shape"]["degree"]}


def quantile(rows, p):
    return sorted(rows)[max(0,math.ceil(p*len(rows))-1)]


def summarise(results, plan):
    layout=results[0]["shape"]
    r={"shape":layout["name"],"variant":results[0]["variant"],"repetitions":len(results),
       **{k:layout[k] for k in ("detail","anchors","cohorts","degree","epochs","circuit_lanes")},
       "commits_per_run":results[0]["rows"],"restore_suffix_commits":results[0]["suffix_rows"]}
    for key in ("cpu_ns","wall_ns"):
        values=[x["duration"][key] for x in results]
        r.update({key+"_median":statistics.median(values),key+"_min":min(values),key+"_max":max(values)})
    for k in ("logical_journal_payload","logical_facts","logical_checkpoints","rss_start_kib","rss_peak_kib","compaction_ns"):
        r[k+"_median"]=statistics.median(x[k] for x in results)
    for k in ("storage_before","storage_after_compaction"):
        r[k+"_allocated_median"]=statistics.median(x[k]["physical_allocated_bytes"] for x in results)
    r["commits_per_second_wall_median"]=statistics.median(x["rows"]*10**9/x["duration"]["wall_ns"] for x in results)
    for key in results[0]["vectors"]:
        values=[v for x in results for v in x["vectors"][key]]
        r[key+"_n"]=len(values)
        if values:
            r[key+"_p50"]=quantile(values,.5)
            r[key+"_max"]=max(values)
            if len(values)>=plan["storage"]["commit_p95_min"]:
                r[key+"_p95"]=quantile(values,.95)
            if len(values)>=plan["storage"]["commit_p99_min"]:
                r[key+"_p99"]=quantile(values,.99)
    return r


def run(plan, raw_cases, scratch, out):
    raw, csv_rows, paired = [], [], {}
    for shape in plan["shapes"]:
        for variant in plan["storage"]["variants"]:
            results=[]
            for seed in plan["seeds"]:
                args={"shape":shape,"seed":seed,"variant":variant}
                path=scratch/f"{shape['name']}-{variant}-{seed}.sqlite"
                done=subprocess.run([sys.executable,"-B",str(Path(__file__)),canonical(args).decode(),
                                     str(raw_cases),str(path)],capture_output=True,timeout=140)
                if done.returncode:
                    raise RuntimeError(done.stderr.decode(errors="replace"))
                r=json.loads(done.stdout)
                if r["rows"] <= 0:
                    raise RuntimeError("empty workload")
                key=(shape["name"], seed)
                control=(r["state_hash"],r["query_hash"],r["rows"])
                if key in paired and paired[key]!=control:
                    raise ValueError(f"variant disagrees with control: {args}")
                paired[key]=control
                results.append(r)
            raw.extend(results)
            csv_rows.append(summarise(results,plan))
    (out/"storage_benchmark_raw.json").write_text(json.dumps(raw,indent=2,sort_keys=True)+"\n")
    with (out/"benchmark_P08.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in csv_rows for k in row)))
        writer.writeheader()
        writer.writerows(csv_rows)
    return {"executions":len(raw),"paired_shapes_seeds":len(paired),"rows":len(csv_rows)}


if __name__=="__main__":
    args,cases,path=sys.argv[1:]
    print(canonical(storage(json.loads(args),json.loads(Path(cases).read_bytes()),Path(path))).decode())
