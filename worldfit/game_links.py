"""Typed individual bindings for the approximate, deterministic village game.

This module makes explicit *design* approximations; none of its numerical
coefficients is presented as an empirical estimate.  It deliberately keeps
objects, partners, propositions and compartments, rather than flattening every
item into a common personality score.  Projection is read-only.  State changes
belong to ``advance_links`` or a journalled ``extension.*`` action.

Intensities in mutable state use fixed point /1000.  Catalogue projections use
exact rational strings in [0,1] or [-1,1], keeping the original domains.  Physical
quantities have units listed in ``schema_game.json``.  A projected catalogue
view is not, by itself, a proof of intervention incidence.
"""
from __future__ import annotations

from copy import deepcopy
import ast
from fractions import Fraction
from hashlib import sha256
import inspect
import json
from pathlib import Path
from typing import Any

SCALE = 1000
ACTIONS = ("rest", "work", "fetch_water", "eat", "drink", "learn", "socialize", "care", "steal", "explore")
ORGANS = ("brain", "heart", "lungs", "locomotor", "reproductive")
SKILLS = ("craft", "care", "communication", "navigation")
PATHOGEN = "respiratory_demo:v1"
TOXIN = "irritant_demo"
INSTITUTION = "village_council"
NEEDS = ("water", "energy", "rest")
CRITERIA = ("survival", "comfort", "attachment", "autonomy", "curiosity", "duty", "equity", "identity", "reciprocity", "status")

# Every non-unit coefficient here is a tunable game design parameter.
DESIGN = {
    "hours_per_design_year": 8760,
    "adult_age_years": 18,
    "development_step_per_hour": 1,
    "learning_step": 8,
    "forgetting_step": 1,
    "emotion_relax_divisor": 12,
    "preference_relax_divisor": 24,
    "identity_revision_divisor": 48,
    "attention_hours_per_tick": 1,
    "base_projection_hours": 24,
    "long_project_hours": 240,
    "base_deliberation_seconds": 60,
    "capacity_mass_g": 20000,
    "food_energy_kj_per_kg": 15000,
    "substrate_energy_kj_per_kg": 17000,
    "water_density_g_per_ml": 1,
    "base_micronutrient_mass_mg": 100,
    "radio_delay_hours": 1,
    "speech_delay_hours": 1,
    "channel_messages_per_hour": 4,
    "default_credential_reliability": 800,
    "promise_memory_step": 10,
    "trust_prior_evidence": 10,
    "preference_initial_range": 250,
    "organ_damage_rate": 2,
    "toxin_absorption_rate": 8,
    "toxin_clearance_rate": 3,
    "immune_learning_rate": 3,
    "immune_forgetting_period": 48,
    "reproduction_min_age": 18,
    "reproduction_upper_age": 50,
    "gestation_duration_hours": 6720,
    "grief_integration_step": 1,
    "somatic_damage_threshold": 1000,
    "mutation_dose_per_hour": 1,
    "heat_comfort_mc": 22000,
    "temperature_discomfort_range_mc": 20000,
    "light_reference": 500,
    "noise_reference": 1000,
    "danger_entry": 250,
    "danger_exit": 400,
    "confirmation_hours": 1,
    "refractory_hours": 2,
    "relationship_break_threshold": 200,
    "trust_action_threshold": 350,
    "norm_penalty": 180,
    "attachment_bonus": 300,
    "project_bonus": 120,
    "curiosity_bonus": 120,
    "preference_bonus": 80,
    "constraint_penalty": 2000,
    "institution_benefit_reference": 100,
    "micronutrient_consumption_period": 24,
    "skin_renewal_period": 72,
    "birth_energy_cost_kj": 300,
    "sensor_learning_factor": 500,
    "deliberation_seconds_per_option": 120,
    "deliberation_attention_floor": 100,
    "deliberation_max_hours": 2,
    "procedure_practice_hours": 4,
    "unpracticed_skill_factor": 700,
    "unrecognized_sender_reliability": 500,
    "discordant_identity_reliability": 250,
    "teaching_duration_hours": 2,
    "teaching_gain": 300,
    "knowledge_acquire_threshold": 200,
    "knowledge_forget_threshold": 100,
    "knowledge_decay_period_hours": 24,
    "reference_body_mass_g": 70000,
}


def _param(world: Any, key: str) -> int:
    return int(world.parameters.get("links", DESIGN)[key])


def _person(world: Any, person: str | dict) -> dict:
    return person if isinstance(person, dict) else world.persons[person]


def _uid(p: dict) -> str:
    return str(p["uid"])


def _clamp(value: int, low: int = 0, high: int = SCALE) -> int:
    return max(low, min(high, int(value)))


def _ratio(value: int, denominator: int = SCALE) -> str:
    f = Fraction(int(value), int(denominator))
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def _relax(value: int, target: int, divisor: int, signed: bool = False) -> int:
    """Bounded relaxation with a minimum nonzero step; no disappearing debt."""
    delta = int(target) - int(value)
    step = (abs(delta) + divisor - 1) // divisor if delta else 0
    return _clamp(value + (step if delta > 0 else -step), -SCALE if signed else 0)


def _initial(world: Any, uid: str, key: str, lower: int, upper: int) -> int:
    material = json.dumps([str(world.seed), uid, "individual-links-v1", key], ensure_ascii=False, separators=(",", ":"))
    return lower + int.from_bytes(sha256(material.encode()).digest()[:8], "big") % (upper - lower + 1)


def _environment(world: Any, p: dict) -> dict:
    result = dict(world.environment)
    result.update(world.environment.get("locations", {}).get(p["position"], {}))
    return result


def _memory(p: dict, tick: int, kind: str, **payload: Any) -> None:
    x = p["extension"]
    x["episodes"].append({"id": f"{_uid(p)}:episode:{len(x['episodes'])}", "kind": kind,
                          "tick": tick, "source": _uid(p), "certainty": SCALE, **payload})


def _emit(world: Any, p: dict, kind: str, causes: list[str], **payload: Any) -> None:
    """Append a local observable with state causes; never emit from seed alone."""
    x = p["extension"]
    evidence = {
        "equipment_availability": ("extension.protection", x["protection"]),
        "exposure_route": ("input.exposure_route", payload.get("exposure")),
        "person_intention": ("extension.consent", x["consent"]),
        "specified_partner_and_scope": ("input.partner_and_scope", {k: payload.get(k) for k in ("partner", "act")}),
        "instruction": ("input.norm_instruction", {k: payload.get(k) for k in ("norm", "strength")}),
        "existing_norm": ("extension.norms", x["norms"]),
        "desired_goal": ("extension.projects", x["projects"]),
        "known_action_model": ("extension.known_actions", x["known_actions"]),
        "appointment_request": ("input.appointment", {k: payload.get(k) for k in ("start", "end")}),
        "person_calendar": ("extension.calendar", x["calendar"]),
        "enforcement_means": ("extension.restrictions", x["restrictions"]),
        "legal_scope": ("social.legal_status", p["social"]["legal_status"]),
        "channel_condition": ("extension.channels", x["channels"]),
        "equipment_access": ("social.rights", p["social"]["rights"]),
        "message_content": ("input.message_target", payload.get("target")),
        "channel_latency": ("extension.channels", x["channels"]),
        "declared_identity": ("name", p["name"]),
        "registry_acceptance": ("extension.credentials", x["credentials"]),
        "reproductive_capacity": ("body.integrity", p["body"]["integrity"]),
        "mutual_consent_and_contact": ("extension.consent_and_position", {"consent": x["consent"], "position": p["position"], "partner": payload.get("partner")}),
        "channel_state": ("extension.channels", x["channels"]),
        "sender_receiver_positions": ("position_and_signal", {"position": p["position"], "signal": payload.get("signal")}),
        "prior_belief": ("mind.belief_prior", payload.get("prior")),
        "delivered_signal_credibility": ("extension.provenance", x["provenance"].get(payload.get("proposition"))),
        "project_commitment": ("extension.projects", x["projects"]),
        "accumulated_activity": ("activity.time_spent", p["activity"]["time_spent"]),
        "attachment_object": ("relations.attachment", {"object": payload.get("object"), "attachment": p["relations"].get(payload.get("object"), {}).get("attachment")}),
        "received_loss_observation": ("extension.loss_evidence", {"local_position": p["position"], "observations": [o for o in x["observations"] if o["proposition"] in ("death", "loss:" + str(payload.get("object")))]}),
        "gestation_elapsed": ("extension.gestation.elapsed_hours", x["gestation"]["elapsed_hours"]),
        "maternal_capacity": ("body.integrity", p["body"]["integrity"]),
        "relationship_trust": ("relations.trust", p["relations"].get(payload.get("other"), {}).get("trust")),
        "cooperation_scope": ("extension.relation_states", x["relation_states"].get(payload.get("other"))),
        "function_capacity": ("body.functional_capacity", payload.get("capacity")),
        "functional_guard": ("extension.function_regimes", x["function_regimes"]),
        "practice_time": ("extension.procedures", x["procedures"].get(payload.get("skill"))),
        "available_attention": ("body.fatigue_and_consciousness", {"fatigue": p["body"]["fatigue"], "consciousness": x["consciousness"]}),
        "secret_scope": ("extension.secret_observations", [o for o in x["observations"] if o.get("secret")]),
        "disclosure_intention": ("input.disclosure", {"target": payload.get("target"), "proposition": payload.get("proposition")}),
        "instructional_content": ("extension.pending_lessons", payload.get("activity")),
        "learned_action_state": ("mind.knowledge", p["mind"]["knowledge"]),
    }
    parents = []
    for cause in causes:
        path, value = evidence[cause]
        category = "input" if path.startswith("input.") else "state"
        parents.append({"path": path if category == "input" else f"persons.{_uid(p)}.{path}", "value": deepcopy(value), "category": category})
    world.emit(kind, actor=_uid(p), target=payload.get("target"), facts={**payload, "origin": "individual_links"}, parents=parents)


def initialize_links(world: Any) -> None:
    """Create missing typed state only; this emits no t0 events."""
    world.parameters["links"] = {**deepcopy(DESIGN), **world.parameters.get("links", {})}
    for uid, p in sorted(world.persons.items()):
        if "extension" in p and p["extension"].get("schema") == "individual-links/1":
            continue
        age = int(p["age_years"])
        genotype = {marker: {"allelic_index": _initial(world, uid, marker, 600, 1000),
                              "interpretation": "fictional bounded capacity factor, not a human genetic score"}
                    for marker in ("motor_capacity", "immune_capacity", "neural_capacity")}
        developmental_age = min(SCALE, age * SCALE // _param(world, "adult_age_years"))
        identities = p.get("social", {}).get("identities", [])
        norms = {"reciprocity": {"strength": _initial(world, uid, "norm:reciprocity", 200, 900), "exceptions": ["immediate_danger"]},
                 "do_not_steal": {"strength": _initial(world, uid, "norm:property", 200, 900), "exceptions": ["survival_emergency"]},
                 "care_for_dependents": {"strength": _initial(world, uid, "norm:care", 200, 900), "exceptions": ["inability"]},
                 "public_duty": {"strength": _initial(world, uid, "norm:duty", 200, 900), "exceptions": ["untrusted_authority"]}}
        initial_energy_mass_g = int(p["body"]["energy_kj"]) * 1000 // _param(world, "substrate_energy_kj_per_kg")
        structural_mass = max(0, int(p["mass_kg"]) * 1000 - int(p["body"]["water_ml"]) * _param(world, "water_density_g_per_ml") - initial_energy_mass_g)
        tissue_mass = {"lean": structural_mass * 45 // 100, "fat": structural_mass * 20 // 100,
                       "bone": structural_mass * 15 // 100}
        tissue_mass["other"] = structural_mass - sum(tissue_mass.values())
        # This fixed dry structural partition excludes the authoritative water
        # and energy stocks. Dynamic tissue reserve views refer to those same
        # stocks; they are never another spendable mass/energy account.
        x = {
            "schema": "individual-links/1", "birth_tick": -age * _param(world, "hours_per_design_year"),
            "genotype": genotype, "development": {"neural": developmental_age, "motor": developmental_age,
                "immune": developmental_age, "reproductive": developmental_age},
            "organ_damage": {name: 0 for name in ORGANS},
            "function_regimes": {name: "normal" for name in ORGANS},
            "somatic_variants": {"lung|repair": {"damage_index": 0, "origin": "accumulated_exposure"},
                                 "neural|repair": {"damage_index": 0, "origin": "accumulated_exposure"}},
            "tissue_mass_g": tissue_mass,
            "immune_memory": {PATHOGEN: {"response": 0, "last_exposure": None}},
            "exposure": {"infection": {PATHOGEN: 0}, "toxin": {TOXIN: 0}, "radiation": 0},
            "toxin_absorbed_last": {TOXIN: 0},
            "protection": {"infection": 0, "toxin": 0, "radiation": 0, "light": 0, "noise": 0, "thermal": 0},
            "consciousness": "awake" if p["alive"] else "dead",
            "gestation": {"state": "none", "elapsed_hours": 0, "conception_tick": None, "partner": None,
                           "complication": 0, "needs_multiplier": SCALE},
            "consent": {}, "norms": norms,
            "projects": [{"id": f"{uid}:project:craft", "goal": "improve_craft", "action": "learn", "beneficiary": uid,
                          "horizon_hours": _param(world, "long_project_hours"), "progress": 0, "active": True}],
            "object_attachment": {"home": _initial(world, uid, "home_attachment", 300, 900),
                                  "village": _initial(world, uid, "village_attachment", 200, 800)},
            "object_aversion": {"danger_zone": _initial(world, uid, "danger_aversion", 300, 800)},
            "relation_states": {other: {"cooperating": True, "entered_tick": 0} for other in p["relations"]},
            "grief": {}, "revision_inertia": _initial(world, uid, "revision_inertia", 100, 800),
            "inequity_sensitivity": _initial(world, uid, "inequity_sensitivity", 200, 900),
            "preferences": {a: _initial(world, uid, "preference:" + a, -250, 250) for a in ACTIONS},
            "satisfaction": {a: 0 for a in ACTIONS},
            "sensory_preferences": {"light": _initial(world, uid, "light_pref", -250, 250),
                                    "noise": _initial(world, uid, "noise_pref", -250, 250),
                                    "temperature": _initial(world, uid, "thermal_pref", -250, 250)},
            "channels": {"speech": {"enabled": True, "latency_hours": _param(world, "speech_delay_hours"), "messages_per_hour": _param(world, "channel_messages_per_hour")},
                         "radio": {"enabled": False, "latency_hours": _param(world, "radio_delay_hours"), "messages_per_hour": _param(world, "channel_messages_per_hour")}},
            "channel_usage": {"speech": {"tick": 0, "sent": 0}, "radio": {"tick": 0, "sent": 0}},
            "calendar": [], "restrictions": [], "route": {"nodes": [p["position"]], "departure_tick": None, "arrival_tick": None, "reservations": []},
            "episodes": [], "observations": [], "provenance": {}, "pending_signals": [], "pending_lessons": [], "known_actions": list(ACTIONS),
            "procedures": {skill: {"nodes": [{"id": f"{skill}:observe", "kind": "observe", "acquired": True, "acquired_tick": 0},
                                              {"id": f"{skill}:practice", "kind": "practice", "acquired": False, "acquired_tick": None}],
                                      "practice_hours": 0,
                                      "edges": [[f"{skill}:observe", f"{skill}:practice"]]} for skill in SKILLS},
            "skill_offsets": {skill: _initial(world, uid, "skill:" + skill, -100, 100) for skill in SKILLS},
            "identity_attributions": {uid: {"civil_name": p["name"], "identifications": deepcopy(identities),
                                               "recognition": SCALE, "tick": 0, "source": "self"}},
            "credentials": {"subject_uid": uid, "civil_name": p["name"], "issuer": INSTITUTION, "valid": True},
            "legitimacy": {INSTITUTION: {"procedure": _initial(world, uid, "legitimacy:procedure", 300, 800),
                                         "result": _initial(world, uid, "legitimacy:result", 300, 800)}},
            "last_position": p["position"], "last_tick": world.tick,
            "last_memory_count": 0, "last_event_index": 0,
            "last_account": int(world.accounts.get(uid, 0)),
            "last_promises": {other: [r.get("promises_kept", 0), r.get("promises_broken", 0)] for other, r in p["relations"].items()},
            "last_activity": p["activity"].get("current", "rest"), "activity_window": [], "received_care_intervals": [],
            "need_entered": {n: 0 for n in NEEDS}, "last_need_active": {n: False for n in NEEDS},
        }
        p["extension"] = x
        for action in ACTIONS:
            p["mind"]["knowledge"].setdefault(action, _initial(world, uid, "action_knowledge:" + action, 300, 800))


def _integrity(p: dict) -> int:
    value = p["body"]["integrity"]
    return sum(value.values()) // max(1, len(value)) if isinstance(value, dict) else int(value)


def _skill(p: dict, skill: str = "craft") -> int:
    value = p["mind"]["skill"]
    base = int(value.get(skill, value.get("craft", 0))) if isinstance(value, dict) else int(value)
    return _clamp(base + p["extension"]["skill_offsets"][skill])


def skill_effective(world: Any, person: str | dict, skill: str) -> int:
    p = _person(world, person)
    if skill not in SKILLS:
        raise ValueError(f"unknown skill {skill}")
    result = _skill(p, skill) * physics_modifiers(world, p)["capacity"] // SCALE
    acquired = all(node["acquired"] for node in p["extension"]["procedures"][skill]["nodes"])
    return result if acquired else result * _param(world, "unpracticed_skill_factor") // SCALE


def attachment_plasticity(world: Any, person: str | dict) -> int:
    p = _person(world, person)
    return int(p["traits"]["attachment_plasticity"]) * (SCALE - int(p["mind"]["stress"]) // 2) // SCALE


def known_actions(world: Any, person: str | dict) -> list[str]:
    return list(_person(world, person)["extension"]["known_actions"])


def projection_horizon(world: Any, person: str | dict) -> int:
    p = _person(world, person)
    attention = _free_time(world, p) * (SCALE - int(p["body"]["fatigue"]) // 2) // SCALE
    attention = attention * (SCALE - int(p["mind"]["stress"]) // 2) // SCALE
    return max(1, int(world.parameters["decision"]["projection_horizon"]) * attention // SCALE)


def deliberation_hours(world: Any, person: str | dict) -> int:
    p = _person(world, person)
    attention = _free_time(world, p) * (SCALE - int(p["body"]["fatigue"]) // 2) // SCALE
    attention = attention * (SCALE - int(p["mind"]["stress"]) // 2) // SCALE
    habit = max(p["mind"]["habits"].values(), default=0)
    seconds = len(known_actions(world, p)) * _param(world, "deliberation_seconds_per_option") * SCALE
    seconds = seconds * (SCALE - habit // 2) // SCALE // max(_param(world, "deliberation_attention_floor"), attention)
    # One master clock: sub-hour planning shares the current action interval;
    # whole additional hours become a real scheduled delay.
    return min(_param(world, "deliberation_max_hours"), seconds // 3600)


def consequence_discount(world: Any, person: str | dict, action: str, target: str | None = None) -> int:
    p = _person(world, person)
    horizon = projection_horizon(world, p)
    delay = int(world.parameters["action_duration"][action]) + deliberation_hours(world, p)
    beneficiary = SCALE if target is None or target == _uid(p) else int(p["relations"].get(target, {}).get("attachment", 0))
    return _clamp(horizon * (SCALE + beneficiary) // (2 * (horizon + delay)))


def relation_permits(world: Any, person: str | dict, target: str, action: str) -> bool:
    p = _person(world, person)
    if action != "socialize":
        return True
    return bool(p["extension"]["relation_states"].get(target, {"cooperating": False})["cooperating"])


def message_permitted(world: Any, person: str | dict, target: str, proposition: str, disclose: bool = False) -> bool:
    p = _person(world, person)
    private_sources = {obs["source"] for obs in p["extension"]["observations"]
                       if obs["proposition"] == proposition and obs.get("secret")}
    return bool(not private_sources or target in private_sources or disclose)


def recognition_reliability(world: Any, receiver: str | dict, sender: str | dict, claimed_identity: str | None = None) -> int:
    recipient, origin = _person(world, receiver), _person(world, sender)
    claim = origin["extension"]["credentials"]["civil_name"] if claimed_identity is None else claimed_identity
    observed = recipient["extension"]["identity_attributions"].get(_uid(origin))
    if observed is None:
        return _param(world, "unrecognized_sender_reliability")
    return int(observed["recognition"]) if observed["civil_name"] == claim else _param(world, "discordant_identity_reliability")


def emission_capacity(world: Any, person: str | dict, channel: str = "speech") -> int:
    p = _person(world, person)
    x = p["extension"]
    config = x["channels"][channel]
    if not config["enabled"] or not p["alive"] or x["consciousness"] == "impaired":
        return 0
    attention = _free_time(world, p) * (SCALE - int(p["body"]["fatigue"]) // 2) // SCALE
    attention = attention * (SCALE - int(p["mind"]["stress"]) // 2) // SCALE
    return config["messages_per_hour"] * attention * _organ_functions(world, p)["brain"] // (SCALE * SCALE)


def reserve_message_slot(world: Any, person: str | dict, channel: str = "speech") -> bool:
    """Consume actual sender bandwidth; validation calls must not call this."""
    p = _person(world, person)
    usage = p["extension"]["channel_usage"][channel]
    sent = usage["sent"] if usage["tick"] == world.tick else 0
    if sent >= emission_capacity(world, p, channel):
        return False
    usage.update(tick=world.tick, sent=sent + 1)
    return True


def _organ_functions(world: Any, p: dict) -> dict[str, int]:
    x, b = p["extension"], p["body"]
    development = x["development"]
    factors = {"brain": development["neural"], "heart": development["motor"], "lungs": development["immune"],
               "locomotor": development["motor"], "reproductive": development["reproductive"]}
    fever_loss = min(500, abs(int(b["temperature_mc"]) - 37000) // 20)
    result = {}
    for organ in ORGANS:
        capacity = _integrity(p) * factors[organ] // SCALE
        capacity = capacity * (SCALE - x["organ_damage"][organ]) // SCALE
        capacity = capacity * (SCALE - fever_loss) // SCALE
        if organ == "lungs":
            capacity = capacity * (SCALE - int(b["pathogen"]) // 2) // SCALE
        if organ == "brain":
            capacity = capacity * int(b["oxygen"]) // SCALE
        result[organ] = capacity if p["alive"] else 0
    return result


def _carried_mass_g(world: Any, p: dict) -> int:
    inv = p["inventory"]
    food_g = int(inv["food_kj"]) * 1000 // _param(world, "food_energy_kj_per_kg")
    goods = sum(int(o.get("mass_g", 0)) for o in world.objects.values()
                if o.get("carrier") == _uid(p) and o.get("active", True))
    return int(inv["water_ml"]) * _param(world, "water_density_g_per_ml") + food_g + goods


def _body_mass_g(world: Any, p: dict) -> int:
    return (sum(p["extension"]["tissue_mass_g"].values())
            + int(p["body"]["water_ml"]) * _param(world, "water_density_g_per_ml")
            + int(p["body"]["energy_kj"]) * 1000 // _param(world, "substrate_energy_kj_per_kg"))


def _free_time(world: Any, p: dict) -> int:
    # One physical-hour window; reservations are unioned, not double counted.
    x = p["extension"]
    if not p["alive"] or x["consciousness"] not in ("awake", "drowsy"):
        return 0
    intervals = [(max(world.tick, int(c["start"])), min(world.tick + 1, int(c["end"])))
                 for c in x["calendar"] if c["blocks_time"]]
    return 0 if any(end > start for start, end in intervals) else SCALE


def physics_modifiers(world: Any, person: str | dict) -> dict[str, int]:
    p = _person(world, person)
    if "extension" not in p:
        initialize_links(world)
    x, b, m = p["extension"], p["body"], p["mind"]
    functions = _organ_functions(world, p)
    env = _environment(world, p)
    fatigue = int(b["fatigue"])
    available = _free_time(world, p)
    attention = available * (SCALE - fatigue // 2) // SCALE
    attention = attention * (SCALE - int(m["stress"]) // 2) // SCALE
    light = min(SCALE, int(env["light"]) * (SCALE - x["protection"]["light"]) // max(1, _param(world, "light_reference")))
    noise = _clamp(SCALE - int(env["noise"]) * SCALE // max(1, _param(world, "noise_reference")))
    visual = functions["brain"] * light // SCALE
    auditory = functions["brain"] * (noise + (SCALE - noise) * x["protection"]["noise"] // SCALE) // SCALE
    perception = max(visual, auditory) * attention // SCALE
    load = _carried_mass_g(world, p)
    load_capacity = _param(world, "capacity_mass_g") * max(1, functions["locomotor"]) // SCALE
    load_factor = min(SCALE, load_capacity * SCALE // max(1, load))
    mobility = functions["locomotor"] * (SCALE - fatigue // 2) // SCALE * load_factor // SCALE
    body_mass = _body_mass_g(world, p)
    locomotion_mass_factor = min(SCALE, _param(world, "reference_body_mass_g") * SCALE // max(1, body_mass))
    mobility = mobility * locomotion_mass_factor // SCALE
    if x["function_regimes"]["locomotor"] == "danger":
        mobility = 0
    if x["function_regimes"]["brain"] == "danger":
        perception = 0
    if any(r["enforced"] and r["start"] <= world.tick < r["end"] for r in x["restrictions"]):
        mobility = 0
    learning = functions["brain"] * attention // SCALE
    return {"mobility": mobility, "capacity": functions["heart"] * load_factor // SCALE,
            "perception": perception, "learning": learning,
            "metabolism": min(SCALE, (functions["heart"] + functions["lungs"]) // 2) * min(SCALE, body_mass * SCALE // _param(world, "reference_body_mass_g")) // SCALE}


def _belief(p: dict, proposition: str, default: int = 500) -> int:
    value = p["mind"]["beliefs"].get(proposition, default)
    if isinstance(value, dict):
        return int(value.get("probability", value.get("value", default)))
    return int(value)


def _available_targets(world: Any, p: dict) -> list[str]:
    return [uid for uid, other in sorted(world.persons.items())
            if uid != _uid(p) and other["alive"] and other["position"] == p["position"]]


def _consent_valid(world: Any, p: dict, partner: str, act: str) -> bool:
    record = p["extension"]["consent"].get(partner + "|" + act)
    if record is None:
        # Absence never means consent for the invasive acts represented here.
        return act not in ("reproduction", "medical_treatment")
    return bool(record["agreed"] and record["start"] <= world.tick < record["expires"])


def decision_inputs(world: Any, person: str | dict) -> dict[str, int]:
    """Specialized preferences and perceived costs used by the core selector.

    Each term has a gameplay reason.  There is no global sum of every catalogue
    value.  Physics belongs to feasibility/capacity, not moral preference.
    """
    p = _person(world, person)
    if "extension" not in p:
        initialize_links(world)
    x, m, b = p["extension"], p["mind"], p["body"]
    bonus = {a: x["preferences"][a] * _param(world, "preference_bonus") // SCALE for a in ACTIONS}
    current = p["activity"].get("current", "rest")
    bonus[current] = bonus.get(current, 0) + x["revision_inertia"] // 20
    norms = x["norms"]
    # A routine need is not a survival emergency. The exception names the
    # critical body regime, not the ordinary thirst/hunger entry threshold.
    urgent = (int(b["water_ml"]) < world.parameters["body"]["critical_water_ml"] or
              int(b["energy_kj"]) < world.parameters["body"]["critical_energy_kj"])
    property_norm = norms["do_not_steal"]["strength"]
    if urgent and "survival_emergency" in norms["do_not_steal"]["exceptions"]:
        property_norm //= 3
    bonus["steal"] -= property_norm * _param(world, "norm_penalty") // SCALE
    bonus["steal"] -= int(m["guilt"]) // 5 + int(m["shame"]) // 8
    wealths = sorted(int(world.accounts.get(uid, 0)) for uid in world.persons)
    median = wealths[len(wealths) // 2] if wealths else 0
    inequality = _clamp(median - int(world.accounts.get(_uid(p), 0)))
    bonus["work"] += x["inequity_sensitivity"] * inequality // (SCALE * 10)
    relations = p["relations"]
    targets = _available_targets(world, p)
    care_values, social_values = [], []
    for uid in targets:
        rel = relations.get(uid)
        if not rel:
            continue
        other = world.persons[uid]
        need = max(int(other["body"]["pathogen"]), SCALE - _integrity(other), int(other["body"]["fatigue"]))
        attach = int(rel["attachment"])
        consent = _consent_valid(world, other, _uid(p), "medical_treatment")
        duty = norms["care_for_dependents"]["strength"] if rel.get("dependent") else 0
        care_values.append((attach + duty) * need // (2 * SCALE) if consent else 0)
        social_values.append(max(0, int(rel["trust"]) - int(rel.get("aversion", 0))))
    bonus["care"] += max(care_values, default=0) * _param(world, "attachment_bonus") // SCALE
    bonus["socialize"] += max(social_values, default=0) // 8
    grief = max((SCALE - g["integration"] for g in x["grief"].values()), default=0)
    bonus["rest"] += grief // 10
    bonus["socialize"] += grief // 20
    bonus["learn"] += int(m["curiosity"]) * _param(world, "curiosity_bonus") // SCALE
    bonus["explore"] += int(m["boredom"]) // 6
    perceived_danger = _belief(p, "threat")
    # Beliefs remain perceived; actual exposure uses the world state instead.
    confidence = x["provenance"].get("threat", {}).get("credibility", SCALE)
    bonus["explore"] -= perceived_danger * int(p["traits"]["risk_aversion"]) * confidence // (SCALE * SCALE * 4)
    bonus["explore"] -= x["object_aversion"]["danger_zone"] * perceived_danger // (SCALE * 8)
    if p["position"] == p["home"]:
        bonus["rest"] += x["object_attachment"]["home"] // 20
    bonus["work"] += x["object_attachment"]["village"] * x["legitimacy"][INSTITUTION]["result"] // (SCALE * 20)
    for project in x["projects"]:
        if project["active"]:
            bonus[project["action"]] += _param(world, "project_bonus") * (SCALE - project["progress"]) // SCALE
    credential_valid = x["credentials"]["valid"] and x["credentials"]["subject_uid"] == _uid(p)
    procedural = x["legitimacy"][INSTITUTION]["procedure"]
    result = x["legitimacy"][INSTITUTION]["result"]
    bonus["work"] += norms["public_duty"]["strength"] * min(procedural, result) // (SCALE * 10)
    if not credential_valid:
        bonus["work"] -= _param(world, "constraint_penalty")
    # Calendar and information limitations have particular downstream actions.
    if _free_time(world, p) == 0:
        for action in ("work", "learn", "socialize", "care", "explore"):
            bonus[action] -= _param(world, "constraint_penalty")
    modifiers = physics_modifiers(world, p)
    if modifiers["mobility"] == 0:
        for action in ("fetch_water", "explore", "work"):
            bonus[action] -= _param(world, "constraint_penalty")
    sensory = x["sensory_preferences"]
    env = _environment(world, p)
    discomfort = abs(int(env["temperature_mc"]) - (_param(world, "heat_comfort_mc") + sensory["temperature"] * 10))
    bonus["rest"] += min(SCALE, discomfort * SCALE // _param(world, "temperature_discomfort_range_mc")) // 8
    bonus["learn"] += modifiers["perception"] * (SCALE + sensory["light"]) // (SCALE * 20)
    bonus["socialize"] += sensory["noise"] * _clamp(int(env["noise"])) // (SCALE * 20)
    return bonus


def validate_link_action(world: Any, action: dict) -> bool:
    """Pure pre-log validation for extension actions. No clamped invalid input."""
    kind = action.get("kind", "")
    if not isinstance(kind, str) or not kind.startswith("extension."):
        return False
    name = kind.removeprefix("extension.")
    required = {
        "protection": ("exposure", "value"), "consent": ("target", "act", "agreed"),
        "norm": ("norm", "value"), "project": ("activity",), "reserve_time": ("end",),
        "restrict": ("end",), "channel": ("channel", "enabled"),
        "inform": ("target", "proposition", "value"), "identity": ("name",),
        "conception": ("target",), "support": ("value",), "environment": ("key", "value"), "teach": ("target", "activity"),
    }
    if name not in required:
        raise ValueError(f"unknown extension action {name}")
    actor = action.get("actor")
    if actor not in world.persons:
        raise ValueError("extension actor must exist")
    p = world.persons[actor]
    x = p["extension"]
    for key in required[name]:
        if key not in action:
            raise ValueError(f"missing {key} for {kind}")
    for key in ("value", "expires", "start", "end", "horizon", "credibility", "delay"):
        if key in action and (not isinstance(action[key], int) or isinstance(action[key], bool)):
            raise ValueError(f"{key} must be an integer")
    for key in ("agreed", "enabled", "registered", "enforced", "secret", "disclose"):
        if key in action and not isinstance(action[key], bool):
            raise ValueError(f"{key} must be a boolean")
    if "value" in action and name != "environment" and not 0 <= action["value"] <= SCALE:
        raise ValueError("intensity must be in [0,1000]")
    if "credibility" in action and not 0 <= action["credibility"] <= SCALE:
        raise ValueError("credibility must be in [0,1000]")
    if name in ("consent", "inform", "conception", "teach") and action["target"] not in world.persons:
        raise ValueError("target must be an existing person")
    if name == "protection" and action["exposure"] not in x["protection"]:
        raise ValueError("unknown exposure index")
    if name == "norm" and action["norm"] not in x["norms"]:
        raise ValueError("unknown norm index")
    if name in ("project", "teach") and action["activity"] not in ACTIONS:
        raise ValueError("unknown project activity")
    if name in ("channel", "inform") and action.get("channel", "speech") not in x["channels"]:
        raise ValueError("unknown channel")
    if name == "reserve_time" and action["end"] <= action.get("start", world.tick):
        raise ValueError("calendar interval must have positive duration")
    if name == "restrict" and action["end"] <= world.tick:
        raise ValueError("restriction must expire in future")
    if name == "consent" and action.get("expires", world.tick + 1) <= world.tick:
        raise ValueError("consent expiry must be in the future")
    if "horizon" in action and action["horizon"] <= 0:
        raise ValueError("horizon must be positive")
    if "delay" in action and action["delay"] <= 0:
        raise ValueError("delay must be positive")
    if name == "support" and action.get("target", "home") not in p["relations"] and action.get("target", "home") not in x["object_attachment"]:
        raise ValueError("unknown attachment object")
    if name == "environment":
        allowed = {"radiation_rate", "toxin_level", "light", "noise", "temperature_mc", "pressure_pa", "oxygen_fraction", "danger", "contamination"}
        if action["key"] not in allowed:
            raise ValueError("unknown environment port")
        if action["key"] != "temperature_mc" and action["value"] < 0:
            raise ValueError("environment quantity must be nonnegative")
        if action["key"] == "temperature_mc" and action["value"] < -273150:
            raise ValueError("absolute temperature must be nonnegative")
        if "location" in action and action["location"] not in world.environment["locations"]:
            raise ValueError("unknown location")
    for key in ("name", "act", "proposition"):
        if key in action and (not isinstance(action[key], str) or not action[key]):
            raise ValueError(f"{key} must be a nonempty string")
    return True


def apply_link_action(world: Any, action: dict) -> bool:
    """Handle typed exogenous actions after the core has appended its input log.

    Some commands are scenario-author controls (equipment efficiency, legal
    restriction, norm teaching).  Their scope is explicit in the action registry;
    they are not claimed to be free capabilities of every player character.
    """
    kind = action.get("kind", "")
    if not kind.startswith("extension."):
        return False
    validate_link_action(world, action)
    actor = str(action["actor"])
    p = world.persons[actor]
    initialize_links(world)
    x = p["extension"]
    name = kind.removeprefix("extension.")
    if name == "protection":
        exposure = str(action["exposure"])
        if exposure not in x["protection"]:
            raise ValueError(f"unknown exposure {exposure}")
        x["protection"][exposure] = _clamp(int(action["value"]))
        _emit(world, p, "protection_equipped", ["equipment_availability", "exposure_route"], exposure=exposure, efficiency=x["protection"][exposure])
    elif name == "consent":
        partner, act = str(action["target"]), str(action["act"])
        if partner not in world.persons:
            raise ValueError("consent partner must exist")
        expires = int(action.get("expires", world.tick + _param(world, "base_projection_hours")))
        x["consent"][partner + "|" + act] = {"partner": partner, "act": act, "agreed": bool(action["agreed"]),
            "scope": str(action.get("scope", act)), "start": world.tick, "expires": expires, "revocable": True,
            "source": "explicit_input"}
        _emit(world, p, "consent_changed", ["person_intention", "specified_partner_and_scope"], partner=partner, act=act, agreed=bool(action["agreed"]))
    elif name == "norm":
        norm = str(action["norm"])
        if norm not in x["norms"]:
            raise ValueError(f"unknown demonstrated norm {norm}")
        strength = _clamp(int(action["value"]))
        x["norms"][norm]["strength"] = strength
        _emit(world, p, "norm_taught", ["instruction", "existing_norm"], norm=norm, strength=strength)
    elif name == "project":
        activity = str(action["activity"])
        if activity not in ACTIONS:
            raise ValueError("unknown project activity")
        x["projects"].append({"id": f"{actor}:project:{len(x['projects'])}", "goal": str(action.get("goal", activity)),
            "action": activity, "beneficiary": str(action.get("target", actor)),
            "horizon_hours": max(1, int(action.get("horizon", _param(world, "long_project_hours")))),
            "progress": 0, "active": True})
        _emit(world, p, "project_adopted", ["desired_goal", "known_action_model"], activity=activity)
    elif name == "reserve_time":
        start, end = int(action.get("start", world.tick)), int(action["end"])
        if end <= start:
            raise ValueError("calendar interval must have positive duration")
        x["calendar"].append({"id": f"{actor}:calendar:{len(x['calendar'])}", "start": start, "end": end,
            "object": str(action.get("object", "personal_time")), "beneficiary": str(action.get("target", actor)),
            "blocks_time": True, "purpose": str(action.get("purpose", "appointment"))})
        _emit(world, p, "calendar_reserved", ["appointment_request", "person_calendar"], start=start, end=end)
    elif name == "restrict":
        end = int(action["end"])
        if end <= world.tick:
            raise ValueError("restriction must expire in future")
        x["restrictions"].append({"id": f"{actor}:restriction:{len(x['restrictions'])}", "authority": str(action.get("authority", INSTITUTION)),
            "scope": str(action.get("scope", p["position"])), "start": world.tick, "end": end,
            "enforced": bool(action.get("enforced", True)), "means": "guarded_exit", "appeal": INSTITUTION})
        _emit(world, p, "movement_restricted", ["enforcement_means", "legal_scope"], end=end)
    elif name == "channel":
        channel = str(action["channel"])
        if channel not in x["channels"]:
            raise ValueError("unknown channel")
        x["channels"][channel]["enabled"] = bool(action["enabled"])
        _emit(world, p, "information_channel_changed", ["channel_condition", "equipment_access"], channel=channel, enabled=bool(action["enabled"]))
    elif name == "inform":
        target = world.persons[str(action["target"])]
        if not message_permitted(world, p, _uid(target), str(action["proposition"]), bool(action.get("disclose", False))):
            _emit(world, p, "secret_withheld", ["secret_scope", "disclosure_intention"], target=_uid(target), proposition=str(action["proposition"]))
            return True
        channel = str(action.get("channel", "speech"))
        if channel not in x["channels"]:
            raise ValueError("unknown channel")
        if not reserve_message_slot(world, p, channel):
            world.emit("message_capacity_exhausted", actor=actor, target=_uid(target),
                facts={"channel": channel, "capacity": emission_capacity(world, p, channel)},
                parents=[{"path": f"persons.{actor}.extension.channel_usage.{channel}", "value": deepcopy(x["channel_usage"][channel]), "category": "state"},
                         {"path": f"persons.{actor}.channel_emission_capacity.{channel}", "value": emission_capacity(world, p, channel), "category": "state"}])
            return True
        delay = max(1, x["channels"][channel]["latency_hours"])
        target["extension"]["pending_signals"].append({"id": f"signal:{actor}:{world.tick}:{len(world.events)}",
            "source": actor, "channel": channel, "sent_tick": world.tick, "due_tick": world.tick + delay,
            "claimed_identity": x["credentials"]["civil_name"],
            "proposition": str(action["proposition"]), "value": _clamp(int(action["value"])),
            "credibility": _clamp(int(action.get("credibility", SCALE))), "secret": bool(action.get("secret", False))})
        _emit(world, p, "information_sent", ["message_content", "channel_latency"], target=_uid(target), due_tick=world.tick + delay)
    elif name == "identity":
        old_name = p["name"]
        p["name"] = str(action["name"])
        registered = bool(action.get("registered", False))
        if registered:
            x["credentials"] = {"subject_uid": actor, "civil_name": p["name"], "issuer": INSTITUTION, "valid": True}
        else:
            x["credentials"]["civil_name"] = p["name"]
            x["credentials"]["valid"] = False
        x["identity_attributions"][actor]["civil_name"] = p["name"]
        x["identity_attributions"][actor]["tick"] = world.tick
        _emit(world, p, "civil_identity_changed", ["declared_identity", "registry_acceptance"], old_name=old_name, name=p["name"], registered=registered)
    elif name == "conception":
        partner = world.persons[str(action["target"])]
        pcap = _reproduction(world, p)
        if not (pcap["can_gestate"] and _consent_valid(world, p, _uid(partner), "reproduction")
                and _consent_valid(world, partner, actor, "reproduction") and partner["alive"]
                and p["position"] == partner["position"]):
            _emit(world, p, "conception_not_feasible", ["reproductive_capacity", "mutual_consent_and_contact"], partner=_uid(partner))
        elif x["gestation"]["state"] != "gestating":
            x["gestation"].update(state="gestating", elapsed_hours=0, conception_tick=world.tick, partner=_uid(partner), needs_multiplier=1100)
            _emit(world, p, "gestation_started", ["reproductive_capacity", "mutual_consent_and_contact"], partner=_uid(partner))
    elif name == "teach":
        target = world.persons[action["target"]]
        activity = str(action["activity"])
        duration = int(action.get("delay", _param(world, "teaching_duration_hours")))
        target["extension"]["pending_lessons"].append({"teacher": actor, "activity": activity, "sent_tick": world.tick,
            "due_tick": world.tick + duration, "place": p["position"], "can_teach": activity in x["known_actions"]})
        _emit(world, p, "instruction_started", ["instructional_content", "learned_action_state"], target=_uid(target), activity=activity)
    elif name == "environment":
        key, value = action["key"], action["value"]
        location = action.get("location")
        if location:
            old = world.environment["locations"][location].get(key, world.environment.get(key))
            world.environment["locations"][location][key] = value
            path = f"environment.locations.{location}.{key}"
        else:
            old = world.environment.get(key)
            world.environment[key] = value
            for loc in world.environment["locations"].values():
                if key in loc:
                    loc[key] = value
            path = f"environment.{key}"
        world.emit("environment_intervened", actor=actor, facts={"key": key, "value": value, "location": location},
                   parents=[{"path": "input.environment", "value": {"key": key, "value": value}, "category": "input"},
                            {"path": path, "value": old, "category": "state"}])
    elif name == "support":
        target = str(action.get("target", "home"))
        value = _clamp(int(action["value"]))
        if target in p["relations"]:
            p["relations"][target]["attachment"] = _relax(p["relations"][target]["attachment"], value, 2)
        elif target in x["object_attachment"]:
            x["object_attachment"][target] = _relax(x["object_attachment"][target], value, 2)
        else:
            raise ValueError("support target must be an existing attachment object")
        _memory(p, world.tick, "attachment_support", target=target, value=value)
    else:
        raise ValueError(f"unknown extension action {name}")
    return True


def _reproduction(world: Any, p: dict) -> dict:
    age = (world.tick - p["extension"]["birth_tick"]) // _param(world, "hours_per_design_year")
    sex = str(p["sex"]).lower()
    gestating_role = sex in ("f", "female", "femme", "feminin")
    age_window = _param(world, "reproduction_min_age") <= age <= _param(world, "reproduction_upper_age")
    capacity = _organ_functions(world, p)["reproductive"]
    return {"can_gestate": bool(gestating_role and age_window and capacity > _param(world, "danger_entry")),
            "gamete_role": "ovum" if gestating_role else "sperm", "function": _ratio(capacity),
            "limitations": [label for label, active in (("age_window", not age_window), ("organ_capacity", capacity <= _param(world, "danger_entry")),
                          ("already_gestating", p["extension"]["gestation"]["state"] == "gestating")) if active],
            "uncertainty": "binary game role and age window; not a medical fertility assessment"}


def advance_links(world: Any) -> None:
    """One time-qualified transition after the core's hour of dynamics.

    Feedback reads the just-completed interval, updates state once, and is used
    by the next decision.  No recursion attempts to solve social feedback as an
    instantaneous algebraic cycle.
    """
    initialize_links(world)
    for uid, p in sorted(world.persons.items()):
        x, m, b = p["extension"], p["mind"], p["body"]
        if x["last_tick"] >= world.tick:
            continue
        elapsed = world.tick - x["last_tick"]
        x["last_tick"] = world.tick
        env = _environment(world, p)
        current = p["activity"].get("current", "rest")
        x["activity_window"].append({"start": world.tick - elapsed, "end": world.tick, "activity": current, "target": p["activity"].get("target")})
        # Retain exactly one named window; episodic history remains separate.
        x["activity_window"] = [a for a in x["activity_window"] if a["end"] > world.tick - _param(world, "base_projection_hours")]
        if not p["alive"]:
            x["consciousness"] = "dead"
            continue
        x["consciousness"] = "sleeping" if current == "rest" else ("drowsy" if int(b["sleep_debt"]) > world.parameters["needs"]["rest"]["enter"] else "awake")
        if int(b["oxygen"]) <= _param(world, "danger_entry"):
            x["consciousness"] = "impaired"
        # Accumulated exposure is a historical dose, not another pathogen stock.
        infection = max(0, int(p["flows"].get("exposure", 0)))
        x["exposure"]["infection"][PATHOGEN] += infection
        if infection:
            x["immune_memory"][PATHOGEN]["last_exposure"] = world.tick
        response = x["immune_memory"][PATHOGEN]["response"]
        if int(b["pathogen"]) > 0:
            response = _clamp(response + _param(world, "immune_learning_rate") * elapsed)
        elif world.tick % _param(world, "immune_forgetting_period") == 0:
            response = max(0, response - 1)
        x["immune_memory"][PATHOGEN]["response"] = response
        toxin_air = max(0, int(env.get("toxin_level", 0)))
        absorbed = toxin_air * (SCALE - x["protection"]["toxin"]) * _param(world, "toxin_absorption_rate") // (SCALE * SCALE)
        x["toxin_absorbed_last"][TOXIN] = absorbed
        x["exposure"]["toxin"][TOXIN] += absorbed * elapsed
        b["toxin"] = _clamp(int(b["toxin"]) + absorbed * elapsed - _param(world, "toxin_clearance_rate") * elapsed)
        rad = max(0, int(env.get("radiation_rate", 0))) * (SCALE - x["protection"]["radiation"]) // SCALE
        x["exposure"]["radiation"] += rad * elapsed
        for tissue_marker, variant in x["somatic_variants"].items():
            increment = rad + (absorbed if tissue_marker.startswith("lung") else 0)
            variant["damage_index"] = _clamp(variant["damage_index"] + increment * _param(world, "mutation_dose_per_hour"))
        x["organ_damage"]["lungs"] = x["somatic_variants"]["lung|repair"]["damage_index"]
        x["organ_damage"]["brain"] = x["somatic_variants"]["neural|repair"]["damage_index"]
        # Development approaches a profile × age × nutrition target.  The
        # genotype remains immutable while its realized phenotype is mutable.
        age_hours = world.tick - x["birth_tick"]
        age_factor = min(SCALE, age_hours * SCALE // (_param(world, "adult_age_years") * _param(world, "hours_per_design_year")))
        nutrient = int(b["micronutrients"])
        for function, marker in (("motor", "motor_capacity"), ("neural", "neural_capacity"), ("immune", "immune_capacity"), ("reproductive", "immune_capacity")):
            target = age_factor * x["genotype"][marker]["allelic_index"] // SCALE
            target = target * (SCALE + nutrient) // (2 * SCALE)
            x["development"][function] = _relax(x["development"][function], target, _param(world, "identity_revision_divisor"))
        for organ, capacity in _organ_functions(world, p).items():
            old_regime = x["function_regimes"][organ]
            new_regime = old_regime
            if old_regime == "normal" and capacity < _param(world, "danger_entry"):
                new_regime = "danger"
            elif old_regime == "danger" and capacity >= _param(world, "danger_exit"):
                new_regime = "normal"
            if new_regime != old_regime:
                x["function_regimes"][organ] = new_regime
                _emit(world, p, "functional_guard_changed", ["function_capacity", "functional_guard"], organ=organ, capacity=capacity, old=old_regime, new=new_regime)
        # Receive only delivered, accessible signals. A broken channel leaves a
        # failed observation, never omniscient belief revision.
        future = []
        for signal in x["pending_signals"]:
            if signal["due_tick"] > world.tick:
                future.append(signal)
                continue
            sender = world.persons[signal["source"]]
            channel = signal["channel"]
            accessible = sender["extension"]["channels"][channel]["enabled"] and x["channels"][channel]["enabled"]
            if channel == "speech":
                accessible = accessible and sender["position"] == p["position"]
            if not accessible:
                _emit(world, p, "signal_not_received", ["channel_state", "sender_receiver_positions"], signal=signal["id"])
                continue
            credibility = signal["credibility"] * physics_modifiers(world, p)["perception"] // SCALE
            credibility = credibility * recognition_reliability(world, p, sender, signal["claimed_identity"]) // SCALE
            rel = p["relations"].get(signal["source"])
            if rel:
                credibility = credibility * int(rel["trust"]) // SCALE
            prior = _belief(p, signal["proposition"])
            rate = max(1, (SCALE - x["revision_inertia"]) * credibility // SCALE)
            posterior = _clamp((prior * (SCALE - rate) + signal["value"] * rate) // SCALE)
            m["beliefs"][signal["proposition"]] = posterior
            obs = {**signal, "received_tick": world.tick, "precision": credibility, "unit": "game_probability/1000"}
            x["observations"].append(obs)
            x["provenance"][signal["proposition"]] = {"sources": [signal["source"]], "observations": [signal["id"]],
                "credibility": credibility, "received_tick": world.tick, "edges": [[signal["id"], signal["proposition"]]]}
            _emit(world, p, "belief_revised", ["prior_belief", "delivered_signal_credibility"], proposition=signal["proposition"], prior=prior, posterior=posterior)
        x["pending_signals"] = future
        future_lessons = []
        for lesson in x["pending_lessons"]:
            if lesson["due_tick"] > world.tick:
                future_lessons.append(lesson)
                continue
            teacher = world.persons[lesson["teacher"]]
            if lesson["can_teach"] and teacher["alive"] and teacher["position"] == p["position"]:
                activity = lesson["activity"]
                m["knowledge"][activity] = _clamp(m["knowledge"][activity] + _param(world, "teaching_gain"))
                if m["knowledge"][activity] >= _param(world, "knowledge_acquire_threshold") and activity not in x["known_actions"]:
                    x["known_actions"].append(activity)
                    x["known_actions"].sort()
                _emit(world, p, "instruction_acquired", ["instructional_content", "learned_action_state"], activity=activity, teacher=lesson["teacher"])
            else:
                _emit(world, p, "instruction_not_received", ["instructional_content", "available_attention"], activity=lesson["activity"])
        x["pending_lessons"] = future_lessons
        if current in ACTIONS:
            m["knowledge"][current] = _clamp(m["knowledge"][current] + max(1, int(p["traits"]["learning"]) // 100))
        if world.tick % _param(world, "knowledge_decay_period_hours") == 0:
            for action_name in ACTIONS:
                if action_name == current or action_name in ("eat", "drink", "rest"):
                    continue
                m["knowledge"][action_name] = max(0, m["knowledge"][action_name] - int(p["traits"]["forgetting"]))
                if m["knowledge"][action_name] < _param(world, "knowledge_forget_threshold") and action_name in x["known_actions"]:
                    x["known_actions"].remove(action_name)
                    _emit(world, p, "action_model_forgotten", ["instructional_content", "learned_action_state"], activity=action_name)
        # Remember only events involving self or a directly observable local
        # participant. No automatic knowledge of remote private events.
        visible_kinds = {"work_completed", "care_completed", "transfer", "transfer_completed", "promise_kept", "promise_broken", "death", "arrived", "arrival", "action_completed", "promise_resolved"}
        for event in world.events[x["last_event_index"]:]:
            actor = event.get("actor")
            target = event.get("target", event.get("payload", {}).get("target"))
            # Social/urban events explicitly declare their audience. A target
            # named in a private decision is not thereby an informed witness.
            audience = event.get("audience")
            if audience is not None and uid not in audience:
                continue
            if event.get("facts", {}).get("origin") == "individual_links":
                continue
            internal_intention = event.get("kind") in {"decision", "deliberation_started", "intention_changed", "action_planned"}
            if actor == uid or (target == uid and not internal_intention) or (audience is not None and uid in audience):
                observed = deepcopy(event)
                if audience is not None and actor != uid:
                    observed.pop("parents", None)
                    for key in ("facts", "payload"):
                        for private in ("decision", "trust_before", "trust_after", "evidence_strength",
                                        "doubt", "causal_event_ids", "observers"):
                            observed.get(key, {}).pop(private, None)
                x["observations"].append({"id": str(event.get("id", f"core:{world.tick}:{len(x['observations'])}")),
                    "proposition": event.get("kind", "event"), "source": actor or "environment", "received_tick": world.tick,
                    "precision": SCALE, "value": observed, "unit": "event_record", "secret": False})
                if target == uid and event.get("kind") == "action_completed" and event.get("facts", {}).get("action") == "care":
                    x["received_care_intervals"].append({"start": max(0, int(event["tick"]) - world.parameters["action_duration"]["care"]),
                        "end": int(event["tick"]), "carer": actor, "event": event["id"]})
            elif event.get("kind") in visible_kinds and event.get("facts", {}).get("action") != "steal" and actor in world.persons and world.persons[actor]["position"] == p["position"]:
                x["identity_attributions"][actor] = {"civil_name": world.persons[actor]["extension"]["credentials"]["civil_name"],
                    "identifications": deepcopy(world.persons[actor]["social"]["identities"]), "recognition": _param(world, "default_credential_reliability"),
                    "tick": world.tick, "source": "local_observation"}
        x["last_event_index"] = len(world.events)
        x["received_care_intervals"] = [record for record in x["received_care_intervals"] if record["end"] > world.tick - _param(world, "base_projection_hours")]
        # Distinct signed pleasure evaluations and stable preferences.
        survival_satisfaction = _clamp(int(b["energy_kj"]) // 10 - int(b["fatigue"]), -SCALE)
        activity_satisfaction = _clamp(survival_satisfaction + x["preferences"].get(current, 0), -SCALE)
        if current in x["satisfaction"]:
            x["satisfaction"][current] = _relax(x["satisfaction"][current], activity_satisfaction, _param(world, "emotion_relax_divisor"), True)
            x["preferences"][current] = _relax(x["preferences"][current], x["satisfaction"][current], _param(world, "preference_relax_divisor"), True)
        successful_project = False
        for project in x["projects"]:
            if project["active"] and project["action"] == current:
                project["progress"] = _clamp(project["progress"] + max(1, elapsed * SCALE // project["horizon_hours"]))
                if project["progress"] == SCALE:
                    project["active"] = False
                    successful_project = True
                    _emit(world, p, "personal_project_completed", ["project_commitment", "accumulated_activity"], project=project["id"])
        guilt_target = x["norms"]["do_not_steal"]["strength"] if current == "steal" else 0
        shame_target = guilt_target if _available_targets(world, p) else 0
        repeat = int(current == x["last_activity"])
        m["guilt"] = _relax(int(m["guilt"]), guilt_target, _param(world, "emotion_relax_divisor"))
        m["shame"] = _relax(int(m["shame"]), shame_target, _param(world, "emotion_relax_divisor"))
        m["boredom"] = _relax(int(m["boredom"]), 700 if repeat and current not in ("learn", "explore") else 100, _param(world, "emotion_relax_divisor"))
        m["curiosity"] = _relax(int(m["curiosity"]), max(0, int(m["boredom"]) - int(b["fatigue"]) // 2), _param(world, "preference_relax_divisor"))
        if successful_project:
            m["joy"] = _clamp(int(m["joy"]) + 100)
        # Grief has an object and remembered loss; it is not deletion of weight.
        for other, rel in sorted(p["relations"].items()):
            relation_state = x["relation_states"][other]
            cooperating = relation_state["cooperating"]
            permitted = int(rel["trust"]) >= (_param(world, "relationship_break_threshold") if cooperating else _param(world, "trust_action_threshold"))
            if permitted != cooperating:
                relation_state.update(cooperating=permitted, entered_tick=world.tick)
                _emit(world, p, "cooperation_scope_changed", ["relationship_trust", "cooperation_scope"], other=other, cooperating=permitted)
            loss_known = other in world.persons and (world.persons[other]["position"] == p["position"] or any(
                obs["proposition"] == "loss:" + other and obs.get("value") for obs in x["observations"]) or _belief(p, "alive:" + other, SCALE) == 0)
            if other in world.persons and not world.persons[other]["alive"] and loss_known and int(rel["attachment"]) > 0 and other not in x["grief"]:
                x["grief"][other] = {"object": other, "loss_tick": world.tick, "integration": 0,
                                     "memory": f"loss:{other}", "practices": ["remember", "seek_support"]}
                _emit(world, p, "loss_registered", ["attachment_object", "received_loss_observation"], object=other)
        for grief in x["grief"].values():
            support = 1 + int(current == "socialize")
            grief["integration"] = _clamp(grief["integration"] + _param(world, "grief_integration_step") * support * elapsed)
        if p["position"] == p["home"]:
            previous = x["object_attachment"]["home"]
            target_step = _relax(previous, max(0, SCALE - int(m["fear"])), _param(world, "identity_revision_divisor"))
            delta = target_step - previous
            gain = abs(delta) * attachment_plasticity(world, p) // SCALE
            x["object_attachment"]["home"] = _clamp(previous + (gain if delta >= 0 else -gain))
        x["object_aversion"]["danger_zone"] = _relax(x["object_aversion"]["danger_zone"], _belief(p, "threat"), _param(world, "identity_revision_divisor"))
        account = int(world.accounts.get(uid, 0))
        benefit = account - x["last_account"]
        result_target = _clamp(500 + benefit * SCALE // _param(world, "institution_benefit_reference"))
        x["legitimacy"][INSTITUTION]["result"] = _relax(x["legitimacy"][INSTITUTION]["result"], result_target, _param(world, "preference_relax_divisor"))
        if x["restrictions"]:
            enforced = any(r["enforced"] and r["start"] <= world.tick < r["end"] for r in x["restrictions"])
            x["legitimacy"][INSTITUTION]["procedure"] = _relax(x["legitimacy"][INSTITUTION]["procedure"], 200 if enforced else 700, _param(world, "identity_revision_divisor"))
        x["last_account"] = account
        x["last_activity"] = current
        practicing = {"work": "craft", "learn": "craft", "care": "care", "socialize": "communication", "explore": "navigation"}.get(current)
        if practicing:
            old_offset = x["skill_offsets"][practicing]
            gain = max(1, _param(world, "learning_step") * int(p["traits"]["learning"]) * (SCALE - _skill(p, practicing)) // (SCALE * SCALE))
            x["skill_offsets"][practicing] = _clamp(old_offset + gain, -500, 500)
            procedure = x["procedures"][practicing]
            procedure["practice_hours"] += elapsed
            if procedure["practice_hours"] >= _param(world, "procedure_practice_hours") and not procedure["nodes"][1]["acquired"]:
                procedure["nodes"][1].update(acquired=True, acquired_tick=world.tick)
                _emit(world, p, "procedure_acquired", ["practice_time", "available_attention"], skill=practicing)
        if world.tick % world.parameters["learning"].get("memory_limit", 96) == 0:
            for skill in SKILLS:
                if skill != practicing:
                    x["skill_offsets"][skill] = max(-500, x["skill_offsets"][skill] - int(p["traits"]["forgetting"]))
        if p["position"] != x["last_position"]:
            x["route"] = {"nodes": [x["last_position"], p["position"]], "departure_tick": world.tick - elapsed,
                          "arrival_tick": world.tick, "reservations": deepcopy(p["social"]["reservations"])}
            x["last_position"] = p["position"]
        for need in NEEDS:
            active = bool(p["needs"][need]["active"])
            if active != x["last_need_active"][need]:
                x["need_entered"][need] = world.tick
                x["last_need_active"][need] = active
        gestation = x["gestation"]
        if gestation["state"] == "gestating":
            gestation["elapsed_hours"] += elapsed
            gestation["complication"] = _clamp((SCALE - _integrity(p)) + int(b["toxin"]))
            gestation["needs_multiplier"] = 1100 + gestation["elapsed_hours"] * 200 // _param(world, "gestation_duration_hours")
            # The core consumes the multiplier as a nutritional demand. The
            # completion event is a birth boundary, not a secretly duplicated
            # adult instance; demographic allocation belongs to the outer layer.
            if gestation["elapsed_hours"] >= _param(world, "gestation_duration_hours"):
                gestation["state"] = "delivery_pending"
                _emit(world, p, "birth_requires_demographic_allocation", ["gestation_elapsed", "maternal_capacity"], partner=gestation["partner"], complication=gestation["complication"])


def _records(value: Any, prefix: str) -> list[dict]:
    if isinstance(value, dict):
        return [{"id": str(key), **(deepcopy(v) if isinstance(v, dict) else {"value": deepcopy(v)})} for key, v in sorted(value.items())]
    if isinstance(value, (list, tuple, set)):
        return [deepcopy(v) if isinstance(v, dict) else {"id": str(v), "kind": prefix} for v in value]
    if value is None:
        return []
    return [{"id": str(value), "kind": prefix}]


def _ratios(value: dict) -> dict:
    return {str(k): _ratio(int(v)) for k, v in sorted(value.items())}


def _union_duration(intervals: list[dict], start: int, end: int) -> int:
    clipped = sorted((max(start, int(record["start"])), min(end, int(record["end"]))) for record in intervals)
    total, last = 0, start
    for left, right in clipped:
        left = max(left, last)
        if right > left:
            total += right - left
            last = right
    return total


def _count_observed(p: dict, success: bool) -> dict:
    counts = {"village|" + a: 0 for a in ACTIONS}
    for episode in p["memory"] + p["extension"]["episodes"]:
        if not isinstance(episode, dict):
            continue
        kind = str(episode.get("kind", episode.get("type", "")))
        act = episode.get("action", episode.get("activity", episode.get("payload", episode.get("facts", {})).get("action")))
        if act not in ACTIONS:
            continue
        good = any(marker in kind for marker in ("completed", "success", "fulfilled", "kept"))
        bad = any(marker in kind for marker in ("failed", "refused", "broken", "blocked", "unavailable"))
        if good if success else bad:
            counts["village|" + str(act)] += 1
    return counts


def _financial_contracts(world: Any, uid: str, role: str) -> list[str]:
    result = []
    for key, contract in sorted(world.contracts.items()):
        if contract.get(role) == uid and contract.get("status", "active") not in ("repaid", "cancelled", "closed"):
            result.append(str(key))
    return result


def project_all(world: Any, person_id: str) -> dict[str, Any]:
    """Return every original item, with preserved indices and no state mutation.

    ``initialize_links`` must already have been called by the world constructor.
    This function intentionally raises if a required core field is missing.
    Missing engine fields do not silently become zero-valued catalogue items.
    """
    p = world.persons[person_id]
    x, b, m, s, a = p["extension"], p["body"], p["mind"], p["social"], p["activity"]
    env, funcs, modifiers = _environment(world, p), _organ_functions(world, p), physics_modifiers(world, p)
    uid = _uid(p)
    inventory = p["inventory"]
    relations = p["relations"]
    free = _free_time(world, p)
    attention = free * (SCALE - int(b["fatigue"]) // 2) // SCALE * (SCALE - int(m["stress"]) // 2) // SCALE
    contacts = _available_targets(world, p)
    beliefs = {str(prop): {"hypotheses": {"true": _ratio(_belief(p, prop)), "false": _ratio(SCALE - _belief(p, prop))},
                          "interpretation": "subjective probability, game reliability mixture"} for prop in sorted(m["beliefs"])}
    provenance = {prop: deepcopy(x["provenance"].get(prop, {"sources": ["initial_subjective_prior"], "observations": [],
                    "credibility": SCALE, "received_tick": 0, "edges": []})) for prop in beliefs}
    for proposition, record in m["belief_provenance"].items():
        if record.get("tick", 0) >= provenance.get(proposition, {}).get("received_tick", 0):
            provenance[proposition] = {"sources": [record["source"]], "observations": [record["event"]],
                "credibility": int(record.get("reliability", SCALE)), "received_tick": record["tick"], "edges": [[record["event"], proposition]]}
    for value in provenance.values():
        value["credibility"] = _ratio(value["credibility"])
    physical_edges = [{"source": uid, "target": other, "place": p["position"], "mode": "co_presence", "start": world.tick,
                       "duration_hours": 1} for other in contacts]
    info_edges = []
    for other in sorted(world.persons):
        if other == uid:
            continue
        q = world.persons[other]
        for channel, conf in sorted(x["channels"].items()):
            if conf["enabled"] and q["extension"]["channels"][channel]["enabled"] and (channel != "speech" or other in contacts):
                info_edges.append({"source": uid, "target": other, "channel": channel, "latency_hours": conf["latency_hours"],
                    "capacity_messages_per_hour": conf["messages_per_hour"], "right": "current_channel_access"})
    attachments = {str(other): _ratio(int(rel["attachment"])) for other, rel in sorted(relations.items())}
    attachments.update({obj: _ratio(v) for obj, v in sorted(x["object_attachment"].items())})
    aversions = {str(other): _ratio(int(rel["aversion"])) for other, rel in sorted(relations.items())}
    aversions.update({obj: _ratio(v) for obj, v in sorted(x["object_aversion"].items())})
    trust = {str(other) + "|cooperation": {"hypotheses": {"reliable": _ratio(int(rel["trust"])), "unreliable": _ratio(SCALE - int(rel["trust"]))},
                "evidence_count": int(rel["promises_kept"]) + int(rel["promises_broken"]), "scope": "cooperation_in_village"}
             for other, rel in sorted(relations.items())}
    attribution = {}
    reputations = {}
    for observer, q in sorted(world.persons.items()):
        if uid in q["extension"]["identity_attributions"]:
            attribution[observer] = deepcopy(q["extension"]["identity_attributions"][uid])
            attribution[observer]["recognition"] = _ratio(attribution[observer]["recognition"])
        if uid in q["relations"]:
            rel = q["relations"][uid]
            reputations[observer + "|cooperation"] = {"judgment": _ratio(int(rel["reputation"])),
                "evidence": {"promises_kept": int(rel["promises_kept"]), "promises_broken": int(rel["promises_broken"])},
                "uncertainty": "partial observations", "tick": world.tick}
    aliases = {observer: [record["civil_name"]] for observer, record in attribution.items()}
    custody = sorted(str(obj_id) for obj_id, obj in world.objects.items()
                     if (obj.get("carrier") == uid or obj.get("owner") == uid) and obj.get("active", True))
    # Ownership and bodily carriage remain separate. Owning a dwelling gives
    # custody/access, but its mass is never placed on the person's shoulders.
    cargo = _carried_mass_g(world, p)
    capacity_g_per_hour = _param(world, "capacity_mass_g") * modifiers["mobility"] // SCALE
    carried_by_resource = {"water": _ratio(capacity_g_per_hour, 1000),
                           "food": _ratio(capacity_g_per_hour * _param(world, "food_energy_kj_per_kg"), 1000),
                           "medicine": _ratio(capacity_g_per_hour, 1000)}
    reservations = _records(s["reservations"], "reservation")
    obligations = _records(s["obligations"], "obligation")
    rights = _records(s["rights"], "right")
    rights_by_object = {str(obj): [deepcopy(r) for r in rights] for obj in custody}
    rights_by_object["public_water"] = [{"id": "water_ration", "subject": uid, "object": "well", "kind": "water_access",
        "allocation_ml": int(world.environment["policy"]["ration_ml"]), "condition": {"water_channel_open": bool(world.environment["water_channel"]["open"])}}]
    observed = deepcopy(x["observations"])
    threats = [obs for obs in observed if obs["proposition"] in ("danger", "threat", "attack")]
    latest = deepcopy(m["last_information"])
    for obs in observed:
        latest[obs["proposition"]] = max(latest.get(obs["proposition"], 0), int(obs["received_tick"]))
    time_window = max(1, min(world.tick, _param(world, "base_projection_hours")))
    spent = {act: sum(max(0, min(world.tick, rec["end"]) - max(world.tick - time_window, rec["start"]))
                      for rec in x["activity_window"] if rec["activity"] == act) for act in ACTIONS}
    share = {act: _ratio(spent[act], time_window) for act in ACTIONS}
    contact_shares = {other: _ratio(sum(rec["end"] - max(rec["start"], world.tick - time_window)
                       for rec in x["activity_window"] if rec["activity"] == "socialize" and rec["target"] == other), time_window)
                      for other in sorted(relations)}
    entry, exit_, duration, since, confirm, refractory, regimes = {}, {}, {}, {}, {}, {}, {}
    sleep_conversion = max(1, int(world.parameters["body"]["sleep_debt_gain"]))
    for need in NEEDS:
        actual = p["needs"][need]
        policy = world.parameters["needs"][need]
        denominator = 1000 if need == "water" else sleep_conversion if need == "rest" else 1
        entry[need] = _ratio(policy["enter"], denominator)
        exit_[need] = _ratio(policy["exit"], denominator)
        entered = actual.get("entered_tick")
        entered = int(x["need_entered"][need] if entered is None else entered)
        since[need] = entered
        duration[need] = max(0, world.tick - entered)
        confirm[need] = int(policy["confirmation"])
        refractory[need] = max(0, int(actual["refractory"]))
        regimes[need] = {"state": "active" if actual["active"] else "latent", "entered_tick": entered,
                         "confirmation_elapsed": int(actual["confirmation"]), "refractory_remaining": refractory[need]}
    feasible = list(ACTIONS) if p["alive"] else []
    if not inventory["water_ml"]:
        feasible = [act for act in feasible if act != "drink"]
    if not inventory["food_kj"]:
        feasible = [act for act in feasible if act != "eat"]
    if not contacts:
        feasible = [act for act in feasible if act not in ("care", "socialize", "steal")]
    if modifiers["mobility"] == 0:
        feasible = [act for act in feasible if act not in ("fetch_water", "work", "explore")]
    if not world.environment["water_channel"]["open"]:
        feasible = [act for act in feasible if act != "fetch_water"]
    known = [{"action": act, "model_version": "village-game/1", "provenance": "procedural_repertoire", "fallible": True}
             for act in x["known_actions"]]
    horizon = projection_horizon(world, p)
    horizons = sorted({1, horizon, *(proj["horizon_hours"] for proj in x["projects"] if proj["active"])})
    discounts = {f"{delay}|{beneficiary}": _ratio(horizon * (SCALE + (SCALE if beneficiary == uid else int(relations.get(beneficiary, {}).get("attachment", 0)))) // (2 * (horizon + delay)))
        for delay in horizons for beneficiary in sorted({uid, *(proj["beneficiary"] for proj in x["projects"])})}
    consequence = {}
    actual_options = world.decision_options(uid)
    for option in actual_options:
        act = option["action"]
        consequence[act] = {"model": "same_limited_model_used_by_core", "horizon_hours": horizon, "subjective_score": option["score"],
            "information_sources": sorted(provenance), "target": option["target"],
            "distribution": {"kind": "dirac_at_expected_game_delta", "probability": "1", "trajectory": deepcopy(option["courses"])},
            "uncertainty": "point expectation approximation; no calibrated outcome probability"}
    perceived_plans = [{"action": option["action"], "target": option["target"], "known": True, "believed_feasible": True,
                        "horizon_hours": horizon} for option in actual_options if option["feasible"]]
    protections = {exposure: {"means": "configured_protective_affordance", "coverage": _ratio(efficiency), "available": efficiency > 0,
        "limitations": ["route_specific", "does_not_stop_uncovered_routes"], "remaining_hours": None}
        for exposure, efficiency in sorted(x["protection"].items())}
    light = max(0, int(env["light"])) * (SCALE - x["protection"]["light"]) // SCALE
    noise = max(0, int(env["noise"])) * (SCALE - x["protection"]["noise"]) // SCALE
    accessibility = {"vision": {"signal": light, "limitations": ["lighting", "neural_capacity"], "aid": protections["light"],
                                "intelligibility": _ratio(min(SCALE, light * funcs["brain"] // max(1, _param(world, "light_reference"))))},
                     "hearing": {"signal": noise, "limitations": ["ambient_noise", "neural_capacity"], "aid": protections["noise"],
                                 "intelligibility": _ratio(funcs["brain"] * max(0, SCALE - noise) // SCALE)}}
    emission = {channel: emission_capacity(world, p, channel) for channel in sorted(x["channels"])}
    memory = deepcopy(p["memory"]) + deepcopy(x["episodes"])
    norms = {norm: {**deepcopy(rec), "strength": _ratio(rec["strength"])} for norm, rec in sorted(x["norms"].items())}
    grief = {obj: {**deepcopy(rec), "integration": _ratio(rec["integration"])} for obj, rec in sorted(x["grief"].items())}
    exposures = x["exposure"]
    habits = m["habits"]
    if not isinstance(habits, dict):
        raise TypeError("mind.habits must be an action-indexed mapping")
    effective_skills = {skill: _ratio(skill_effective(world, p, skill)) for skill in SKILLS}
    learning = {skill: _ratio(int(p["traits"]["learning"]) * (SCALE - _skill(p, skill)) * modifiers["learning"], SCALE ** 3) for skill in SKILLS}
    forgetting = {skill: _ratio(int(p["traits"]["forgetting"]) * _skill(p, skill), SCALE ** 2) for skill in SKILLS}
    active = {need: rec["state"] for need, rec in regimes.items()}
    def weight(criterion: str) -> int:
        return int(p["traits"]["weights"][criterion])
    raw = {
        "absorption_toxique[agent]": deepcopy(x["toxin_absorbed_last"]),
        "accessibilite_signal[modalite]": accessibility,
        "actions_connues": known,
        "actions_physiquement_faisables": sorted(feasible),
        "actions_ratees[contexte,action]": _count_observed(p, False),
        "actions_reussies[contexte,action]": _count_observed(p, True),
        "actualisation_percue[delai,beneficiaire]": discounts,
        "alias_reconnus[observateur]": aliases,
        "appartenances": _records(s["memberships"], "membership"),
        "attachement[objet]": attachments,
        "attention_disponible": _ratio(attention),
        "aversion[objet]": aversions,
        "aversion_incertitude": _ratio(int(p["traits"]["risk_aversion"])),
        "besoin_actif[besoin]": active,
        "capacite_emission[canal]": emission,
        "capacite_fonctionnelle[organe]": _ratios(funcs),
        "capacite_reproductive": _reproduction(world, p),
        "capacite_transport[ressource]": carried_by_resource,
        "charge_pathogene[agent_variant]": {PATHOGEN: int(b["pathogen"])},
        "charge_portee": _ratio(cargo, 1000),
        "charge_stress": _ratio(int(m["stress"])),
        "charge_toxique[agent]": {TOXIN: int(b["toxin"])},
        "clairance_pathogene[agent_variant]": {PATHOGEN: int(p["flows"]["pathogen_clearance"])},
        "colere": _ratio(int(m["anger"])),
        "competence_effective[competence]": effective_skills,
        "compteur_contre_factuels_valides": int(p["counters"]["counterfactuals"]),
        "compteur_evaluations_decision": int(p["counters"]["decisions"]),
        "confiance[personne,domaine]": trust,
        "consentement[partenaire,acte]": deepcopy(x["consent"]),
        "contacts_informationnels": {"nodes": sorted({uid, *(edge["target"] for edge in info_edges)}), "edges": info_edges},
        "contacts_physiques": {"nodes": [uid] + contacts, "edges": physical_edges},
        "cout_changement_intention": int(world.parameters["decision"]["switch_cost"]) + x["revision_inertia"] // 20,
        "creances_detenues": _financial_contracts(world, uid, "creditor"),
        "croyance[proposition]": beliefs,
        "culpabilite": _ratio(int(m["guilt"])),
        "curiosite": _ratio(int(m["curiosity"])),
        "date_naissance_historique": x["birth_tick"],
        "debit_depenses[devise]": {"village_token": int(p["flows"]["expense"])},
        "debit_gains[devise]": {"village_token": int(p["flows"]["income"])},
        "debit_messages[canal]": {"speech": sum(1 for signal in x["observations"] if signal.get("channel") == "speech" and signal["received_tick"] == world.tick - 1),
                                   "radio": sum(1 for signal in x["observations"] if signal.get("channel") == "radio" and signal["received_tick"] == world.tick - 1),
                                   "addressed_courier": int(p["flows"]["messages"])},
        "derniere_information[objet]": latest,
        "dettes_contractees": _financial_contracts(world, uid, "debtor"),
        "deuil_en_cours[objet]": grief,
        "developpement_effectif[fonction]": _ratios(x["development"]),
        "douleur": _ratio(int(m["pain"])),
        "droits_acces[objet]": rights_by_object,
        "duree_confirmation[transition]": confirm,
        "duree_dans_regime[besoin]": duration,
        "engagements_calendaires": deepcopy(x["calendar"]),
        "ennui": _ratio(int(m["boredom"])),
        "etat_conscience": x["consciousness"],
        "etat_gestation": deepcopy(x["gestation"]),
        "excretion[ressource]": {"water": _ratio(int(p["flows"]["excretion_water_ml"]), 1000)},
        "exposition_infectieuse_cumulee[agent]": deepcopy(exposures["infection"]),
        "exposition_radiative_cumulee": exposures["radiation"],
        "exposition_toxique_cumulee[agent]": deepcopy(exposures["toxin"]),
        "fatigue": _ratio(int(b["fatigue"])),
        "force_habitude[contexte,action]": {"village|" + action: _ratio(int(value)) for action, value in sorted(habits.items())},
        "genotype_initial[marqueur]": deepcopy(x["genotype"]),
        "honte": _ratio(int(m["shame"])),
        "horizon_projection": horizon,
        "identifiant_personne": uid,
        "identites_attribuees[observateur]": attribution,
        "identites_declarees": _records(s["identities"], "declared_identity"),
        "illuminance_recue": light,
        "inertie_revision": _ratio(x["revision_inertia"]),
        "ingestion[ressource]": {"water": _ratio(int(p["flows"]["ingestion_water_ml"]), 1000), "food": _ratio(int(p["flows"]["ingestion_food_kj"]), _param(world, "food_energy_kj_per_kg"))},
        "instant_entree_regime[besoin]": since,
        "integrite_organe[organe]": {organ: _ratio(_integrity(p) * (SCALE - x["organ_damage"][organ]), SCALE ** 2) for organ in ORGANS},
        "intensite_sonore_recue": noise,
        "intention_engagee": {"action": a["current"], "objective": a.get("target"), "reserved_until": a["busy_until"], "revision_conditions": ["action_completed", "emergency", "explicit_player_order"]},
        "itineraire_engage": deepcopy(x["route"]),
        "joie": _ratio(int(m["joy"])),
        "latence_message[canal]": {channel: conf["latency_hours"] for channel, conf in sorted(x["channels"].items())},
        "legitimite_procedure[institution]": {inst: _ratio(rec["procedure"]) for inst, rec in sorted(x["legitimacy"].items())},
        "legitimite_resultat[institution]": {inst: _ratio(rec["result"]) for inst, rec in sorted(x["legitimacy"].items())},
        "liens_dependance": {"nodes": [uid] + sorted(relations), "edges": [{"carer": uid, "dependent": other, "function": "care", "deadline": None} for other, rel in sorted(relations.items()) if rel["dependent"]]},
        "mandats": _records(s["mandates"], "mandate"),
        "masse_tissus[tissu]": {**{tissue: _ratio(mass, 1000) for tissue, mass in sorted(x["tissue_mass_g"].items())},
                                "available_energy_reserve": _ratio(int(b["energy_kj"]), _param(world, "substrate_energy_kj_per_kg")),
                                "distributed_body_water": _ratio(int(b["water_ml"]) * _param(world, "water_density_g_per_ml"), 1000)},
        "memoire_episodique": memory,
        "memoire_immunitaire[cible]": {pathogen: {**deepcopy(rec), "response": _ratio(rec["response"])} for pathogen, rec in x["immune_memory"].items()},
        "menaces_recues": threats,
        "milieu_respire": "atmosphere:" + str(p["position"]),
        "mobilite_effective": {"movements": ["walk"] if modifiers["mobility"] else [], "capacity": _ratio(modifiers["mobility"]), "aids": [], "limitations": deepcopy(x["restrictions"])},
        "modele_consequences[action]": consequence,
        "nom_civil": x["credentials"]["civil_name"],
        "normes_interiorisees[norme]": norms,
        "objets_en_garde": custody,
        "obligations": obligations,
        "observations_disponibles": observed,
        "part_temps_apprentissage": share["learn"],
        "part_temps_contact[relation]": contact_shares,
        "part_temps_repos": share["rest"],
        "part_temps_soin_donne": share["care"],
        "part_temps_soin_recu": _ratio(_union_duration(x["received_care_intervals"], world.tick - time_window, world.tick), time_window),
        "part_temps_travail": share["work"],
        "peur": _ratio(int(m["fear"])),
        "plans_percus_faisables": perceived_plans,
        "plasticite_attachement[objet]": {obj: _ratio(attachment_plasticity(world, p)) for obj in attachments},
        "plasticite_confiance[relation]": {other: _ratio(int(p["traits"]["trust_plasticity"]), SCALE) for other in sorted(relations)},
        "poids_attachement": weight("attachment"),
        "poids_autonomie": weight("autonomy"),
        "poids_confort": weight("comfort"),
        "poids_curiosite": weight("curiosity"),
        "poids_devoir": weight("duty"),
        "poids_equite": weight("equity"),
        "poids_identite": weight("identity"),
        "poids_reciprocite": weight("reciprocity"),
        "poids_statut": weight("status"),
        "poids_survie": weight("survival"),
        "position": {"reference_frame": "village_location_graph", "node": p["position"], "physical_tick": world.tick},
        "preference_activite[acte]": _ratios(x["preferences"]),
        "preference_sensorielle[modalite]": _ratios(x["sensory_preferences"]),
        "pression_locale": int(env["pressure_pa"]),
        "preuves_disponibles": _records(s["evidence"], "evidence") + [obs for obs in observed if obs["precision"] > 0],
        "production_pathogene[agent_variant]": {PATHOGEN: int(p["flows"]["pathogen_growth"])},
        "projets_personnels": deepcopy(x["projects"]),
        "promesses_rompues[relation,contexte]": {other + "|cooperation": int(rel["promises_broken"]) for other, rel in sorted(relations.items())},
        "promesses_tenues[relation,contexte]": {other + "|cooperation": int(rel["promises_kept"]) for other, rel in sorted(relations.items())},
        "protections_effectives[exposition]": protections,
        "provenance_croyance[proposition]": provenance,
        "puissance_effort": _ratio(int(world.parameters["effort"].get(a["current"], 0)) * world.parameters["body"]["effort_kj_per_hour"], SCALE),
        "puissance_metabolique": int(p["flows"]["metabolism_kj"]),
        "reactivite_stress": _ratio(int(p["traits"]["reactivity"])),
        "refractarite_restante[transition]": refractory,
        "regime_besoin[besoin]": regimes,
        "repertoire_gestes[competence]": deepcopy(x["procedures"]),
        "reputation[observateur,domaine]": reputations,
        "reservations[objet]": {"all_declared_objects": reservations},
        "reserve_eau_corporelle": _ratio(int(b["water_ml"]), 1000),
        "reserve_energie_metabolique": int(b["energy_kj"]),
        "reserve_micronutriments[nutriment]": {"representative_micronutrient": _ratio(int(b["micronutrients"]), SCALE)},
        "reserve_oxygene_disponible": _ratio(int(b["oxygen"])),
        "reserve_substrats[nutriment]": {"representative_energy_substrate": _ratio(int(b["energy_kj"]), _param(world, "substrate_energy_kj_per_kg"))},
        "restrictions_mouvement": deepcopy(x["restrictions"]),
        "satisfaction_activite[acte]": _ratios(x["satisfaction"]),
        "secrets_connus[proposition]": {str(obs["proposition"]): {"source": obs["source"], "received_tick": obs["received_tick"], "disclosure_scope": "private"} for obs in observed if obs.get("secret")},
        "sensibilite_iniquite": _ratio(x["inequity_sensitivity"]),
        "sentiment_autonomie": _ratio(int(m["autonomy"])),
        "sentiment_securite": _ratio(int(m["safety"])),
        "seuil_besoin_entree[besoin]": entry,
        "seuil_besoin_sortie[besoin]": exit_,
        "seuil_confiance_action[acte]": {"socialize": {"resume_reliability": _ratio(_param(world, "trust_action_threshold")), "context": "cooperation_village", "hysteresis": True, "other_conditions": ["capacity", "available_time"]},
                                            "care": {"minimum_reliability": None, "exception": "care_despite_distrust_allowed", "other_conditions": ["capacity", "no_explicit_refusal"]}},
        "seuil_danger_entree[fonction]": {organ: _ratio(_param(world, "danger_entry")) for organ in ORGANS},
        "seuil_danger_sortie[fonction]": {organ: _ratio(_param(world, "danger_exit")) for organ in ORGANS},
        "seuil_refus[acte]": {"medical_treatment": {"core_noninvasive_assistance": True, "active_explicit_refusal_blocks": True, "absence_is_not_invasive_consent": True, "revocable": True},
                              "reproduction": {"mutual_explicit_agreement_required": True, "revocable": True}},
        "seuil_rupture_relation[relation]": {other: {"trust_below": _ratio(_param(world, "relationship_break_threshold")), "scope": "cooperation", "remaining_attachment": _ratio(int(rel["attachment"]))} for other, rel in sorted(relations.items())},
        "solde_compte[devise]": {"village_token": int(world.accounts[uid])},
        "sommeil_manquant": _ratio(int(b["sleep_debt"]), sleep_conversion),
        "statut_juridique": {"jurisdiction": INSTITUTION, "status": deepcopy(s["legal_status"]), "credentials": deepcopy(x["credentials"]), "restrictions": deepcopy(x["restrictions"])},
        "stock_personnel[ressource]": {"water": _ratio(int(inventory["water_ml"]), 1000), "food": int(inventory["food_kj"]), "medicine": int(inventory["medicine_doses"])},
        "temperature_centrale": _ratio(int(b["temperature_mc"]) + 273150, 1000),
        "temperature_locale": _ratio(int(env["temperature_mc"]) + 273150, 1000),
        "temps_deliberation": deliberation_hours(world, p),
        "temps_disponible": _ratio(free),
        "variantes_somatiques[tissu,marqueur]": deepcopy(x["somatic_variants"]),
        "vitesse_apprentissage[competence]": learning,
        "vitesse_oubli[competence]": forgetting,
    }
    return {"individu." + key: value for key, value in sorted(raw.items())}


def _binding_groups() -> dict[str, dict]:
    result: dict[str, dict] = {}
    def add(names: str, paths: list[str], consumers: list[str], actions: list[str], form: str, unit: str = "typed catalogue domain", caveat: str = "") -> None:
        for name in names.split(";"):
            if name in result:
                raise AssertionError("duplicate binding " + name)
            result[name] = {"runtime_paths": paths, "consumers": consumers, "player_actions": actions,
                            "form": form, "unit": unit, "approximation": caveat or "Explicit approximate game relation; not an empirical law."}
    add("reserve_eau_corporelle;reserve_energie_metabolique;reserve_substrats[nutriment];reserve_micronutriments[nutriment];reserve_oxygene_disponible;temperature_centrale;ingestion[ressource];excretion[ressource];puissance_effort;puissance_metabolique",
        ["persons.{person}.body", "persons.{person}.flows", "parameters.body", "parameters.effort"],
        ["GameWorld._physiology", "GameWorld._need_severity", "GameWorld.decision_options"],
        ["deliver_water", "deliver_food", "assign", "care", "extension.environment"], "stock_balance_and_unit_projection",
        "water kg; energy kJ; temperature K; oxygen and micronutrient availability game index",
        "One representative chemical substrate derived from energy, one micronutrient availability index, oxygen availability index. No claim to resolve biochemical substances or moles.")
    add("fatigue;sommeil_manquant;douleur;charge_stress;peur;colere;joie;sentiment_autonomie;sentiment_securite;reactivite_stress",
        ["persons.{person}.body", "persons.{person}.mind", "persons.{person}.traits.reactivity"],
        ["GameWorld._physiology", "GameWorld.decision_options", "physics_modifiers", "decision_inputs"],
        ["assign", "inform", "care", "deliver_water", "extension.restrict"], "bounded_relaxation",
        "affect [0,1]; sleep debt hours-equivalent",
        "Sleep debt index is divided by the actual hourly debt-gain coefficient. It is an equivalent deficit, not a medical sleep quantity.")
    add("culpabilite;honte;curiosite;ennui;satisfaction_activite[acte];preference_activite[acte];preference_sensorielle[modalite]",
        ["persons.{person}.mind", "persons.{person}.extension.norms", "persons.{person}.extension.preferences", "persons.{person}.extension.satisfaction", "persons.{person}.extension.sensory_preferences"],
        ["advance_links", "decision_inputs"], ["assign", "extension.norm", "extension.project", "extension.environment"],
        "signed_or_unsigned_bounded_relaxation", "affects [0,1]; preferences and satisfaction [-1,1]")
    add("capacite_fonctionnelle[organe];integrite_organe[organe];developpement_effectif[fonction];variantes_somatiques[tissu,marqueur];capacite_reproductive;etat_gestation",
        ["persons.{person}.body.integrity", "persons.{person}.extension.organ_damage", "persons.{person}.extension.development", "persons.{person}.extension.somatic_variants", "persons.{person}.extension.gestation"],
        ["_organ_functions", "physics_modifiers", "GameWorld._physiology", "apply_link_action", "advance_links"],
        ["care", "deliver_food", "extension.environment", "extension.protection", "extension.consent", "extension.conception"],
        "bottleneck_capacity_and_temporal_state_machine", "organs normalized; gestation hours; somatic damage game index",
        "Five functional organ groups; two somatic damage compartments; three fictional capacity markers. Gestation ends at a birth boundary requiring demographic allocation, not an already implemented new child.")
    add("charge_pathogene[agent_variant];production_pathogene[agent_variant];clairance_pathogene[agent_variant];memoire_immunitaire[cible];exposition_infectieuse_cumulee[agent]",
        ["persons.{person}.body.pathogen", "persons.{person}.flows", "persons.{person}.extension.immune_memory", "persons.{person}.extension.exposure.infection"],
        ["GameWorld._physiology", "advance_links", "_organ_functions"],
        ["care", "move", "extension.protection", "extension.environment"], "dose_contact_growth_clearance",
        "one named respiratory_demo:v1, index quantities and hourly index fluxes", "One illustrative pathogen; no measured infectivity, strains, or biological-unit calibration.")
    add("charge_toxique[agent];absorption_toxique[agent];exposition_toxique_cumulee[agent];exposition_radiative_cumulee",
        ["persons.{person}.body.toxin", "persons.{person}.extension.exposure", "persons.{person}.extension.toxin_absorbed_last", "environment.toxin_level", "environment.radiation_rate"],
        ["advance_links", "_organ_functions"], ["extension.environment", "extension.protection", "move"],
        "exposure_stock_balance", "irritant_demo and radiation dose indices; no SI dose calibration")
    add("regime_besoin[besoin];besoin_actif[besoin];seuil_besoin_entree[besoin];seuil_besoin_sortie[besoin];instant_entree_regime[besoin];duree_dans_regime[besoin];duree_confirmation[transition];refractarite_restante[transition]",
        ["persons.{person}.needs", "parameters.needs"], ["GameWorld._update_needs", "GameWorld._need_severity", "GameWorld.decision_options"],
        ["deliver_water", "deliver_food", "assign", "care"], "hysteresis_with_confirmation_and_refractory",
        "water kg; energy kJ; rest hours-equivalent; transition durations hours", "Projections read the exact thresholds the core consumes; no second threshold authority.")
    add("seuil_danger_entree[fonction];seuil_danger_sortie[fonction]", ["parameters.links.danger_entry", "parameters.links.danger_exit", "persons.{person}.body", "persons.{person}.extension.function_regimes"],
        ["_reproduction", "advance_links", "physics_modifiers"], ["care", "extension.environment"], "hysteretic_functional_guard", "normalized functional index",
        "Independent named functional regimes retain entry/exit hysteresis. Locomotor danger blocks mobility and brain danger blocks perception; reproductive entry also limits conception.")
    add("position;itineraire_engage;mobilite_effective;capacite_transport[ressource];charge_portee;objets_en_garde;stock_personnel[ressource];reservations[objet];restrictions_mouvement",
        ["persons.{person}.position", "persons.{person}.inventory", "persons.{person}.extension.route", "persons.{person}.extension.restrictions", "persons.{person}.social.reservations", "objects", "environment.water_channel"],
        ["physics_modifiers", "GameWorld._start_action", "GameWorld._allocate_water", "GameWorld._process_pending", "GameWorld._raw_totals"],
        ["move", "deliver_water", "transfer", "break_channel", "repair_channel", "extension.restrict"],
        "resource_graph_custody_and_delayed_transport", "locations on declared village graph; carried mass kg; rates kg or kJ/hour",
        "Coarse location graph, no geometric coordinates. Legal custody is separate from carried mass. Material movement is represented by queued packets.")
    add("temperature_locale;pression_locale;milieu_respire;illuminance_recue;intensite_sonore_recue;protections_effectives[exposition];accessibilite_signal[modalite]",
        ["environment", "persons.{person}.position", "persons.{person}.extension.protection"],
        ["physics_modifiers", "GameWorld._physiology", "decision_inputs", "advance_links"],
        ["move", "extension.environment", "extension.protection"], "environment_port_and_route_specific_attenuation",
        "temperature K; pressure Pa; light/noise game signal indices", "Light and noise are game indices, not calibrated lux or W/m². Exposure, sensory access, and preferences remain distinct quantities.")
    add("etat_conscience;attention_disponible;temps_disponible;engagements_calendaires;temps_deliberation;horizon_projection;actualisation_percue[delai,beneficiaire]",
        ["persons.{person}.extension.consciousness", "persons.{person}.extension.calendar", "persons.{person}.body", "persons.{person}.mind", "persons.{person}.extension.projects"],
        ["physics_modifiers", "decision_inputs", "deliberation_hours", "consequence_discount", "GameWorld._start_action", "GameWorld.decision_options"], ["assign", "extension.reserve_time", "extension.project", "care"],
        "interval_union_and_limited_attention", "hours; future weighting [0,1]",
        "Calendar constraints affect availability; limited attention determines a capped whole-hour deliberation delay. Horizon and beneficiary weighting discount perceived consequences; the core retains a distinct physical pending action.")
    add("part_temps_apprentissage;part_temps_contact[relation];part_temps_repos;part_temps_soin_donne;part_temps_soin_recu;part_temps_travail",
        ["persons.{person}.extension.activity_window", "persons.{person}.activity.time_spent", "persons.{person}.flows.care_received"],
        ["GameWorld._physiology", "GameWorld._finish_action", "advance_links"], ["assign", "care", "move"],
        "time_window_projection", "fraction of last min(tick,24) hours",
        "Statistics project executed activity; they are not a second time allocation authority. Received-care time is the union of observed care intervals, avoiding overlap double counting.")
    add("competence_effective[competence];vitesse_apprentissage[competence];vitesse_oubli[competence];repertoire_gestes[competence];actions_connues;actions_reussies[contexte,action];actions_ratees[contexte,action];force_habitude[contexte,action]",
        ["persons.{person}.mind.skill", "persons.{person}.mind.habits", "persons.{person}.traits.learning", "persons.{person}.traits.forgetting", "persons.{person}.extension.skill_offsets", "persons.{person}.extension.procedures", "persons.{person}.memory"],
        ["skill_effective", "GameWorld._finish_action", "GameWorld.decision_options", "advance_links"], ["assign", "extension.inform", "extension.project"],
        "learning_with_saturation_forgetting_and_event_counts", "skill [0,1]; rates hour^-1; counts nonnegative",
        "Four skill dimensions share general skill plus separately practiced offsets. Procedure prerequisites require practice time before full effective skill. Graph topology is a small explicit repertoire, not generated arbitrary programs.")
    add("actions_physiquement_faisables;plans_percus_faisables;modele_consequences[action];intention_engagee;cout_changement_intention;aversion_incertitude",
        ["persons.{person}.activity", "persons.{person}.inventory", "persons.{person}.mind.beliefs", "persons.{person}.traits.risk_aversion", "persons.{person}.extension.revision_inertia"],
        ["GameWorld.decision_options", "GameWorld._choose", "GameWorld._start_action", "decision_inputs"],
        ["assign", "inform", "move", "extension.inform", "extension.reserve_time"], "limited_information_multicourse_choice",
        "typed plans; scores internal utility; probability tables subjective",
        "Physical feasibility and perceived opportunity are distinct. The projection preserves the small action repertoire; a general planner is not implemented.")
    add("poids_survie;poids_confort;poids_attachement;poids_autonomie;poids_curiosite;poids_devoir;poids_equite;poids_identite;poids_reciprocite;poids_statut",
        ["persons.{person}.traits.weights"], ["GameWorld.decision_options"], ["assign", "care", "inform", "deliver_water"],
        "persistent_nonnegative_multicourse_weights", "nonnegative game importance; normalized by core at use",
        "Persistent dispositions are initialized once. Context changes consequences and active survival importance. Personality learning over years is not implemented; scenario editing can change a disposition.")
    add("attachement[objet];aversion[objet];confiance[personne,domaine];plasticite_attachement[objet];plasticite_confiance[relation];promesses_rompues[relation,contexte];promesses_tenues[relation,contexte];liens_dependance;reputation[observateur,domaine]",
        ["persons.{person}.relations", "persons.{person}.traits", "persons.{person}.extension.object_attachment", "persons.{person}.extension.object_aversion", "contracts"],
        ["GameWorld._best_target", "GameWorld._finish_action", "GameWorld._contracts_and_succession", "decision_inputs", "advance_links"],
        ["promise", "transfer", "care", "assign", "extension.support", "extension.inform"],
        "object_specific_relationship_and_observed_commitment_updates", "strengths [0,1]; reliability two-hypothesis distribution; counts integer",
        "Person attachments and place/group attachments keep distinct object identities. Cooperation is the one instantiated trust/reputation domain.")
    add("deuil_en_cours[objet]", ["persons.{person}.extension.grief", "persons.{person}.extension.observations", "persons.{person}.relations", "persons.{other}.alive"],
        ["decision_inputs", "advance_links"], ["care", "move", "extension.inform", "assign"], "object_loss_memory_and_integration",
        "loss object, time, integration [0,1]", "A remote death is unknown until a loss signal is received; co-located deaths can be directly observed. No global death oracle for grief.")
    add("consentement[partenaire,acte];seuil_refus[acte]", ["persons.{person}.extension.consent", "persons.{person}.body", "persons.{person}.extension.gestation"],
        ["GameWorld._best_target", "GameWorld._finish_action", "_consent_valid", "apply_link_action"],
        ["extension.consent", "extension.conception", "care"], "scoped_revocable_temporal_guard", "partner/act-indexed permission records",
        "An explicit active refusal blocks medical care. Absence of a record permits the core's non-invasive assistance but not conception. Reproduction requires mutual explicit consent.")
    add("seuil_confiance_action[acte];seuil_rupture_relation[relation]", ["persons.{person}.relations", "parameters.links.trust_action_threshold", "parameters.links.relationship_break_threshold", "persons.{person}.extension.relation_states"],
        ["relation_permits", "advance_links", "GameWorld._best_target"], ["promise", "transfer", "assign"], "cooperation_scope_hysteresis", "contextual records",
        "Trust below breakup threshold suspends voluntary social cooperation; a larger resumption threshold avoids chatter. Attachment persists and care despite distrust remains possible.")
    add("contacts_physiques;contacts_informationnels;capacite_emission[canal];latence_message[canal];debit_messages[canal]",
        ["persons.{person}.position", "persons.{person}.extension.channels", "persons.{person}.flows.messages", "persons.{person}.extension.pending_signals"],
        ["GameWorld._physiology", "apply_link_action", "advance_links", "emission_capacity", "reserve_message_slot"], ["move", "inform", "extension.channel", "extension.inform"],
        "directed_channel_graph_with_delayed_delivery", "hours; messages/hour",
        "Speech requires local presence at delivery; radio requires enabled endpoints. Extension messages consume per-hour sender capacity. The core's inform action is a separate addressed-courier port with an explicit transport delay.")
    add("croyance[proposition];provenance_croyance[proposition];observations_disponibles;derniere_information[objet];menaces_recues;memoire_episodique;preuves_disponibles;secrets_connus[proposition];inertie_revision",
        ["persons.{person}.mind.beliefs", "persons.{person}.mind.belief_provenance", "persons.{person}.memory", "persons.{person}.extension.observations", "persons.{person}.extension.provenance", "persons.{person}.extension.revision_inertia"],
        ["advance_links", "decision_inputs", "message_permitted", "GameWorld.decision_options", "GameWorld._process_pending"],
        ["inform", "extension.inform", "extension.channel", "assign"], "reliability_weighted_belief_revision_and_event_provenance",
        "binary hypotheses plus typed observation/provenance records", "Truth and belief are separate. A private received proposition is withheld from third parties unless the journalled action explicitly elects disclosure, allowing betrayal. No complete epistemic logic is claimed.")
    add("projets_personnels;normes_interiorisees[norme];sensibilite_iniquite;legitimite_procedure[institution];legitimite_resultat[institution]",
        ["persons.{person}.extension.projects", "persons.{person}.extension.norms", "persons.{person}.extension.inequity_sensitivity", "persons.{person}.extension.legitimacy", "accounts"],
        ["decision_inputs", "advance_links"], ["extension.project", "extension.norm", "extension.restrict", "transfer", "set_policy"],
        "commitment_progress_and_institution_specific_judgment", "one council; bounded judgment indices",
        "Procedure judgment responds to enforced restriction; outcome judgment responds to received material benefit. Neither is asserted as a universal sociological law.")
    add("solde_compte[devise];debit_gains[devise];debit_depenses[devise];creances_detenues;dettes_contractees",
        ["accounts", "contracts", "persons.{person}.flows.income", "persons.{person}.flows.expense"],
        ["GameWorld._payment", "GameWorld._allocate_water", "GameWorld._process_pending", "GameWorld.decision_options", "GameWorld.conservation_report"],
        ["transfer", "lend", "repay", "assign", "set_policy"], "double_entry_money_and_contract_projection",
        "one village_token; hourly flows; contract IDs", "A single token currency and principal-only debt ledger; no interest-rate economy or legal enforcement hierarchy.")
    add("statut_juridique;droits_acces[objet];obligations;mandats;appartenances;identites_declarees",
        ["persons.{person}.social", "persons.{person}.extension.credentials", "persons.{person}.extension.restrictions", "environment.institution"],
        ["GameWorld.decision_options", "GameWorld._contracts_and_succession", "decision_inputs"],
        ["promise", "extension.identity", "extension.restrict", "set_policy", "care"], "typed_rights_and_delegation_projection",
        "jurisdiction, group, scope and identity records", "Rights, promises and delegated office are operative; a general legal reasoner and identity-dependent institutions are not implemented.")
    add("identites_attribuees[observateur];alias_reconnus[observateur]", ["persons.{observer}.extension.identity_attributions"],
        ["advance_links", "recognition_reliability"], ["extension.identity", "move", "extension.inform"], "observer_local_identity_attribution",
        "observer-indexed recognition records", "Local observations update recognized civil identities. Agreement or discordance with a message's claimed identity alters credibility; unknown senders retain uncertainty. No accusation system is implemented.")
    add("nom_civil", ["persons.{person}.extension.credentials.civil_name"],
        ["recognition_reliability", "advance_links"], ["extension.identity"], "civil_identity_recognition", "string",
        "Civil registry name is distinct from p.name display text. Renaming display alone is mechanically inert. Changing a civil identity through a logged action changes claims and observer recognition without changing stable UID or random streams.")
    add("masse_tissus[tissu]", ["persons.{person}.extension.tissue_mass_g", "persons.{person}.body.energy_kj", "persons.{person}.body.water_ml"],
        ["_body_mass_g", "physics_modifiers", "GameWorld._physiology"], ["deliver_food", "deliver_water", "assign"],
        "structural_partition_plus_authoritative_stock_views", "kg",
        "Fixed dry structural partition plus energy-reserve mass and distributed body water, projected from the same existing energy/water stocks. The reserve conversion is a design parameter. Total mass affects locomotion and metabolic capacity. No second spendable stock and no detailed tissue growth model.")
    add("identifiant_personne;date_naissance_historique;genotype_initial[marqueur]",
        ["persons.{person}.uid", "persons.{person}.extension.birth_tick", "persons.{person}.extension.genotype"],
        ["advance_links", "_reproduction", "GameWorld._hash_int", "world identity and contract references"], [],
        "immutable_historical_data", "stable ID; physical birth hour; three fictional archived markers",
        "Not mutable player targets. Birth date and fictional genotype affect development, whose realized trajectory is mutable. Identity is a key, not a gameplay intensity.")
    add("compteur_evaluations_decision;compteur_contre_factuels_valides",
        ["persons.{person}.counters"], ["instrumentation only"], [], "audit_counter", "nonnegative integer",
        "Counters observe execution; they do not influence choices. Counterfactual count is meaningful only when an audit explicitly records a validated test.")
    return result


def build_links() -> list[dict]:
    """Return 158 honest bindings, not 158 claimed causal validations."""
    root = Path(__file__).resolve().parents[1]
    catalogue = json.loads((root / "data/catalogue/individual_compilation.json").read_text())
    groups = _binding_groups()
    tree = ast.parse(inspect.getsource(project_all))
    raw_dict = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "raw" for t in n.targets))
    expressions = {k.value: ast.unparse(v) for k, v in zip(raw_dict.keys, raw_dict.values)}
    expected = {item["id"].removeprefix("individu.") for item in catalogue["items"]}
    if set(groups) != expected or set(expressions) != expected:
        raise AssertionError({"missing_groups": sorted(expected - set(groups)), "extra_groups": sorted(set(groups) - expected),
                              "missing_expressions": sorted(expected - set(expressions))})
    records = []
    for item in catalogue["items"]:
        name = item["id"].removeprefix("individu.")
        binding = groups[name]
        if item["authority"] == "instrument":
            status, kind = "AUDIT_ONLY", "instrument"
        elif item["authority"] == "parametre":
            status, kind = "IMMUTABLE_HISTORY_EXEMPT_FROM_MUTATION_TEST", "archive"
        else:
            status, kind = "EXECUTED_BINDING_INCIDENCE_NOT_INDIVIDUALLY_PROVEN", "canonical_state" if item["authority"] == "canonique" else "view"
        records.append({"id": item["id"], "domain": item["domain"], "source_domain": item["domain"],
            "game_domain": {"indexing_preserved": "[" in name, "unit_and_scope": binding["unit"], "representation_note": binding["approximation"]},
            "layer": item["layer"], "authority": item["authority"],
            "binding_kind": kind, "status": status, "parents_catalogue": item["source_parent_ids"],
            "declared_parents_are_all_implemented": False, "projection_expression": expressions[name], **deepcopy(binding),
            "temporal_stages": ["journalled player action or prior physical state", "finite-time action/contact/flow", "state update after interval", "next perception and decision"],
            "incidence": {"structural_route_declared": bool(binding["player_actions"]), "counterfactual_witness": "see executed campaign, not inferred from this registry"},
            "parameter_status": "GAME_DESIGN_NOT_EMPIRICAL_ESTIMATE"})
    return records


def export_registry(path: str | Path | None = None) -> dict:
    records = build_links()
    manifest = {"version": "individual-game-links/1", "item_count": len(records),
        "status": "EXECUTED_PROJECTIONS_WITH_EXPLICIT_PARTIAL_CLOSURES", "numeric_encoding": "fixed point mutable state /1000; exact rational projection strings",
        "scope": "small individual village game; not a world of eight billion directly simulated persons",
        "time_unit": "hour", "parameters": {"status": "EXPLICIT_REVERSIBLE_GAME_DESIGN", "values": DESIGN},
        "instances": {"organs": list(ORGANS), "skills": list(SKILLS), "pathogens": [PATHOGEN], "toxins": [TOXIN],
                      "institutions": [INSTITUTION], "needs": list(NEEDS), "currency": ["village_token"]},
        "immutable_exceptions": [r["id"] for r in records if r["binding_kind"] == "archive"],
        "audit_exceptions": [r["id"] for r in records if r["binding_kind"] == "instrument"],
        "extension_action_registry": [
            {"kind": "extension.protection", "required": ["actor", "exposure", "value"], "role": "scenario equipment affordance", "effect": "route-specific exposure attenuation"},
            {"kind": "extension.consent", "required": ["actor", "target", "act", "agreed"], "role": "person decision", "effect": "scoped revocable permission"},
            {"kind": "extension.norm", "required": ["actor", "norm", "value"], "role": "controlled preference intervention", "effect": "specific norm strength and subsequent decisions"},
            {"kind": "extension.project", "required": ["actor", "activity"], "role": "person decision", "effect": "goal, progress and activity preference"},
            {"kind": "extension.reserve_time", "required": ["actor", "end"], "role": "calendar commitment", "effect": "attention and time availability"},
            {"kind": "extension.restrict", "required": ["actor", "end"], "role": "scenario enforcement intervention", "effect": "effective movement constraint and legitimacy"},
            {"kind": "extension.channel", "required": ["actor", "channel", "enabled"], "role": "channel equipment intervention", "effect": "transmission graph edge state"},
            {"kind": "extension.inform", "required": ["actor", "target", "proposition", "value"], "role": "person message", "effect": "delayed bandwidth-limited signal; optional explicit disclosure"},
            {"kind": "extension.identity", "required": ["actor", "name"], "role": "civil identity claim and registration", "effect": "credentials and delayed observer recognition; display text alone is inert"},
            {"kind": "extension.conception", "required": ["actor", "target"], "role": "mutually consented interaction", "effect": "gestation conditional on contact and capability"},
            {"kind": "extension.support", "required": ["actor", "value"], "role": "controlled attachment intervention", "effect": "attachment to a specified person or object"},
            {"kind": "extension.environment", "required": ["actor", "key", "value"], "role": "scenario environmental intervention", "effect": "specific named local/global environment port"},
            {"kind": "extension.teach", "required": ["actor", "target", "activity"], "role": "person instruction", "effect": "positive-delay acquisition conditional on teacher knowledge and contact"},
        ],
        "items": records}
    if path is not None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    return manifest

