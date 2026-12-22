"""P07 reference household acts on the ENGINE-02 commit boundary.

The host supplies authenticated actor UIDs, the owner binding, registry and
hour-to-tick origin. Each P07 command executes one legacy hour. The inherited
agenda still has its own reference domain pending EXP-09A.
"""

from dataclasses import asdict

from . import world_ports as ports
from .social_life import SocialWorld
from .world_boundary import (
    CALENDAR, EXECUTED_ACTIVITIES, Interval, Refusal, _identifiers, _integer, _owner, _tick,
)
from .world_circuits import WorldCircuits
from .world_views import household_projection, received_events


HOUR_US = 3_600_000_000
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


def _situated_access(state, binding, command, target, tick):
    permission = command.get("permission")
    if permission is None:
        raise Refusal("permission_missing")
    if (permission["registry_key"], permission["jurisdiction"]) != (
            binding["registry_key"], binding["jurisdiction"]):
        raise Refusal("wrong_jurisdiction")
    reads, dependencies = ports._authorize(state, command, target, tick)
    mandates = state["ports"][binding["registry_key"]]["state"]["mandates"]
    if mandates[permission["mandate_uid"]]["parent"] is not None:
        raise Refusal("delegation_unqualified")
    return reads, dependencies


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


def _step(state, row, command, tick):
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
    reads, dependencies = _situated_access(state, binding, command, target, tick)
    inputs = []
    if action != WAIT:
        inputs.append({"id": f"p07-delta:{world.tick}:{actor}:{action}", "tick": world.tick,
                       "actor": actor, "kind": action, **payload,
                       "admission": {"principal": actor, "role": "direct", "knowledge": []}})
    world.step(inputs)
    fact = {"actor": actor, "hour_before": world.tick - 1, "hour_after": world.tick,
            "input_id": inputs[0]["id"] if inputs else None}
    return binding | {"snapshot": world.snapshot()}, fact, (ports._read(row, CALENDAR), *reads), dependencies


class WorldActions(WorldCircuits):
    """Versioned P07 owner in a new composition of the P11 reference engine."""

    profile = "LH.P11-ENGINE-03.household-reference.v1"
    actions = WorldCircuits.actions | {act: (HOUSEHOLD, EXECUTED_ACTIVITIES, _step) for act in _PAYLOADS}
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

    def view(self, authority_key: str, actor_uid: str, permission: ports.Permission) -> dict:
        """Read the current snapshot with an explicit grant for the session actor."""
        _identifiers(authority_key, actor_uid)
        state = self._store.restore()
        row = ports._required_port(state, authority_key, HOUSEHOLD)
        tick = state["clock"]["tick"]
        _owner(state["authorities"], authority_key, Interval(tick, tick + 1), tick)
        binding = row["state"]
        grant = asdict(permission) if permission is not None else None
        if grant is not None:
            _integer(permission.expected_version)
        _situated_access(state, binding, {"actor_uid": actor_uid, "action": VIEW, "permission": grant},
                         actor_uid, tick)
        world = SocialWorld.from_snapshot(binding["snapshot"])
        if actor_uid not in world.persons:
            raise Refusal("actor_unavailable")
        return household_projection(world, actor_uid) | {"owner_version": row["version"], "as_of_tick": tick}
