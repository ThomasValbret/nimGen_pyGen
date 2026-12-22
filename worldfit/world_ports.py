"""Owner ports for the bounded P11 producer profile.

The scheduler supplies elapsed microsecond ticks. The composition root
supplies owner bindings, fixture laws, rights, units and initial states.
Each command has one writer. Cross-owner dependencies are versioned reads
or committed receipts in the same journal.
"""

from copy import deepcopy
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Callable, Iterable

from . import _p05j_d as agenda, _p05j_e as population, _p05j_g as registry
from . import _p05j_h as transport, _p05j_market_fixture as market
from ._p08_store import Store, canonical
from .world_boundary import (
    Authority, CALENDAR, ENGAGEMENTS, Interval, MANDATES, OBSERVATIONS, RIGHTS,
    Read, Refusal, Stamp, TIME_PROFILE, _authority, _identifiers, _integer, _next_stamp,
    _no_fault, _owner, _tick,
)

PROFILE = "LH.P11-ENGINE-01.owner-ports.v1"
BOOK = "p02:1cec65d9d4198051"
CUSTODY = "p02:fb958233a4dcb932"
ITINERARY = "p02:1b9cf62c958846ab"
POSITION = "p02:d51686138d7fae0e"
PERSON = "person"


@dataclass(frozen=True)
class Port:
    kind: str
    authority_key: str
    instance_uid: str
    unit_uid: str | None
    state: dict


@dataclass(frozen=True)
class Permission:
    registry_key: str
    expected_version: int
    mandate_uid: str
    jurisdiction: str


@dataclass(frozen=True)
class Command:
    occurrence_uid: str
    authority_key: str
    owner_uid: str
    expected_version: int
    action: str
    actor_uid: str
    payload: dict
    permission: Permission | None = None


@dataclass(frozen=True)
class Proposal:
    _command: bytes
    at: Stamp
    _anchor: str
    _snapshot: bytes


@dataclass(frozen=True)
class Resolution:
    proposal: Proposal
    authority: Authority
    reads: tuple[Read, ...]
    dependencies: tuple[Authority, ...]
    result: bytes
    replay: Stamp | None


@dataclass(frozen=True)
class Receipt:
    world_uid: str
    occurrence_uid: str
    action: str
    authority: Authority
    reads: tuple[Read, ...]
    dependencies: tuple[Authority, ...]
    proposed_at: Stamp
    resolved_at: Stamp
    committed_at: Stamp
    version: int
    _fact: bytes

    @property
    def fact(self) -> dict:
        return json.loads(self._fact)


def _receipt(row) -> Receipt:
    return Receipt(
        row["world_uid"], row["occurrence_uid"], row["action"], _authority(row["authority"]),
        tuple(Read(**read) for read in row["reads"]),
        tuple(_authority(binding) for binding in row["dependencies"]),
        Stamp(**row["proposed_at"]), Stamp(**row["resolved_at"]),
        Stamp(**row["committed_at"]), row["version"], canonical(row["fact"]),
    )


def _transport(state):
    return transport.Transport(
        state["tick"],
        {key: transport.Link(**row) for key, row in state["links"].items()},
        {key: tuple(value) for key, value in state["custody"].items()},
        {key: transport.Transit(**(row | {"route": tuple(row["route"])}))
         for key, row in state["trips"].items()},
        state["energy"], state["lost"],
    )


def _book_balance(book):
    market.verify(book)
    # The source verifies totals by their existing keys. Check coverage so a
    # foreign unit cannot bypass its verifier by omitting the declared total.
    for field, totals in (("money", "money_total"), ("stock", "goods_total")):
        if {key.split("|")[1] for key in book[field]} != set(book[totals]):
            raise ValueError(f"incomplete {field} unit ledger")
    cash, stock = market.obligations(book)

    def partition(quantities, unit):
        return sum(quantity for key, quantity in quantities.items() if key.split("|")[1] == unit)

    currencies = {}
    for unit, total in book["money_total"].items():
        reserved = partition(cash, unit)
        currencies[unit] = {"total": total, "reserved": reserved, "available": total - reserved}
    goods = {}
    for unit, total in book["goods_total"].items():
        held = partition(book["stock"], unit)
        reserved = partition(stock, unit)
        goods[unit] = {"total": total, "reserved": reserved, "available": held - reserved,
                       "in_transit": total - held}
    return {"currency": currencies, "goods": goods}


def _transport_balance(state, unit):
    h = _transport(state["transport"])
    return {
        "quantity": {"unit": unit, "held": sum(q for _, q in h.custody.values()),
                     "in_transit": sum(trip.quantity for trip in h.trips.values()),
                     "lost": h.lost, "total": h.mass()},
        "energy_J": h.energy,
    }


def _population_view(state, site):
    return {"physical": population.count_physical(state, site),
            "residents": population.count_residents(state, site),
            "world": population.count_world(state)}


def _required_port(state, key, kind):
    row = state["ports"].get(key)
    if row is None or row["kind"] != kind:
        raise Refusal("port_missing")
    return row


def _read(row, schema_uid):
    return Read(schema_uid, row["instance_uid"], row["authority_key"],
                row["version"], row["unit_uid"])


def _authorize(state, command, target, tick, *, through=None):
    permission = command.get("permission")
    if permission is None:
        raise Refusal("permission_missing")
    row = _required_port(state, permission["registry_key"], "G")
    if row["version"] != permission["expected_version"]:
        raise Refusal("stale_permission")
    validity = Interval(tick, (through if through is not None else tick) + 1)
    owner = _owner(state["authorities"], row["authority_key"], validity, tick)
    g = row["state"]
    actor, act, place = command["actor_uid"], command["action"], permission["jurisdiction"]
    for when in (tick, validity.end - 1):
        if (target not in registry.rights_at(g["rights"], actor, when, place)
                or not registry.competence(g["rule"], g["mandates"], permission["mandate_uid"],
                                           actor, act, place, target, when)):
            raise Refusal("permission_denied")
    return (_read(row, RIGHTS), _read(row, MANDATES)), (owner,)


def _reserve_slot(state, row, command, tick):
    data, current = command["payload"], row["state"]
    interval = Interval(data["start"], data["end"])
    if tick > interval.start:
        raise Refusal("slot_expired")
    _owner(state["authorities"], row["authority_key"], interval, tick)
    if data["unit_uid"] != row["unit_uid"]:
        raise Refusal("unit_mismatch")
    reads, dependencies = _authorize(state, command, row["instance_uid"], tick, through=interval.end - 1)
    request = {"uid": command["occurrence_uid"], "actor": command["actor_uid"],
               "start": interval.start, "end": interval.end, "quantity": data["quantity"],
               "authorized": True}
    reservations = agenda.reserve(current["reservations"], request, current["capacity"])
    return current | {"reservations": reservations}, {"reservation": request, "unit": row["unit_uid"]}, reads, dependencies


def _reserve_order(state, row, command, tick):
    data = command["payload"]
    reads, dependencies = _authorize(state, command, data["good"], tick)
    book = row["state"]
    order = {"id": command["occurrence_uid"], "buyer": command["actor_uid"],
             "seller": data["seller"], "currency": data["currency"], "good": data["good"],
             "qty": data["quantity"], "price": data["price"], "authorized": True}
    proposal = market.propose(book, [order])
    if not proposal["selected"]:
        raise Refusal("order_unfilled")
    new = market.commit_batch(book, command["occurrence_uid"], tick, [order], proposal)
    return new, {"order": new["orders"][order["id"]], "balance": _book_balance(new)}, reads, dependencies


def _revoke_mandate(_state, row, command, tick):
    current = row["state"]
    data = command["payload"]
    new = registry.revoke(current, row["version"], data["mandate_uid"], command["actor_uid"],
                          tick, data["receipt_tick"], current["revocation_effect"])
    mandate = new["mandates"][data["mandate_uid"]]
    return new, {"mandate_uid": data["mandate_uid"], "revoked_at": mandate["revoked_at"],
                 "notice_at": mandate["notice_at"]}, (), ()


def _departure(state, row, command, tick):
    data, current = command["payload"], row["state"]
    cargo = data["cargo"]
    reads, dependencies = _authorize(state, command, cargo, tick)
    if data["unit_uid"] != row["unit_uid"]:
        raise Refusal("unit_mismatch")
    h = _transport(current["transport"])
    if tick != current["origin_tick"] + h.tick * current["quantum_us"]:
        raise Refusal("transport_tick")
    new, status = h.admit(cargo, tuple(data["route"]), True)
    if status != "committed":
        raise Refusal(f"transport_{status}")
    trip = new.trips[cargo]
    earliest = tick + trip.remaining * current["quantum_us"]
    _tick(earliest)
    fact = {"cargo": cargo, "unit": row["unit_uid"], "quantity": trip.quantity,
            "origin": h.custody[cargo][0], "destination": trip.destination,
            "earliest_tick": earliest, "route": list(trip.route), "quantum_us": current["quantum_us"]}
    if new.mass() != h.mass():
        raise ValueError("transport balance mismatch")
    return current | {"transport": asdict(new), "departures": current["departures"] | {
        cargo: command["occurrence_uid"]}}, fact, reads, dependencies


def _advance(_state, row, command, tick):
    current = row["state"]
    h = _transport(current["transport"])
    if tick != current["origin_tick"] + (h.tick + 1) * current["quantum_us"]:
        raise Refusal("transport_tick")
    for key, available in command["payload"].get("availability", {}).items():
        if type(available) is not bool:
            raise ValueError("availability must be boolean")
        h = h.toggle(key, available)
    next_transport = h.advance()
    if next_transport.mass() != h.mass():
        raise ValueError("transport balance mismatch")
    departures = current["departures"].copy()
    arrivals = {}
    for cargo in h.trips.keys() - next_transport.trips.keys():
        destination, quantity = next_transport.custody[cargo]
        arrivals[cargo] = {"departure": departures.pop(cargo), "destination": destination,
                           "unit": row["unit_uid"], "quantity": quantity}
    new = current | {"transport": asdict(next_transport), "departures": departures}
    return new, {"arrivals": arrivals, "balance": _transport_balance(new, row["unit_uid"])}, (), ()


def _presence(state, row, command, now):
    current, data = row["state"], command["payload"]
    uid, source = data["person_uid"], data["transport_receipt"]
    person = current["population"]["people"].get(uid)
    transport_key = current["transport_keys"].get(uid)
    if person is None or transport_key is None:
        raise Refusal("unbound_identity")
    record = state["receipts"].get(source)
    if record is None:
        raise Refusal("transport_receipt_missing")
    receipt = record["receipt"]
    if receipt["authority"]["authority_key"] != transport_key:
        raise Refusal("transport_receipt_mismatch")
    if source in current["applied"].get(uid, ()):
        raise Refusal("transport_receipt_used")
    fact, tick = receipt["fact"], receipt["committed_at"]["tick"]
    _owner(state["authorities"], row["authority_key"], Interval(tick, now + 1), now)
    event = {"id": command["occurrence_uid"], "uid": uid, "tick": tick}
    previous = current["population"]
    if command["action"] == "record_departure":
        if (receipt["action"] != "dispatch" or fact["cargo"] != uid or fact["unit"] != PERSON
                or fact["quantity"] != 1 or fact["origin"] != person["location"]):
            raise Refusal("transport_receipt_mismatch")
        event.update(kind="depart", destination=fact["destination"], arrival=fact["earliest_tick"],
                     authorized=True)
    else:
        arrival = fact.get("arrivals", {}).get(uid)
        journey = person["journey"]
        if (receipt["action"] != "advance" or arrival is None or arrival["unit"] != PERSON
                or arrival["quantity"] != 1 or journey is None or
                current["active_departures"].get(uid) != arrival["departure"] or
                journey["destination"] != arrival["destination"] or tick < journey["arrival"]):
            raise Refusal("arrival_unconfirmed")
        # E's fixture requires an exact arrival time. H supplies the observed
        # time after any delay. The E departure event keeps its initial date.
        previous = deepcopy(previous)
        previous["people"][uid]["journey"]["arrival"] = tick
        event.update(kind="arrive", journey_id=journey["id"], passengers=[uid])
    updated = population.transition(previous, event)
    active = current["active_departures"].copy()
    if event["kind"] == "depart":
        active[uid] = source
    else:
        del active[uid]
    applied = current["applied"] | {uid: [*current["applied"].get(uid, ()), source]}
    snapshot = updated["people"][uid]
    return current | {"population": updated, "active_departures": active, "applied": applied}, {
        "person_uid": uid, "source_receipt": source, "effective_tick": tick,
        "location": snapshot["location"], "residence": snapshot["residence"],
    }, (Read(ITINERARY, state["ports"][transport_key]["instance_uid"], transport_key,
             receipt["version"], PERSON),), (_authority(receipt["authority"]),)


# Tables declare the owner and canonical schema for each command.
_ACTIONS = {
    "reserve_slot": ("D", CALENDAR, _reserve_slot),
    "reserve_order": ("F", BOOK, _reserve_order),
    "revoke_mandate": ("G", MANDATES, _revoke_mandate),
    "dispatch": ("H", ITINERARY, _departure),
    "advance": ("H", CUSTODY, _advance),
    "record_departure": ("E", POSITION, _presence),
    "record_arrival": ("E", POSITION, _presence),
}

_PAYLOADS = {
    "reserve_slot": {"start", "end", "quantity", "unit_uid"},
    "reserve_order": {"seller", "currency", "good", "quantity", "price"},
    "revoke_mandate": {"mandate_uid", "receipt_tick"},
    "dispatch": {"cargo", "route", "unit_uid"},
    "advance": {"availability"},
    "record_departure": {"person_uid", "transport_receipt"},
    "record_arrival": {"person_uid", "transport_receipt"},
}


def _initial_port(port):
    """Check the input domain before opening a journal."""
    current = deepcopy(port.state)
    kind = port.kind
    if kind in {"D", "H"}:
        _identifiers(port.unit_uid)
    elif kind not in {"F", "G", "E"} or port.unit_uid is not None:
        raise ValueError("invalid port kind or scalar unit")
    version = 0
    if kind == "D":
        _integer(current["capacity"], 1)
        if current["reservations"]:
            raise ValueError("initialize D with an empty agenda")
    elif kind == "F":
        _book_balance(current)
        version = current["version"]
    elif kind == "G":
        version = current["version"]
        _integer(version)
        if current["revocation_effect"] not in {"emit", "receipt"}:
            raise ValueError("declare the registry's effective-date rule")
        rights = [(r["subject"], r["jurisdiction"], r["id"]) for r in current["rights"]]
        if len(set(rights)) != len(rights):
            raise ValueError("duplicate right")
    elif kind == "H":
        _integer(current["quantum_us"], 1)
        _tick(current["origin_tick"])
        h = _transport(current["transport"])
        _integer(h.tick)
        if h.tick != 0 or h.trips or current["departures"]:
            raise ValueError("initialize H at the start of its local clock")
        _integer(h.energy)
        _integer(h.lost)
        for link in h.links.values():
            _integer(link.duration, 1)
            for value in (link.capacity, link.energy, link.loss):
                _integer(value)
            if type(link.available) is not bool:
                raise ValueError("availability must be boolean")
        for location, quantity in h.custody.values():
            _identifiers(location)
            _integer(quantity, 1)
    else:
        people = current["population"]["people"]
        if current["active_departures"] or current["applied"] or any(p["journey"] for p in people.values()):
            raise ValueError("initialize E before travel or reopen the committed journal")
        if not current["transport_keys"].keys() <= people.keys():
            raise ValueError("transport binding without an E identity")
    return asdict(port) | {"state": current, "version": version}


@dataclass(frozen=True)
class PortWrites:
    """Atomic replacements returned by a transition with multiple owners."""
    states: dict[str, dict]


def _apply(state, command, tick, actions=_ACTIONS, payloads=_PAYLOADS):
    if tick < state["clock"]["tick"]:
        raise Refusal("clock_regression")
    action = command["action"]
    kind, schema_uid, transition = actions[action]
    key = command["authority_key"]
    row = _required_port(state, key, kind)
    owner = _owner(state["authorities"], key, Interval(tick, tick + 1), tick)
    if owner.owner_uid != command["owner_uid"]:
        raise Refusal("foreign_owner")
    if row["version"] != command["expected_version"]:
        raise Refusal("stale_version")
    fields = set(command["payload"])
    if fields != payloads[action] and not (action == "advance" and not fields):
        raise Refusal("invalid_payload")
    try:
        updated, fact, reads, dependencies = transition(state, row, command, tick)
    except Refusal:
        raise
    except (ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        raise Refusal("owner_refused") from exc
    return owner, (_read(row, schema_uid), *reads), dependencies, updated, fact


def _previous(state, command):
    row = state["receipts"].get(command["occurrence_uid"])
    if row is None:
        return None
    if canonical(row["command"]) != canonical(command):
        raise Refusal("occurrence_conflict")
    return _receipt(row["receipt"])


class WorldPorts:
    """Single-host reference ports with one P08 commit boundary.

    Owner and actor identities are supplied by the trusted scheduler.
    Applications can inspect owner state through read(), or use observe()
    for audience-scoped facts. Use a connection per writer.
    """

    profile = PROFILE
    actions = _ACTIONS
    payloads = _PAYLOADS
    initial_port = staticmethod(_initial_port)

    def _transition(self, state, command, tick):
        return _apply(state, command, tick, self.actions, self.payloads)

    def __init__(self, path: str | Path, *, expected_anchor: str | None = None,
                 boundary_deltas: bool = False):
        # Both delta producers use the same P08 envelope. The writer may switch
        # producers after reopening without changing any persisted payload.
        self._boundary_deltas = boundary_deltas
        self._store = Store(path)
        try:
            self._store.verify_archive()
            self._anchor = self._store.db.execute(
                "SELECT row_hash FROM checkpoints WHERE seq=0"
            ).fetchone()[0]
            if expected_anchor is not None and expected_anchor != self.source_anchor:
                raise ValueError("source anchor mismatch")
            if self._store.restore().get("profile") != self.profile:
                raise ValueError("unsupported owner-ports profile")
        except BaseException:
            self.close()
            raise

    @classmethod
    def create(cls, path: str | Path, *, world_uid: str, authorities: Iterable[Authority],
               ports: Iterable[Port], checkpoint_period: int = 16,
               boundary_deltas: bool = False) -> "WorldPorts":
        if type(checkpoint_period) is not int or checkpoint_period < 1:
            raise ValueError("invalid checkpoint period")
        _identifiers(world_uid)
        bindings = {}
        for authority in sorted(authorities, key=lambda a: (a.authority_key, a.validity.start)):
            rows = bindings.setdefault(authority.authority_key, [])
            if rows and rows[-1]["validity"]["end"] > authority.validity.start:
                raise ValueError("overlapping authority intervals")
            rows.append(asdict(authority))
        indexed = {}
        instances = set()
        for port in ports:
            _identifiers(port.instance_uid, port.authority_key)
            if port.authority_key in indexed or port.instance_uid in instances:
                raise ValueError("duplicate owner key or port instance")
            if port.authority_key not in bindings:
                raise ValueError("missing port authority")
            indexed[port.authority_key] = cls.initial_port(port)
            instances.add(port.instance_uid)
        identities = set()
        for row in indexed.values():
            if row["kind"] == "E":
                current = row["state"]
                people = set(current["population"]["people"])
                if identities & people:
                    raise ValueError("duplicate E identity across registers")
                identities.update(people)
                for key in current["transport_keys"].values():
                    if _required_port({"ports": indexed}, key, "H")["unit_uid"] != PERSON:
                        raise ValueError("E requires a person transport port")
        initial = {"profile": cls.profile, "time_profile": TIME_PROFILE, "world_uid": world_uid,
                   "authorities": bindings, "ports": indexed, "receipts": {},
                   "clock": {"tick": 0, "microstep": -1}}
        Store(path, create=True, initial=initial, period=checkpoint_period).close()
        return cls(path, boundary_deltas=boundary_deltas)

    def close(self):
        self._store.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def head(self):
        return self._store.head()

    @property
    def source_anchor(self) -> str:
        return self._anchor

    def receipt(self, occurrence_uid: str) -> Receipt | None:
        row = self._store.restore()["receipts"].get(occurrence_uid)
        return _receipt(row["receipt"]) if row else None

    def read(self, authority_key: str) -> dict:
        return self._store.restore()["ports"][authority_key]

    def presence(self, authority_key: str, site: str) -> dict:
        row = _required_port(self._store.restore(), authority_key, "E")
        return _population_view(row["state"]["population"], site)

    def balance(self, authority_key: str, *, tick: int | None = None) -> dict:
        row = self.read(authority_key)
        current = row["state"]
        if row["kind"] == "D":
            _tick(tick)
            reserved = sum(r["quantity"] for r in current["reservations"] if r["start"] <= tick < r["end"])
            return {"unit": row["unit_uid"], "capacity": current["capacity"], "reserved": reserved,
                    "available": current["capacity"] - reserved}
        if row["kind"] == "F":
            return _book_balance(current)
        if row["kind"] == "H":
            return _transport_balance(current, row["unit_uid"])
        raise ValueError("port has no quantitative balance")

    def propose(self, command: Command, *, tick: int) -> Proposal:
        _tick(tick)
        _identifiers(command.occurrence_uid, command.authority_key, command.owner_uid, command.actor_uid)
        _integer(command.expected_version)
        if command.action not in self.actions:
            raise Refusal("unsupported_action")
        if not isinstance(command.payload, dict):
            raise Refusal("invalid_payload")
        if command.permission is not None:
            permission = command.permission
            _identifiers(permission.registry_key, permission.mandate_uid, permission.jurisdiction)
            _integer(permission.expected_version)
        state = self._store.restore()
        return Proposal(canonical(asdict(command)), _next_stamp(state, tick, "propose"),
                        self.source_anchor, canonical(state))

    def resolve(self, proposal: Proposal) -> Resolution:
        if proposal._anchor != self.source_anchor:
            raise Refusal("foreign_proposal")
        state = json.loads(proposal._snapshot)
        command = json.loads(proposal._command)
        if proposal.at != _next_stamp(state, proposal.at.tick, "propose"):
            raise Refusal("invalid_proposal_stamp")
        old = _previous(state, command)
        if old is not None:
            return Resolution(proposal, old.authority, old.reads, old.dependencies, old._fact, old.committed_at)
        owner, reads, dependencies, _, fact = self._transition(state, command, proposal.at.tick)
        return Resolution(proposal, owner, reads, dependencies, canonical(fact), None)

    def engage(self, resolution: Resolution, *, tick: int,
               hook: Callable[[str], None] = _no_fault) -> Receipt:
        _tick(tick)
        proposal = resolution.proposal
        if self.resolve(proposal) != resolution:
            raise Refusal("invalid_resolution")
        command = json.loads(proposal._command)
        before = self._store.restore()
        old = _previous(before, command)
        if old is not None:
            return old
        if tick < proposal.at.tick:
            raise Refusal("clock_regression")
        owner, reads, dependencies, updated, fact = self._transition(before, command, tick)
        if (owner, reads, dependencies) != (resolution.authority, resolution.reads, resolution.dependencies):
            raise Refusal("stale_read")
        committed = _next_stamp(before, tick, "commit")
        occurrence, key = command["occurrence_uid"], command["authority_key"]
        version = before["ports"][key]["version"] + 1
        row = {"world_uid": before["world_uid"], "occurrence_uid": occurrence,
               "action": command["action"], "authority": asdict(owner),
               "reads": [asdict(read) for read in reads],
               "dependencies": [asdict(binding) for binding in dependencies], "proposed_at": asdict(proposal.at),
               "resolved_at": asdict(Stamp(proposal.at.tick, proposal.at.microstep, "resolve")),
               "committed_at": asdict(committed), "version": version, "fact": fact}
        after = deepcopy(before)
        after["clock"] = {"tick": tick, "microstep": committed.microstep}
        writes = updated.states if isinstance(updated, PortWrites) else {key: updated}
        if key not in writes or not writes.keys() <= {key, *(a.authority_key for a in dependencies)}:
            raise ValueError("unbound write")
        for target, value in writes.items():
            port = after["ports"][target]
            if not any(r.authority_key == target and r.version == port["version"] for r in reads):
                raise ValueError("unversioned write")
            port.update(state=value, version=port["version"] + 1)
        after["receipts"][occurrence] = {"command": command, "receipt": row}
        message = {"audience": {command["actor_uid"]: tick},
                   "public": {"schema_uid": OBSERVATIONS, "engagement_schema_uid": ENGAGEMENTS,
                              "occurrence_uid": occurrence, "action": command["action"],
                              "version": version, "committed_at": committed.wire()},
                   "notice": {"id": occurrence, "due": tick}}
        operations = None
        if self._boundary_deltas and self._store.period != 1:
            operations = [["set", ["clock"], after["clock"]],
                          ["set", ["receipts", occurrence], after["receipts"][occurrence]]]
            operations.extend(["set", ["ports", target], after["ports"][target]]
                              for target in sorted(writes))
        try:
            self._store.append(occurrence, before, after, tick, message, hook, operations=operations)
        except ValueError as exc:
            if str(exc) not in {"conflicting occurrence", "stale state or commit date"}:
                raise
            current = self._store.restore()
            old = _previous(current, command)
            if old is not None:
                return old
            self._transition(current, command, tick)
            raise Refusal("snapshot_moved") from exc
        return _receipt(row)

    def notify(self, receipt: Receipt, *, tick: int,
               hook: Callable[[str], None] = _no_fault) -> str:
        _tick(tick)
        row = self._store.restore()["receipts"].get(receipt.occurrence_uid)
        if row is None or _receipt(row["receipt"]) != receipt:
            raise Refusal("uncommitted_receipt")
        outcome = self._store.deliver(receipt.occurrence_uid, tick, hook)
        if outcome != "not-due":
            hook("after_acknowledgement")
        return outcome

    def observe(self, actor_uid: str, *, tick: int) -> list[dict]:
        _identifiers(actor_uid)
        _tick(tick)
        return self._store.visible(actor_uid, tick)
