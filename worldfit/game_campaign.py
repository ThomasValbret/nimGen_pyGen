"""Reproducible experiments on the *implemented* individual game simulator.

This module compares mechanical effects, not journal/hash differences.  Its
campaign sizes and action quantities are declared test fixtures, not measured
population parameters.  No scientific causal validation is inferred here.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]


def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def fingerprint(value):
    return sha256(canonical_bytes(value)).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True,
                               indent=2, allow_nan=False) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as stream:
        for row in rows:
            stream.write(canonical_bytes(row) + b"\n")


def differences(left, right, path="$", limit=80):
    """Bounded human-readable differences; equality is never based on this cap."""
    rows = []

    def visit(a, b, where):
        if a == b or len(rows) >= limit:
            return
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b)):
                if key not in a or key not in b:
                    rows.append({"path": where + "." + key,
                                 "before": a.get(key), "after": b.get(key)})
                else:
                    visit(a[key], b[key], where + "." + key)
                if len(rows) >= limit:
                    break
        elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
            for index, (aa, bb) in enumerate(zip(a, b)):
                visit(aa, bb, where + "[" + str(index) + "]")
                if len(rows) >= limit:
                    break
        else:
            rows.append({"path": where, "before": a, "after": b})

    visit(left, right, path)
    return rows


_PROVENANCE_KEYS = {
    "id", "uid", "event_id", "parents", "factors", "causes", "input_id",
    "parent_ids", "cause_ids", "book", "hash", "sha256", "trace", "sequence",
    "seq", "provenance", "source_action", "action_id", "signature",
}


def effect_only(event):
    """Discard bookkeeping at the event root, keep real actor/target/effect data."""
    return {key: deepcopy(value) for key, value in event.items()
            if key not in _PROVENANCE_KEYS}


def mechanical_state(world):
    """Only outcome variables, without action schedules or provenance counters.

    The engine's complete mechanical snapshot is useful for checkpoints, but a
    newly numbered pending event, changed memory provenance or policy setting
    alone is deliberately insufficient as our intervention outcome.
    """
    people = {}
    for uid, person in sorted(world.persons.items()):
        mind = {key: deepcopy(value) for key, value in person["mind"].items()
                if key not in {"belief_provenance", "last_information"}}
        people[uid] = {
            "alive": person["alive"], "position": person["position"],
            "body": deepcopy(person["body"]), "inventory": deepcopy(person["inventory"]),
            "mind": mind, "relations": deepcopy(person["relations"]),
            "rights": deepcopy(person["social"]["rights"]),
            "mandates": deepcopy(person["social"]["mandates"]),
        }
    return {"tick": world.tick, "persons": people, "accounts": deepcopy(world.accounts),
            "resource_pool": deepcopy(world.environment["resource_pool"])}


def decision_trace(world):
    """Actual choices, without score traces or 'forced' flags."""
    return [{"tick": event["tick"], "actor": event.get("actor"),
             "target": event.get("target"), "action": event.get("facts", {}).get("action")}
            for event in world.events if event.get("type", event.get("kind")) == "decision"]


def effect_trace(world):
    # Input acceptance is not evidence that the physical/social world changed.
    return [effect_only(event) for event in world.events
            if event.get("kind", event.get("type", ""))
            not in {"input_accepted", "action_recorded", "input_scheduled"}]


def projections(world):
    from .game_links import project_all
    return {uid: project_all(world, uid) for uid in sorted(world.persons)}


def projection_changes(left, right):
    changed = {}
    for uid in sorted(set(left) & set(right)):
        for item in sorted(set(left[uid]) | set(right[uid])):
            if left[uid].get(item) != right[uid].get(item):
                changed.setdefault(item, []).append(uid)
    return changed


def trajectory_row(world):
    # The final snapshot is hashed separately; hashing the entire growing
    # trace at every observation would dominate the observation cost.
    result = deepcopy(world.summary(include_hash=False))
    result.pop("hash", None)
    return result


def run_observed(seed="jeu-13-decembre", steps=168, population=40,
                 scenario="village", actions=None, sample_every=6,
                 parameters=None):
    from .game_core import create_world
    if steps < 0 or sample_every <= 0:
        raise ValueError("steps must be nonnegative and sample_every positive")
    world = create_world(seed=seed, population=population,
                         scenario=scenario, parameters=parameters)
    initial = world.snapshot()
    initial_projections = projections(world)
    rows = [trajectory_row(world)]
    # Register the entire exogenous book once. Future actions must survive a
    # checkpoint; this is also exercised by the independent contract tests.
    registered = False
    remaining = steps
    while remaining:
        count = min(sample_every, remaining)
        world.run(count, actions=deepcopy(actions or []) if not registered else [])
        registered = True
        remaining -= count
        rows.append(trajectory_row(world))
    return world, initial, initial_projections, rows


def simulate_to_directory(output, **kwargs):
    directory = Path(output)
    started = perf_counter()
    world, initial, initial_projections, rows = run_observed(**kwargs)
    final_projections = projections(world)
    write_json(directory / "initial.json", initial)
    write_json(directory / "final.json", world.snapshot())
    write_json(directory / "projections_initiales.json", initial_projections)
    write_json(directory / "projections_finales.json", final_projections)
    write_json(directory / "livre.json", world.book)
    write_jsonl(directory / "evenements.jsonl", world.events)
    write_jsonl(directory / "trajectoire.jsonl", rows)
    result = {
        "status": "SIMULATION_EXECUTED",
        "scope": "approximate individual game model with collective boundary ports",
        "summary": world.summary(),
        "snapshot_sha256": fingerprint(world.snapshot()),
        "mechanical_sha256": fingerprint(mechanical_state(world)),
        "event_effects_sha256": fingerprint(effect_trace(world)),
        "exposed_item_count": len(next(iter(final_projections.values()), {})),
        "items_changed_during_run": sorted(projection_changes(initial_projections, final_projections)),
        "elapsed_seconds_observed": format(perf_counter() - started, ".6f"),
        "performance_is_environment_specific": True,
        "scientific_validation": False,
    }
    write_json(directory / "summary.json", result)
    return result


def experiment_definitions(population=40):
    """All quantities here are reproducible campaign fixtures, in engine units."""
    workshop_context = [
        {"tick": 0, "kind": "extension.environment", "actor": "$first",
         "location": "workshop", "key": key, "value": value}
        for key, value in [("toxin_level", 300), ("radiation_rate", 8),
                           ("temperature_mc", 42000), ("noise", 800), ("light", 80)]
    ]
    return [
        {"id": "water_channel", "scenario": "shortage", "horizon": 72,
         "input_scope": "collective_boundary_intervention",
         "baseline": [{"tick": 0, "kind": "break_channel"}],
         "intervention": [{"tick": 0, "kind": "repair_channel"}],
         "intended_chain": "canal → collecte → réserve corporelle → fatigue → choix"},
        {"id": "water_delivery", "scenario": "shortage", "horizon": 72,
         "input_scope": "collective_boundary_intervention",
         "parameters": {"transport": {"source_flow_ml_per_hour": 0}},
         "baseline": [{"tick": 0, "kind": "repair_channel"}],
         "intervention": [{"tick": 0, "kind": "repair_channel"},
                          {"tick": 0, "kind": "deliver_water",
                           "amount": population * 1800, "delay": 6}],
         "intended_chain": "transport → stock partagé → consommation → santé/activité"},
        {"id": "care", "scenario": "outbreak", "horizon": 48,
         "input_scope": "person_action",
         "baseline": [{"tick": 0, "kind": "assign", "actor": "$first",
                       "activity": "rest"}],
         "intervention": [{"tick": 0, "kind": "care", "actor": "$first",
                           "target": "$second"}],
         "intended_chain": "soin → charge pathogène → capacité → décisions"},
        {"id": "learning", "scenario": "village", "horizon": 48,
         "input_scope": "person_action",
         "baseline": [{"tick": 0, "kind": "assign", "actor": "$first",
                       "activity": "rest"}],
         "intervention": [{"tick": 0, "kind": "assign", "actor": "$first",
                           "activity": "learn"}],
         "intended_chain": "allocation du temps → pratique → compétence → possibilités"},
        {"id": "information", "scenario": "conflict", "horizon": 48,
         "input_scope": "person_action",
         "baseline": [],
         "intervention": [{"tick": 0, "kind": "inform", "actor": "$first",
                           "target": "$second", "proposition": "threat",
                           "value": 900}],
         "intended_chain": "message → canal/délai → croyance → peur/choix"},
        {"id": "promise", "scenario": "attachment", "horizon": 48,
         "input_scope": "person_action",
         "baseline": [],
         "intervention": [{"tick": 0, "kind": "promise", "actor": "$first",
                           "target": "$second", "resource": "water_ml",
                           "amount": 500, "due": 8}],
         "intended_chain": "promesse → arbitrage d'allocation → mémoire → confiance"},
        {"id": "credit", "scenario": "village", "horizon": 48,
         "input_scope": "person_action",
         "baseline": [],
         "intervention": [{"tick": 0, "kind": "lend", "actor": "$first",
                           "target": "$second", "amount": 1000}],
         "intended_chain": "prêt → comptes et créance → accès/obligation → choix"},
        {"id": "hazardous_workshop", "scenario": "village", "horizon": 36,
         "input_scope": "person_action_in_shared_synthetic_environment",
         "baseline": workshop_context + [{"tick": 0, "kind": "assign", "actor": "$first", "activity": "rest"}],
         "intervention": workshop_context + [{"tick": 0, "kind": "move", "actor": "$first", "destination": "workshop"}],
         "intended_chain": "déplacement → exposition locale → organes/perception → capacité et décisions",
         "context_note": "Identical authored environmental setup in both branches; only the person's action differs."},
        {"id": "calendar", "scenario": "village", "horizon": 48,
         "input_scope": "person_action",
         "baseline": [],
         "intervention": [{"tick": 0, "kind": "extension.reserve_time", "actor": "$first",
                           "end": 12, "purpose": "appointment"}],
         "intended_chain": "engagement → disponibilité/attention → activité/apprentissage → besoins"},
        {"id": "secrecy", "scenario": "village", "horizon": 24,
         "input_scope": "person_action",
         "baseline": [
             {"tick": 0, "kind": "inform", "actor": "$first", "target": "$second",
              "proposition": "threat", "value": 900, "secret": True},
             {"tick": 3, "kind": "inform", "actor": "$second", "target": "$third",
              "proposition": "threat", "value": 900, "disclose": False}],
         "intervention": [
             {"tick": 0, "kind": "inform", "actor": "$first", "target": "$second",
              "proposition": "threat", "value": 900, "secret": True},
             {"tick": 3, "kind": "inform", "actor": "$second", "target": "$third",
              "proposition": "threat", "value": 900, "disclose": True}],
         "intended_chain": "confidence privée → décision de divulgation → message différé → croyance du tiers"},
    ]


def concrete_actions(actions, world):
    ids = sorted(world.persons)
    identities = {"$first": ids[0], "$second": ids[min(1, len(ids)-1)], "$third": ids[min(2, len(ids)-1)]}
    return [{key: identities.get(value, value) if isinstance(value, str) else value
             for key, value in action.items()} for action in actions]


def counterfactual(definition, seed, population, output=None):
    from .game_core import create_world
    base = create_world(seed=seed, population=population, scenario=definition["scenario"],
                        parameters=definition.get("parameters"))
    changed = create_world(seed=seed, population=population, scenario=definition["scenario"],
                           parameters=definition.get("parameters"))
    baseline = concrete_actions(definition["baseline"], base)
    intervention = concrete_actions(definition["intervention"], changed)
    base.run(definition["horizon"], actions=baseline)
    changed.run(definition["horizon"], actions=intervention)
    a, b = mechanical_state(base), mechanical_state(changed)
    ea, eb = effect_trace(base), effect_trace(changed)
    pa, pb = projections(base), projections(changed)
    changed_items = projection_changes(pa, pb)
    family_expectations = {
        "water_channel": {"individu.reserve_eau_corporelle"},
        "water_delivery": {"individu.reserve_eau_corporelle"},
        "care": {"individu.charge_pathogene[agent_variant]", "individu.integrite_organe[organe]"},
        "learning": {"individu.competence_effective[competence]", "individu.repertoire_gestes[competence]"},
        "information": {"individu.croyance[proposition]"},
        "promise": {"individu.confiance[personne,domaine]", "individu.promesses_rompues[relation,contexte]",
                    "individu.promesses_tenues[relation,contexte]"},
        "credit": {"individu.solde_compte[devise]", "individu.dettes_contractees"},
        "hazardous_workshop": {"individu.exposition_toxique_cumulee[agent]", "individu.exposition_radiative_cumulee"},
        "calendar": {"individu.part_temps_travail", "individu.part_temps_apprentissage", "individu.part_temps_repos"},
        "secrecy": {"individu.croyance[proposition]"},
    }
    expected = family_expectations[definition["id"]]
    family_witnesses = sorted(expected & set(changed_items))
    result = {
        "experiment": definition["id"], "seed": seed,
        "input_scope": definition["input_scope"],
        "scenario": definition["scenario"], "population": population,
        "parameters_override": deepcopy(definition.get("parameters", {})),
        "horizon_hours": definition["horizon"],
        "baseline_inputs": baseline, "intervention_inputs": intervention,
        "intended_chain": definition["intended_chain"],
        "mechanical_divergence": a != b,
        "event_effect_divergence": ea != eb,
        "actual_choice_divergence": decision_trace(base) != decision_trace(changed),
        "expected_effect_items": sorted(expected),
        "specific_effect_witnesses": family_witnesses,
        "specific_effect_observed": bool(family_witnesses),
        "baseline_mechanical_sha256": fingerprint(a),
        "intervention_mechanical_sha256": fingerprint(b),
        "baseline_summary": base.summary(),
        "intervention_summary": changed.summary(),
        "changed_item_count": len(changed_items),
        "changed_items": changed_items,
        "mechanical_differences": differences(a, b),
        "claim": "existential in-model intervention witness in this tested context; not scientific causality",
    }
    result["status"] = "INCIDENCE_OBSERVED" if result["mechanical_divergence"] else "NO_EFFECT_OBSERVED"
    if output:
        directory = Path(output)
        write_json(directory / "comparison.json", result)
        write_jsonl(directory / "baseline_effects.jsonl", ea)
        write_jsonl(directory / "intervention_effects.jsonl", eb)
    return result


def source_manifest():
    paths = sorted((ROOT / "worldfit").glob("game_*.py"))
    paths += sorted((ROOT / "data/game").glob("*.json"))
    paths += sorted((ROOT / "tests").glob("test_game*.py"))
    paths += [ROOT / "audit_individu.py"]
    return {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
            for path in paths}


def run_campaign(output=None, seeds=None, population=40, baseline_steps=168):
    from .game_core import GameWorld, create_world
    from .game_links import build_links, project_all
    output = Path(output or ROOT / "results/game")
    seeds = seeds or ["village-a", "village-b", "village-c"]
    if population < 3:
        raise ValueError("The relational campaign includes a three-person message relay and needs at least three people")
    checks = []

    def check(name, passed, detail=None):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    started = perf_counter()
    initial_source_manifest = source_manifest()
    # Reading all 158 projections must not influence the future.
    read_world = create_world(seed=seeds[0], population=population)
    plain_world = create_world(seed=seeds[0], population=population)
    before = canonical_bytes(read_world.snapshot())
    all_projection = projections(read_world)
    check("projection_read_is_pure", before == canonical_bytes(read_world.snapshot()))
    read_world.run(12)
    plain_world.run(12)
    check("observation_does_not_change_future",
          canonical_bytes(read_world.snapshot()) == canonical_bytes(plain_world.snapshot()))
    registry = json.loads((ROOT / "data/catalogue/registre_individu_arbitre.json").read_text())
    expected_ids = {row["id"] for row in registry["individual_items"]}
    check("all_original_individual_items_exposed",
          all(set(values) == expected_ids for values in all_projection.values()),
          {"expected": len(expected_ids), "counts": sorted({len(v) for v in all_projection.values()})})
    snapshot = plain_world.snapshot()
    restored = GameWorld.from_snapshot(snapshot)
    plain_world.run(12)
    restored.run(12)
    check("checkpoint_replay_byte_exact",
          canonical_bytes(plain_world.snapshot()) == canonical_bytes(restored.snapshot()))
    baseline_runs = []
    for seed in seeds:
        entry = simulate_to_directory(output / "runs" / seed, seed=seed,
                                      steps=baseline_steps, population=population)
        baseline_runs.append({"seed": seed, **entry})
        repeat = create_world(seed=seed, population=population)
        repeat.run(baseline_steps)
        check("replay:" + seed, entry["snapshot_sha256"] == fingerprint(repeat.snapshot()))
    experiments = experiment_definitions(population)
    counterfactuals = []
    for definition in experiments:
        for seed in seeds:
            row = counterfactual(definition, seed, population,
                                 output / "counterfactuals" / definition["id"] / seed)
            counterfactuals.append(row)
        subset = [r for r in counterfactuals if r["experiment"] == definition["id"]]
        check("intervention_has_effect:" + definition["id"],
              any(r["mechanical_divergence"] for r in subset),
              {"contexts_with_effect": sum(r["mechanical_divergence"] for r in subset),
               "contexts_tested": len(subset)})
        check("intended_family_has_effect:" + definition["id"],
              any(r["specific_effect_observed"] for r in subset),
              {"contexts_with_specific_effect": sum(r["specific_effect_observed"] for r in subset),
               "contexts_tested": len(subset)})
    changed_ids = set().union(*(set(row["changed_items"]) for row in counterfactuals))
    individual_changed_ids = set().union(*(set(row["changed_items"]) for row in counterfactuals
                                          if row["input_scope"].startswith("person_action")))
    link_registry = build_links()
    write_json(output / "individual_links.json", link_registry)
    final_source_manifest = source_manifest()
    check("source_files_stable_during_campaign", initial_source_manifest == final_source_manifest)
    receipt = {
        "status": "PASS" if all(c["passed"] for c in checks) else "FAIL",
        "scope": "individual approximate game simulation; the other five layers are not certified",
        "world_status": "PARTIAL_INDIVIDUAL_ADAPTER_CONNECTED",
        "fixture_parameters_status": "chosen test and game conventions, not measured human parameters",
        "seeds": seeds, "population_per_run": population,
        "baseline_hours_per_seed": baseline_steps,
        "checks": checks, "checks_passed": sum(c["passed"] for c in checks),
        "checks_total": len(checks),
        "baseline_runs": baseline_runs,
        "counterfactual_count": len(counterfactuals),
        "counterfactuals": counterfactuals,
        "exposed_item_count": len(expected_ids),
        "items_changed_by_player_interventions": sorted(changed_ids),
        "items_changed_by_person_actions": sorted(individual_changed_ids),
        "boundary_interventions_count_separately": True,
        "items_without_change_witness_in_this_campaign": sorted(expected_ids - changed_ids),
        "item_change_is_not_full_mediation_proof": True,
        "interest_in_play": {
            "status": "NOT_MEASURED_WITH_PLAYERS",
            "reason": "simulated decision counts do not measure meaningful choices per minute of active play",
        },
        "global_aggregation_commutation": "NOT_IMPLEMENTED",
        "all_observable_events_effective_arity_certified": False,
        "scientific_causal_validation": False,
        "source_files": final_source_manifest,
        "elapsed_seconds_observed": format(perf_counter() - started, ".6f"),
    }
    write_json(output / "campaign.json", receipt)
    write_json(output / "experiments.json", experiments)
    return receipt
