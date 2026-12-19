"""Produce replayable raw observations, paired contrasts and the verdict of the fixture."""
from collections import defaultdict
import gzip
import json
from pathlib import Path
import sys

from campaign import portfolio
from profile import canonical


def save(out, name, data):
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                            encoding="utf-8")


def main():
    reference, target = map(Path, sys.argv[1:])
    sys.path.insert(0, str(reference.resolve()))
    from witnesses import exercise
    target.mkdir()
    spec = json.loads((Path(__file__).parent.parent / "tech_campaign_specs/preregistration.json").read_text())
    checks, scenes = exercise()
    rows = []
    statuses = defaultdict(int)
    with gzip.GzipFile(filename="", mode="wb", fileobj=(target / "trajectories.jsonl.gz").open("xb"),
                      mtime=0) as raw:
        for scenario in spec["scenarios"]:
            for seed in spec["seeds"]:
                row = portfolio(seed, scenario, spec)
                raw.write((canonical(row) + "\n").encode())
                for observation in row["observations"]:
                    rows.append({"scenario": scenario, "seed": seed, **observation})
                for event in row["events"]:
                    statuses[event["stage"]] += 1
                check_run(row, spec, checks)
    save(target, "checks.json", checks)
    save(target, "game_witnesses.json", scenes)
    save(target, "horizon_observations.json", rows)
    baseline = {(row["seed"], row["horizon"]): row for row in rows if row["scenario"] == "reference"}
    grouped = defaultdict(list)
    for row in rows:
        base = baseline[row["seed"], row["horizon"]]
        grouped[row["scenario"], row["horizon"]].append({
            "seed": row["seed"], "candidates": row["candidate_count"] - base["candidate_count"],
            "corroborations": row["corroboration_count"] - base["corroboration_count"],
            "service_N": row["service_years"]["N"] - base["service_years"]["N"],
            "service_S": row["service_years"]["S"] - base["service_years"]["S"],
            "credits": row["credits"] - base["credits"],
            "priority": row["private_priority"], "no_candidate": row["candidate_count"] == 0,
            "no_adoption": row["adopters"] == 0
        })
    summary = []
    for (scenario, horizon), pairs in grouped.items():
        moments = {}
        for key in ("candidates", "corroborations", "service_N", "service_S", "credits"):
            values = [pair[key] for pair in pairs]
            moments[key] = {"min": min(values), "max": max(values), "sum": sum(values),
                            "n": len(values), "nonzero": sum(value != 0 for value in values)}
        summary.append({"scenario": scenario, "horizon": horizon, "contrasts": moments,
                        "private_priority_parallel": sum(row["priority"] == "parallel-bio" for row in pairs),
                        "private_priority_none": sum(row["priority"] is None for row in pairs),
                        "no_candidate": sum(row["no_candidate"] for row in pairs),
                        "no_adoption": sum(row["no_adoption"] for row in pairs)})
    save(target, "paired.json", [{"scenario": k[0], "horizon": k[1], "pairs": v} for k, v in grouped.items()])
    failure = [check["test"] for check in checks if not check["pass"]]
    result = {"observations": len(rows), "trajectories": len(rows) // len(spec["horizons"]),
              "years": len(rows) // len(spec["horizons"]) * max(spec["horizons"]),
              "checks": len(checks), "failures": failure, "event_counts": statuses, "scenarios": summary}
    save(target, "summary.json", result)
    print(canonical({key: value for key, value in result.items() if key != "scenarios"}))
    if failure:
        raise SystemExit(1)


def check_run(row, spec, checks):
    scenario = row["scenario"]
    cfg = spec["fixture"]

    def add(test, success):
        checks.append({"test": f"{scenario}/{row['seed']}/{test}", "pass": success})

    budgets = row["budget"]
    add("conserved budget", all(sum(year["allocation"].values()) + year["education"] + year["unspent"] ==
                                cfg["annual_credits"] and year["unspent"] >= 0 for year in budgets))
    add("allocated within request", all(all(0 <= v <= b["requested"][k] for k, v in b["allocation"].items())
                                        for b in budgets))
    add("separate occurrences", len({(e["project"], e["attempt"]) for e in row["events"] if e["stage"] == "candidate"})
        == sum(e["stage"] == "candidate" for e in row["events"]))
    add("no clinical output", not any(e["stage"] in {"prototype", "production", "adopted"} and
                                      e["project"].endswith("-bio") for e in row["events"]))
    if scenario == "biology":
        add("effective reallocation offset", all(b["biology_transfer"] == cfg["biology_transfer"] for b in budgets[:30]))
    if scenario == "no_route":
        add("missing required route", not any(e["stage"] == "candidate" and e["project"] in {"workshop", "terminal"}
                                             for e in row["events"]))
    if scenario in {"private", "private_exit"}:
        add("private outcome not disclosed automatically", not any(e["stage"] == "corroborated" and
             e["project"] == "parallel-bio" and e["public"] for e in row["events"]))
    if scenario == "private_exit":
        add("withdrawal freezes spending", all(b["allocation"]["parallel-bio"] == 0 for b in budgets[cfg["private_exit"]:]))
    if scenario == "abandon":
        add("withdrawal freezes spending", all(b["allocation"]["public-bio"] == 0 for b in budgets[cfg["withdrawal"]:]))
    if scenario == "interrupted":
        start, end = cfg["pause"]
        add("pause freezes spending", all(b["allocation"]["workshop"] == 0 for b in budgets[start:end]))
    if scenario == "mentoring":
        add("mentorship completes before departure", any(
            e["stage"] == "completed" and e.get("seat") == "mentor/technical" and e["year"] < cfg["departure"]
            for e in row["events"]))
    if scenario == "constrained":
        add("independent local demand and distant supply", row["observations"][-1]["service_years"]["S"] == 0)


if __name__ == "__main__":
    main()
