"""Run preregistered cross-lot scenarios against the locked, unmodified references."""
import argparse
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from circuits import (Checks, authority_checks, civil_circuit, contract_negatives, house_circuit,
                      learning_circuit, market_circuit)
from trace import graph, load_references

ROOT = Path(__file__).resolve().parents[1]


def encode_exact(value):
    if isinstance(value, Fraction):
        return {"numerator": value.numerator, "denominator": value.denominator}
    raise TypeError(f"Unsupported JSON value: {type(value)}")


def save(out, name, data):
    text = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2,
                      allow_nan=False, default=encode_exact)
    (out / name).write_text(text + "\n")


def run(out):
    modules = load_references(ROOT)
    out.mkdir(parents=True, exist_ok=False)
    policy = json.loads((ROOT / "data/fixture_policy.json").read_text())["examples"]
    bound = json.loads((ROOT / "bound_ports.json").read_text())
    contracts = {item["node"]: item for item in bound}
    checks = Checks()
    contract_negatives(checks)
    authority_checks(checks, [json.loads(line) for line in (ROOT / "authority_matrix.jsonl").read_text().splitlines()])
    results, traces = {}, []

    def record(execution):
        result, trace = execution
        results[trace.scenario] = result
        traces.append(trace)
        return result

    for closed, revoked, late_revoke in product((False, True), repeat=3):
        if revoked and late_revoke:
            continue
        def market(observe=False, reverse=False, compact=True):
            return record(market_circuit(modules, contracts, checks, closed=closed,
                          revoked=revoked, late_revoke=late_revoke, observe=observe,
                          reverse=reverse, compact=compact, **policy["market"]))
        normal = market()
        checks.eq(f"market/{closed}/{revoked}/{late_revoke}/differential_observation", normal, market(observe=True))
        checks.eq(f"market/{closed}/{revoked}/{late_revoke}/differential_permutation", normal, market(reverse=True))

        if closed and not revoked:
            detail=market(compact=False)
            observable=lambda r: [r["arrival"],r["book"],r["civil_sample"],r["ration"],r["state"]["pending"]]
            checks.eq(f"market/{closed}/{late_revoke}/R1_detailed_vs_compact",observable(detail),observable(normal))

    care = policy["care"]
    for mandate, time, piece, route in product((False,True),repeat=4):
        record(house_circuit(modules,contracts,checks,mandate=mandate,time=time,piece=piece,route=route,
          supply=care["stock"],amount=care["unit"],delay=care["effect_delay_quanta"],
          care_window=care["care_window_start"]))

    learning = policy["learning"]
    for rights, budget, equipment, cancel, pause in product((False,True),repeat=5):
        row = dict(rights=rights,budget=budget,equipment=equipment,cancel=cancel,pause=pause,
                   prior=Fraction(learning["prior_fixture_score"]),
                   feedback=Fraction(learning["observed_fixture_feedback"]), weight=Fraction(learning["fixture_weight"]))
        c1=record(learning_circuit(modules,contracts,checks,**row))
        c2=record(learning_circuit(modules,contracts,checks,**row,observe=True))
        checks.eq(f"learning/{rights}{budget}{equipment}{cancel}{pause}/differential",c1,c2)

    procedure=policy["procedure"]
    for allowed, conflicting in product((False,True),repeat=2):
        kwargs=dict(allowed=allowed,conflicting=conflicting,case=procedure["case"],
                    effective=procedure["effective_tick"],notification_due=procedure["notification_due_tick"])
        c1=record(civil_circuit(modules,contracts,checks,**kwargs))
        c2=record(civil_circuit(modules,contracts,checks,**kwargs,observe=True))
        checks.eq(f"civil/{allowed}/{conflicting}/differential",c1,c2)

    structure=graph(traces)
    checks.eq("graph/no-same-time-algebraic-cycle-in-these-circuits",structure["same_physical_time_scc"],[])
    covered={row['node'] for trace in traces for row in trace.rows}
    checks.eq("graph/all-adapters-exercised",sorted(covered),sorted(contracts))
    # Positive affordances and the observability limits in this profile.
    checks.eq("jeu/no-right-no-action", results["civil/000"]["choice"],"wait")
    checks.eq("jeu/action-with-right", results["civil/010"]["choice"],"activity")
    checks.eq("jeu/transport-intervention", [results[f"market/{name}"]["arrival"]
              for name in ("0/0/0/0/0","1/0/0/0/0")], [4,5])
    bindings=[]
    for scenario,result in sorted(results.items()):
        state=result.get("state")
        if state is None:
            continue
        for key,cell in sorted(state["cells"].items()):
            bindings.append({"scenario":scenario,"key":key,"owner":cell["owner"],"since_us":cell["since_us"],
                             "until_us_exclusive":None,"version":cell["version"],"epoch":cell["epoch"],
                             "unit":cell["unit"],"scope":"fixture"})
        for transfer in state["authority_transfers"]:
            for key,change in sorted(transfer["changes"].items()):
                bindings.append({"scenario":scenario,"key":key,"owner":change["previous_owner"],
                                 "since_us":change["prior_start_us"],"until_us_exclusive":change["previous_end_us"],
                                 "unit":state["cells"][key]["unit"],"scope":"fixture"})
    save(out,"executed_authority_instances.json",bindings)
    save(out,"scenario_results.json",results)
    save(out,"traces_raw.json",{trace.scenario:trace.rows for trace in traces})
    save(out,"dependency_graph.json",structure)
    save(out,"checks_raw.json",checks.rows)
    save(out,"native_vectors.json",{
        "market_open_arrival":results["market/0/0/0/0/0"]["arrival"],
        "market_closed_arrival":results["market/1/0/0/0/0"]["arrival"],
        "market_paid":results["market/1/0/0/0/0"]["book"]["money"]["s|X"],
        "precommit_revoked_settlements":len(results["market/0/1/0/0/0"]["state"]["cells"]["book"]["value"]["orders"]),
        "civil_executions":results["civil/010"]["executions"],
        "civil_notice_at":results["civil/010"]["notice_at"],
        "practice_no_pause":results["learning/111000"]["due"],
        "practice_paused":results["learning/111010"]["due"],
        "practice_cancelled_score_num4":int(4*results["learning/111100"]["score"]),
        "practice_completed_score_num4":int(4*results["learning/111000"]["score"]),
    })
    passed,total=checks.total()
    receipt={"status":"PASS" if passed==total else "FAILED","passed":passed,"total":total,
             "scenario_count":len(results),"families":{lot:sum(k.startswith(lot+"/") for k in results)
             for lot in ["market","care","learning","civil"]},"source_scope":"locked upstream pure operators, P05-J adapters",
             "scientific_gate":"NOT_EVALUATED_HERE"}
    save(out,"run_receipt.json",receipt)
    print(json.dumps(receipt,sort_keys=True))
    return passed==total


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("out",type=Path)
    if not run(cli.parse_args().out):
        raise SystemExit(1)
