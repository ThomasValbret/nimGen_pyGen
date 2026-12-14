"""Focused experiments for the causal social-life prototype.

No prescribed day or story ending is an acceptance condition.  Experiments
remove a cause or change a feasible input; direct mechanical effects and
knowledge are reported separately from narrative event counts.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path

from .game_core import ROOT, canonical_bytes
from .social_report import simulate_social_to_directory, write_json


def source_hashes() -> dict:
    paths = sorted(list((ROOT / "worldfit").glob("*.py")) +
                   list((ROOT / "data/game").glob("*.json")) +
                   list((ROOT / "tests").glob("test_*social*.py")) +
                   [ROOT / "tests/test_game_theft.py", ROOT / "audit_social.py", ROOT / "pyproject.toml"])
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths if p.is_file()}


def _read_world(path):
    from .social_life import SocialWorld
    return SocialWorld.from_snapshot(json.loads(Path(path).read_text(encoding="utf-8")))


def _mechanical_outcome(world):
    """Concrete state, excluding provenance, book and event counters."""
    return {"persons": {uid: {
                "alive": p["alive"], "position": p["position"], "home": p["home"],
                "body": p["body"], "relations": p["relations"], "beliefs": p["mind"]["beliefs"],
                "stress": p["mind"]["stress"], "inventory": p["inventory"]}
            for uid, p in sorted(world.persons.items())},
            "accounts": world.accounts, "care_deficit": world.social["care_deficit"],
            "attendance": world.social["attendance_hours"]}


def run_social_campaign(output="results/social", seeds=None, days=30):
    from .social_life import create_social_world, SocialWorld
    seeds = list(seeds or ["foyer-a", "foyer-b", "foyer-c"])
    if not seeds:
        raise ValueError("At least one seed is required")
    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    sources = source_hashes()
    checks, baselines, experiments = [], [], []

    def check(name, passed, scope):
        checks.append({"name": name, "passed": bool(passed), "scope": scope})

    worlds = {}
    for seed in seeds:
        # A hash is used for a filesystem component; the seed remains opaque
        # simulation data and cannot become a path.
        folder = hashlib.sha256(seed.encode()).hexdigest()[:12]
        result = simulate_social_to_directory(out / "baselines" / folder, seed=seed, days=days)
        baseline = _read_world(out / "baselines" / folder / "final.json")
        worlds[seed] = baseline
        baselines.append(result)
        replay = create_social_world(seed=seed).run(days * 24)
        check("replay:" + seed, canonical_bytes(replay.snapshot()) == canonical_bytes(baseline.snapshot()),
              "Same seed/configuration/inputs produce identical saved states and traces")
        checkpoint_tick = min(days * 24, 73)
        split = create_social_world(seed=seed).run(checkpoint_tick)
        resumed = SocialWorld.from_snapshot(json.loads(canonical_bytes(split.snapshot())))
        resumed.run(days * 24 - checkpoint_tick)
        check("checkpoint:" + seed, canonical_bytes(resumed.snapshot()) == canonical_bytes(baseline.snapshot()),
              "Pending travel, messages, appointments, resources and input book survive a checkpoint")
        check("conservation:" + seed, baseline.conservation_report()["ok"],
              "The runtime also checks balances at each simulated hour")

    primary = worlds[seeds[0]]
    first, spouse, colleague = "person-0000", "person-0001", "person-0002"
    primary_relation = primary.persons[first]["relations"][colleague]
    check("demonstration_has_real_contact", primary_relation["contact_hours"] > 0,
          "This chosen demonstration provides a positive witness; it is not a universal story requirement")
    check("demonstration_has_mutual_relation", primary_relation["romance"],
          "The refusal comparison must remove an actually realized relationship, not validate a vacuous absence")
    variants = [
        {"id": "no_shared_schedule", "label": "Horaires sans chevauchement avec le nouveau collègue",
         "actions": [{"tick": 0, "kind": "social.change_schedule", "actor": colleague,
                      "start": 19, "end": 23}]},
        {"id": "reciprocal_refusal", "label": "Refus de la relation par le collègue",
         "actions": [{"tick": 0, "kind": "social.consent", "actor": colleague,
                      "target": first, "allowed": False}]},
    ]
    late = next((e for e in primary.events if e["type"] == "social_expected_return_missing"
                 and e["actor"] == spouse), None)
    if late and late["tick"] + 1 < days * 24:
        variants.append({"id": "early_confrontation", "label": "Le joueur confronte à partir d'une absence observée",
                         "actions": [{"tick": late["tick"] + 1, "kind": "social.confront",
                                      "actor": spouse, "target": first}],
                         "selection": "Intervention time selected from the baseline's first observed absence"})
    missing_care = next((e for e in primary.events if e["type"] == "social_care_missing"), None)
    if missing_care:
        variants.append({"id": "care_reservation", "label": "Réserver une garde avant l'absence parentale",
                         "actions": [{"tick": max(0, missing_care["tick"] - 1), "kind": "social.childcare",
                                      "actor": spouse, "hours": 4}],
                         "selection": "Intervention targets the first missing-care window observed in baseline"})

    for variant in variants:
        result = simulate_social_to_directory(out / "counterfactuals" / variant["id"], seed=seeds[0],
                                              days=days, actions=variant["actions"])
        world = _read_world(out / "counterfactuals" / variant["id"] / "final.json")
        changed = canonical_bytes(_mechanical_outcome(primary)) != canonical_bytes(_mechanical_outcome(world))
        relation = world.persons[first]["relations"][colleague]
        detail = {**variant, "mechanical_divergence": changed,
                  "baseline_summary": primary.social_summary(), "intervention_summary": world.social_summary(),
                  "relation_after": {k: relation.get(k) for k in ("familiarity", "attraction", "intimacy", "romance", "contact_hours")},
                  "receipt": result}
        experiments.append(detail)
        if variant["id"] == "no_shared_schedule":
            check("no_shared_schedule_no_contact", relation["contact_hours"] == 0 and primary_relation["contact_hours"] > 0,
                  "Contact-derived relationships require actual compatible activity and co-presence")
            check("no_shared_schedule_no_romance", not relation["romance"],
                  "No date or relationship is injected merely by hiring or by elapsed days")
        elif variant["id"] == "reciprocal_refusal":
            check("refusal_blocks_romance", not relation["romance"] and primary_relation["romance"],
                  "One actor's motivation cannot create mutual consent")
        elif variant["id"] == "care_reservation":
            base_count = sum(e["type"] == "social_care_missing" for e in primary.events)
            count = sum(e["type"] == "social_care_missing" for e in world.events)
            detail["care_missing_events"] = {"baseline": base_count, "intervention": count}
            check("paid_care_has_care_effect", count < base_count,
                  "The paid intervention changes actual uncovered care, not just a receipt")
        check("counterfactual_state:" + variant["id"], changed,
              "Concrete body/relations/beliefs/resources/attendance state, excluding book and trace identity")
        write_json(out / "counterfactuals" / variant["id"] / "comparison.json", detail)

    check("source_files_stable_during_campaign", source_hashes() == sources,
          "No campaign is certified against code that changed during its execution")
    result = {"status": "PASS" if all(c["passed"] for c in checks) else "FAIL",
              "scope": "Focused social prototype; no empirical or all-world validation",
              "seeds": seeds, "days": days, "population": len(primary.persons),
              "checks_passed": sum(c["passed"] for c in checks), "checks_total": len(checks),
              "checks": checks, "baselines": baselines, "experiments": experiments, "source_files": sources}
    write_json(out / "campaign.json", result)
    return result
