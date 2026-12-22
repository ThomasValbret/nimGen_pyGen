"""Passive P07 projections from an authorized household snapshot."""

from copy import deepcopy

from .social_life import SocialWorld
from .world_boundary import OBSERVATIONS


# P07 v2's player-facing event fields. The author trace also carries private
# causes, inferred intentions and facts about other members of the household.
_VISIBLE = {
    "social_intention": ("action",),
    "social_question_sent": (),
    "social_childcare_reserved": ("hours", "cost", "until"),
    "social_application_rejected": ("workplace",),
    "social_employment_started": ("workplace",),
    "social_departure": ("origin", "hour", "purpose"),
    "social_arrival": ("place",),
    "social_expected_return_missing": ("hour",),
    "social_care_missing": ("care_deficit_hours",),
    "social_agenda_activity": ("schema_uid", "reservation", "offer", "site", "kind", "care_schema_uid"),
}


def received_events(world: SocialWorld, actor: str) -> list[dict]:
    events = []
    for event in world.observer_events(actor):
        kind, facts = event["type"], event["facts"]
        if event["tick"] >= world.tick:
            continue
        if kind == "social_observation" and facts.get("proposition") == "declared_schedule":
            details = {"proposition": "declared_schedule", "source": facts["source"],
                       "work_end": facts["value"]["work_end"]}
        elif kind == "social_meal" and event["actor"] == actor:
            details = facts["consumed"]
        elif kind in _VISIBLE:
            details = {key: facts[key] for key in _VISIBLE[kind] if key in facts}
        else:
            continue
        events.append({key: event[key] for key in ("id", "type", "tick", "actor", "target")}
                      | {"details": details})
    return events


def household_projection(world: SocialWorld, actor: str) -> dict:
    """Project one person. Call through WorldActions.view for situated access."""
    person, profile = world.persons[actor], world.profile(actor)
    body, last = person["body"], person["flows"]
    notices = received_events(world, actor)
    care = next((notice for notice in reversed(notices)
                 if notice["type"] == "social_childcare_reserved" and notice["actor"] == actor), None)
    meal = next((notice["details"] for notice in reversed(notices)
                 if notice["type"] == "social_meal" and notice["tick"] == world.tick - 1), None)
    return deepcopy({
        "schema_uid": OBSERVATIONS,
        "actor": actor,
        "hour": world.tick,
        "alive": person["alive"],
        "position": person["position"],
        "activity": person["activity"]["current"],
        "balance_tokens": world.accounts[actor],
        "work": {"schedule": profile["work"], "attendance_hours": world.social["attendance_hours"][actor],
                 "missed_hours": world.social["missed_work_hours"][actor]},
        "housing": {"home": person["home"], "at_home": person["position"] == person["home"]},
        "meals": {"energy_kj": body["energy_kj"], "food_on_hand_kj": person["inventory"]["food_kj"],
                  "water_on_hand_ml": person["inventory"]["water_ml"], "last_hour_consumed": meal},
        "rest": {"fatigue": body["fatigue"], "sleep_debt": body["sleep_debt"]},
        "childcare": {"dependents": profile["children"], "last_own_booking_notice": care,
                      "own_deficit_hours": world.social["care_deficit"][actor]},
        "health": {"integrity": body["integrity"], "last_care_received": last["care_received"],
                   "clinical_service": None},
        "relationships": {"spouse": profile.get("spouse"), "separated": profile["separated"],
                          "parents": profile["parents"]},
        "leisure": {"status": "candidate", "dependency": "EXP-09A"},
        "notices": notices,
    })


def shared_agenda_projection(binding: dict, actor: str) -> dict:
    """Project bookings addressed to the actor from the authorized owner snapshot."""
    fields = ("occurrence", "offer", "kind", "site", "start", "end", "status", "cost")
    return {
        "profile": "shared_reference",
        "bookings": [{field: booking[field] for field in fields} for booking in binding["bookings"].values()
                     if booking["actor"] == actor],
    }
