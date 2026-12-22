"""P07 household acts and views on the P11 commit boundary."""

from dataclasses import asdict

from . import world_ports as ports
from .shared_agenda import (
    HOUR_US, KIND, RESERVE, SharedAgenda, _ScheduledWorld, _access, _capacity, _context, _run_hour, _time,
)
from .social_life import SocialWorld
from .world_boundary import (
    CALENDAR, EXECUTED_ACTIVITIES, Interval, Refusal, _identifiers, _integer, _owner, _tick,
)
from .world_circuits import WorldCircuits
from .world_views import household_projection, received_events, shared_agenda_projection


HOUSEHOLD = "P07"
WAIT = "household.wait"
VIEW = "household.view"
_PAYLOADS = {
    "social.ask": {"target"},
    "social.childcare": {"hours"},
    "social.job_join": set(),
    "move": {"destination"},
    "social.support": {"target", "amount"},
    WAIT: set(),
}


def _target(world, actor, action, payload, instance):
    """Check the P07 v2 admission context and return the target for G."""
    person, profile = world.persons[actor], world.profile(actor)
    if action in {"social.ask", "social.support"}:
        target = payload["target"]
        _identifiers(target)
        known = {profile.get("spouse"), *profile["children"]}
        for notice in received_events(world, actor):
            known.update((notice["actor"], notice["target"]))
        if target == actor or target not in known or target not in world.persons:
            raise Refusal("unknown_recipient")
        if action == "social.support":
            amount = payload["amount"]
            if type(amount) is not int or not 0 < amount <= world.accounts[actor]:
                raise Refusal("support_unaffordable")
        return target
    if action == "social.childcare":
        hours = payload["hours"]
        price = world.social_parameters["childcare_cost_per_hour"]
        if (type(hours) is not int or hours < 1 or person["age_years"] < 18
                or not profile["children"] or hours * price > world.accounts[actor]):
            raise Refusal("childcare_inadmissible")
        return person["home"]
    if action == "move":
        destination = payload["destination"]
        if destination not in (person["home"], person["position"], profile["work"]["place"]):
            raise Refusal("unknown_destination")
        return destination
    if action == "social.job_join":
        return profile["work"]["place"]
    return instance


def _household_inputs(world, command):
    actor, action = command["actor_uid"], command["action"]
    if action == WAIT:
        return []
    return [{"id": f"p07-delta:{world.tick}:{actor}:{action}", "tick": world.tick,
             "actor": actor, "kind": action, **command["payload"],
             "admission": {"principal": actor, "role": "direct", "knowledge": []}}]


def _legacy_step(state, row, command, tick):
    binding = row["state"]
    world = SocialWorld.from_snapshot(binding["snapshot"])
    expected_tick = binding["origin_tick"] + world.tick * HOUR_US
    if tick != expected_tick:
        raise Refusal("household_tick_mismatch")
    # One owner covers the whole P07 hour. The right to submit an act is
    # evaluated at its effect tick, not used as a claim on a D interval.
    _owner(state["authorities"], row["authority_key"], Interval(tick, tick + HOUR_US), tick)
    actor, action, payload = command["actor_uid"], command["action"], command["payload"]
    if actor not in world.persons or not world.persons[actor]["alive"]:
        raise Refusal("actor_unavailable")
    target = _target(world, actor, action, payload, row["instance_uid"])
    reads, dependencies = _access(state, binding, command, target, tick)
    inputs = _household_inputs(world, command)
    world.step(inputs)
    fact = {"actor": actor, "hour_before": world.tick - 1, "hour_after": world.tick,
            "input_id": inputs[0]["id"] if inputs else None}
    return binding | {"snapshot": world.snapshot()}, fact, (ports._read(row, CALENDAR), *reads), dependencies


def _shared_step(state, row, command, tick):
    binding, world = _context(state, row, command, tick, _ScheduledWorld)
    actor, action = command["actor_uid"], command["action"]
    target = _target(world, actor, action, command["payload"], row["instance_uid"])
    reads, dependencies = _access(state, binding, command, target, tick)
    was_employed = world.profile(actor)["work"]["active"]
    inputs = _household_inputs(world, command)
    updated, fact = _run_hour(state, binding, world, command, tick, inputs)
    if action == "social.job_join" and not was_employed and world.profile(actor)["work"]["active"]:
        # A newly accepted job must still fit existing reservations. Reuse D's
        # work and capacity checks before committing either consequence.
        for uid, booking in updated["bookings"].items():
            if booking["status"] == "reserved" and actor in booking["participants"]:
                other = {key: value for key, value in updated["bookings"].items() if key != uid}
                _capacity(other, world, booking, uid, binding["resources"][booking["resource"]])
    fact.update(actor=actor, input_id=inputs[0]["id"] if inputs else None)
    return updated, fact, (ports._read(row, CALENDAR), *reads), dependencies


def _view_snapshot(store, kind, authority_key, actor_uid, permission):
    _identifiers(authority_key, actor_uid)
    state = store.restore()
    row = ports._required_port(state, authority_key, kind)
    tick = state["clock"]["tick"]
    _owner(state["authorities"], authority_key, Interval(tick, tick + 1), tick)
    if permission is not None:
        _identifiers(permission.registry_key, permission.mandate_uid, permission.jurisdiction)
        _integer(permission.expected_version)
    _access(state, row["state"], {"actor_uid": actor_uid, "action": VIEW,
                                  "permission": asdict(permission) if permission is not None else None},
            actor_uid, tick)
    world = SocialWorld.from_snapshot(row["state"]["snapshot"])
    if actor_uid not in world.persons:
        raise Refusal("actor_unavailable")
    return state, row, world


class WorldActions(WorldCircuits):
    """Original P07 owner profile for ENGINE-03 reference journals."""

    profile = "LH.P11-ENGINE-03.household-reference.v1"
    actions = WorldCircuits.actions | {act: (HOUSEHOLD, EXECUTED_ACTIVITIES, _legacy_step) for act in _PAYLOADS}
    payloads = WorldCircuits.payloads | _PAYLOADS

    @classmethod
    def create(cls, path, *, world_uid, authorities, ports):
        items, bindings = tuple(ports), tuple(authorities)
        households = [port for port in items if port.kind == HOUSEHOLD]
        if len(households) != 1:
            raise ValueError("declare one P07 reference owner")
        household = households[0]
        if sum(a.authority_key == household.authority_key for a in bindings) != 1:
            raise ValueError("declare one P07 owner interval")
        if not any(p.kind == "G" and p.authority_key == household.state["registry_key"] for p in items):
            raise ValueError("missing household registry")
        people = household.state["snapshot"]["persons"].keys()
        if any(people & p.state["population"]["people"].keys() for p in items if p.kind == "E"):
            raise ValueError("P07 and E identity binding is not qualified")
        return super().create(path, world_uid=world_uid, authorities=bindings, ports=items)

    @staticmethod
    def initial_port(port):
        if port.kind != HOUSEHOLD:
            return WorldCircuits.initial_port(port)
        binding = port.state
        if port.unit_uid is not None or set(binding) != {"snapshot", "registry_key", "jurisdiction", "origin_tick"}:
            raise ValueError("invalid P07 owner binding")
        _identifiers(binding["registry_key"], binding["jurisdiction"])
        _tick(binding["origin_tick"])
        world = SocialWorld.from_snapshot(binding["snapshot"])
        if world.tick or world.book or world.pending or world.scheduled_inputs or world.events:
            raise ValueError("initialize with the unscripted P07 reference snapshot")
        return asdict(port) | {"version": 0}

    def view(self, authority_key: str, actor_uid: str, permission: ports.Permission | None) -> dict:
        """Read the current snapshot with an explicit grant for the session actor."""
        state, row, world = _view_snapshot(self._store, HOUSEHOLD, authority_key, actor_uid, permission)
        return household_projection(world, actor_uid) | {"owner_version": row["version"],
                                                          "as_of_tick": state["clock"]["tick"]}


_SHARED_PAYLOADS = {action: fields for action, fields in _PAYLOADS.items() if action != "social.childcare"}


class EmbodiedWorld(SharedAgenda):
    """Household views and direct acts on EXP-09A's single D.social owner."""

    profile = "LH.P11-ENGINE-03.shared-household-reference.v1"
    actions = SharedAgenda.actions | {act: (KIND, EXECUTED_ACTIVITIES, _shared_step) for act in _SHARED_PAYLOADS}
    payloads = SharedAgenda.payloads | _SHARED_PAYLOADS

    def view(self, authority_key: str, actor_uid: str, permission: ports.Permission | None, *, requests=()) -> dict:
        """Project the actor's snapshot and check their explicitly supplied offers."""
        requests = tuple(requests)
        head = self.head() if requests else None
        state, row, world = _view_snapshot(self._store, KIND, authority_key, actor_uid, permission)
        binding = row["state"]
        view = household_projection(world, actor_uid)
        agenda = shared_agenda_projection(binding, actor_uid)
        if requests:
            tick = _time(binding, world.tick)
            agenda["command_tick"] = tick
            if (any((c.action, c.authority_key, c.actor_uid) != (RESERVE, authority_key, actor_uid)
                    or not isinstance(c.payload, dict) or set(c.payload) != {"offer"} for c in requests)
                    or len({c.occurrence_uid for c in requests}) != len(requests)):
                raise Refusal("foreign_options")
            eligible, refused = [], {}
            for command in requests:
                offer = command.payload["offer"]
                _identifiers(offer)
                try:
                    _access(state, binding, asdict(command), offer, tick)
                except Refusal as exc:
                    refused[command.occurrence_uid] = exc.code
                else:
                    eligible.append(command)
            options = self.options(eligible, tick=tick)
            options["refused"].update(refused)
            agenda["options"] = options
            if self.head() != head:
                raise Refusal("snapshot_moved")
        return view | {"agenda": agenda,
                       "leisure": {"status": "shared_reference", "catalogue_status": "candidate"},
                       "owner_version": row["version"], "as_of_tick": state["clock"]["tick"]}
