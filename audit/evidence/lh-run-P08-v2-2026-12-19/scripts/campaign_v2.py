"""Run frozen P08-v2 workload, interfaces and native candidates."""
from hashlib import sha256
import importlib
import json
import os
from pathlib import Path
import platform
from shutil import which
import sqlite3
import subprocess
import sys
import time
import traceback

import bench2
import fault
import native_python
import player
from store import canonical, state_hash
from workload import build, check_pairs, native_packet

ROOT=Path(__file__).resolve().parent
PARENTS={
    "base":"base",
    "p03":"p03",
    "p05j":"jnew",
    "p06":"p06",
    "p06v2":"p06v2",
    "p07":"lh-run-P07-v1-2026-12-18-production",
    "p07new":"lh-run-P07-v1-2026-12-19-qualification",
    "v1":"p08v1",
}

def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False,default=str)+"\n")


def flat(run):
    result=subprocess.run(run,capture_output=True,timeout=180,cwd=ROOT.parent/"scratch")
    if result.returncode:
        raise RuntimeError(f"{run}: {result.stderr.decode(errors='replace')}")
    return json.loads(result.stdout)


def measure(argv, capture_path, cwd):
    # wait4 gives child resource usage per invocation. Binaries and their outputs
    # are kept outside the package. Logs and hashes are preserved.
    with capture_path.open("wb") as stream, capture_path.with_suffix(".stderr").open("wb") as err:
        t=time.perf_counter_ns()
        child=subprocess.Popen(argv,stdout=stream,stderr=err,cwd=cwd)
        _, code, usage=os.wait4(child.pid,0)
        child.returncode=os.waitstatus_to_exitcode(code)
        return {"argv":argv,"wall_ns":time.perf_counter_ns()-t,"cpu_user_s":usage.ru_utime,
                "cpu_sys_s":usage.ru_stime,"maxrss_kib":usage.ru_maxrss,"exit":child.returncode}


def long_run(plan,sources,scratch,out,check):
    root=sources["p03"]
    cmd=root/"scheduler_candidates/p03_benchmark.py"
    history=json.loads((root/"out/raw_results.json").read_bytes())
    original=next(r for r in history if r["category"]=="200_year_synthetic")
    rows=[]
    for years in plan["long_horizons"]["years"]:
        for repeat in range(3):
            runfile=scratch/f"centuries-{years}-{repeat}.json"
            arg=[sys.executable,"-B",str(cmd),"--n","2","--days",str(years*365),"--seed","17","--engine","hybrid"]
            execution=measure(arg,runfile,root)
            if execution["exit"]:
                raise RuntimeError(runfile.with_suffix(".stderr").read_text())
            r=json.loads(runfile.read_bytes())
            r.update({"years":years,"repetition":repeat,"exec":execution})
            balances=r["balances"]
            check(f"horizon/{years}/{repeat}/material-balance",
                  balances["supplied"],sum(balances[k] for k in ("stock","transit","in_clinic","used")))
            if years==200:
                check(f"horizon/{years}/{repeat}/previously-published-hashes",
                      [r["state_hash"],r["trace_hash"]],[original["state_hash"],original["trace_hash"]])
            else:
                first=next((x for x in rows if x["years"]==years),r)
                check(f"horizon/{years}/{repeat}/independent-process-hashes",
                      [r["state_hash"],r["trace_hash"]],[first["state_hash"],first["trace_hash"]])
            rows.append(r)
    write(out/"horizon_runs.json",rows)
    return len(rows)


def native_run(plan, sources, cases, scratch, out, check):
    builds=[]
    rows=[]
    blocked=[]
    init,updates=build(cases,plan["shapes"][0],plan["seeds"][0])
    data=native_packet(init,updates)
    packet=scratch/"native-packet.json"
    packet.write_bytes(canonical(data))
    (out/"native_packet.json").write_bytes(packet.read_bytes())
    wanted=native_python.run(data)
    expected=state_hash(wanted)
    check("native/reference-replays-domain",
          state_hash(wanted["state"]),state_hash(updates[-1]["after"]))
    upstream=sources["p05j"]
    j_expected=json.loads((upstream/"evidence/raw/native_vectors.json").read_bytes())
    builds_dir=out/"native_builds"
    builds_dir.mkdir()
    for compiler in plan["native"]["compilers"]:
        if which(compiler) is None:
            blocked.append({"compiler":compiler,"status":"NO_EXECUTABLE","modes":plan["native"]["modes"]})
            continue
        if not which("nim"):
            blocked.append({"compiler":compiler,"status":"NO_NIM","modes":plan["native"]["modes"]})
            continue
        for mode in plan["native"]["modes"]:
            flags=["-d:release","--opt:speed"] if mode=="release" else []
            for name,src,dataset,expected_hash in (
                ("boundary-patch",ROOT/"native.nim",packet,expected),
                ("p05j-integer-circuit",upstream/"tests/native_vectors.nim",upstream/"data/fixture_policy.json",state_hash(j_expected))
            ):
                target=f"{name}-{compiler}-{mode}"
                exe=scratch/target
                argv=["nim","c",f"--cc:{compiler}",f"--nimcache:{scratch/('cache-'+target)}",f"--out:{exe}",*flags,str(src)]
                r=measure(argv,builds_dir/f"{target}.stdout",scratch)
                builds.append(r)
                if r["exit"]:
                    check(f"native/{target}/build",r["exit"],0)
                    continue
                repetitions=3 if name=="boundary-patch" else 1
                for rep in range(repetitions):
                    path=scratch/f"{target}-{rep}.json"
                    stamp=measure([str(exe),str(dataset)],path,scratch)
                    if stamp["exit"]:
                        check(f"native/{target}/{rep}/exit",stamp["exit"],0)
                        rows.append({"target":target,"repetition":rep,"run":stamp,
                                     "stderr":path.with_suffix(".stderr").read_text()})
                        continue
                    actual=json.loads(path.read_bytes())
                    actual_hash=state_hash(actual)
                    check(f"native/{target}/{rep}/normalized-state",actual_hash,expected_hash)
                    rows.append({"target":target,"repetition":rep,"run":stamp,"normalized_hash":actual_hash,
                                 "stdout_bytes":path.stat().st_size,"expected":expected_hash,
                                 "exact_native_values":actual if name!="boundary-patch" else None})
    for rep in range(3):
        path=scratch/f"boundary-python-{rep}.json"
        stamp=measure([sys.executable,"-B",str(ROOT/"native_python.py"),str(packet)],path,scratch)
        if stamp["exit"]:
            raise RuntimeError(path.with_suffix(".stderr").read_text())
        actual_hash=state_hash(json.loads(path.read_bytes()))
        check(f"native/boundary-python/{rep}",actual_hash,expected)
        rows.append({"target":"boundary-python","repetition":rep,"run":stamp,"normalized_hash":actual_hash,
                     "stdout_bytes":path.stat().st_size,"expected":expected})
    write(out/"native_runs.json",{"blocked":blocked,"builds":builds,"runs":rows,"packet_sha256":sha256(packet.read_bytes()).hexdigest(),
                                  "scope":"Actual P05-J values and committed patches; Python decoded normalization; no general D3"})
    return {"runs":len(rows),"builds":len(builds),"blocked":blocked,"patch_transactions":len(updates)}


def main():
    out=ROOT/"evidence"
    out.mkdir()
    scratch=ROOT.parent/"scratch"
    scratch.mkdir()
    sources={k:ROOT.parent/"inputs"/val for k,val in PARENTS.items()}
    plan=json.loads((ROOT/"preregistration.json").read_bytes())
    tools={}
    for name in ("nim","gcc","clang"):
        if which(name):
            tools[name]=subprocess.check_output([name,"--version"],text=True).splitlines()[0]
        else:
            tools[name]=None
    write(out/"environment.json",{"platform":platform.platform(),"machine":platform.machine(),
          "python":sys.version,"sqlite":sqlite3.sqlite_version,"tools":tools,"visible_cpus":os.cpu_count(),
          "cpu_model":next(v.split(":",1)[1].strip() for v in Path("/proc/cpuinfo").read_text().splitlines() if v.startswith("model name")),
          "cpu_max":Path("/sys/fs/cgroup/cpu.max").read_text().strip(),
          "memory_max":Path("/sys/fs/cgroup/memory.max").read_text().strip(),
          "filesystem":subprocess.check_output(["stat","-f","-c","%T",str(ROOT)],text=True).strip(),
          "preregistration_sha256":sha256((ROOT/"preregistration.json").read_bytes()).hexdigest()})
    rows,failures,finish=[],[],{}
    def check(name,x,y):
        rows.append({"test":name,"actual":x,"expected":y,"pass":x==y})
    def section(name,fun):
        try:
            finish[name]=fun()
            print(name, {k:v for k,v in finish[name].items() if k!="cases"}
                  if isinstance(finish[name],dict) else finish[name], flush=True)
        except Exception as exc:
            failures.append({"section":name,"error":str(exc)})
            (out/f"{name}_error.log").write_text(traceback.format_exc())
            print(name,str(exc),flush=True)

    def inputs():
        v1=sources["v1"]
        sha=sha256((v1/"analysis_pass1.md").read_bytes()).hexdigest()
        check("v1/analysis-bytes-kept",sha,"2879d96dd9b2d8670f1adee4286ea78cd11f8ef03cb582f55cf5996cd332ca29")
        return sha
    section("report",inputs)
    sys.path.append(str(sources["v1"]/"scripts"))
    from p05j_bind import capture, replay

    def upstream():
        begin=time.process_time_ns()
        cases, traces, ledger=capture(sources["p05j"])
        elapsed=time.process_time_ns()-begin
        write(out/"p05j_commands.json",cases)
        write(out/"p05j_original_traces.json",traces)
        for name,seq in cases.items():
            state=replay(ledger,seq[0]["before"],seq)
            check(f"p05j/{name}/original-boundary-authority-replay",state_hash(state),state_hash(seq[-1]["after"]))
        exact=importlib.import_module("exact_checkpoint")
        witness=cases["market"][2]["before"]
        packet={"anchors":{"book":witness["cells"]["book"]},
                "residual":{k:v for k,v in witness["cells"].items() if k!="book"},
                **{k:v for k,v in witness.items() if k!="cells"}}
        restored=exact.restore_exact(packet,ledger.sha(witness))
        check("p05j/verified-lossless-anchor",state_hash(restored.snapshot()),state_hash(witness))
        try:
            exact.restore_exact(packet|{"anchors":{}},ledger.sha(witness))
        except ValueError as exc:
            check("p05j/omitted-anchor-counterexample","checkpoint differs" in str(exc),True)
        else:
            check("p05j/omitted-anchor-counterexample",False,True)
        return {"cases":cases,"capture_cpu_ns":elapsed,"command_counts":{k:len(v) for k,v in cases.items()}}
    section("p05j",upstream)
    def historical_composition():
        p5=sources["p05j"]
        target=scratch/"p05j-reference"
        result=subprocess.run([sys.executable,"-B",str(p5/"scripts/run.py"),str(target)],capture_output=True,timeout=150)
        (out/"p05j_replay.log").write_bytes(result.stdout+result.stderr)
        if result.returncode: raise RuntimeError("P05-J inherited replay failed")
        expected=p5/"evidence/raw"
        for path in sorted(target.iterdir()):
            check("p05j/full-replay/"+path.name,sha256(path.read_bytes()).hexdigest(),
                  sha256((expected/path.name).read_bytes()).hexdigest())
        return json.loads((target/"run_receipt.json").read_bytes())
    section("p05j_reference_replay",historical_composition)
    for name,args in [("p06",["p06",sources["p06"],sources["p05j"]]),
                      ("p06v2",["p06v2",sources["p06v2"],sources["p05j"]]),
                      ("p07_counterexample",["p07",sources["base"],sources["p07new"]])]:
        def do(args=args,name=name):
            items=flat([sys.executable,"-B",str(ROOT/"ancillary.py"),*map(str,args)])
            write(out/f"{name}.json",items)
            return len(items["checks"])
        section(name,do)
    p07={}
    def investigate():
        p07.update(player.run(sources["base"],sources["p07"],sources["p07new"],scratch,check,plan["p07"]["technical_repetitions"]))
        write(out/"p07_inquiry.json",p07)
        write(out/"p07_benchmark_raw.json",p07["benchmark"])
        return {"historical_reference_age_hours":p07["old_reference_age_hours"],
                "answer_emission_tick":p07["answer"]["tick"],"receipt_tick":p07["receipt"]["tick"]}
    section("p07_inquiry",investigate)
    if "p05j" in finish:
        cases=finish["p05j"].pop("cases")
        if p07:
            def crash():
                trials=fault.run(cases,p07,scratch,plan["crash_stage"],check)
                write(out/"crash_trials.json",trials)
                return len(trials)
            section("crash",crash)
        def storage():
            for shape in plan["shapes"]:
                init,updates=build(cases,shape,plan["seeds"][0])
                end=check_pairs(init,updates)
                check(f"storage/{shape['name']}/equal-business-and-diff",state_hash(end),state_hash(updates[-1]["after"]))
            return bench2.run(plan,out/"p05j_commands.json",scratch,out)
        section("benchmark",storage)
        section("native",lambda:native_run(plan,sources,cases,scratch,out,check))
    section("centuries",lambda:long_run(plan,sources,scratch,out,check))
    write(out/"checks.json",rows)
    finish["checks"]={"passed":sum(x["pass"] for x in rows),"total":len(rows)}
    finish["failures"]=failures
    write(out/"campaign_receipt.json",finish)
    print(finish,flush=True)
    return not failures and finish["checks"]["passed"]==finish["checks"]["total"]


if __name__=="__main__":
    raise SystemExit(0 if main() else 1)
