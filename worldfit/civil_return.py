"""Join an attested civil prefix to an explicitly authorised D activity."""

from copy import deepcopy
from dataclasses import asdict

from . import _p05j_civil_return as reference
from . import world_ports as ports
from .civil_sequence import PORT_UID as CASES, decode_cases, encode_cases
from .world_boundary import CALENDAR, OBSERVATIONS, Interval, Read, Refusal, _identifiers, _tick
from .world_circuits import ACTIVITY, WorldCircuits

CONSENT = "p02:1ec40e040c798896"
MESSAGES = "p02:b6974476840d81a4"
PROFILE = "LH.EXP-03.civil-return.reference.v1"


def _cases(row):
    return decode_cases(row["state"]["civil_cases"].encode())


def _import_prefix(_state, row, command, tick):
    current = row["state"]
    source = current["civil_source"]
    decision = command["action"] == "record_civil_decision"
    phase = "decision" if decision else "effect"
    uid = source[phase + "_uid"]
    if (command["occurrence_uid"] != uid or tick != source[phase + "_tick"]
            or command["actor_uid"] != command["owner_uid"]):
        raise Refusal("civil_source_mismatch")

    cases = _cases(row)
    if decision:
        if cases:
            raise Refusal("civil_decision_already_recorded")
        cases = [{"id": source["case_uid"], "source_uid": source["source_uid"],
                  "decision_uid": uid, "decision": source["decision"]}]
    else:
        if not cases or "effect_uid" in cases[0]:
            raise Refusal("civil_effect_without_pending_decision")
        cases[0].update(effect_uid=uid, effect=source["effect"])

    fact = {"case_uid": source["case_uid"], "source_uid": source["source_uid"],
            "decision_uid": source["decision_uid"], phase: source[phase]}
    if not decision:
        fact["notice"] = {"origin": uid, "receiver": source["recipient_uid"],
                          "due_tick": source["due_tick"]}
    return current | {"civil_cases": encode_cases(cases).decode(), "version": row["version"] + 1}, fact, (), ()


def _receive(state, row, command, tick):
    current = row["state"]
    g = ports._required_port(state, current["registry_key"], "G")
    gm = g["state"]["civil_source"]
    actor, origin = command["actor_uid"], command["payload"]["origin"]
    if actor != gm["recipient_uid"]:
        raise Refusal("outside_notice_audience")
    cases = _cases(g)
    if not cases or origin != cases[0].get("effect_uid") or origin not in state["receipts"]:
        raise Refusal("notice_unavailable")
    if tick < gm["due_tick"]:
        raise Refusal("notice_not_due")
    # The committed G effect supplies the content. The receiver supplies its
    # delivery tick; a transport copy cannot change the proposition or value.
    observation = reference.Receipt(origin, actor, "effective", "civil", True, gm["due_tick"], tick)
    ledger = tuple(reference.Receipt(**r["observation"]) for r in current["civil_receipts"].values())
    _, new = reference.evidence_accept(ledger, observation, tick)
    if not new:
        raise Refusal("notice_already_received")
    fact = {"case_uid": gm["case_uid"], "source_uid": gm["source_uid"],
            "decision_uid": gm["decision_uid"], "observation": asdict(observation)}
    receipts = current["civil_receipts"] | {command["occurrence_uid"]: fact}
    effect = state["receipts"][origin]["receipt"]
    return current | {"civil_receipts": receipts}, fact, (ports._read(g, MESSAGES),), (
        ports._authority(effect["authority"]),)


def _activity(state, row, command, tick):
    current, data = row["state"], command["payload"]
    binding = current["civil_binding"]
    c = ports._required_port(state, binding["receiver_key"], "C")
    receipt_uid = data["receipt_uid"]
    received = c["state"]["civil_receipts"].get(receipt_uid)
    actor = command["actor_uid"]
    if received is None or received["observation"]["receiver"] != actor:
        raise Refusal("addressed_receipt_missing")

    registry_key = c["state"]["registry_key"]
    g = ports._required_port(state, registry_key, "G")
    scope = g["state"]["civil_source"]
    permission = command.get("permission")
    if (permission is None or permission["registry_key"] != registry_key
            or permission["mandate_uid"] != binding["mandate_uid"]
            or permission["jurisdiction"] != scope["jurisdiction"]):
        raise Refusal("civil_mandate_mismatch")

    consent = binding["consent"]
    if (consent["target"] != row["instance_uid"] or consent["occurrence_uid"] != command["occurrence_uid"]
            or not reference.permission(consent, actor, "activity", tick)):
        raise Refusal("civil_consent_missing")
    if data["start"] != tick or data["end"] > consent["end"]:
        raise Refusal("civil_activity_outside_consent")
    _identifiers(data["attestation_uid"])
    if current["civil_activity"] is not None:
        raise Refusal("civil_activity_already_recorded")

    # D owns capacity and the activity. ENGINE-01 checks the effective G right
    # and competence on this interval, using the permission version supplied
    # by the caller. WorldPorts repeats all reads at engage.
    updated, fact, reads, dependencies = ports._reserve_slot(state, row, command, tick)
    c_receipt = state["receipts"][receipt_uid]["receipt"]
    activity = {
        "occurrence_uid": command["occurrence_uid"], "actor_uid": actor,
        "attestation_uid": data["attestation_uid"], "notice_receipt_uid": receipt_uid,
        "consent_source_uid": consent["source_uid"], "consent_issuer_uid": consent["issuer_uid"],
        "mandate_uid": permission["mandate_uid"], "jurisdiction": permission["jurisdiction"],
        "mandate_principal_uid": g["state"]["mandates"][permission["mandate_uid"]]["principal"],
        "decision_uid": received["decision_uid"], "effect_uid": received["observation"]["origin"],
        "case_uid": received["case_uid"], "source_uid": received["source_uid"],
    }
    return updated | {"civil_activity": activity}, fact | {"activity": activity}, (
        ports._read(row, CALENDAR),
        Read(CONSENT, row["instance_uid"], row["authority_key"], row["version"], None),
        ports._read(c, OBSERVATIONS), *reads
    ), (ports._authority(c_receipt["authority"]), *dependencies)


class CivilReturn(WorldCircuits):
    """Bounded reference adapter. Scheduler inputs and source attestations are trusted."""

    profile = PROFILE
    actions = WorldCircuits.actions | {
        "record_civil_decision": ("G", CASES, _import_prefix),
        "record_civil_effect": ("G", CASES, _import_prefix),
        "receive_civil_notice": ("C", OBSERVATIONS, _receive),
        "civil_activity": ("D", ACTIVITY, _activity),
    }
    payloads = WorldCircuits.payloads | {
        "record_civil_decision": set(),
        "record_civil_effect": set(),
        "receive_civil_notice": {"origin"},
        "civil_activity": ports._PAYLOADS["reserve_slot"] | {"receipt_uid", "attestation_uid"},
    }

    @classmethod
    def create(cls, path, *, world_uid, authorities, ports):
        ports = tuple(ports)
        case_registries = {port.authority_key for port in ports
                           if port.kind == "G" and "civil_source" in port.state}
        receivers = {port.authority_key: port.state["registry_key"] for port in ports if port.kind == "C"}
        activities = [port.state["civil_binding"]["receiver_key"] for port in ports
                      if port.kind == "D" and "civil_binding" in port.state]
        if (len(receivers) != len(set(receivers.values()))
                or not set(receivers.values()) <= case_registries
                or len(activities) != len(set(activities))
                or not set(activities) <= receivers.keys()):
            raise ValueError("ambiguous civil registry, receiver or agenda binding")
        return super().create(path, world_uid=world_uid, authorities=authorities, ports=ports)

    @staticmethod
    def initial_port(port):
        config = deepcopy(port.state)
        if port.kind == "C":
            _identifiers(config["registry_key"])
            if port.unit_uid is not None or set(config) != {"registry_key"}:
                raise ValueError("declare only the source registry of an empty C port")
            return asdict(port) | {"state": config | {"civil_receipts": {}}, "version": 0}
        row = WorldCircuits.initial_port(port)
        current = row["state"]
        if port.kind == "G" and "civil_source" in current:
            source = current["civil_source"]
            _identifiers(*(source[key] for key in ("source_uid", "case_uid", "decision_uid",
                                                  "effect_uid", "recipient_uid", "jurisdiction")))
            for key in ("decision_tick", "effect_tick", "due_tick"):
                _tick(source[key])
            if (source["decision_uid"] == source["effect_uid"]
                    or not source["decision_tick"] <= source["effect_tick"] <= source["due_tick"]
                    or not all(isinstance(source[key], dict) and source[key] for key in ("decision", "effect"))):
                raise ValueError("invalid attested civil prefix")
            current["civil_cases"] = encode_cases([]).decode()
        if port.kind == "D" and "civil_binding" in current:
            binding = current["civil_binding"]
            consent = binding["consent"]
            _identifiers(binding["receiver_key"], binding["mandate_uid"],
                         *(consent[key] for key in ("source_uid", "issuer_uid", "holder",
                                                    "purpose", "target", "occurrence_uid")))
            Interval(consent["start"], consent["end"])
            if type(consent["revoked"]) is not bool:
                raise ValueError("consent revocation must be explicit")
            current["civil_activity"] = None
        return row

    def _transition(self, state, command, tick):
        row = state["ports"].get(command["authority_key"])
        if (row is not None and "civil_binding" in row["state"]
                and command["action"] in {"reserve_slot", "enroll"}):
            raise Refusal("civil_activity_required")
        return super()._transition(state, command, tick)

    def cases(self, registry_key):
        """Read the ordered snapshot as the trusted registry operator."""
        return _cases(self.read(registry_key))

    def civil_view(self, receiver_key, actor_uid, *, tick):
        """Return only delivered civil information addressed to this actor."""
        _identifiers(actor_uid)
        _tick(tick)
        row = ports._required_port(self._store.restore(), receiver_key, "C")
        return [r for r in row["state"]["civil_receipts"].values()
                if r["observation"]["receiver"] == actor_uid and r["observation"]["delivery_tick"] <= tick]
