"""Versioned reference wire format for commun.affaires_en_instance."""

import json

from ._p08_store import canonical


PORT_UID = "p02:3f39616a4b90fca7"
SCHEMA = "LH.P11.civil_sequence.v1"


def _validate_json(value):
    if type(value) is list:
        for item in value:
            _validate_json(item)
    elif type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise ValueError("JSON object keys must be strings")
            _validate_json(item)
    elif value is not None and type(value) not in (str, bool, int, float):
        raise ValueError("case fields must be JSON values")


def _unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON member")
        result[key] = value
    return result


def encode_cases(cases: list[dict]) -> bytes:
    """Write a JSON snapshot in the caller's order, with opaque case fields."""
    if type(cases) is not list:
        raise ValueError("cases must be an ordered array")
    seen = set()
    for case in cases:
        if type(case) is not dict:
            raise ValueError("case must be an object")
        uid = case.get("id")
        if type(uid) is not str or not uid:
            raise ValueError("case id must be a nonempty string")
        if uid in seen:
            raise ValueError("duplicate case id")
        seen.add(uid)
    _validate_json(cases)
    return canonical({"schema": SCHEMA, "port_uid": PORT_UID, "cases": cases})


def decode_cases(raw: bytes) -> list[dict]:
    """Read an independent snapshot, preserving all case values and positions."""
    envelope = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_members)
    if (
        type(envelope) is not dict
        or envelope.keys() != {"schema", "port_uid", "cases"}
        or envelope["schema"] != SCHEMA
        or envelope["port_uid"] != PORT_UID
    ):
        raise ValueError("unsupported civil sequence envelope")
    cases = envelope["cases"]
    if encode_cases(cases) != raw:
        raise ValueError("noncanonical civil sequence encoding")
    return cases
