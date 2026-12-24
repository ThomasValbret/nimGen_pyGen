"""Common causal boundary for the P11 ordinary reservation reference profile.

The scheduler supplies elapsed simulation ticks. The fixture supplies the
authority, availability, mandates and rights. A slot identifies one bounded
capacity in one unit. This profile commits one proposal at a time.
"""

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Callable, Iterable

from ._p08_store import Store, canonical

PROFILE = "LH.P11-ENGINE-00.ordinary-reservation.v1"
TIME_PROFILE = "P03R.time.int64-us.v1"
ENGAGEMENTS = "p02:0e51afcfd1890036"
MANDATES = "p02:ae008fee71b920e4"
RIGHTS = "p02:88e84635d2192ff1"
EXECUTED_ACTIVITIES = "p02:37c2eff01b3b7698"
CALENDAR = "p02:e7f1ff88abbdfe9c"
OBSERVATIONS = "p02:82ebeee0068e4859"
SCHEMA_UIDS = (ENGAGEMENTS, MANDATES, RIGHTS, EXECUTED_ACTIVITIES, CALENDAR, OBSERVATIONS)
MAX_TICK = (1 << 63) - 1


class Refusal(ValueError):
    """A proposal was rejected. Its occurrence remains available."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def _identifiers(*values: str) -> None:
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ValueError("identifiers must be nonempty strings")


def _integer(value: int, minimum: int = 0) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError("expected an exact integer in range")


def _tick(tick: int) -> None:
    _integer(tick)
    if tick > MAX_TICK:
        raise ValueError("tick exceeds the elapsed int64 time profile")


@dataclass(frozen=True)
class Interval:
    start: int
    end: int

    def __post_init__(self):
        _tick(self.start)
        _tick(self.end)
        if self.start >= self.end:
            raise ValueError("expected a nonempty half-open interval")

    def contains(self, tick: int) -> bool:
        return self.start <= tick < self.end

    def covers(self, other: "Interval") -> bool:
        return self.start <= other.start and other.end <= self.end


@dataclass(frozen=True)
class Authority:
    authority_key: str
    owner_uid: str
    source_uid: str
    validity: Interval
    version: int = 0

    def __post_init__(self):
        _identifiers(self.authority_key, self.owner_uid, self.source_uid)
        _integer(self.version)


@dataclass(frozen=True)
class Slot:
    uid: str
    authority_key: str
    interval: Interval
    unit_uid: str
    capacity: int
    version: int = 0

    def __post_init__(self):
        _identifiers(self.uid, self.authority_key, self.unit_uid)
        _integer(self.capacity, 1)
        _integer(self.version)


@dataclass(frozen=True)
class Grant:
    uid: str
    actor_uid: str
    authority_key: str
    validity: Interval
    version: int = 0
    revoked_at: int | None = None

    def __post_init__(self):
        _identifiers(self.uid, self.actor_uid, self.authority_key)
        _integer(self.version)
        if self.revoked_at is not None:
            _tick(self.revoked_at)


@dataclass(frozen=True)
class Reservation:
    occurrence_uid: str
    actor_uid: str
    mandate_uid: str
    right_uid: str
    authority_key: str
    slot_uid: str
    expected_version: int
    unit_uid: str
    quantity: int
    valid_until_tick: int

    def __post_init__(self):
        _identifiers(self.occurrence_uid, self.actor_uid, self.mandate_uid, self.right_uid,
                     self.authority_key, self.slot_uid, self.unit_uid)
        _integer(self.expected_version)
        _integer(self.quantity, 1)
        _tick(self.valid_until_tick)


@dataclass(frozen=True)
class Read:
    schema_uid: str
    instance_uid: str
    authority_key: str
    version: int
    unit_uid: str | None


@dataclass(frozen=True)
class Stamp:
    tick: int
    microstep: int
    phase: str

    def wire(self) -> dict[str, str]:
        return {"tick": str(self.tick), "microstep": str(self.microstep), "phase": self.phase}


@dataclass(frozen=True)
class Proposal:
    request: Reservation
    at: Stamp
    _anchor: str
    _snapshot: bytes


@dataclass(frozen=True)
class Resolution:
    proposal: Proposal
    reads: tuple[Read, ...]
    authority: Authority
    replay: Stamp | None


@dataclass(frozen=True)
class Receipt:
    world_uid: str
    request: Reservation
    authority: Authority
    interval: Interval
    reads: tuple[Read, ...]
    proposed_at: Stamp
    resolved_at: Stamp
    committed_at: Stamp
    available_before: int
    available_after: int

    @property
    def slot_version(self) -> int:
        return self.request.expected_version + 1


def _authority(row: dict) -> Authority:
    return Authority(**{**row, "validity": Interval(**row["validity"])})


def _receipt(row: dict) -> Receipt:
    return Receipt(**{
        **row,
        "request": Reservation(**row["request"]),
        "authority": _authority(row["authority"]),
        "interval": Interval(**row["interval"]),
        "reads": tuple(Read(**read) for read in row["reads"]),
        "proposed_at": Stamp(**row["proposed_at"]),
        "resolved_at": Stamp(**row["resolved_at"]),
        "committed_at": Stamp(**row["committed_at"]),
    })


def _index(rows: Iterable[Slot | Grant]) -> dict:
    by_uid = {}
    for row in rows:
        if row.uid in by_uid:
            raise ValueError(f"duplicate instance UID: {row.uid}")
        by_uid[row.uid] = asdict(row)
    return by_uid


def _owner(authorities: dict, key: str, interval: Interval, tick: int) -> Authority:
    for row in authorities.get(key, ()):
        owner = _authority(row)
        if owner.validity.contains(tick) and owner.validity.covers(interval):
            return owner
    raise Refusal("authority_inactive")


def _grant(rows: dict, uid: str, request: Reservation, tick: int, interval: Interval | None,
           kind: str) -> dict:
    row = rows.get(uid)
    if row is None or row["actor_uid"] != request.actor_uid or row["authority_key"] != request.authority_key:
        raise Refusal(f"{kind}_missing")
    revoked = row["revoked_at"]
    if revoked is not None and (tick >= revoked or (interval and interval.end > revoked)):
        raise Refusal(f"{kind}_revoked")
    validity = Interval(**row["validity"])
    if not validity.contains(tick) or (interval and not validity.covers(interval)):
        raise Refusal(f"{kind}_expired")
    return row


def _previous(state: dict, request: Reservation) -> Receipt | None:
    row = state["reservations"].get(request.occurrence_uid)
    if row is None:
        return None
    if row["request"] != asdict(request):
        raise Refusal("occurrence_conflict")
    return _receipt(row)


def _admit(state: dict, request: Reservation, tick: int) -> tuple[tuple[Read, ...], Authority, dict]:
    if tick < state["clock"]["tick"]:
        raise Refusal("clock_regression")
    if tick > request.valid_until_tick:
        raise Refusal("proposal_expired")
    slot = state["slots"].get(request.slot_uid)
    if slot is None or slot["authority_key"] != request.authority_key:
        raise Refusal("slot_missing")
    interval = Interval(**slot["interval"])
    if tick > interval.start:
        raise Refusal("slot_expired")
    owner = _owner(state["authorities"], request.authority_key, interval, tick)
    mandate = _grant(state["mandates"], request.mandate_uid, request, tick, None, "mandate")
    right = _grant(state["rights"], request.right_uid, request, tick, interval, "right")
    if slot["version"] != request.expected_version:
        raise Refusal("stale_version")
    if slot["unit_uid"] != request.unit_uid:
        raise Refusal("unit_mismatch")
    if request.quantity > slot["capacity"]:
        raise Refusal("insufficient_capacity")
    if request.quantity > slot["available"]:
        raise Refusal("reservation_conflict")
    key = request.authority_key
    reads = (
        Read(CALENDAR, request.slot_uid, key, slot["version"], slot["unit_uid"]),
        Read(MANDATES, request.mandate_uid, key, mandate["version"], None),
        Read(RIGHTS, request.right_uid, key, right["version"], None),
    )
    return reads, owner, slot


def _next_stamp(state: dict, tick: int, phase: str) -> Stamp:
    clock = state["clock"]
    microstep = clock["microstep"] + 1 if tick == clock["tick"] else 0
    return Stamp(tick, microstep, phase)


def _resolution(proposal: Proposal) -> Resolution:
    state = json.loads(proposal._snapshot)
    if proposal.at != _next_stamp(state, proposal.at.tick, "propose"):
        raise Refusal("invalid_proposal_stamp")
    previous = _previous(state, proposal.request)
    if previous:
        return Resolution(proposal, previous.reads, previous.authority, previous.committed_at)
    reads, owner, _ = _admit(state, proposal.request, proposal.at.tick)
    return Resolution(proposal, reads, owner, None)


def _no_fault(stage: str) -> None:
    pass


class WorldBoundary:
    """Single-host reference using P08's journal, recovery and local receipt.

    Use a connection per writer. A concurrent change to an unrelated slot can
    be retried from the same resolution. Conflicting reads must be proposed
    again. Known semantic ties require a policy outside this reference.
    """

    def __init__(self, path: str | Path, *, expected_anchor: str | None = None):
        self._store = Store(path)
        try:
            self._store.verify_archive()
            self._anchor = self._store.db.execute(
                "SELECT row_hash FROM checkpoints WHERE seq=0"
            ).fetchone()[0]
            if expected_anchor is not None and expected_anchor != self._anchor:
                raise ValueError("source anchor mismatch")
            if self._store.restore().get("profile") != PROFILE:
                raise ValueError("unsupported reservation profile")
            self._verify_outbox()
        except BaseException:
            self.close()
            raise

    def _verify_outbox(self) -> None:
        # A durable receipt may precede its acknowledgement during recovery.
        invalid = self._store.db.execute("""
            SELECT 1 FROM journal j
            LEFT JOIN outbox o ON j.occurrence=o.notice AND j.seq=o.seq AND j.stamp=o.due
            WHERE o.notice IS NULL
            UNION ALL
            SELECT 1 FROM outbox o
            LEFT JOIN journal j ON j.occurrence=o.notice AND j.seq=o.seq AND j.stamp=o.due
            LEFT JOIN received r ON r.notice=o.notice AND r.seq=o.seq
            WHERE j.seq IS NULL OR (o.acknowledged=1 AND r.notice IS NULL)
            UNION ALL
            SELECT 1 FROM received r
            LEFT JOIN outbox o ON o.notice=r.notice AND o.seq=r.seq
            WHERE o.notice IS NULL
            LIMIT 1
        """).fetchone()
        if invalid:
            raise ValueError("incomplete durable outbox")

    @classmethod
    def create(cls, path: str | Path, *, world_uid: str, authorities: Iterable[Authority],
               slots: Iterable[Slot], mandates: Iterable[Grant], rights: Iterable[Grant]) -> "WorldBoundary":
        _identifiers(world_uid)
        bindings = {}
        for authority in sorted(authorities, key=lambda a: (a.authority_key, a.validity.start)):
            rows = bindings.setdefault(authority.authority_key, [])
            if rows and rows[-1]["validity"]["end"] > authority.validity.start:
                raise ValueError("overlapping authority intervals")
            rows.append(asdict(authority))
        slots = sorted(slots, key=lambda slot: (slot.authority_key, slot.interval.start))
        slot_rows = _index(slots)
        last_end = {}
        for slot in slots:
            _owner(bindings, slot.authority_key, slot.interval, slot.interval.start)
            if last_end.get(slot.authority_key, 0) > slot.interval.start:
                raise ValueError("overlapping slots for one capacity key")
            last_end[slot.authority_key] = slot.interval.end
            slot_rows[slot.uid]["available"] = slot.capacity
        state = {
            "profile": PROFILE,
            "time_profile": TIME_PROFILE,
            "world_uid": world_uid,
            "clock": {"tick": 0, "microstep": -1},
            "authorities": bindings,
            "slots": slot_rows,
            "mandates": _index(mandates),
            "rights": _index(rights),
            "reservations": {},
        }
        Store(path, create=True, initial=state).close()
        return cls(path)

    def close(self) -> None:
        self._store.close()

    def __enter__(self) -> "WorldBoundary":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    @property
    def source_anchor(self) -> str:
        return self._anchor

    def head(self) -> tuple[int, str, str]:
        """Committed journal length, prefix digest and state digest."""
        return self._store.head()

    def clock(self) -> Stamp:
        clock = self._store.restore()["clock"]
        if clock["microstep"] == -1:
            return Stamp(clock["tick"], 0, "snapshot")
        return Stamp(**clock, phase="commit")

    def propose(self, request: Reservation, *, tick: int) -> Proposal:
        _tick(tick)
        state = self._store.restore()
        return Proposal(request, _next_stamp(state, tick, "propose"), self._anchor, canonical(state))

    def resolve(self, proposal: Proposal) -> Resolution:
        if proposal._anchor != self._anchor:
            raise Refusal("foreign_proposal")
        return _resolution(proposal)

    def engage(self, resolution: Resolution, *, tick: int,
               hook: Callable[[str], None] = _no_fault) -> Receipt:
        """Revalidate and atomically commit. The hook supports fault injection."""
        _tick(tick)
        proposal = resolution.proposal
        if self.resolve(proposal) != resolution:
            raise Refusal("invalid_resolution")
        request = proposal.request
        before = self._store.restore()
        previous = _previous(before, request)
        if previous:
            return previous
        if tick < proposal.at.tick:
            raise Refusal("clock_regression")
        reads, owner, slot = _admit(before, request, tick)
        if reads != resolution.reads or owner != resolution.authority:
            raise Refusal("stale_read")
        committed_at = _next_stamp(before, tick, "commit")
        receipt = Receipt(
            before["world_uid"], request, owner, Interval(**slot["interval"]), reads,
            proposal.at, Stamp(proposal.at.tick, proposal.at.microstep, "resolve"), committed_at,
            slot["available"], slot["available"] - request.quantity,
        )
        after = json.loads(canonical(before))
        after["clock"] = {"tick": tick, "microstep": committed_at.microstep}
        after["slots"][request.slot_uid].update(available=receipt.available_after, version=receipt.slot_version)
        after["reservations"][request.occurrence_uid] = asdict(receipt)
        fact = {
            "audience": {request.actor_uid: tick},
            "public": {
                "schema_uid": OBSERVATIONS,
                "engagement_schema_uid": ENGAGEMENTS,
                "occurrence_uid": request.occurrence_uid,
                "slot_uid": request.slot_uid,
                "owner_uid": owner.owner_uid,
                "quantity": request.quantity,
                "unit_uid": request.unit_uid,
                "committed_at": receipt.committed_at.wire(),
                "notification_at": Stamp(tick, committed_at.microstep, "notify").wire(),
            },
            "notice": {"id": request.occurrence_uid, "due": tick},
        }
        try:
            self._store.append(request.occurrence_uid, before, after, tick, fact, hook)
        except ValueError as exc:
            if str(exc) not in {"conflicting occurrence", "stale state or commit date"}:
                raise
            current = self._store.restore()
            previous = _previous(current, request)
            if previous:
                return previous
            _admit(current, request, tick)
            raise Refusal("snapshot_moved") from exc
        return receipt

    def notify(self, receipt: Receipt, *, tick: int,
               hook: Callable[[str], None] = _no_fault) -> str:
        """Deliver the committed fact to the durable local receiver once."""
        _tick(tick)
        state = self._store.restore()
        if _previous(state, receipt.request) != receipt:
            raise Refusal("uncommitted_receipt")
        return self._store.deliver(receipt.request.occurrence_uid, tick, hook)

    def observe(self, actor_uid: str, *, tick: int) -> list[dict]:
        """Passive, actor-scoped read of committed facts visible by tick."""
        _identifiers(actor_uid)
        _tick(tick)
        return self._store.visible(actor_uid, tick)

    def balance(self, slot_uid: str) -> dict[str, int | str]:
        """Exact balance for one slot and unit, with no cross-unit aggregation."""
        state = self._store.restore()
        slot = state["slots"][slot_uid]
        reserved = sum(row["request"]["quantity"] for row in state["reservations"].values()
                       if row["request"]["slot_uid"] == slot_uid)
        if slot["capacity"] != slot["available"] + reserved:
            raise ValueError("reservation balance mismatch")
        return {key: slot[key] for key in ("unit_uid", "capacity", "available")} | {"reserved": reserved}
