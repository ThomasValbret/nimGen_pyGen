"""EXP-06 contracts for receipt evidence and ordinal observations."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal

from .world_boundary import MAX_TICK, Interval


OPENESM_SCALES = {
    item: 7 for item in (
        "feel_loved", "rely_on", "need_love", "share_feelings", "keep_distance", "closeness_nervous",
    )
} | {item: 5 for item in ("reappraisal", "rumination", "suppression")}


def _require_ids(*uids: str) -> None:
    if any(not isinstance(uid, str) or not uid.strip() for uid in uids):
        raise ValueError("unbound identifier")


def _require_tick(tick: int) -> None:
    if type(tick) is not int or not 0 <= tick <= MAX_TICK:
        raise ValueError("invalid elapsed tick")


@dataclass(frozen=True)
class FeedbackAddress:
    receiver_uid: str
    subject_uid: str
    domain_uid: str
    version: int

    def __post_init__(self):
        _require_ids(self.receiver_uid, self.subject_uid, self.domain_uid)
        if type(self.version) is not int or self.version < 0:
            raise ValueError("invalid address version")


@dataclass(frozen=True)
class FeedbackDelivery:
    address: FeedbackAddress
    origin_uid: str
    proposition_uid: str
    delivery_uid: str
    reported_value: bool
    issued_at: int
    received_at: int | None

    def __post_init__(self):
        _require_ids(self.origin_uid, self.proposition_uid, self.delivery_uid)
        if type(self.reported_value) is not bool:
            raise ValueError("expected a binary report")
        _require_tick(self.issued_at)
        if self.received_at is not None:
            _require_tick(self.received_at)
            if self.received_at < self.issued_at:
                raise ValueError("receipt precedes issue")


@dataclass(frozen=True)
class FeedbackView:
    first_receipts: tuple[FeedbackDelivery, ...]
    copies: tuple[FeedbackDelivery, ...]


def feedback_as_of(deliveries: Iterable[FeedbackDelivery], *, address: FeedbackAddress,
                   tick: int) -> FeedbackView:
    """Project dated receipts for one address without assigning evidential weight.

    The caller supplies the receipt journal and the address already resolved by
    its owner. A missing receipt is excluded from the view and stays in the input.
    """
    _require_tick(tick)
    visible = sorted(
        (row for row in deliveries
         if row.address == address and row.received_at is not None and row.received_at <= tick),
        key=lambda row: (row.received_at, row.delivery_uid),
    )
    by_delivery = {}
    first_by_provenance = {}
    copies = []
    for row in visible:
        previous_delivery = by_delivery.get(row.delivery_uid)
        if previous_delivery is not None:
            if previous_delivery != row:
                raise ValueError("conflicting delivery identity")
            continue
        by_delivery[row.delivery_uid] = row
        provenance = (row.origin_uid, row.proposition_uid)
        first = first_by_provenance.get(provenance)
        if first is None:
            first_by_provenance[provenance] = row
        elif (first.reported_value, first.issued_at) != (row.reported_value, row.issued_at):
            raise ValueError("conflicting feedback provenance")
        else:
            copies.append(row)
    return FeedbackView(tuple(first_by_provenance.values()), tuple(copies))


@dataclass(frozen=True)
class OrdinalObservation:
    """One item in an openESM 0054 questionnaire block, including missing items."""

    participant_uid: str
    block_uid: str
    item: str
    value: int | None
    questionnaire_elapsed_hours: Decimal | None
    missing_reason: str | None = None

    def __post_init__(self):
        _require_ids(self.participant_uid, self.block_uid)
        upper = OPENESM_SCALES.get(self.item)
        if upper is None:
            raise ValueError("unknown openESM item")
        if self.value is not None:
            if type(self.value) is not int or not 1 <= self.value <= upper:
                raise ValueError("value outside the qualified ordinal scale")
            if self.missing_reason is not None:
                raise ValueError("missingness reason on a present item")
        elif self.missing_reason is not None:
            _require_ids(self.missing_reason)
        hours = self.questionnaire_elapsed_hours
        if hours is not None and (not isinstance(hours, Decimal) or not hours.is_finite() or hours < 0):
            raise ValueError("invalid questionnaire elapsed hours")


@dataclass(frozen=True)
class Episode:
    unit_uid: str
    episode_uid: str
    person_uids: tuple[str, ...]
    period: Interval

    def __post_init__(self):
        _require_ids(self.unit_uid, self.episode_uid, *self.person_uids)
        if not self.person_uids:
            raise ValueError("episode has no participant identities")


def require_held_out(development: Iterable[Episode], evaluation: Iterable[Episode]) -> None:
    """Reject overlaps in the declared units, episodes, people and periods."""
    development, evaluation = tuple(development), tuple(evaluation)
    if not development or not evaluation:
        raise ValueError("development and evaluation episodes are both required")
    for field in ("unit_uid", "episode_uid"):
        if {getattr(row, field) for row in development} & {getattr(row, field) for row in evaluation}:
            raise ValueError(f"shared {field}")
    if {uid for row in development for uid in row.person_uids} & {
        uid for row in evaluation for uid in row.person_uids
    }:
        raise ValueError("shared person_uid")
    periods = [sorted((row.period for row in part), key=lambda period: period.start)
               for part in (development, evaluation)]
    dev_index = eval_index = 0
    while dev_index < len(periods[0]) and eval_index < len(periods[1]):
        dev_period, eval_period = periods[0][dev_index], periods[1][eval_index]
        if dev_period.end <= eval_period.start:
            dev_index += 1
        elif eval_period.end <= dev_period.start:
            eval_index += 1
        else:
            raise ValueError("overlapping periods")
