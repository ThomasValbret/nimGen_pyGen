"""Bounded META-02 relation register for one explicit G reference jurisdiction."""

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Callable

from . import _p05g_jurisdiction as g
from ._p08_store import Store, canonical
from .world_boundary import (
    Authority, Interval, Refusal, Stamp, TIME_PROFILE, _identifiers, _next_stamp, _no_fault, _tick,
)

PORT_UID = "p02:08a96af393fe8de0"
PROFILE = "LH.P11-META-02.civil-jurisdiction.reference.v1"


@dataclass(frozen=True)
class InitialFact:
    uid: str
    case_uid: str
    source_uid: str
    tick: int
    observation: str

    def __post_init__(self):
        _identifiers(self.uid, self.case_uid, self.source_uid, self.observation)
        _tick(self.tick)


@dataclass(frozen=True)
class Relation:
    occurrence_uid: str
    actor_uid: str
    mandate_uid: str
    jurisdiction_uid: str
    fact_uid: str
    infraction_uid: str
    sanction_uid: str
    procedure_uid: str

    def __post_init__(self):
        _identifiers(*asdict(self).values())

    def key(self) -> str:
        return canonical([self.fact_uid, self.infraction_uid, self.sanction_uid, self.procedure_uid]).decode()


def _previous(state: dict, relation: Relation) -> dict | None:
    receipt = state["receipts"].get(relation.occurrence_uid)
    if receipt is not None and receipt["relation"] != asdict(relation):
        raise Refusal("occurrence_conflict")
    return receipt


def _admit(state: dict, relation: Relation, tick: int) -> None:
    fact = state["initial_fact"]
    authority = state["authority"]
    if tick < state["clock"]["tick"]:
        raise Refusal("clock_regression")
    if relation.fact_uid != fact["uid"] or tick < fact["tick"]:
        raise Refusal("fact_unavailable")
    if relation.jurisdiction_uid != state["jurisdiction_uid"]:
        raise Refusal("outside_jurisdiction")
    if not Interval(**authority["validity"]).contains(tick):
        raise Refusal("authority_inactive")
    target = fact["case_uid"]
    scope = (state["act_uid"], relation.jurisdiction_uid, target)
    if not g.competence(state["rule"], state["mandates"], relation.mandate_uid, relation.actor_uid, *scope, tick):
        raise Refusal("competence_denied")
    if target not in g.rights_at(state["rights"], relation.actor_uid, tick, relation.jurisdiction_uid):
        raise Refusal("right_missing")


class CivilJurisdiction:
    """Store a dated relation and an immutable fact under a declared owner.

    The supplied G rule and mandate ledger are a reference snapshot. The
    scheduler provides elapsed ticks. Each process uses its own connection.
    """

    @classmethod
    def create(cls, path: str | Path, *, world_uid: str, authority: Authority,
               jurisdiction_uid: str, act_uid: str, initial_fact: InitialFact,
               rule: dict, mandates: dict, rights: list) -> "CivilJurisdiction":
        _identifiers(world_uid, jurisdiction_uid, act_uid)
        if authority.authority_key != initial_fact.case_uid:
            raise ValueError("authority does not identify this case register")
        for mandate in mandates.values():
            if mandate.get("parent") is None and mandate["principal"] != authority.owner_uid:
                raise ValueError("root mandate has a different owner")
        state = {
            "profile": PROFILE,
            "time_profile": TIME_PROFILE,
            "world_uid": world_uid,
            "jurisdiction_uid": jurisdiction_uid,
            "act_uid": act_uid,
            "authority": asdict(authority),
            "initial_fact": asdict(initial_fact),
            "rule": rule,
            "mandates": mandates,
            "rights": rights,
            "clock": {"tick": 0, "microstep": -1},
            "receipts": {},
            "relation_occurrences": {},
        }
        canonical(state)
        Store(path, create=True, initial=state).close()
        return cls(path)

    def __init__(self, path: str | Path, *, expected_anchor: str | None = None):
        self._store = Store(path)
        try:
            self._store.verify_archive()
            self._anchor = self._store.db.execute(
                "SELECT row_hash FROM checkpoints WHERE seq=0"
            ).fetchone()[0]
            if expected_anchor is not None and self._anchor != expected_anchor:
                raise ValueError("source anchor mismatch")
            if self._store.restore().get("profile") != PROFILE:
                raise ValueError("unsupported civil jurisdiction profile")
        except BaseException:
            self._store.close()
            raise

    def __enter__(self) -> "CivilJurisdiction":
        return self

    def __exit__(self, *exc):
        self._store.close()

    @property
    def source_anchor(self) -> str:
        return self._anchor

    def head(self) -> tuple[int, str, str]:
        return self._store.head()

    def initial_fact(self) -> InitialFact:
        return InitialFact(**self._store.restore()["initial_fact"])

    def qualify(self, relation: Relation, *, tick: int) -> Authority:
        """Read competence at this tick. The commit evaluates it again."""
        _tick(tick)
        state = self._store.restore()
        _admit(state, relation, tick)
        owner = state["authority"]
        return Authority(**(owner | {"validity": Interval(**owner["validity"])}))

    def commit(self, relation: Relation, *, tick: int,
               hook: Callable[[str], None] = _no_fault) -> dict:
        """Append once or return the original receipt for the same occurrence."""
        _tick(tick)
        before = self._store.restore()
        previous = _previous(before, relation)
        if previous is not None:
            return previous
        _admit(before, relation, tick)
        key = relation.key()
        if key in before["relation_occurrences"]:
            raise Refusal("relation_already_committed")
        stamp: Stamp = _next_stamp(before, tick, "commit")
        receipt = {
            "schema_uid": PORT_UID,
            "world_uid": before["world_uid"],
            "source_anchor": self.source_anchor,
            "authority": before["authority"],
            "committed_at": stamp.wire(),
            "relation": asdict(relation),
        }
        after = json.loads(canonical(before))
        after["clock"] = {"tick": stamp.tick, "microstep": stamp.microstep}
        after["receipts"][relation.occurrence_uid] = receipt
        after["relation_occurrences"][key] = relation.occurrence_uid
        fact = {"kind": "civil_relation_committed", "receipt": receipt}
        try:
            self._store.append(relation.occurrence_uid, before, after, tick, fact, hook)
        except ValueError as exc:
            if str(exc) not in {"conflicting occurrence", "stale state or commit date"}:
                raise
            current = self._store.restore()
            previous = _previous(current, relation)
            if previous is not None:
                return previous
            _admit(current, relation, tick)
            if key in current["relation_occurrences"]:
                raise Refusal("relation_already_committed") from exc
            raise Refusal("snapshot_moved") from exc
        return receipt
