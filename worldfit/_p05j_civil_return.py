"""P05-J receipt and consent predicates, within their reference domains."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Receipt:
    origin: str
    receiver: str
    proposition: str
    domain: str
    value: bool
    due_tick: int
    delivery_tick: int

    def key(self):
        return self.origin,self.receiver,self.proposition,self.domain


def evidence_accept(previous, r, now):
    # exact provenance key; different origin is NOT automatically independence
    if not all(type(t) is int and t>=0 for t in (now,r.due_tick,r.delivery_tick)):
        raise ValueError('invalid time')
    if r.delivery_tick<r.due_tick or now<r.delivery_tick:
        raise ValueError('premature evidence')
    if type(r.value) is not bool or not all(r.key()): raise ValueError('invalid receipt')
    for old in previous:
        if old.key()==r.key():
            if old.value!=r.value: raise ValueError('conflicting provenance; resolve explicitly')
            return tuple(previous),False
    return tuple(previous)+(r,),True


def permission(token, actor, purpose, tick):
    return bool(token and token["holder"] == actor and token["purpose"] == purpose
                and token["start"] <= tick < token["end"] and not token["revoked"])
