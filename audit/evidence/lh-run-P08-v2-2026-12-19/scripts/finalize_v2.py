"""Assemble the qualification receipt from actual safe orchestrator outputs."""
from hashlib import sha256
import json
from pathlib import Path

package=Path("package")
a=package/"evidence/pilot"
b=package/"evidence/intermediate"
c=package/"evidence/raw"
def read(path): return json.loads(path.read_bytes())
def sha(path): return sha256(path.read_bytes()).hexdigest()
def save(path,value): path.write_text(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
checks=[read(p/"checks.json") for p in (a,b,c)]
old=[r for r in checks[0] if not r["pass"]]
assert len(old)==1 and old[0]["test"]=="care/actual-budget-debit"
assert all(r["pass"] for runs in checks[1:] for r in runs)
select=("shape","seed","variant","state_hash","query_hash","prefix_hash","rows")
comparison = []
for initial,middle,last in zip(*(read(p/"storage_benchmark_raw.json") for p in (a,b,c)),strict=True):
 assert all(initial[k]==middle[k]==last[k] for k in select)
 comparison.append({k:last[k] for k in select})
p07=read(c/"p07_inquiry.json")
assert p07["answer"]["tick"] < p07["receipt"]["tick"]
assert p07["continuous_hash"]==p07["restored_hash"]
mid=read(b/"p07_inquiry.json")
proof={"instructions_version":"0.0.6","stored_state_query_and_prefix_hashes_match_across_runs":len(comparison),
      "p05j_exact_boundaries_same_bytes":len({sha(p/"p05j_commands.json") for p in (a,b,c)})==1,
      "pilot_care_failure":old[0],
      "paired_care_replacement":next(r for r in checks[2] if r["test"]=="care/marginal-debit-against-matched-tick"),
      "intermediate_summary_error":{"continuous_hash":mid["continuous_hash"],"reported_restored_hash":mid["restored_hash"],
          "causal_equality_control":next(r for r in checks[1] if r["test"]=="inquiry/saved-and-continuous-state-equal")},
      "final_inquiry_hash":p07["restored_hash"],"matched_probe_balances":p07["care"],"paired_benchmark_hashes":comparison}
save(package/"evidence/replay_comparison.json",proof)
lock=read(package/"input_lock.json")
lock["recipes"]={str(v):sha(Path(f"recipe-attempt-0{v}.json")) for v in (1,2,3)}
lock["guide"]={"version":"0.0.6","url":"https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1"}
lock["programme"]={"section":11,"last_edit_utc":"2026-12-19T06:23:49.441Z","url":"https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3"}
lock["report"]["v2_specific_report"]={"status":"not located as a distinct source; exact v1 report preserved in full",
                                     "v2_preregistration":"scripts/preregistration.json"}
save(package/"input_lock.json",lock)
d=read(c/"campaign_receipt.json")
assert not d["failures"] and d["checks"]["passed"]==d["checks"]["total"] and d["p06v2"]>0
gate=read(package/"gate_receipt.json")
gate.update({"scoped_controls":d["checks"],"production_execution":"run-03"})
gate["benchmarks"]["P06_v2_joint_fh_checks"]=d["p06v2"]
gate["benchmarks"]["P06_v2_joint_fh_measurements"]=len(read(c/"p06v2.json")["samples"])
gate["R"]["R1"]="PASS_SCOPED_FIXED_P05J_BOUNDARY_AND_P06_JOINT_CHECKPOINT"
save(package/"gate_receipt.json",gate)
