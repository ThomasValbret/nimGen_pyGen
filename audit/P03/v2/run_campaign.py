"""One standalone child per measurement. Raw rows and comparison, fail closed."""
import csv,json,sys,subprocess,platform,os,hashlib,time,statistics
from pathlib import Path
from collections import defaultdict, Counter
P=Path(__file__).parent; OUT=P/"out"; OUT.mkdir(exist_ok=True)
SCRIPT=P/"scheduler_candidates/p03_benchmark.py"
rows=[]; raw=[]; tests=[]
def call(n,days,seed,engine,rng="sha256",workers=1,flags=(),trace=False,timeout=180):
    argv=[sys.executable,str(SCRIPT),"--n",str(n),"--days",str(days),"--seed",str(seed),"--engine",engine,"--rng",rng,"--workers",str(workers),*flags]
    if trace:argv+=["--trace"]
    start=time.monotonic()
    try:
        p=subprocess.run(argv,capture_output=True,text=True,timeout=timeout,check=True)
        r=json.loads(p.stdout)
        r["command"]=[sys.executable,str(SCRIPT.relative_to(P)),*argv[2:]]
        r["flags"]=list(flags);r["exit_code"]=0
        return r
    except Exception as e:
        print("FAILED",argv,repr(e),flush=True)
        return {"error":repr(e),"command":argv,"wall_s":time.monotonic()-start,"stderr":getattr(e,"stderr",None)}
def keyed(trace):
    # compare nth transition of each kind per UID, not arbitrary event matching
    out={}; cnt=Counter()
    for e in trace:
        if e[2] not in ("enter","exit"):continue
        k=(e[2],e[3]);i=cnt[k];cnt[k]+=1;out[(*k,i)]=e[0]
    return out
def compare(ref,r):
    a=keyed(ref["trace"]);b=keyed(r["trace"]);k=a.keys()&b.keys()
    delays=[b[x]-a[x] for x in k]
    ag={(e[3],e[4]) for e in ref["trace"] if e[2]=="grant"}
    bg={(e[3],e[4]) for e in r["trace"] if e[2]=="grant"}
    return {"same_trace":r["trace_hash"]==ref["trace_hash"],"same_state":r["state_hash"]==ref["state_hash"],
        "mark_missing":len(a.keys()-b.keys()),"mark_extra":len(b.keys()-a.keys()),
        "mark_max_abs_delay_min":max(map(abs,delays),default=0),
        "mark_mean_abs_delay_min":sum(map(abs,delays))/max(1,len(delays)),
        **{f"mark_within_{v}min":sum(abs(d)<=v for d in delays)/max(1,len(a.keys()|b.keys())) for v in [0,1,5,15,60]},
        "grant_symmetric_difference":len(ag^bg)}
def add(r,category,ref=None):
    if "error" in r:
        raw.append({"category":category,**r});return
    counts=r["counts"]; row={k:r[k] for k in ["n","days","seed","engine","rng","workers","cpu_s","wall_s","cpu_per_365d","peak_rss_kib","trace_bytes","trace_hash","state_hash"]}
    row.update(category=category,**{k:counts.get(k,0) for k in ["scheduler_round","flow_eval","guard_eval","root_eval","proposal_eval","rng_calls","heap_push","heap_pop","stale_root","grant","refusal","arrival","effect","discovery","enter","exit"]},**r["balances"])
    if ref and "error" not in ref:row.update(compare(ref,r))
    rows.append(row);raw.append({"category":category,**{k:v for k,v in r.items() if k not in ("trace","state")}})
    print(category,r["n"],r["days"],r["seed"],r["engine"],r["rng"],round(r["cpu_s"],3),row.get("same_trace"),flush=True)
for n in [16,64,256]:
    for seed in [17,42,99]:
        ref=call(n,7,seed,"fine",trace=True)
        add(ref,"scheduler")
        for e in ["batch15","batch60","hybrid"]:
            r=call(n,7,seed,e,trace=True);add(r,"scheduler",ref)
            if e=="hybrid" and "error" not in r and "error" not in ref:
                tests.append({"name":f"hybrid_equal_{n}_{seed}","pass":compare(ref,r)["same_trace"] and compare(ref,r)["same_state"]})
            if n==16 and seed==17 and "error" not in r:
                (OUT/f"trace_{e}.json").write_text(json.dumps(r["trace"],separators=(",",":"))+"\n")
        if n==16 and seed==17 and "error" not in ref:(OUT/"trace_fine.json").write_text(json.dumps(ref["trace"],separators=(",",":"))+"\n")
for seed in [17,42,99]:
    for alg in ["sha256","blake2b","philox","threefry"]:add(call(64,7,seed,"hybrid",alg),"rng")
base=call(64,7,17,"hybrid")
for a in ["sha256","blake2b","philox","threefry"]:
    r0=call(64,7,17,"hybrid",a)
    for workers,flags in [(1,()),(1,("--permute","--rename","--extra")),(2,("--permute",)),(4,("--permute","--rename")),(8,("--permute","--extra"))]:
        r=call(64,7,17,"hybrid",a,workers,flags)
        tests.append({"name":f"D1_D2_{a}_{workers}_{flags}","pass":"error" not in r and r["trace_hash"]==r0["trace_hash"] and r["state_hash"]==r0["state_hash"]})
        add(r,"determinism")
for e in ["fine","batch15","batch60","hybrid"]:add(call(8,365,17,e),"annual")
add(call(2,73000,17,"hybrid",timeout=180),"200_year_synthetic")
keys=list(dict.fromkeys(k for r in rows for k in r))
with (OUT/"benchmark_P03.csv").open("w") as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
(OUT/"raw_results.json").write_text(json.dumps(raw,indent=2)+"\n")
(OUT/"scheduler_tests.json").write_text(json.dumps(tests,indent=2)+"\n")
env={"python":sys.version,"platform":platform.platform(),"machine":platform.machine(),"cpu_count":os.cpu_count(),
     "cpu_model":next((l.split(":")[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines() if l.startswith("model name")),"unknown"),
     "cpu_max":Path("/sys/fs/cgroup/cpu.max").read_text().strip() if Path("/sys/fs/cgroup/cpu.max").exists() else None,
     "rss":"process peak ru_maxrss KiB (includes interpreter, trace retention for scheduler campaign); not incremental memory",
     "trace":"stored in memory for scheduler runs only; long/RNG runs hash streaming", "command":"python run_campaign.py","prereg_sha256":hashlib.sha256((P/"preregistration.json").read_bytes()).hexdigest()}
(OUT/"environment.json").write_text(json.dumps(env,indent=2)+"\n")
print("tests",sum(t["pass"] for t in tests),"/",len(tests),"rows",len(rows),"errors",sum("error" in x for x in raw),flush=True)
