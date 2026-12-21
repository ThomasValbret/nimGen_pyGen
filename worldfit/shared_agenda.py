"""One owner for D reservations and the bounded SocialWorld routine.

The trusted host supplies offers, participant attestations and the action to
submit. Capacity rejects overlaps with declared work and existing commitments.
This profile does not select a winner among unresolved business alternatives.
"""

from dataclasses import asdict

from . import _p05j_d as agenda, world_ports as ports
from .game_core import _parent
from .social_life import SocialWorld
from .world_boundary import CALENDAR, EXECUTED_ACTIVITIES, Interval, Refusal, _identifiers, _integer, _owner
from .world_circuits import WorldCircuits


HOUR_US = 3_600_000_000
KIND = "D.social"
TOKEN = "token"
CARE = "p02:ede5e5ed5ccb6386"
RESERVE = "agenda.reserve"
CANCEL = "agenda.cancel"
PARTICIPATE = "agenda.participate"
STEP = "agenda.step"


def _time(binding, hour):
    return binding["origin_tick"] + HOUR_US * hour


def _context(state, row, command, tick, world_type=SocialWorld):
    binding = row["state"]
    world = world_type.from_snapshot(binding["snapshot"])
    if tick != _time(binding, world.tick):
        raise Refusal("agenda_tick_mismatch")
    if world.tick >= binding["horizon"]:
        raise Refusal("agenda_horizon")
    owner = _owner(state["authorities"], row["authority_key"], Interval(tick, tick + HOUR_US), tick)
    if owner.owner_uid != command["owner_uid"]:
        raise Refusal("foreign_owner")
    person = world.persons.get(command["actor_uid"])
    if person is None or not person["alive"]:
        raise Refusal("actor_unavailable")
    return binding, world


def _access(state, binding, command, target, tick, *, through=None):
    permission = command.get("permission")
    if permission is None:
        raise Refusal("permission_missing")
    if (permission["registry_key"], permission["jurisdiction"]) != (
            binding["registry_key"], binding["jurisdiction"]):
        raise Refusal("wrong_jurisdiction")
    reads, dependencies = ports._authorize(state, command, target, tick, through=through)
    mandate = state["ports"][binding["registry_key"]]["state"]["mandates"][permission["mandate_uid"]]
    if mandate["parent"] is not None:
        raise Refusal("delegation_unqualified")
    return reads, dependencies


def _consent(state, binding, offer_uid, offer, tick, through, expected_version):
    registry = ports._required_port(state, binding["registry_key"], "G")
    proofs = {}
    for actor, mandate_uid in offer["consents"].items():
        permission = ports.Permission(binding["registry_key"], expected_version, mandate_uid,
                                       binding["jurisdiction"])
        try:
            _access(state, binding, {"actor_uid": actor, "action": PARTICIPATE,
                                     "permission": asdict(permission)}, offer_uid, tick, through=through)
        except Refusal as exc:
            raise Refusal("consent_unavailable") from exc
        record = registry["state"]["mandates"][mandate_uid]
        proofs[actor] = {"mandate_uid": mandate_uid, "source": record["source"]}
    return proofs


def _capacity(bookings, world, offer, uid, capacity):
    start, end = offer["start"], offer["end"]

    def claim(occurrence, a, b, quantity):
        return {"uid": occurrence, "start": a, "end": b, "quantity": quantity, "authorized": True}

    active = [b for b in bookings.values() if b["status"] == "reserved"]
    for actor in offer["participants"]:
        claims = [claim(b["occurrence"], b["start"], b["end"], 1)
                  for b in active if actor in b["participants"]]
        for day in range(start // 24, (end - 1) // 24 + 1):
            window = world.work_window(actor, day)
            if window is not None and window[0] < end and start < window[1]:
                raise Refusal("work_conflict")
        try:
            agenda.reserve(claims, claim(uid, start, end, 1), 1)
        except ValueError as exc:
            raise Refusal("person_conflict") from exc

    claims = [claim(b["occurrence"], b["start"], b["end"], len(b["participants"]))
              for b in active if offer["resource"] == b["resource"]]
    try:
        agenda.reserve(claims, claim(uid, start, end, len(offer["participants"])), capacity)
    except ValueError as exc:
        raise Refusal("resource_conflict") from exc


def _reserve(state, row, command, tick):
    binding, world = _context(state, row, command, tick)
    offer_uid = command["payload"]["offer"]
    offer = binding["offers"].get(offer_uid)
    if offer is None or offer["actor"] != command["actor_uid"]:
        raise Refusal("offer_unavailable")
    if world.tick > offer["start"]:
        raise Refusal("slot_expired")
    if any(not world.persons[actor]["alive"] for actor in offer["participants"]):
        raise Refusal("participant_unavailable")

    slot = Interval(_time(binding, offer["start"]), _time(binding, offer["end"]))
    _owner(state["authorities"], row["authority_key"], slot, tick)
    reads, dependencies = _access(state, binding, command, offer_uid, tick, through=slot.end - 1)
    consent = _consent(state, binding, offer_uid, offer, tick, slot.end - 1,
                       command["permission"]["expected_version"])
    uid = command["occurrence_uid"]
    bookings = binding["bookings"]
    _capacity(bookings, world, offer, uid, binding["resources"][offer["resource"]])
    cost = offer["cost"]
    if cost:
        try:
            world.accounts = agenda.transfer(world.accounts, offer["actor"], offer["payee"], cost, True)
        except ValueError as exc:
            raise Refusal("cost_unavailable") from exc
    booking = offer | {"offer": offer_uid, "occurrence": uid, "status": "reserved"}
    money = {"unit": TOKEN, "debit": -cost, "credit": cost,
             "payer": offer["actor"], "payee": offer["payee"]}
    return (binding | {"bookings": bookings | {uid: booking}, "snapshot": world.snapshot()},
            {"reservation": booking, "slot": asdict(slot), "money": money, "consent": consent},
            reads, dependencies)


def _cancel(state, row, command, tick):
    binding, world = _context(state, row, command, tick)
    uid = command["payload"]["reservation"]
    booking = binding["bookings"].get(uid)
    if booking is None or booking["actor"] != command["actor_uid"] or booking["status"] != "reserved":
        raise Refusal("reservation_unavailable")
    reads, dependencies = _access(state, binding, command, booking["offer"], tick)
    if world.tick > booking["start"]:
        raise Refusal("activity_started")
    if booking["cancellation_source"] is None:
        raise Refusal("cancellation_terms_unbound")
    updated = booking | {"status": "cancelled", "cancelled_by": command["occurrence_uid"]}
    return (binding | {"bookings": binding["bookings"] | {uid: updated}},
            {"reservation": updated, "money": {"unit": TOKEN, "net_cost": 0}}, reads, dependencies)


class _ScheduledWorld(SocialWorld):
    def _resolve_meetings(self):
        super()._resolve_meetings()
        for booking in self.hourly_bookings:
            participants = booking["participants"]
            if any(not self.persons[uid]["alive"] or self.persons[uid]["position"] != booking["site"]
                   or self.persons[uid]["activity"]["current"] != "wait"
                   or uid in self.social["investigations"] or self._active_appointment(uid)
                   for uid in participants):
                raise Refusal("execution_context_unavailable")
            is_care = booking["kind"] == "care"
            for uid in participants:
                if not is_care or uid == booking["actor"]:
                    self.persons[uid]["activity"]["current"] = "care" if is_care else "socialize"
            event = self._social_emit("agenda_activity", booking["actor"], observers=participants,
                causes=[_parent("agenda.reservation", booking["occurrence"], "commitment"),
                        _parent("participant_presence", {uid: self.persons[uid]["position"]
                                                         for uid in participants})],
                facts={"schema_uid": EXECUTED_ACTIVITIES, "reservation": booking["occurrence"],
                       "offer": booking["offer"], "participants": participants,
                       "site": booking["site"], "kind": booking["kind"],
                       "care_schema_uid": CARE if is_care else None})
            self.agenda_events.append({"event": event["id"], "reservation": booking["occurrence"],
                                       "offer": booking["offer"], "hour": self.tick})


def _advance(state, row, command, tick):
    binding, world = _context(state, row, command, tick, _ScheduledWorld)
    reads, authorities = _access(state, binding, command, row["instance_uid"], tick)
    updated, fact = _run_hour(state, binding, world, command, tick)
    return updated, fact, (ports._read(row, CALENDAR), *reads), authorities


def _run_hour(state, binding, world, command, tick, inputs=()):
    """Apply one authorized hour with the same bookings and SocialWorld inputs."""
    hour = world.tick
    world.agenda_events = []
    bookings = binding["bookings"]
    world.hourly_bookings = [b for b in bookings.values()
                             if b["status"] == "reserved" and b["start"] <= world.tick < b["end"]]
    for booking in world.hourly_bookings:
        _consent(state, binding, booking["offer"], booking, tick, tick,
                 command["permission"]["expected_version"])
    world.step(inputs)
    finished = {b["occurrence"]: b | {"status": "completed"} for b in world.hourly_bookings
                if b["end"] == world.tick}
    fact = {"hour": hour, "next_hour": world.tick, "activities": world.agenda_events}
    return binding | {"snapshot": world.snapshot(), "bookings": bookings | finished}, fact


def _validate_offer(uid, offer, binding, world):
    _identifiers(uid, offer["source"], offer["actor"], *offer["participants"], offer["resource"], offer["site"])
    start, end = offer["start"], offer["end"]
    Interval(start, end)
    _integer(offer["cost"])
    participants = set(offer["participants"])
    if (end > binding["horizon"] or offer["resource"] not in binding["resources"]
            or offer["site"] not in world.environment["locations"] or
            len(participants) != len(offer["participants"]) or offer["actor"] not in participants
            or not participants <= world.persons.keys() or participants != offer["consents"].keys()
            or offer["kind"] not in {"leisure", "care"}):
        raise ValueError("invalid agenda offer")
    _identifiers(*offer["consents"].values())
    if offer["cancellation_source"] is not None:
        _identifiers(offer["cancellation_source"])
        if offer["cost"]:
            raise ValueError("paid cancellation terms are unqualified")
    if offer["cost"]:
        _identifiers(offer["payee"])
        if offer["payee"] == offer["actor"] or offer["payee"] not in world.accounts:
            raise ValueError("invalid agenda payee")
    elif offer["payee"] is not None:
        raise ValueError("unexpected agenda payee")
    if offer["kind"] == "care":
        # The P07 children routine observes parental presence at home from 18 to 21.
        parent = offer["actor"]
        children = participants - {parent}
        if (not children or world.persons[parent]["age_years"] < 18
                or world.persons[parent]["home"] != offer["site"]
                or any(world.persons[c]["age_years"] >= 18 or parent not in world.profile(c)["parents"]
                       or world.persons[c]["home"] != offer["site"] for c in children)
                or start // 24 != (end - 1) // 24 or not 18 <= start % 24 <= (end - 1) % 24 <= 21):
            raise ValueError("care outside the P07 household profile")


class SharedAgenda(WorldCircuits):
    """Owner D, the SocialWorld snapshot and the inherited journal in one profile."""

    profile = "LH.P11-EXP-09A.shared-agenda-reference.v1"
    actions = WorldCircuits.actions | {
        RESERVE: (KIND, CALENDAR, _reserve),
        CANCEL: (KIND, CALENDAR, _cancel),
        STEP: (KIND, EXECUTED_ACTIVITIES, _advance),
    }
    payloads = WorldCircuits.payloads | {RESERVE: {"offer"}, CANCEL: {"reservation"}, STEP: set()}

    @classmethod
    def create(cls, path, *, world_uid, authorities, ports):
        items, owners = tuple(ports), tuple(authorities)
        shared = [p for p in items if p.kind == KIND]
        if len(shared) != 1:
            raise ValueError("declare one shared SocialWorld agenda")
        owner = shared[0]
        binding = owner.state
        interval = Interval(_time(binding, 0), _time(binding, binding["horizon"]))
        matching = [a for a in owners if a.authority_key == owner.authority_key]
        if len(matching) != 1 or not matching[0].validity.covers(interval):
            raise ValueError("declare one agenda owner across the instance horizon")
        registry = next((p for p in items if p.kind == "G" and p.authority_key == binding["registry_key"]), None)
        if registry is None:
            raise ValueError("missing agenda registry")
        for offer in binding["offers"].values():
            for actor, mandate in offer["consents"].items():
                record = registry.state["mandates"].get(mandate)
                if record is None or record["principal"] != actor or record["agent"] != actor:
                    raise ValueError("declare a direct participant consent")
                _identifiers(record["source"])
        people = binding["snapshot"]["persons"].keys()
        if any(people & p.state["population"]["people"].keys() for p in items if p.kind == "E"):
            raise ValueError("P07 and E identity binding is not qualified")
        return super().create(path, world_uid=world_uid, authorities=owners, ports=items)

    @staticmethod
    def initial_port(port):
        if port.kind != KIND:
            return WorldCircuits.initial_port(port)
        binding = port.state
        if port.unit_uid is not None or set(binding) != {
            "snapshot", "registry_key", "jurisdiction", "origin_tick", "horizon", "offers", "resources", "bookings",
        }:
            raise ValueError("invalid shared agenda binding")
        _identifiers(binding["registry_key"], binding["jurisdiction"], *binding["resources"])
        _integer(binding["horizon"], 1)
        Interval(_time(binding, 0), _time(binding, binding["horizon"]))
        for capacity in binding["resources"].values():
            _integer(capacity, 1)
        world = SocialWorld.from_snapshot(binding["snapshot"])
        if (world.tick or world.events or world.book or world.pending or world.scheduled_inputs
                or world.social["childcare_until"] or binding["bookings"]):
            raise ValueError("initialize with an unscripted SocialWorld and an empty shared agenda")
        for uid, offer in binding["offers"].items():
            _validate_offer(uid, offer, binding, world)
        return asdict(port) | {"version": 0}

    def _transition(self, state, command, tick):
        if command["action"] in {"reserve_slot", "enroll"}:
            binding = next(row["state"] for row in state["ports"].values() if row["kind"] == KIND)
            if command["actor_uid"] in binding["snapshot"]["persons"]:
                raise Refusal("use_shared_agenda")
        return super()._transition(state, command, tick)

    def options(self, commands, *, tick):
        """Host diagnostic over one immutable head. Return a next offer only if unique."""
        commands = tuple(commands)
        if (any(c.action != RESERVE for c in commands)
                or len({(c.actor_uid, c.authority_key) for c in commands}) > 1
                or len({c.occurrence_uid for c in commands}) != len(commands)):
            raise ValueError("expected fresh reserve commands for one actor and agenda")
        proposals = [self.propose(command, tick=tick) for command in commands]
        # All checks must use the same head, including when a writer is active.
        if proposals and any(p._snapshot != proposals[0]._snapshot for p in proposals):
            raise Refusal("snapshot_moved")
        admissible, refused = [], {}
        for command, proposal in zip(commands, proposals, strict=True):
            try:
                resolution = self.resolve(proposal)
                if resolution.replay is not None:
                    refused[command.occurrence_uid] = "occurrence_used"
                else:
                    admissible.append(command.occurrence_uid)
            except Refusal as exc:
                refused[command.occurrence_uid] = exc.code
        return {"admissible": admissible, "refused": refused,
                "next": admissible[0] if len(admissible) == 1 else None}
