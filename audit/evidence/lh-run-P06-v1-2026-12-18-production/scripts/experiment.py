"""Execute all preregistered P06 reference checks and write raw reproducible evidence."""
import argparse
from collections import defaultdict
from fractions import Fraction
import gzip
import importlib
import json
from pathlib import Path
import statistics
import sys

from campaign import available_groups, run_campaign
from fit import fit


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


class Checks:
    def __init__(self):
        self.rows = []

    def eq(self, name, actual, expected):
        self.rows.append(dict(check=name, actual=actual, expect=expected, passed=actual == expected))


def composition(ref, checks):
    i, ic, g, b, market = (ref[key] for key in ("i", "i_complement", "g", "b", "market_fixture"))
    scope = [["fund", "region", "research"]]
    rule = {"start": 0, "end": 10, "scope": scope}
    grant = {"agent": "delegate", "scope": scope, "start": 0, "end": 10, "parent": None,
             "root_authorized": True}
    acts = [{"order": 1, "start": 3, "end": 9, "field": "budget", "target": "campus", "value": 2}]
    policy_trace = []
    for authorized in (False, True):
        for equipped in (False, True):
            for revoked in (False, True):
                mandate = dict(grant, revoked_at=4) if revoked else grant
                rights = [dict(id="research", subject="delegate", jurisdiction="region", status="recognized",
                               start=0, end=10)] if authorized else []
                for tick in (2, 4, 8, 9):
                    key = f"act/{authorized}/{equipped}/{revoked}/{tick}"
                    allowed = bool(g.rights_at(rights, "delegate", tick, "region")) and g.competence(
                        rule, {"grant": mandate}, "grant", "delegate", "fund", "region", "research", tick)
                    base = {"budget": 0}
                    policy = i.apply_policy(base, acts if allowed else [], "campus", tick)
                    seats = i.places([policy["budget"], int(equipped), 1])
                    learners = i.enroll(["learner"], ["learner"], seats)
                    receipt = bool(learners)
                    score = b.learn(0.25, 0.75, 0.5) if receipt else 0.25
                    right = ic.read_permission({"source_owner": "P05-G", "version": 1, "permission": allowed}, 1)
                    use = ic.local_capability(["method"], ["method"] if score >= 0.5 else [], equipped, right)
                    expected = authorized and equipped and 3 <= tick < 9 and (not revoked or tick < 4)
                    checks.eq(key + "/capacity", bool(use["executable"]), expected)
                    checks.eq(key + "/immutable_base", base, {"budget": 0})
                    checks.eq(key + "/no_score_without_occurrence", score, 0.5 if expected else 0.25)
                    policy_trace.append(dict(case=key, permission=allowed, proposal=policy, practice=receipt,
                                             learned=score, available=use))
    checks.eq("adoption/unknown_right", ic.local_capability(["method"], ["method"], True, None)["executable"], [])
    checks.eq("adoption/archive_only", ic.local_capability(["method"], [], True, True)["executable"], [])
    checks.eq("adoption/archive_survives", ic.local_capability(["method"], [], True, True)["codified"], ["method"])
    repeated = [dict(id="a", tick=1, lab="same", dataset="d", outcome="positive"),
                dict(id="b", tick=2, lab="same", dataset="other", outcome="positive"),
                dict(id="publication", tick=3, lab="", dataset="", outcome="publication")]
    checks.eq("validation/independence_before_transfer", ic.validation_state(repeated)["status"], "CANDIDATE")
    checks.eq("validation/explicit_conflict",
              ic.validation_state(repeated + [dict(id="c", tick=3, lab="other", dataset="c", outcome="negative")])["status"],
              "CONTESTED")
    checks.eq("validation/discovery_no_capacity", i.stage(True, False, True, True, False)["capacity"], False)
    checks.eq("market/initial_fixture_conservation", market.verify(market.open_book()), None)
    vectors = []
    for threshold in (Fraction(3, 5), Fraction(2), Fraction(17, 3)):
        for before in (Fraction(1, 3), Fraction(1, 2)):
            for pause in (0, 3):
                intervals = [(2, before), (pause, 0), (12, Fraction(2, 3))]
                batch_time = i.active_crossing(intervals, threshold)
                state = {"elapsed": "0", "remaining": str(threshold), "event_time": None}
                for dt, rate in intervals:
                    prior = state
                    state = ic.advance_hazard(state, dt, rate)
                    if rate == 0:
                        checks.eq(f"pause/{threshold}/{before}/{pause}", state["remaining"], prior["remaining"])
                checks.eq(f"dual_parent/{threshold}/{before}/{pause}", state["event_time"], str(batch_time))
                vectors.append(dict(threshold=str(threshold), segments=[(dt, str(rate)) for dt, rate in intervals],
                                    batch=str(batch_time), incremental=state))
    groups = [["power"], ["partner", "local"]]
    witnesses = []
    for available in (set(), {"power"}, {"power", "local"}, {"partner", "power"}):
        graph, tree, free = [available_groups(groups, available, mode) for mode in ("graph", "tree", "free")]
        checks.eq("ablation/graph/" + sorted(available).__repr__(), graph, "power" in available and len(available) == 2)
        witnesses.append(dict(available=sorted(available), graph=graph, tree=tree, free=free))
    checks.eq("ablation/tree_missing_mandatory_group", witnesses[1]["tree"], True)
    checks.eq("ablation/free_missing_all", witnesses[0]["free"], True)
    hourly = i.active_crossing([(4, 1)], 3)
    checks.eq("ablation/persistent_threshold_repartition", str(hourly), str(i.active_crossing([(1, 1)] * 4, 3)))
    fake_per_tick_probability = {str(n): str(1 - Fraction(9, 10)**n) for n in (1, 2, 4)}
    checks.eq("ablation/constant_per_tick_reroll_creates_step_bias",
              len(set(fake_per_tick_probability.values())), 3)
    return dict(policies=policy_trace, hazard_vectors=vectors, ablation=witnesses,
                constant_probability_per_tick=fake_per_tick_probability)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--identities", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir()
    sys.path.insert(0, str(args.reference.resolve()))
    ref = {name: importlib.import_module(name) for name in ("i", "i_complement", "b", "g", "market_fixture")}
    spec = json.loads(args.spec.read_bytes())
    identities = json.loads(args.identities.read_bytes())
    checks = Checks()
    dump(args.output / "composition.json", composition(ref, checks))
    dump(args.output / "calibration_receipts.json", fit(spec, args.output))
    first = spec["seeds"]["first"]
    seeds = range(first, first + spec["seeds"]["count"])
    aggregated = defaultdict(list)
    by_case = {}
    events = 0
    years = 0
    # Hold raw evidence for every run. Empty filename and mtime make the archive replayable.
    with (args.output / "trajectories.jsonl.gz").open("xb") as file, gzip.GzipFile(
        filename="", mode="wb", fileobj=file, mtime=0
    ) as archive:
        for name in spec["scenarios"]:
            for horizon in spec["horizons_years"]:
                for seed in seeds:
                    run = run_campaign(spec, identities, name, seed, horizon, ref)
                    archive.write((json.dumps(run, ensure_ascii=False, separators=(",", ":")) + "\n").encode())
                    events += len(run["events"])
                    years += horizon
                    aggregated[name, horizon].append(run["final"])
                    by_case[name, horizon, seed] = run["states"][-1]
                    for period in run["states"]:
                        checks.eq(f"budget/{name}/{horizon}/{seed}/{period['year']}",
                                  period["spent"] + period["unspent"], spec["synthetic_parameters"]["budget_year"])
                        checks.eq(f"admissible/{name}/{horizon}/{seed}/{period['year']}",
                                  all(all(a <= m for a, m in zip(p["adoption"], p["maintenance"]))
                                      and (not any(p["adoption"]) or p["capacity"] and p["industry"])
                                      for p in period["projects"].values()), True)
                    if name == "sans_prerequis":
                        checks.eq(f"hard_prerequisites/{horizon}/{seed}",
                                  run["states"][-1]["projects"]["ARC-T-011"]["candidate"], False)
    for name in ("baseline", "interruption", "rivalite"):
        for seed in range(first, first + 3):
            run = run_campaign(spec, identities, name, seed, 100, ref)
            for slices in (2, 4):
                variant = run_campaign(spec, identities, name, seed, 100, ref,
                                       slices=slices, reverse=True, observe=True)
                checks.eq(f"replay/{name}/{seed}/{slices}", run == variant, True)
    def state(name, seed=first):
        return by_case[name, 200, seed]
    checks.eq("education/broad_diversity", len(set(state("education_large")["competence"].values()))
              <= len(set(state("education_elite")["competence"].values())), True)
    checks.eq("budget/targeted_offset", [state("budget_biologie")["allocations"][k] -
              state("baseline")["allocations"][k] for k in ("ARC-T-006", "ARC-T-010")], [2, -2])
    checks.eq("expert/loss_and_transmission", [state(name)["competence"]["biologie"] for name in
              ("expert_absent", "perte_expert", "perte_transmise", "baseline")], [4, 4, 6, 7])
    checks.eq("secret/no_external_diffusion_if_validated", all(not r["projects"]["ARC-T-006"]["public"]
              for (name, _, _), r in by_case.items() if name == "clandestin"), True)
    checks.eq("stagnation/at_least_one_seed_without_discovery",
              any(row["discoveries"] == 0 for row in aggregated["stagnation", 200]), True)
    checks.eq("local_adoption/reachable_external_delta", any(a["remote"] > b["remote"] and a["local"] == b["local"]
              for a, b in zip(aggregated["baseline", 200], aggregated["acces_inegal", 200])), True)
    checks.eq("abandon/end_credits", all(r["allocations"]["ARC-T-006"] == 0 and
              r["projects"]["ARC-T-006"]["abandoned"] for (name, _, _), r in by_case.items() if name == "abandon"), True)
    summary = []
    for (name, horizon), rows in aggregated.items():
        means = {metric: statistics.fmean(r[metric] for r in rows) for metric in rows[0]}
        summary.append(dict(scenario=name, horizon=horizon, seeds=len(rows),
                            means=means, no_discovery=sum(not r["discoveries"] for r in rows)))
    failures = [row for row in checks.rows if not row["passed"]]
    dump(args.output / "checks.json", checks.rows)
    result = dict(trajectories=len(by_case), simulated_years=years, recorded_events=events,
                  checks_total=len(checks.rows), checks_passed=len(checks.rows) - len(failures),
                  failed=failures, scenarios=summary)
    dump(args.output / "summary.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "scenarios"}, ensure_ascii=False))
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
