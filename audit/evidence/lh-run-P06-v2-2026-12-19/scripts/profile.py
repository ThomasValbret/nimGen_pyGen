"""Exact bounded P06 compositions over the sealed P05-J reference functions."""
from dataclasses import asdict, dataclass
from fractions import Fraction
from hashlib import sha256
import json


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def fingerprint(value):
    return sha256(canonical(value).encode()).hexdigest()


def draw(seed, *parts, bound):
    return int(fingerprint([seed, *parts])[:16], 16) % bound


def allowed(groups, capabilities):
    return all(set(group) & capabilities for group in groups)


def right(actor, action, site, target, tick, *, expiry=10_000, revoked=None, recognized=True):
    scope = [(action, site, target)]
    rule = {"start": 0, "end": expiry, "scope": scope}
    record = {"id": target, "subject": actor, "jurisdiction": site, "start": 0,
              "end": expiry, "status": "recognized" if recognized else "claimed"}
    mandate = {"m": dict(rule, agent=actor, parent=None, root_authorized=True, revoked_at=revoked)}
    from g import competence, rights_at
    return (target in rights_at([record], actor, tick, site)
            and competence(rule, mandate, "m", actor, action, site, target, tick))


@dataclass(frozen=True)
class Skill:
    score: Fraction
    start: int
    end: int
    version: int


@dataclass(frozen=True)
class Seat:
    id: str
    holder: str
    start: int
    end: int
    skill_version: int


def capacity(ranked, budget, equipped, staff):
    import i
    count = i.places([budget, equipped, staff])
    return i.enroll(set(ranked), ranked, count)


def practice(seat, skill, now, completed, instrument, permitted, seen):
    """I.practice → B.learning. Issuance and execution are distinct commits."""
    import b
    if seat is None:
        return skill, "new_enrollment_required"
    if seat.id in seen:
        return skill, "already_consumed"
    if seat.skill_version != skill.version or not skill.start <= now < skill.end:
        return skill, "stale_skill"
    if not (seat.start <= now < seat.end and completed and instrument and permitted):
        return skill, "practice_unavailable"
    seen.add(seat.id)
    value = b.learn(skill.score, 1, Fraction(1, 3))
    return Skill(value, now, now + 30, skill.version + 1), "completed"


def use(archive, skilled, equipment, permission, operational, maintained, demand):
    from i_complement import local_capability
    roster = ["method"] if skilled else []
    executable = bool(local_capability(archive, roster, equipment, permission)["executable"])
    available = executable and operational and maintained
    reason = ("available" if available and demand else
              "no_current_demand" if available else "right" if permission is not True else
              "competence" if not skilled else "equipment" if not equipment else
              "industrial_service" if not operational else "maintenance")
    return {"capacity": executable, "available_service": available,
            "adopted": available and demand, "reason": reason}


def crossing(state, duration, rate):
    from i_complement import advance_hazard
    result = advance_hazard(state, duration, rate)
    if result["event_time"] is not None:
        result["remaining"] = "0"
    return result


def evidence(identifier, tick, lab, dataset, outcome):
    return {"id": identifier, "tick": tick, "lab": lab, "dataset": dataset, "outcome": outcome}


def resume(snapshot, source_digest):
    if fingerprint(snapshot) != source_digest:
        raise ValueError("checkpoint content differs from source snapshot")
    if set(snapshot["keys"]) != {"funds", "trip"}:
        raise ValueError("required keys")
    owners = {"funds": "P05-F", "trip": "P05-H"}
    if any(value["owner"] != owners[key] for key, value in snapshot["keys"].items()):
        raise ValueError("incorrect authority")
    if len({value["epoch"] for value in snapshot["keys"].values()}) != 1:
        raise ValueError("mixed boundary epoch")
    return json.loads(canonical(snapshot))


def encode_skill(skill):
    return asdict(skill) | {"score": str(skill.score)}
