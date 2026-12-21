"""Reproduce the registered ENGINE-05 paired trajectories and durable controls."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from audit.implementation.capability_ports import discriminators as exp05
from worldfit._p08_store import Store, canonical, state_hash
from worldfit.civilization import advance_year, initial_state

from .verify_inputs import HERE, ROOT, load, read, require

ENGINE04 = HERE.parent / "P11-ENGINE-04"


def institutional_anchor(witnesses):
    """Import the issued ENGINE-04 receipts and their original effective dates."""
    witness = next(item for item in witnesses if item["case"] == "test_attested_handover_and_recovery")
    committed = {}
    for entry in witness["trace"]:
        receipt = entry.get("receipt")
        if receipt is not None:
            uid = receipt["occurrence_uid"]
            require(committed.setdefault(uid, receipt) == receipt, uid)
    handover, restoration, activity = (committed[uid] for uid in ("G:handover", "H:resume", "step:19"))
    facts = handover["fact"]
    instruments = facts["instruments"]
    require(witness["before"]["instruments"] == instruments == witness["final"]["instruments"],
            "continued institutional instrument")
    require(witness["final"]["titles"][facts["service_uid"]] == facts["holder"]
            and restoration["fact"]["handover_uid"] == handover["occurrence_uid"]
            and activity["fact"]["dwelling_dependencies"]["film"]["receipt"] == restoration["occurrence_uid"],
            "committed institutional lineage")
    return {"world_uid": handover["world_uid"], "role": "inherited_receipt_prefix",
            "institution_uid": facts["institution_uid"], "holder": facts["holder"],
            "instruments": instruments, "addressed_activity": activity["occurrence_uid"],
            "recovery_occurrence": restoration["occurrence_uid"], "handover_occurrence": handover["occurrence_uid"],
            "source_digest": state_hash(witness)}


def source_series(profile, run, trace, annual_credits):
    events = defaultdict(list)
    for event in run["events"]:
        events[event["year"]].append(event)
    intervals = {item["year"]: item for item in trace}
    require(len(intervals) == len(trace), "terminal intervals must have distinct years")
    projects, workshop = {}, None
    local = profile["local_service"]
    series = []
    for year, budget in enumerate(run["budget"]):
        require(budget["year"] == year, "P06 budget date")
        residual = annual_credits - sum(budget["allocation"].values()) - budget["education"] - budget["unspent"]
        require(residual == 0, "P06 annual research conservation")
        for event in events[year]:
            project, stage = event["project"], event["stage"]
            current = projects.get(project, {})
            if stage == "corroborated":
                projects[project] = current | {"knowledge": f"P06:{run['scenario']}:{run['seed']}:{project}:{year}",
                                               "public": event["public"], "corroborated_year": year}
            if (stage, project, event.get("site")) == ("service", local["project"], local["site"]):
                workshop = event
        series.append({"year": year, "seed": run["seed"], "scenario": run["scenario"],
                       "events": events[year], "budget": budget, "budget_residual": residual,
                       "terminal_interval": intervals.get(year),
                       "closing": {"projects": projects.copy(), "workshop_north": workshop}})
    return series


def simulate(profile, opening, series, right, use):
    state, records = opening, []
    for source in series:
        state, record = advance_year(state, profile, source, right=right, use=use)
        records.append(record)
    return state, records


def durable_replay(path, initial, records, profile, series, right, use):
    """Reopen the P08 journal at 100 and after an interrupted year-101 commit."""
    cut = profile["calendar"]["horizons"][0]
    failure_year = profile["training"]["enrollment"]["start"]
    require(failure_year >= cut, "failure probe must follow prefix cut")
    store = Store(path, create=True, initial=initial)
    anchor = state_hash(initial)
    state = initial
    cut_head = None

    def append(before, after, row, hook=lambda _: None):
        return store.append(f"year:{row['year']}", before, after, row["year"], row, hook)

    def cut_before_commit(stage):
        if stage == "before_commit":
            raise RuntimeError("interrupted before commit")

    try:
        for index, source in enumerate(series):
            if index == cut:
                cut_head = store.head()
                store.close()
                store = Store(path)
                require(store.restore() == state and store.verify_archive() == cut, "P08 prefix cut")
            after, row = advance_year(state, profile, source, right=right, use=use)
            require(row == records[index], "durable annual occurrence diverged")
            if index == failure_year:
                before = store.head()
                try:
                    append(state, after, row, cut_before_commit)
                except RuntimeError as error:
                    require(str(error) == "interrupted before commit", "unexpected replay error")
                else:
                    raise ValueError("precommit failure was ignored")
                store.close()
                store = Store(path)
                require(store.head() == before and store.restore() == state, "P08 precommit rollback")
            require(append(state, after, row) == "committed", "annual effect was not committed")
            if index == failure_year:
                require(append(state, after, row) == "duplicate", "duplicated annual effect")
            state = after
        end = store.head()
        require(store.restore() == state and store.verify_archive() == len(series), "P08 terminal state")
    finally:
        store.close()
    return {"anchor": anchor, "checkpoint": cut_head, "end": end, "rollback_year": failure_year,
            "precommit_effects": 0, "idempotent_retry": True}


def first_event(events, stage, cut):
    first = next((event["year"] for event in events if event["stage"] == stage), None)
    return {"year": first, "observed": first is not None, "censor_at_year": cut if first is None else None}


def endpoint(records, state, projects):
    cut = state["year"]
    events = [event for row in records for event in row["research"]["events"]]
    research = {}
    for project in projects:
        watched = [event for event in events if event["project"] == project]
        counts = Counter(event["stage"] for event in watched)
        research[project] = {"events": dict(counts), "first_candidate": first_event(watched, "candidate", cut),
                             "first_corroboration": first_event(watched, "corroborated", cut),
                             "first_adoption": first_event(watched, "adopted", cut)}
    service = [row["service"] for row in records]
    installed = state["first_adoption"]
    interruptions = []
    for year, row in enumerate(service):
        if row["interrupted"]:
            interruptions.append({"start": year, "first_reason": row["reason"], "recovery": None})
        if row["available_service"] and interruptions and interruptions[-1]["recovery"] is None:
            interruptions[-1]["recovery"] = year
    for episode in interruptions:
        recovery = episode["recovery"]
        episode.update(right_censored=recovery is None,
                       elapsed=(cut if recovery is None else recovery) - episode["start"])
    intervals = [row["research"]["terminal_interval"] for row in records
                 if row["research"]["terminal_interval"] is not None]
    return {"horizon": cut, "population": records[-1]["population"],
            "research": research, "terminal_funded_research_years": len(intervals),
            "terminal_exposed_years": sum(record["prior_workshop_service"] for record in intervals),
            "terminal_portfolio_opportunity_years": cut,
            "service": {"site_years": cut, "demand_years": sum(row["demand"] for row in service),
                        "capacity_years": sum(row["capacity"] for row in service),
                        "available_years": sum(row["available_service"] for row in service),
                        "use_years": sum(row["ecology"]["withdrawal"] > 0 for row in records),
                        "withdrawal_units": sum(row["ecology"]["withdrawal"] for row in records),
                        "first_adoption_year": installed, "adoption_censored_at": cut if installed is None else None,
                        "interruptions": interruptions, "annual_reasons": dict(Counter(row["reason"] for row in service))},
            "gestations_pending": sorted(uid for uid, person in state["population"]["people"].items()
                                         if person["gestation"] is not None),
            "enrollment_pending": state["seat"],
            "state_sha256": state_hash(state)}


def compare(summaries, cut, arm):
    """Use matched pairs as denominator, distinct from exposures and person-years."""
    projected = [(row["arms"]["reference"][str(cut)], row["arms"][arm][str(cut)]) for row in summaries]
    require(all(a["research"] == b["research"] and a["population"] == b["population"] for a, b in projected),
            "local intervention changed the pinned P06 or E background")
    return {"matched_pairs": len(projected),
            "site_years_per_arm": sum(a["service"]["site_years"] for a, _ in projected),
            "common_terminal_funded_research_years": sum(a["terminal_funded_research_years"] for a, _ in projected),
            "common_terminal_exposed_years": sum(a["terminal_exposed_years"] for a, _ in projected),
            "terminal_first_candidate_event_pairs": sum(a["research"]["terminal"]["first_candidate"]["observed"]
                                                       for a, _ in projected),
            "terminal_first_candidate_censored_pairs": sum(not a["research"]["terminal"]["first_candidate"]["observed"]
                                                          for a, _ in projected),
            "terminal_first_corroboration_event_pairs": sum(a["research"]["terminal"]["first_corroboration"]["observed"]
                                                           for a, _ in projected),
            "arm_minus_reference": {metric: sum(b["service"][metric] - a["service"][metric] for a, b in projected)
                                    for metric in ("capacity_years", "available_years", "use_years", "withdrawal_units")},
            "reference_interrupted_paths": sum(bool(a["service"]["interruptions"]) for a, _ in projected),
            "changed_interrupted_paths": sum(bool(b["service"]["interruptions"]) for _, b in projected),
            "changed_censored_episodes": sum(episode["right_censored"] for _, b in projected
                                             for episode in b["service"]["interruptions"]),
            "pairs_with_service_change": sum(a["service"]["available_years"] != b["service"]["available_years"]
                                             for a, b in projected)}


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def stream(handle, data):
    handle.write(canonical(data) + b"\n")


def campaign(out, work, upstream_witnesses):
    profile = load(HERE / "profiles.json")
    spec = exp05.pinned_json("p06_parent_spec")
    registration = exp05.pinned_json("p06_complement_spec")
    postal = registration["terminal"]
    cuts = profile["calendar"]["horizons"]
    short, long = cuts
    require(cuts == spec["horizons"] == postal["horizons"]
            and set(profile["research"]["scenarios"]) == set(postal["scenarios"])
            and profile["research"]["terminal_rate_factor"] == postal["exposed_factor"]
            and profile["source_profiles"]["research"] == registration["profile"], "P06 profile identity")
    source_root = work / "p06"
    source_root.mkdir()
    exp05.stage_replay_modules(source_root)
    sys.path.insert(0, str(source_root))
    from campaign_variant import portfolio
    from profile import right, use

    corpus = {(row["scenario"], row["seed"]): row for row in
              map(json.loads, gzip.decompress(exp05.verify_blob(exp05.PINS["p06_parent_corpus"])).splitlines())}
    original = read(ENGINE04 / "witnesses.jsonl")
    require(upstream_witnesses.read_bytes() == original, "ENGINE-04 raw witnesses must reproduce bytewise")
    institution = institutional_anchor(list(map(json.loads, original.splitlines())))
    factor = Fraction(postal["exposed_factor"])
    summaries, durable = [], []
    with ((out / "annual.jsonl.gz").open("xb") as file, gzip.GzipFile(fileobj=file, mode="wb", mtime=0) as raw,
          (out / "checkpoints.jsonl.gz").open("xb") as checkpoints,
          gzip.GzipFile(fileobj=checkpoints, mode="wb", mtime=0) as snapshots):
        for scenario in postal["scenarios"]:
            for seed in spec["seeds"]:
                trace, short_trace = [], []
                owner = portfolio(seed, scenario, spec, terminal_rate_factor=factor, terminal_trace=trace)
                owner_short = portfolio(seed, scenario, spec | {"horizons": [short]}, terminal_rate_factor=factor,
                                        terminal_trace=short_trace)
                require(owner == corpus[scenario, seed], "long P06 observation differs from its manifest")
                require(owner_short["snapshots"] == owner["snapshots"][:1]
                        and owner_short["observations"] == owner["observations"][:1], "P06 close at year 100")
                series = source_series(profile, owner, trace, spec["fixture"]["annual_credits"])
                short_series = source_series(profile, owner_short, short_trace, spec["fixture"]["annual_credits"])
                require(short_series == series[:short], "P06 source prefix")
                arms = {}
                for arm in profile["arms"]:
                    initial = initial_state(profile, arm, seed, scenario, institution)
                    end, annual = simulate(profile, initial, series, right, use)
                    cut_state, first = simulate(profile, initial, short_series, right, use)
                    resumed, second = simulate(profile, json.loads(canonical(cut_state)), series[short:], right, use)
                    require(first + second == annual and resumed == end, "fixed profile prefix and state continuity")
                    require(cut_state["institution"] == end["institution"] == institution, "institution receipt changed")
                    require(cut_state["population"]["people"]["parent"]["gestation"] is not None
                            and cut_state["seat"]["id"] == profile["training"]["enrollment"]["id"], "pending commitments")
                    if seed == spec["seeds"][0]:
                        result = durable_replay(work / f"{scenario}-{arm}.sqlite", initial, annual,
                                                profile, series, right, use)
                        durable.append({"scenario": scenario, "seed": seed, "arm": arm, **result})
                    for row in annual:
                        stream(raw, {"seed": seed, "scenario": scenario, "arm": arm, **row})
                    for state in (cut_state, end):
                        stream(snapshots, state)
                    projects = profile["research"]["monitored_projects"]
                    arms[arm] = {str(short): endpoint(first, cut_state, projects),
                                 str(long): endpoint(annual, end, projects)}
                summaries.append({"seed": seed, "scenario": scenario, "arms": arms,
                                  "prefix_verified": True})
    comparisons = {scenario: {arm: {str(cut): compare([s for s in summaries if s["scenario"] == scenario], cut, arm)
                                    for cut in cuts}
                              for arm in profile["arms"] if arm != "reference"} for scenario in postal["scenarios"]}
    products = {file: sha256((out / file).read_bytes()).hexdigest()
                for file in ("annual.jsonl.gz", "checkpoints.jsonl.gz")}
    save(out / "results.json", {"profile": profile["profile"], "p06_prefixes": len(summaries),
                              "civilization_prefixes": len(summaries) * len(profile["arms"]),
                              "annual_records": long * len(summaries) * len(profile["arms"]),
                              "paired_endpoints": len(summaries) * (len(profile["arms"]) - 1) * len(cuts),
                              "source_institution": institution, "comparisons": comparisons,
                              "durable_replays": durable, "endpoints": summaries, "raw_sha256": products})


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--engine04-witnesses", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir()
    with TemporaryDirectory(dir=ROOT.parent) as tmp:
        campaign(args.out, Path(tmp), args.engine04_witnesses)
