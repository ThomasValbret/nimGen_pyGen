"""Read-only qualification of the contracts and exact source evidence used by P08 v2."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("repo",type=Path)
parser.add_argument("inputs",type=Path)
args=parser.parse_args()

def git(*argv):
    return subprocess.check_output(["git","-C",str(args.repo),*argv])

def blob(ref,path):
    return git("show",f"{ref}:{path}")

def qualified(ref,folder,paths):
    records=[]
    for path in paths:
        root="/".join(filter(None,[folder,path]))
        raw=blob(ref,root)
        records.append({"path":root,"bytes":len(raw),"sha256":sha256(raw).hexdigest(),
                        "git_blob":git("rev-parse",f"{ref}:{root}").decode().strip()})
    return {"commit":ref,"path":folder,"tree":git("rev-parse",f"{ref}:{folder}" if folder else f"{ref}^{{tree}}").decode().strip(),
            "evidence_read":records}

pieces={
 "base":["worldfit/game_core.py","worldfit/social_life.py","worldfit/runtime.py","docs/causalite_sociale.md","pyproject.toml"],
 "p03":["scheduler_candidates/p03_benchmark.py","out/raw_results.json","numeric_rng_protocol.json","interfaces/P08_runtime_interface.json"],
 "p03b":["b2_2/rng_receipt.json","b2_3/nim_ci_receipt.json","contracts/replay_contract_b.json","contracts/scheduler_workloads_b.json"],
 "g1r":["G1R/KEEP.json","decision_register.jsonl","contracts/replay_contract.json","contracts/execution_contract.json",
        "contracts/resolution_handoff.json","contracts/numeric_contract.json","contracts/time_contract.json","handoff/P08.json"],
 "g2":["gate_receipt.json","scc_plan.json","M40_port_spec.json","producer_role_rules.json","source_manifest.json"],
 "p04":["decision_P04.md","gate_receipt.json","evidence/lumpability.json","profile_receipt.json","handoff.json",
        "publication_2026-12-18/coverage_recheck.json"],
 "p04x":["gate_receipt.json","handoff.json"],
 "jnew":["gate_receipt.json","handoffs/P08.json","evidence/verification_2026-12-19/linked_port_graph.json",
         "evidence/verification_2026-12-19/resolution_boundary_raw.json","scripts/exact_checkpoint.py","scripts/ledger.py"],
 "p06v2":["gate_receipt.json","handoffs/P08.json","scripts/witnesses.py","scripts/profile.py","decision_P06.md","composition_report.md"],
 "p06":["gate_receipt.json","handoff.json","scripts/experiment.py","scripts/hazard_vectors.nim","evidence/python/composition.json"],
 "lh-run-P07-v1-2026-12-18-production":["gate_receipt.json","handoff.json","scripts/incarnation.py"],
 "lh-run-P07-v1-2026-12-19-qualification":["gate_receipt.json","handoff.json","scripts/session.py","results/p08_resume.json",
                                       "results/ordinary_life.json","observation_contracts.jsonl","results/differential.json"],
 "p08v1":["analysis_pass1.md","LH_P08_memoire-et-performances_analysis_pass1_v1_2026-12-18.md","import.json",
          "manifest.json","decision_P08.md","scripts/preregistration.json","scripts/store.py","scripts/p05j_bind.py"]
}
configured=json.loads(args.inputs.read_bytes())
records={key:qualified(*configured[key],paths) for key,paths in pieces.items()}
records["p04x_reconstruction"]=qualified("a7d5b12b72bb53c68e1a1887867cbc756284ca93",
    "audit/P04x/reconstruction_G1R_2026-12-15",["interfaces/P08_interface.json","evidence/replay_receipt.json","decision_P04x.md"])
records["p05j_original"]=qualified("45e3160ad9150a6cc13e38a496fcdda0c208414d",
    "audit/evidence/lh-run-P05-J-integration-v1-2026-12-18",["gate_receipt.json","handoffs/P08.json"])
records["p06_publication"]=qualified("167e68e0bdd8010a79fa369b00226672bfc29aff",
    "audit/evidence/lh-run-P06-v1-2026-12-18-production-publication",["publication_receipt.json","independent_replay.json"])
records["orchestrator"]=qualified("ba70ba3ffc697fbdaaebcec69f54d598b99a8665","audit/orchestrator",["README.md","lh.py","delivery.py"])
p04sha,p04root=configured["p04"]
lump=json.loads(blob(p04sha,f"{p04root}/evidence/lumpability.json"))
def outcome(matrix,row):
    return sum(map(Fraction,matrix[row][2:4]))
base=[str(outcome(lump["base"],row)) for row in (0,1)]
changed=[str(outcome(lump["intervention"],row)) for row in (0,1)]
assert (base,changed)==(["1/5","1/5"],["1/4","1/5"])
report=records["p08v1"]["evidence_read"][:2]
assert {x["sha256"] for x in report}=={"2879d96dd9b2d8670f1adee4286ea78cd11f8ef03cb582f55cf5996cd332ca29"}
print(json.dumps({"instructions_version":"0.0.6","job":"P08","version":"v2",
                  "report":{"origin":"P08 v1 user-supplied full text, kept without re-encoding",
                    "sha256":report[0]["sha256"],"bytes":report[0]["bytes"]},
                  "P04_counterexample_exact_check":{"law_spontaneous":base,"targeted_intervention":changed,
                    "scope":"exact two-row projection verification from P04 rational fixture"},
                  "sources":records},indent=2,ensure_ascii=False))
