"""Annual composition of attested E, B, P06 and H reference inputs."""

from dataclasses import asdict
from fractions import Fraction

from . import _p05j_e as population, _p05j_h as infrastructure
from .world_circuits import Seat, Skill, practice


def initial_state(profile, arm, seed, scenario, institution):
    return {
        "profile": profile["profile"], "arm": arm, "seed": seed, "scenario": scenario, "year": 0,
        "population": population.init_state(),
        "skills": profile["training"]["initial_attestations"],
        "seat": None, "practice_receipt": None,
        "research": {"projects": {}, "workshop_north": None},
        "stock": profile["ecology"]["initial"], "previous_service": False,
        "first_adoption": None, "institution": institution,
    }


def _vital_events(state, profile, year):
    current = state["population"]
    events = []
    ticks = profile["calendar"]["year_days"] * population.DAY_US
    for source in profile["vital_events"]:
        if source["year"] != year:
            continue
        event = {key: value for key, value in source.items() if key not in {"year", "due_year"}}
        event["tick"] = year * ticks
        if "due_year" in source:
            event["due"] = source["due_year"] * ticks
        current = population.transition(current, event)
        events.append(current["events"][-1])
    return current, events


def _training(state, profile, arm, year, people, permitted):
    training = profile["training"]
    seat, receipt, skills = state["seat"], state["practice_receipt"], state["skills"]
    offer = training["enrollment"]
    if year == offer["issued_year"]:
        seat = {key: value for key, value in offer.items() if key != "issued_year"}
    attempt = None
    if seat is not None and year == seat["start"]:
        holder = seat["holder"]
        attestation = skills[holder]
        skill = Skill(**(attestation | {"score": Fraction(attestation["score"])}))
        person = people[holder]
        present = person["alive"] and person["in_world"] and person["location"] == profile["local_service"]["site"]
        seen = {receipt["seat"]} if receipt else set()
        learned, result = practice(Seat(**seat), skill, year, arm["practice_completed"], present, permitted, seen)
        attempt = {"seat": seat["id"], "status": result, "score_before": str(skill.score),
                   "score_after": str(learned.score), "version": learned.version}
        if result == "completed":
            receipt = attempt | {"id": training["completion_id"], "year": year, "holder": holder}
            skills = skills | {holder: asdict(learned) | {"score": str(learned.score)}}
        seat = None
    return skills, seat, receipt, attempt


def _population_balance(current):
    people = current["people"]
    living = {uid: person for uid, person in people.items() if person["alive"] and person["in_world"]}
    territories = {event[key] for event in current["events"]
                   for key in ("residence", "destination") if event.get(key) is not None}
    counts = {site: population.resident_ledger(current, site) for site in sorted(territories)}
    physical = {site: population.count_physical(current, site) for site in sorted(territories)}
    transit = sorted(uid for uid, person in living.items() if person["journey"] is not None)
    world = population.count_world(current)
    entry, reentry, birth, exit_count, death = (
        population.event_count(current, kind) for kind in ("entry", "reentry", "birth", "exit", "death")
    )
    residual = world - (current["initial"] + entry + reentry + birth - exit_count - death)
    if residual or any(value["residual"] for value in counts.values()) or world != sum(physical.values()) + len(transit):
        raise ValueError("population conservation or physical presence mismatch")
    return {"world": world, "residences": counts, "physical": physical, "transit": transit,
            "entries": entry + reentry, "births": birth, "exits": exit_count, "deaths": death,
            "world_residual": residual}


def advance_year(state, profile, source, *, right, use):
    """Advance one fixed interval using the previous closing P06 observation.

    The caller supplies the pinned P06 permission and local-capability
    operators. This composition leaves P06's portfolio and rights unchanged.
    """
    year = state["year"]
    if state["profile"] != profile["profile"]:
        raise ValueError("foreign civilization profile")
    if (source["year"], source["seed"], source["scenario"]) != (year, state["seed"], state["scenario"]):
        raise ValueError("foreign or out-of-sequence P06 observation")
    arm = profile["arms"][state["arm"]]
    local = profile["local_service"]
    current, events = _vital_events(state, profile, year)
    people = current["people"]
    balance = _population_balance(current)
    skills, seat, practice_receipt, attempt = _training(
        state, profile, arm, year, people, right(**local["practice_right"], tick=year),
    )
    site = local["site"]
    threshold = Fraction(local["competence_threshold"])
    skilled = sorted(uid for uid, value in skills.items() if
                     people[uid]["alive"] and people[uid]["in_world"] and people[uid]["location"] == site
                     and value["start"] <= year < value["end"] and Fraction(value["score"]) >= threshold)
    demand = any(person["alive"] and person["in_world"] and person["location"] == site
                 and person["residence"] == site for person in people.values())

    prior = state["research"]
    archive = prior["projects"].get(local["project"], {}).get("knowledge")
    upstream = prior["workshop_north"]
    ecology = profile["ecology"]
    window = arm["zero_growth_window"]
    growth = 0 if window is not None and window[0] <= year < window[1] else ecology["growth"]
    opening, influx, requested = state["stock"], ecology["influx"], ecology["requested_withdrawal"]
    resource_ready = opening + influx >= requested
    status = use([archive] if archive else [], bool(skilled), True,
                 bool(archive) and right(**local["deployment_right"], tick=year),
                 bool(upstream and upstream["available_service"]), resource_ready, demand)
    if status["reason"] == "maintenance" and not resource_ready:
        status = status | {"reason": "ecological_stock"}
    harvest = requested if status["adopted"] else 0
    closing, incorporated = infrastructure.ecology(opening, influx, harvest, growth, ecology["capacity"])
    residual = opening + influx - harvest + incorporated - closing
    if residual:
        raise ValueError("ecological stock conservation mismatch")
    first = state["first_adoption"]
    service = status["available_service"]
    observation = {
        "year": year, "vital_events": events, "population": balance, "practice": attempt,
        "pending_seat": seat, "practice_receipt": practice_receipt,
        "service": status | {"demand": demand, "skilled": skilled, "knowledge": archive,
                             "upstream_service_year": upstream["year"] if upstream else None,
                             "first_adoption": first is None and status["adopted"],
                             "interrupted": state["previous_service"] and not service},
        "ecology": {"unit": ecology["unit"], "opening": opening, "influx": influx, "requested": requested,
                    "withdrawal": harvest, "potential_growth": growth, "incorporated": incorporated,
                    "closing": closing, "residual": residual},
        "research": source, "institution": state["institution"],
    }
    updated = state | {
        "year": year + 1, "population": current, "skills": skills, "seat": seat,
        "practice_receipt": practice_receipt, "research": source["closing"], "stock": closing,
        "previous_service": service, "first_adoption": year if observation["service"]["first_adoption"] else first,
    }
    return updated, observation
