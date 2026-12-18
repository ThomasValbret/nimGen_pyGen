"""Bounded P06 research and adoption fixture using the locked P05-J operators."""
from dataclasses import asdict, dataclass, field
from fractions import Fraction
import hashlib
import json
import math


def address(seed, uid, occurrence, purpose):
    framed = json.dumps(["P06.fixture.v1", seed, uid, occurrence, purpose],
                        ensure_ascii=False, separators=(",", ":")).encode()
    return int.from_bytes(hashlib.sha256(framed).digest()[:8], "big")


def target(seed, uid, occurrence, precision):
    # Midpoint of an open 52-bit grid. libm confines this exercise to the recorded runtime.
    draw = (int(address(seed, uid, occurrence, "discovery") >> 12) + 0.5) / 2**52
    return Fraction(math.ceil(-math.log1p(-draw) * precision), precision)


@dataclass
class Project:
    uid: str
    hazard: dict
    attempt: int = 0
    candidate: bool = False
    validated: bool = False
    archive: bool = False
    public: bool = False
    prototype: bool = False
    spent_since_validation: int = 0
    spend: int = 0
    capacity: bool = False
    industry: bool = False
    maintenance: list = field(default_factory=lambda: [0, 0])
    adoption: list = field(default_factory=lambda: [0, 0])
    ever_adopted: bool = False
    abandoned: bool = False
    evidence: list = field(default_factory=list)


def available_groups(groups, available, architecture):
    if architecture == "tree":
        return not groups or groups[0][0] in available
    if architecture == "free":
        return True
    return all(set(group) & available for group in groups)


def advance(hazard, rate, slices, operator):
    for _ in range(slices):
        hazard = operator(hazard, Fraction(1, slices), rate)
        if hazard["event_time"] is not None:
            # P05-I reports the pre-crossing input residual. A completed P06
            # episode stores the consumed residual and keeps the crossing time.
            return dict(hazard, remaining="0")
    return hazard


def run_campaign(spec, identities, name, seed, horizon, ref, slices=1, reverse=False, observe=False):
    variant = spec["scenarios"][name]
    n = spec["synthetic_parameters"]
    nodes = spec["prototype_nodes"]
    process_order = sorted(nodes, reverse=reverse)
    budget_annual = n["budget_year"]
    architecture = variant.get("architecture", "graph")
    projects, events, states = {}, [], []
    budget_spent = 0
    result_years = set()
    domains = sorted({item["domain"] for item in nodes.values()})
    training = {key: n["initial_competence"] for key in domains}
    last_spend = last_education = {}
    future_training = {}
    for key in sorted(nodes):
        uid = identities[key]
        projects[key] = Project(uid, {"remaining": str(target(seed, uid, 0, n["rng_threshold_precision"])),
                                     "elapsed": "0", "event_time": None})

    def event(key, year, status, **values):
        events.append(dict(year=year, project=projects[key].uid, step=status, **values))

    for year in range(horizon):
        externally_supplied = set(spec["external_fixture_capabilities"])
        if variant.get("missing_all"):
            externally_supplied -= {"ARC-T-010", "calcul partenaire", "données autorisées"}
        # Snapshot before all proposals. Rights and locality are inputs from their own fixtures.
        available = externally_supplied | {key for key, p in projects.items() if p.industry}
        if variant.get("missing_all"):
            available -= {"ARC-T-010"}
        education = variant.get("education", "neutral")
        education_cost = 4 if education != "neutral" and n["education_start"] <= year < 30 else 0
        if education_cost:
            delay = n["large_delay"] if education == "large" else n["elite_delay"]
            increments = {"large": {"biologie": 1, "industrie": 1, "science": 1}, "elite": {"biologie": 3}}
            future_training[year + delay] = increments[education]
        for domain, delta in future_training.pop(year, {}).items():
            training[domain] = min(n["maximum_competence"], training[domain] + delta)
        last_education = dict(training)
        expert_variant = variant.get("expert", "present")
        bonus = n["expert_bonus"] if expert_variant != "absent" else 0
        if expert_variant in ("lost", "mentored_loss") and year >= n["loss_year"]:
            bonus = n["mentoring_bonus"] if expert_variant == "mentored_loss" else 0
        last_education["biologie"] += bonus

        allocations = {key: 4 for key in nodes}
        # Fixed reservation and explicit opportunity cost; no credit creation.
        transfer = variant.get("biology_transfer", 0)
        allocations["ARC-T-006"] += transfer
        allocations["ARC-T-010"] -= transfer
        if education_cost:
            for key in ("ARC-T-001", "ARC-T-010", "ARC-T-012", "ARC-T-016"):
                allocations[key] -= 1
        spent = 0
        last_spend = {}
        for key in process_order:
            project = projects[key]
            if observe:
                ref["i_complement"].frozen_snapshot(project.hazard)
            eligible = ref["i"].eligible(
                [available_groups(nodes[key]["capacity_groups"], available, architecture)],
                not project.abandoned,
            )
            if key == "ARC-T-006" and variant.get("abandon") and year == n["abandon_year"]:
                project.abandoned = True
                event(key, year, "abandon", previous_spend=project.spend, prior_evidence=len(project.evidence))
            paused = key == "ARC-T-006" and variant.get("pause") and n["pause_years"][0] <= year < n["pause_years"][1]
            credits = allocations[key] if eligible and not project.abandoned and not paused else 0
            spent += credits
            project.spend += credits
            last_spend[key] = credits
            competence = last_education[nodes[key]["domain"]]
            if not project.candidate and not project.abandoned:
                modifier = n["stagnation_divisor"] if variant.get("slow") else 1
                # A soft accelerator and competing project pressure alter intensity only.
                accelerator = 2 if key in ("ARC-T-012", "ARC-T-016") and "ARC-T-011" in available else 1
                if variant.get("rival") and key in ("ARC-T-010", "ARC-T-011"):
                    modifier *= 2
                denominator = (n["hazard_rate_divisor"] * modifier * nodes[key]["difficulty"] *
                               budget_annual * n["maximum_competence"])
                rate = Fraction(credits * competence * accelerator, denominator)
                project.hazard = advance(project.hazard, rate, slices, ref["i_complement"].advance_hazard)
                if project.hazard["event_time"] is not None:
                    project.candidate = True
                    result_years.add(year)
                    event(key, year, "candidate", crossing=project.hazard["event_time"], address_occurrence=project.attempt)
                    # Corroboration is scheduled separately, including the negative case.
                    project.evidence = []
            elif project.candidate and not project.validated and credits:
                attempt_i = len(project.evidence)
                lab = ["origin", "peer", "auditor"][attempt_i]
                if variant.get("secret") and key == "ARC-T-006":
                    lab = ["origin", "local_peer", "local_auditor"][attempt_i]
                positive = address(seed, project.uid, project.attempt, "evidence/" + lab) % 100 < n["corroboration_positive_percent"]
                project.evidence.append(dict(id=f"{project.attempt}:{lab}", tick=year, lab=lab,
                                             dataset=f"independent-fixture/{lab}", outcome="positive" if positive else "negative"))
                verdict = ref["i_complement"].validation_state(project.evidence)["status"]
                event(key, year, "replication", evidence=project.evidence[-1], outcome=verdict)
                if verdict == "SUPPORTED_UNDER_FIXTURE_POLICY":
                    project.validated = project.archive = True
                    project.public = not (variant.get("secret") and key == "ARC-T-006")
                    event(key, year, "validated", public=project.public)
                elif attempt_i == 2 or verdict == "REFUTED_UNDER_FIXTURE_POLICY":
                    project.attempt += 1
                    project.candidate = False
                    project.hazard = dict(remaining=str(target(seed, project.uid, project.attempt,
                                          n["rng_threshold_precision"])), elapsed=str(year + 1), event_time=None)
                    event(key, year, "refuted_or_unconfirmed", next_occurrence=project.attempt)
            elif project.validated:
                project.spent_since_validation += credits
                if not project.prototype and project.spent_since_validation >= n["prototype_credits"] and not project.abandoned:
                    project.prototype = True
                    event(key, year, "prototype")
                prior = project.capacity, project.industry, project.adoption[:]
                archive = [project.uid] if project.archive else []
                practitioners = [project.uid] if competence >= 4 and not project.abandoned else []
                capacity = ref["i_complement"].local_capability(archive, practitioners, eligible, True)
                stages = ref["i"].stage(project.candidate, project.validated, eligible,
                                        bool(capacity["executable"]) and project.prototype, False)
                project.capacity = stages["capacity"]
                project.industry = project.capacity and bool(credits)
                remote = n["constrained_remote_capacity"] if variant.get("unequal") else n["remote_capacity"]
                project.maintenance = [n["maintenance_local"], n["maintenance_remote"]] if project.industry else [0, 0]
                project.adoption = [min(n["local_capacity"], project.maintenance[0]),
                                    min(remote, project.maintenance[1]) if project.public else 0]
                project.ever_adopted |= any(project.adoption)
                if prior != (project.capacity, project.industry, project.adoption):
                    event(key, year, "operation", capacity=project.capacity, industry=project.industry,
                          adopted=project.adoption, maintenance=project.maintenance)
        budget_spent += spent + education_cost
        if not (0 <= spent + education_cost <= budget_annual):
            raise ValueError(f"{name}/{seed}/{year}: budget fictif dépassé")
        if year % 10 == 0 or year == horizon - 1:
            states.append(dict(year=year + 1, spent=spent + education_cost,
                               unspent=budget_annual - spent - education_cost, competence=last_education,
                               allocations=last_spend,
                               projects={key: asdict(projects[key]) for key in sorted(projects)}))
    final = dict(discoveries=sum(e["step"] == "candidate" for e in events),
                 unconfirmed=sum(e["step"] == "refuted_or_unconfirmed" for e in events),
                 validated=sum(p.validated for p in projects.values()), industry=sum(p.industry for p in projects.values()),
                 unpublished=sum(p.archive and not p.public for p in projects.values()),
                 validated_never_adopted=sum(p.validated and not p.ever_adopted for p in projects.values()),
                 local=sum(p.adoption[0] for p in projects.values()), remote=sum(p.adoption[1] for p in projects.values()),
                 longest_no_result=max(b - a - 1 for a, b in zip(
                     sorted({-1, *result_years}), sorted({*result_years, horizon}))),
                 active_domains=len({nodes[key]["domain"] for key, p in projects.items() if p.industry}),
                 budget_used=budget_spent, budget_total=budget_annual * horizon,
                 abandoned=sum(p.abandoned for p in projects.values()))
    events.sort(key=lambda e: (e["year"], e["project"], e["step"]))
    return dict(scenario=name, seed=seed, horizon=horizon, final=final,
                states=states, events=events)
