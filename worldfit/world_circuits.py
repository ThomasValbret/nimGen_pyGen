"""Lossless freight and the two-practice P05-J/P09 reference profile.

Ticks are supplied by the scheduler. Freight custody indexes the same units
as F, never additional inventory. A completed activity is asserted by the
trusted scheduler and admitted only against a live seat, presence and G.
"""
from copy import deepcopy
from dataclasses import asdict, dataclass
from fractions import Fraction

from . import world_ports as ports
from .world_boundary import CALENDAR, Interval, Refusal, _identifiers, _owner

INVENTORY = "p02:e93b5540afe68eb5"
ACTIVITY = "p02:37c2eff01b3b7698"
SKILL = "p02:4480fbe28c4f44fd"


def _dependency(state, key, kind, tick):
    row = ports._required_port(state, key, kind)
    owner = _owner(state["authorities"], key, Interval(tick, tick + 1), tick)
    return row, owner


def _same_grant(command, grant):
    permission = command["permission"]
    if not permission or permission != grant | {"expected_version": permission["expected_version"]}:
        raise Refusal("grant_mismatch")


def _order(state, row, command):
    uid = command["payload"]["order"]
    source = state["receipts"].get(uid)
    if (not source or source["command"]["action"] != "reserve_order"
            or source["command"]["authority_key"] != row["authority_key"]
            or source["command"]["actor_uid"] != command["actor_uid"]):
        raise Refusal("order_mismatch")
    return row["state"]["orders"][uid], source["command"]["permission"]


def _ship(state, row, command, tick):
    order, grant = _order(state, row, command)
    data = command["payload"]
    cargo = order["id"]
    key = data["transport"]
    h, owner = _dependency(state, key, "H", tick)
    config = h["state"]
    if (config.get("book_key") != row["authority_key"] or h["unit_uid"] != order["good"]
            or order["state"] != "reserved"):
        raise Refusal("freight_mismatch")
    _same_grant(command, grant)
    # Transfer the lot from F to H at the seller's bound site. The intermediate
    # custody used for H.admit never becomes visible outside this transaction.
    staged = deepcopy(h)
    sites = config["sites"]
    staged["state"]["transport"]["custody"][cargo] = [sites[order["seller"]], order["qty"]]
    request = command | {"action": "dispatch", "payload": {
        "cargo": cargo, "unit_uid": order["good"], "route": data["route"]}}
    moved, fact, reads, authorities = ports._departure(state, staged, request, tick)
    if fact["destination"] != sites[order["buyer"]]:
        raise Refusal("destination_mismatch")
    if moved["transport"]["trips"][cargo]["loss"]:
        raise Refusal("loss_policy_missing")
    uid = command["occurrence_uid"]
    book = ports.market.step(row["state"], uid, row["version"], tick, cargo, "dispatch", True)
    book["orders"][cargo]["shipment"] = uid
    fact.update(transport=key, transport_version=h["version"] + 1, balance=ports._book_balance(book))
    return (ports.PortWrites({row["authority_key"]: book, key: moved}), fact,
            (*reads, ports._read(h, ports.CUSTODY), ports._read(row, ports.BOOK)), (*authorities, owner))


def _settle(state, row, command, tick):
    # P05-J late revocation governs future purchases. Delivery discharges
    # the existing commitment, with no second authorization of the purchase.
    order, _ = _order(state, row, command)
    if order["state"] != "transit":
        raise Refusal("not_in_transit")
    shipment = state["receipts"][order["shipment"]]["receipt"]["fact"]
    key = shipment["transport"]
    h, owner = _dependency(state, key, "H", tick)
    source = command["payload"]["arrival"]
    record = state["receipts"].get(source)
    receipt = record["receipt"] if record else {}
    cargo = order["id"]
    expected = {"departure": order["shipment"], "quantity": order["qty"],
                "unit": order["good"], "destination": shipment["destination"]}
    if (receipt.get("action") != "advance" or receipt["authority"]["authority_key"] != key
            or receipt["fact"]["arrivals"].get(cargo) != expected
            or receipt["committed_at"]["tick"] < shipment["earliest_tick"]
            or h["state"]["transport"]["custody"].get(cargo) != [expected["destination"], order["qty"]]):
        raise Refusal("arrival_unconfirmed")
    book = ports.market.step(row["state"], command["occurrence_uid"], row["version"],
                             tick, cargo, "deliver", True)
    fact = {"order": book["orders"][cargo], "arrival": source, "balance": ports._book_balance(book),
            "amount": order["price"] * order["qty"], "currency": order["currency"]}
    return book, fact, (ports._read(h, ports.CUSTODY), ports._read(row, ports.BOOK)), (owner,)


def _dispatch(state, row, command, tick):
    if "book_key" in row["state"]:
        raise Refusal("bound_freight")
    return ports._departure(state, row, command, tick)


# Extracts from P05-J B and P06 v2 (local learn binding). P09 applies
# practice to the second seat. The first uses P05-J's separate parameters.
def learn(q, reward, alpha):
    if not (0 <= q <= 1 and 0 <= reward <= 1 and 0 <= alpha <= 1):
        raise ValueError("domain")
    return (1 - alpha) * q + alpha * reward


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


def practice(seat, skill, now, completed, instrument, permitted, seen):
    """I.practice → B.learning. Issuance and execution are distinct commits."""
    if seat is None:
        return skill, "new_enrollment_required"
    if seat.id in seen:
        return skill, "already_consumed"
    if seat.skill_version != skill.version or not skill.start <= now < skill.end:
        return skill, "stale_skill"
    if not (seat.start <= now < seat.end and completed and instrument and permitted):
        return skill, "practice_unavailable"
    seen.add(seat.id)
    value = learn(skill.score, 1, Fraction(1, 3))
    return Skill(value, now, now + 30, skill.version + 1), "completed"



def _enroll(state, row, command, tick):
    data = command["payload"]
    b, owner = _dependency(state, data["skill"], "B", tick)
    if (b["state"]["holder"] != command["actor_uid"] or b["state"]["agenda"] != row["authority_key"]
            or data["quantity"] != 1 or type(data["quantity"]) is not int):
        raise Refusal("seat_mismatch")
    updated, fact, reads, authorities = ports._reserve_slot(state, row, command, tick)
    fact.update(skill=data["skill"], skill_version=b["version"])
    return updated, fact, (*reads, ports._read(b, SKILL)), (*authorities, owner)


def _practice(state, row, command, tick):
    current = row["state"]
    data = command["payload"]
    uid = data["enrollment"]
    record = state["receipts"].get(uid)
    if not record or record["command"]["action"] != "enroll":
        raise Refusal("new_enrollment_required")
    issued = record["receipt"]
    fact = issued["fact"]
    reservation = fact["reservation"]
    actor = command["actor_uid"]
    d, agenda = _dependency(state, current["agenda"], "D", tick)
    if (issued["authority"]["authority_key"] != current["agenda"]
            or fact["skill"] != row["authority_key"] or reservation["actor"] != actor
            or current["holder"] != actor or reservation not in d["state"]["reservations"]):
        raise Refusal("seat_mismatch")
    if uid in current["activities"]:
        raise Refusal("already_consumed")
    if fact["skill_version"] != row["version"]:
        raise Refusal("stale_skill")
    _same_grant(command, record["command"]["permission"])
    reads, authorities = ports._authorize(state, command, d["instance_uid"], tick)
    e, population = _dependency(state, current["population"], "E", tick)
    person = e["state"]["population"]["people"][actor]
    if not (person["alive"] and person["in_world"] and not person["journey"]
            and person["location"] == current["site"]):
        raise Refusal("absent")
    seat = Seat(uid, actor, reservation["start"], reservation["end"], fact["skill_version"])
    skill = Skill(Fraction(current["score"]), current["start"], current["end"], row["version"])
    if not (seat.start <= tick < seat.end and skill.start <= tick < skill.end
            and data["completed"] is True and current["instrument"] is True):
        raise Refusal("practice_unavailable")
    if skill.version == 0:
        learned = Skill(learn(skill.score, Fraction(3, 4), Fraction(1, 2)), tick, tick + 30, 1)
    elif skill.version == 1:
        learned, status = practice(seat, skill, tick, True, True, True, set(current["activities"]))
        if status != "completed":
            raise Refusal(status)
    else:
        raise Refusal("practice_outside_profile")
    activity = {"uid": command["occurrence_uid"], "holder": actor, "tick": tick,
                "enrollment": uid, "enrollment_version": issued["version"], "schema_uid": ACTIVITY}
    updated = current | {"score": str(learned.score), "start": learned.start, "end": learned.end,
                         "activities": current["activities"] | {uid: activity}}
    result = {"activity": activity, "before": current["score"], "score": updated["score"]}
    return (updated, result, (*reads, ports._read(d, CALENDAR), ports._read(e, ports.POSITION)),
            (*authorities, agenda, population))


class WorldCircuits(ports.WorldPorts):
    """Same commands, receipts, version checks and P08 store as WorldPorts."""

    profile = "LH.P11-ENGINE-02.circuits.v1"
    actions = ports._ACTIONS | {
        "dispatch": ("H", ports.ITINERARY, _dispatch),
        "ship": ("F", INVENTORY, _ship),
        "settle": ("F", INVENTORY, _settle),
        "enroll": ("D", CALENDAR, _enroll),
        "practice": ("B", SKILL, _practice),
    }
    payloads = ports._PAYLOADS | {
        "ship": {"order", "transport", "route"},
        "settle": {"order", "arrival"},
        "enroll": ports._PAYLOADS["reserve_slot"] | {"skill"},
        "practice": {"enrollment", "completed"},
    }

    @staticmethod
    def initial_port(port):
        config = port.state
        if port.kind == "B":
            _identifiers(config["holder"], config["agenda"], config["population"], config["site"])
            Interval(config["start"], config["end"])
            if (port.unit_uid is not None or config["activities"] or type(config["instrument"]) is not bool
                    or Fraction(config["score"]) != Fraction(1, 4)):
                raise ValueError("expected initial P05-J practice fixture")
            return asdict(port) | {"version": 0}
        if port.kind == "H" and "book_key" in config:
            _identifiers(config["book_key"], *config["sites"].values())
            if port.unit_uid == ports.PERSON or config["transport"]["custody"]:
                raise ValueError("freight starts in F")
        return ports._initial_port(port)
