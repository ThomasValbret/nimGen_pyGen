"""P09 bounded, deterministic integration campaign over immutable owner packages."""
from copy import deepcopy
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parent
IN = ROOT.parent / "inputs"
OUT = ROOT / "evidence"
J = IN / "p05j"
P08 = IN / "p08"
sys.path[:0] = [str(J / "scripts"), str(IN / "p08base" / "scripts"), str(IN / "p07" / "scripts"),
                str(IN / "lh-run-P07-v1-2026-12-18-production" / "scripts"), str(IN / "base")]

from circuits import Checks, authorize, civil_circuit, house_circuit, learning_circuit, market_circuit, rules
from ledger import Ledger, QUANTUM, stamp
from trace import load_references
from store import Store, canonical, state_hash
from workload import ledger_operations


class CampaignChecks(Checks):
    def eq(self, name, actual, expected):
        super().eq(name, deepcopy(actual), deepcopy(expected))


def read(path):
    return json.loads(path.read_bytes())


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False,
                      default=lambda number: str(number) if isinstance(number, Fraction) else invalid(number)) + "\n"


def invalid(value):
    raise TypeError(type(value).__name__)


def save(name, value):
    (OUT / name).write_text(encode(value), encoding="utf-8")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def launch(name, argv, timeout=250):
    result = subprocess.run(argv, capture_output=True, timeout=timeout)
    (OUT / (name + ".log")).write_bytes(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"{name} exited {result.returncode}")


def restore_ledger(state):
    return Ledger.restore({k: v for k, v in state.items() if k != "cells"}
                          | {"anchors": state["cells"], "residual": {}})


def propose(ledger, key, value, tick, occurrence, *, reads=(), microstep=0):
    cell = ledger.cells[key]
    return ledger.proposal(occurrence, tick, {key: value}, {key: cell["owner"]},
                           {key: cell["unit"]}, read=reads, microstep=microstep)


def trace_output(result):
    state, trace = result
    return {"state": state, "occurrences": trace.rows, "edges": trace.edges}


def upstream_j(ck):
    temp = ROOT.parent / "j-rerun"
    launch("p05j", [sys.executable, "-B", str(J / "scripts/run.py"), str(temp)])
    names = [p.name for p in (J / "evidence/raw").glob("*.json")
             if p.name in {"executed_authority_instances.json","scenario_results.json","traces_raw.json",
                           "dependency_graph.json","checks_raw.json","native_vectors.json","run_receipt.json"}]
    ck.eq("P05J/expected-files", len(names), 7)
    for name in sorted(names):
        ck.eq("P05J/exact/" + name, sha(temp / name), sha(J / "evidence/raw" / name))
    receipt = read(temp / "run_receipt.json")
    ck.eq("P05J/executed", [receipt["scenario_count"], receipt["passed"]], [108, 888])
    return {"checks":receipt["passed"], "files": {name:sha(temp/name) for name in sorted(names)}}


def market(ref, contracts, ck, plan):
    args = {"closed": True, "revoked": False, "late_revoke": True, "observe": False}
    normal = trace_output(market_circuit(ref, contracts, ck, **args))
    reverse = trace_output(market_circuit(ref, contracts, ck, **(args | {"reverse": True})))
    opened = trace_output(market_circuit(ref, contracts, ck, **(args | {"closed": False})))
    revoked = trace_output(market_circuit(ref, contracts, ck, **(args | {"revoked": True, "late_revoke": False})))
    ck.eq("market/semantic-permutation", normal["state"], reverse["state"])
    ck.eq("market/arrival", [opened["state"]["arrival"], normal["state"]["arrival"]], [4,5])
    ck.eq("market/early-revocation", revoked["state"]["status"], "refused")

    recorded = read(P08 / "evidence/parent_replay/p05j_commands.json")["market"]
    ck.eq("market/rebound-source-state", state_hash(recorded[-1]["after"]), state_hash(normal["state"]["state"]))
    records = []
    for mode, period in (("snapshot", 1), ("business", 16)):
        dbpath = OUT / f"market-{mode}.sqlite"
        db = Store(dbpath, create=True, initial=recorded[0]["before"], period=period)
        for row in recorded:
            before, after = row["before"], row["after"]
            args = (row["id"], before, after, row["time"][0], row["fact"])
            operations = ledger_operations([], row) if mode == "business" else None
            if row["operation"] == "transfer" and operations:
                ck.reject("market/omitted-ownership-delta",
                          lambda: db.append(*args, operations=operations[:1]), db.head, "business delta")
            ck.eq(f"market/{mode}/{row['id']}/storage", db.append(*args, operations=operations), "committed")
            if row["operation"] == "transfer":
                db.close()
                db = Store(dbpath)
                restored = db.restore()
                ck.eq(f"market/{mode}/restored-boundary", restored, after)
                ck.eq(f"market/{mode}/pending", sorted(restored["pending"]), ["settle:o1"])
                ck.eq(f"market/{mode}/joint-epoch",
                      [restored["cells"][k]["epoch"] for k in ("book","transport")], [1,1])
                ck.eq(f"market/{mode}/retry", db.append(*args, operations=operations), "duplicate")
                alternative = row["fact"] | {"changed_request":True}
                ck.reject(f"market/{mode}/conflicting-retry",lambda:
                          db.append(*args[:4],alternative,operations=operations),db.head,"conflicting occurrence")
        ck.eq(f"market/{mode}/full-prefix", db.verify_archive(), len(recorded))
        ck.eq(f"market/{mode}/final", db.restore(), recorded[-1]["after"])
        db.compact()
        ck.eq(f"market/{mode}/compact-final", db.restore(), recorded[-1]["after"])
        records.append({"mode":mode,"head":list(db.head())})
        db.close()
    return {"direct": [normal, reverse, opened, revoked], "commands": recorded, "durable":records}


def care(ref, contracts, ck, plan):
    d = ref["d"]
    positive = trace_output(house_circuit(ref, contracts, ck))
    blocked = trace_output(house_circuit(ref, contracts, ck, route=False))
    result = []
    for name, parent, due in (("effective",positive,6),("route_blocked",blocked,6),("before_effect",positive,4)):
        effects = [row for row in parent["occurrences"] if row["node"]=="A.effect" and row["time_us"]<=due*QUANTUM]
        template = {"assistance":{"skill":"care","minutes":1}}
        # A narrowly declared fixture adapter: close the prior request when its own
        # receipt was observed. The unrelated ongoing need is independent of it.
        old_open = int(not effects)
        tasks = d.care_tasks({"assistance": old_open + 1},template)
        window = 6
        requests = [{"uid":"new-care-window","kind":"care","start":window,
                     "end":window+tasks[0]["minutes"],"priority":1,"authorized":True,"skill":"care"}]
        out = d.allocate_exact({"uid":"house","kind":"household","members":["helper"]},
                 [{"uid":"helper","skills":["care"],"blocked":[],"horizon":10}],requests)
        ck.eq(f"care/{name}/new-window",out["assigned"][0]["end"]-window,1 if name=="effective" else 2)
        task = out["assigned"][0]
        ledger = Ledger({"agenda":("D","fixture-care-window",[])})
        proposal = propose(ledger,"agenda",[task],window,"new-care-window")
        ck.eq(f"care/{name}/engaged",ledger.commit(proposal,stamp(window)),"committed")
        result.append({"variant":name,"effect_parents":effects,"retained_unrelated_need":1,
                       "pending_original_need":old_open,"proposal":out,"committed_agenda":ledger.snapshot()})
    return {"source":[positive,blocked],"new_window":result,"scope":"explicit synthetic request bookkeeping"}


def learning(ref, contracts, ck, plan):
    p06 = module("p09_owner_p06",IN / "p06/scripts/profile.py")
    parent = trace_output(learning_circuit(ref,contracts,ck,pause=True))
    root = parent["state"]["state"]
    observed = [row for row in parent["occurrences"] if row["node"]=="I.practice"]
    ck.eq("learning/first-practice",len(observed),1)
    rows=[]
    for arm in ("absent","stale","revoked","valid"):
        ledger=restore_ledger(root)
        old_score=Fraction(str(ledger.read("score")))
        subject="learner"
        skill=p06.Skill(old_score,5,35,ledger.version("score")[0])
        right=p06.right(subject,"practice","N","seat",7,revoked=7 if arm=="revoked" else None)
        seat=None
        if arm!="absent":
            seat=p06.Seat("second-seat",subject,6,9,0 if arm=="stale" else skill.version)
            reservation=ref["d"].reserve(ledger.read("seat"),{"uid":seat.id,"quantity":1,"authorized":True,
                              "start":seat.start,"end":seat.end},1)
            grant=propose(ledger,"seat",reservation,6,seat.id,reads=("score",))
            ck.eq(f"learning/{arm}/new-enrollment",ledger.commit(grant,stamp(6)),"committed")
        seen=set()
        learned,outcome=p06.practice(seat,skill,7,True,True,right,seen)
        expected={"absent":"new_enrollment_required","stale":"stale_skill",
                  "revoked":"practice_unavailable","valid":"completed"}[arm]
        ck.eq(f"learning/{arm}/practice",outcome,expected)
        if arm=="valid":
            next_score=propose(ledger,"score",str(learned.score),7,"second-practice",reads=("seat",))
            ck.eq("learning/second-commit",ledger.commit(next_score,stamp(7)),"committed")
            ck.eq("learning/second-occurrence-idempotent",ledger.commit(next_score,stamp(7)),"duplicate")
            ck.eq("learning/second-seat-idempotent",p06.practice(seat,learned,7,True,True,right,seen)[1],"already_consumed")
        service=p06.use(["method"],learned.score>=Fraction(2,3),True,right,True,True,True)
        ck.eq(f"learning/{arm}/same-tick-received-practice",
              [str(learned.score),service["adopted"]],["2/3",True] if arm=="valid" else ["1/2",False])
        rows.append({"variant":arm,"parents":observed,"rights_at_effect":right,
                     "practice":outcome,"ledger":ledger.snapshot(),"service":service})
    return rows


def civil(ref, contracts, ck, plan):
    from boundaries import civil as p07_civil, permission
    genuine = trace_output(civil_circuit(ref,contracts,ck,observe=True))
    upstream_checks=[]
    allowed=p07_civil(ref,upstream_checks,revoked=False)
    revoked=p07_civil(ref,upstream_checks,revoked=True)
    for row in upstream_checks:
        ck.eq("civil/source/"+row["test"],row["pass"],True)
    receipt=ref["c"].Receipt(**allowed["receipt"])
    ledger=restore_ledger(allowed["effect"])
    state_before=ledger.snapshot()
    dbpath=OUT/"civil.sqlite"
    db=Store(dbpath,create=True,initial=state_before,period=16)
    fact={"audience":{"delegate":receipt.delivery_tick},"public":{"parent":receipt.origin,"effect":True}}
    db.append("notification",state_before,state_before,receipt.delivery_tick,fact)
    db.close()
    db=Store(dbpath)
    observed=[]
    for tick in (4,5):
        if tick<5:
            ck.reject("civil/premature-reception",lambda:ref["c"].evidence_accept((),receipt,tick),db.head,"premature")
        authorized_view=db.visible("delegate",tick)
        if authorized_view:
            accepted,first=ref["c"].evidence_accept((),receipt,tick)
            _,duplicate=ref["c"].evidence_accept(accepted,receipt,tick)
            ck.eq("civil/reception-idempotent",[first,duplicate],[True,False])
        decision=ref["xp"].decide(bool(authorized_view),permission(ref["g"],tick,revoked=False),2,1)
        ck.eq(f"civil/{tick}/choice",decision["selected"],"activity" if tick==5 else "wait")
        if decision["selected"]=="activity":
            reservation=ref["d"].reserve([],{"uid":"action-after-notice","quantity":1,
                                             "authorized":True,"start":5,"end":6},1)
            action=state_before | {"fixture_D_follow_on":reservation}
            action_fact={"public":{"origin":receipt.origin,"action":"activity"},"audience":{"delegate":5}}
            ck.eq("civil/follow-on-commit",db.append("action-after-notice",state_before,action,5,action_fact),"committed")
            ck.eq("civil/follow-on-retry",db.append("action-after-notice",state_before,action,5,action_fact),"duplicate")
        observed.append({"time":tick,"authorized_view":authorized_view,"decision":decision})
    ck.eq("civil/other-audience",db.visible("other",5),[])
    ck.eq("civil/prefix",db.verify_archive(),2)
    ck.eq("civil/restores-second-occurrence",db.restore()["fixture_D_follow_on"][0]["uid"],"action-after-notice")
    ck.eq("civil/revocation-preserves-committed-decision",
          [revoked["decision"]["cells"]["case"]["value"]["decision"],revoked["effect"],revoked["receipt"]],
          [True,None,None])
    db.close()
    return {"source_g":genuine,"p07_allowed":allowed,"p07_revoked":revoked,"follow_on":observed}


def p07(ref, contracts, ck, plan):
    from session import load_worldfit,new_session
    from experiment import welfare
    from worldfit.social_life import SocialWorld
    load_worldfit(IN / "base")
    output=[]
    variants=("inaction","simple","delegation","detaille","detaille_sans_recu")
    for case in ("foyer","garde"):
        for seed in plan["seeds"]:
            arms={}
            for arm in variants:
                session=new_session(IN/"base",f"p09-{seed}",case)
                stages=[]
                for tick in range(22):
                    before=state_hash(session.game.save_world())
                    t=time.perf_counter_ns()
                    view=session.view()
                    elapsed=time.perf_counter_ns()-t
                    ck.eq(f"P07/{case}/{seed}/{arm}/{tick}/passive",state_hash(session.game.save_world()),before)
                    notices=[e for e in view["reçus"] if e["details"].get("proposition")=="declared_schedule"]
                    command=None
                    if tick==0 and arm in {"detaille","detaille_sans_recu"}:
                        command=("social.ask",{"target":session.other})
                    if tick==18 and (arm in {"simple","delegation","detaille_sans_recu"} or
                       (arm=="detaille" and (not notices or notices[-1]["details"]["value"]["work_end"]>=21))):
                        command=("social.childcare",{"hours":4})
                    t=time.perf_counter_ns()
                    if command:
                        known=[e["id"] for e in notices] if arm=="detaille" else []
                        session.submit(*command,delegate=arm=="delegation",knowledge=known)
                    else:
                        session.game.step()
                    stages.append({"tick":tick,"verb":command[0] if command else None,
                                   "visible_receptions":[e["id"] for e in notices],"view_ns":elapsed,
                                   "operation_ns":time.perf_counter_ns()-t})
                world=session.game.save_world()
                ck.eq(f"P07/{case}/{seed}/{arm}/conservation",SocialWorld.from_snapshot(world).conservation_report()["ok"],True)
                arms[arm]={"state":state_hash(world),"obs":welfare(session),"stages":stages,
                           "acts":[x for x in world["book"] if x["id"].startswith("p07-fixture-")]}
            ck.eq(f"P07/{case}/{seed}/delegation",arms["simple"]["obs"],arms["delegation"]["obs"])
            gap=lambda v:sum(v["obs"]["child_care_deficit_hours"].values())
            if case=="garde":
                ck.eq(f"P07/{case}/{seed}/care-contrast",gap(arms["detaille"])<gap(arms["inaction"]),True)
            output.append({"case":case,"seed":seed,"arms":arms,
                           "delta_child_hours":gap(arms["detaille"])-gap(arms["inaction"]),
                           "value_of_receipt_budget_delta": arms["detaille"]["obs"]["own_balance_tokens"]-
                                                            arms["detaille_sans_recu"]["obs"]["own_balance_tokens"]})
    negative=read(IN/"p07/results/ordinary_life.json")["vacancy_counterexample"]
    ck.eq("P07/vacancy-known-D2-counterexample",negative[0]["winners"]!=negative[1]["winners"],True)
    return {"pairs":output,"open_d2":negative,"human_n":0}


def population(ref, contracts, ck, plan):
    e=ref["e"]
    state=e.init_state()
    for uid in ("r1","r2"):
        state=e.transition(state,{"kind":"entry","id":"enter-"+uid,"tick":0,"uid":uid,"residence":"N"})
    move={"kind":"depart","id":"move","uid":"r1","tick":1,"destination":"S","arrival":3,"authorized":True}
    transit=e.transition(state,move)
    arrival={"kind":"arrive","id":"arrive","uid":"r1","tick":3,"journey_id":"move","passengers":["r1"]}
    ck.reject("population/early-arrival",lambda:e.transition(transit,arrival|{"tick":2}),lambda:transit,"wrong arrival")
    ck.reject("population/duplicated-passenger",lambda:e.transition(transit,arrival|{"passengers":["r1","r1"]}),
              lambda:transit,"passenger")
    landed=e.transition(transit,arrival)
    ck.eq("population/presence-vs-registered-residence",[e.count_physical(landed,"S"),e.count_residents(landed,"N")],[1,2])
    claimed={"kind":"settle","id":"settle","uid":"r1","tick":4,"destination":"S","authorized":True}
    ck.reject("population/unauthorized-settlement",lambda:e.transition(landed,claimed|{"authorized":False}),
              lambda:landed,"invalid settlement")
    settled=e.transition(landed,claimed)
    ledgers={site:e.resident_ledger(settled,site) for site in ("N","S")}
    ck.eq("population/residual",[ledgers[site]["residual"] for site in ("N","S")],[0,0])
    ck.eq("population/identity-and-balance",[sorted(settled["people"]),e.count_world(settled)],[["r1","r2"],2])
    ck.reject("population/duplicate-settlement",lambda:e.transition(settled,claimed),lambda:settled,"duplicate")
    return {"initial":state,"transit":transit,"landed":landed,"settled":settled,"residence":ledgers,
            "scope":"P05-E two-site fixture; H/E production dispatch open"}


def p03_run(label, seq, trace=False):
    runner=IN/"p03/scheduler_candidates/p03_benchmark.py"
    args=[sys.executable,"-B",str(runner),*seq]
    if trace:
        args.append("--trace")
    r=subprocess.run(args,capture_output=True,check=True,timeout=100)
    record=json.loads(r.stdout)
    if trace:
        data=record.pop("trace")
        name=label+".json.gz"
        (OUT/name).write_bytes(gzip.compress(encode(data).encode(),mtime=0))
        record["trace_file"]=name
        return record,data
    return record


def scheduler(ref, contracts, ck, plan):
    results=[]
    for seed in (17,42,99):
        for engine, extra in (("fine",[]),("hybrid",[]),("hybrid",["--workers","2","--permute","--rename"]),("batch15",[])):
            results.append(p03_run(engine,["--n","16","--days","2","--seed",str(seed),"--engine",engine,*extra]))
        fine,hybrid,parallel,batch=results[-4:]
        observable=lambda row:[row["state_hash"],row["trace_hash"]]
        ck.eq(f"P03/{seed}/reference-vs-hybrid",observable(fine),observable(hybrid))
        ck.eq(f"P03/{seed}/technical-permutation",observable(hybrid),observable(parallel))
    ck.eq("P03/batch-negative",any(results[i]["trace_hash"]!=results[i+3]["trace_hash"] for i in range(0,len(results),4)),True)
    return results


def horizons(ref, contracts, ck, plan):
    records=[]
    traces=[]
    for years in (100,200):
        row, events=p03_run(f"p03-prefix-{years}",["--n","2","--days",str(years*365),"--seed","17","--engine","hybrid"],trace=True)
        b=row["balances"]
        ck.eq(f"century/{years}/balance",b["supplied"],sum(b[k] for k in ("stock","transit","in_clinic","used")))
        records.append(row|{"years":years,"events":len(events)})
        traces.append(events)
    boundary=100*365*1440
    before_cut=[[row for row in events if row[0]<boundary] for events in traces]
    ck.eq("century/prefix-before-terminal-cut",state_hash(before_cut[0]),state_hash(before_cut[1]))
    parent=next(r for r in read(P08/"evidence/parent_replay/horizon_runs.json") if r["years"]==200)
    ck.eq("century/200/historical", [records[1]["state_hash"],records[1]["trace_hash"]],
          [parent["state_hash"],parent["trace_hash"]])
    return {"runs":records,"common_prefix_events":[len(p) for p in before_cut],"cut_minute":boundary}


def delta(ref,contracts,ck,plan):
    source=IN/"p06c"
    temp=ROOT.parent/"p06-rerun"
    launch("p06_delta",[sys.executable,"-B",str(source/"scripts/run_delta.py"),str(IN/"p06"),
                       str(J/"data/reference"),str(IN/"p05f"),str(temp)])
    output={}
    parent=source/"evidence/delta/raw"
    for file in ("financing.json","summary.json","terminal-active-intervals.jsonl.gz","terminal-paired.json","terminal-trajectories.jsonl.gz"):
        ck.eq("P06/exact/"+file,sha(temp/file),sha(parent/file))
        output[file]=sha(temp/file)
    result=read(temp/"summary.json")
    ck.eq("P06/financing-estimands",[result["financing"][k]["exact_two_sided"] for k in ("same_state","worlds_paired")],[368,218])
    ck.eq("P06/no-exposure",result["terminal"]["reference"]["200"]["first_candidate_earlier"],0)
    ck.eq("P06/stagnation-service",result["terminal"]["stagnation"]["200"]["service_years_delta"],{"N":59,"S":59})
    return {"summary":result,"published_files_replayed":output}


def inventory(ref,contracts,ck,plan):
    from collections import Counter
    g2=IN/"g2"
    source=[json.loads(line) for line in (g2/"candidate_items.jsonl").read_text().splitlines()]
    by_port={}
    for port,row in contracts.items():
        for uid in row.get("uid_anchors",[]):
            by_port.setdefault(uid,[]).append(port)
    ck.eq("G2/identity-count",len({x["uid"] for x in source}),3632)
    ck.eq("G2/keep-count",sum(r["status"]=="R_PROTECTED_BASELINE" for r in source),158)
    counts=Counter()
    with (OUT/"coverage_by_item.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(["uid","source_id","layer","kind","g2_status","p09_status","scoped_fixture_ports"])
        for row in source:
            ports=by_port.get(row["uid"],[])
            mark="FIXTURE_PORT_ANCHOR_ONLY" if ports else "NO_NEW_RUNTIME_COVERAGE"
            layer = row["layer"] if row["layer"] is not None else "layer_unspecified"
            counts[layer,mark]+=1
            writer.writerow([row["uid"],row["source_id"],layer,row["kind"],row["status"],mark,
                             "|".join(sorted(ports))])
    with (OUT/"coverage_by_layer.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(["layer","all_g2_uids","fixture_port_anchors","no_new_runtime_coverage"])
        for layer in sorted({k[0] for k in counts}):
            linked=counts[layer,"FIXTURE_PORT_ANCHOR_ONLY"]
            rest=counts[layer,"NO_NEW_RUNTIME_COVERAGE"]
            writer.writerow([layer,linked+rest,linked,rest])
    return {"g2":len(source),"fixture_port_anchors":sum(row["uid"] in by_port for row in source),
            "reported_source":"P05J-bound ports, scope of trace, no completion claim"}


def main():
    OUT.mkdir()
    plan=read(ROOT/"preregistration.json")
    refs=load_references(J)
    contracts={p["node"]:p for p in read(J/"bound_ports.json")}
    sections={"p05j_reuse":lambda ck:upstream_j(ck),"market":lambda ck:market(refs,contracts,ck,plan),
              "care":lambda ck:care(refs,contracts,ck,plan),"learning":lambda ck:learning(refs,contracts,ck,plan),
              "civil":lambda ck:civil(refs,contracts,ck,plan),"p07":lambda ck:p07(refs,contracts,ck,plan),
              "population":lambda ck:population(refs,contracts,ck,plan),"scheduler":lambda ck:scheduler(refs,contracts,ck,plan),
              "horizons":lambda ck:horizons(refs,contracts,ck,plan),"p06_delta":lambda ck:delta(refs,contracts,ck,plan),
              "inventory":lambda ck:inventory(refs,contracts,ck,plan)}
    all_checks={}
    metrics=[]
    for label in plan["section_order"]:
        ck=CampaignChecks()
        start_wall,start_cpu=time.perf_counter_ns(),time.process_time_ns()
        try:
            save(label+".json",sections[label](ck))
        except Exception:
            save(label+"-error.json",{"traceback":traceback.format_exc()})
            ck.eq(label+"/runtime-aborted",False,True)
        passed,total=ck.total()
        all_checks[label]=ck.rows
        metrics.append({"section":label,"passed":passed,"total":total,"wall_ns":time.perf_counter_ns()-start_wall,
                        "parent_cpu_ns":time.process_time_ns()-start_cpu,
                        "python_process_peak_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                        "children_cpu_user_s_cumulative":resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime})
        print(label,passed,total,flush=True)
    save("invariant_receipts.json",all_checks)
    with (OUT/"campaign_metrics.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=metrics[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(metrics)
    save("gate_receipt.json",{"technical":"PASS_SCOPED" if all(r["passed"]==r["total"] for r in metrics)
                             else "PARTIAL_WITH_FAILURES","scientific":"PARTIAL","G3":"PARTIAL",
                             "sections": [{k:r[k] for k in ("section","passed","total")} for r in metrics],
                             "protocol_sha256":sha(ROOT/"preregistration.json"),
                             "environment":{"python":platform.python_version(),"host":platform.platform()},
                             "open":plan["open"]})
    if any(r["passed"]!=r["total"] for r in metrics):
        raise SystemExit(1)


if __name__=="__main__":
    main()
