"""P11-ENGINE-04 composition for an attested service handover.

The registry supplies an instance adjudication and an existing instrument
inventory. The journal applies it and preserves the institutional debtor.
The physical operator supplies restoration conditions as a separate act.
"""

from . import _p05j_g as registry, world_ports as ports
from .civil_return import CivilReturn
from .shared_agenda import KIND as AGENDA
from .world_boundary import ENGAGEMENTS, Interval, Refusal, _identifiers, _integer, _owner, _tick
from .world_circuits import ACTIVITY
from .world_services import NETWORK, SERVICE, SET, WorldServices, _project, _set_conditions

HANDOVER = "services.handover"
RESUME = "services.resume"
TITLE = "p02:3281e504fb0a8002"


def _handover(state, row, command, tick):
    current = row["state"]
    binding = current.get("service_succession")
    if binding is None:
        raise Refusal("succession_unqualified")
    order = binding["adjudication"]
    service = ports._required_port(state, binding["service_key"], SERVICE)
    title, site = service["instance_uid"], binding["site"]
    if current.get("service_handover") is not None:
        raise Refusal("succession_already_applied")
    if (command["occurrence_uid"] != order["occurrence_uid"]
            or tick < order["effective_tick"]
            or current["titles"][title] != order["previous_holder"]):
        raise Refusal("succession_attestation_mismatch")

    permission = command.get("permission")
    if permission is None or (permission["registry_key"], permission["jurisdiction"]) != (
        row["authority_key"], current["civil_source"]["jurisdiction"],
    ):
        raise Refusal("succession_jurisdiction_missing")
    reads, dependencies = ports._authorize(state, command, title, tick)

    activity = ports._required_port(state, binding["activity_key"], "D")
    act = activity["state"]["civil_activity"]
    if act is None or act["occurrence_uid"] != order["activity_uid"]:
        raise Refusal("succession_activity_missing")
    act_receipt = state["receipts"][act["occurrence_uid"]]["receipt"]

    supply = service["state"]["sites"][site]
    outage = state["receipts"].get(order["outage_uid"])
    if (supply["receipt"] != order["outage_uid"] or outage is None
            or outage["receipt"]["action"] != SET or outage["command"]["authority_key"] != binding["service_key"]
            or outage["receipt"]["fact"]["site"] != site):
        raise Refusal("succession_outage_missing")
    before = outage["receipt"]["fact"]["previous"]
    if not _project(site, before, False)["habitable"] or _project(site, supply, False)["habitable"]:
        raise Refusal("succession_outage_unconfirmed")
    operator = _owner(state["authorities"], service["authority_key"], Interval(tick, tick + 1), tick)
    updated = registry.succession(current, row["version"], title, order["candidates"], order["successor_uid"])
    fact = {
        "adjudication_uid": order["source_uid"], "activity_uid": act["occurrence_uid"],
        "notice_uid": act["notice_receipt_uid"], "case_uid": act["case_uid"],
        "outage_uid": order["outage_uid"], "service_uid": title, "site": site,
        "institution_uid": binding["institution_uid"], "previous_holder": order["previous_holder"],
        "holder": updated["titles"][title], "instruments": binding["instruments"],
    }
    return updated | {"service_handover": command["occurrence_uid"]}, fact, (
        *reads, ports._read(row, ENGAGEMENTS), ports._read(activity, ACTIVITY),
        ports._read(service, NETWORK),
    ), (*dependencies, ports._authority(act_receipt["authority"]), operator)


def _resume(state, row, command, tick):
    data = command["payload"]
    agenda = ports._required_port(state, row["state"]["agenda_key"], AGENDA)
    g = ports._required_port(state, agenda["state"]["registry_key"], "G")
    binding = g["state"].get("service_succession")
    committed = g["state"].get("service_handover")
    if (binding is None or committed is None or committed != data["handover_uid"]
            or (binding["service_key"], binding["site"]) != (row["authority_key"], data["site"])):
        raise Refusal("service_handover_missing")
    handover = state["receipts"][data["handover_uid"]]["receipt"]["fact"]
    if command["actor_uid"] != g["state"]["titles"][row["instance_uid"]]:
        raise Refusal("service_holder_mismatch")
    if row["state"]["sites"][data["site"]]["receipt"] != handover["outage_uid"]:
        raise Refusal("service_outage_changed")
    updated, fact, reads, dependencies = _set_conditions(state, row, command, tick)
    if not _project(data["site"], fact["conditions"], False)["habitable"]:
        raise Refusal("restoration_unconfirmed")
    outage_tick = state["receipts"][handover["outage_uid"]]["receipt"]["committed_at"]["tick"]
    return updated, fact | {
        "handover_uid": data["handover_uid"], "outage_uid": handover["outage_uid"],
        "service_uid": handover["service_uid"], "interruption_us": tick - outage_tick,
    }, (*reads, ports._read(g, TITLE)), dependencies


class InstitutionalServices(WorldServices, CivilReturn):
    """Join IMP-02 and EXP-03 in one journal, optionally with one attested handover."""

    profile = "LH.P11-ENGINE-04.institutional-services-reference.v1"
    actions = CivilReturn.actions | WorldServices.actions | {
        HANDOVER: ("G", TITLE, _handover), RESUME: (SERVICE, NETWORK, _resume),
    }
    payloads = CivilReturn.payloads | WorldServices.payloads | {
        HANDOVER: set(), RESUME: WorldServices.payloads[SET] | {"handover_uid"},
    }

    @classmethod
    def create(cls, path, *, world_uid, authorities, ports):
        items = tuple(ports)
        indexed = {port.authority_key: port for port in items}
        for g in items:
            if g.kind != "G" or "service_succession" not in g.state:
                continue
            binding = g.state["service_succession"]
            order = binding["adjudication"]
            if not isinstance(order["candidates"], list) or not isinstance(order["instrument_uids"], list):
                raise ValueError("declare candidates and covered instruments as lists")
            service = indexed[binding["service_key"]]
            agenda = indexed[service.state["agenda_key"]]
            activity = indexed[binding["activity_key"]]
            civil = activity.state["civil_binding"]
            receiver = indexed[civil["receiver_key"]]
            _identifiers(binding["institution_uid"], binding["site"], order["source_uid"], order["occurrence_uid"],
                         order["previous_holder"], order["successor_uid"], order["outage_uid"],
                         order["activity_uid"], *order["candidates"], *binding["instruments"])
            _tick(order["effective_tick"])
            if (service.kind != SERVICE or agenda.kind != AGENDA or activity.kind != "D" or receiver.kind != "C"
                    or g.authority_key != agenda.state["registry_key"]
                    or g.authority_key != receiver.state["registry_key"]
                    or agenda.state["jurisdiction"] != g.state["civil_source"]["jurisdiction"]
                    or order["activity_uid"] != civil["consent"]["occurrence_uid"]
                    or binding["site"] not in service.state["sites"]
                    or "service_handover" in g.state
                    or g.state["titles"][service.instance_uid] != order["previous_holder"]
                    or order["previous_holder"] == order["successor_uid"]
                    or not binding["instruments"]
                    or sorted(order["instrument_uids"]) != sorted(binding["instruments"])):
                raise ValueError("unqualified service succession binding")
            for instrument in binding["instruments"].values():
                _identifiers(instrument["source_uid"], instrument["creditor_uid"], instrument["unit_uid"])
                _integer(instrument["principal"], 1)
                _tick(instrument["due_tick"])
                if instrument["debtor_uid"] != binding["institution_uid"]:
                    raise ValueError("instrument debtor differs from the continuing institution")
        return super().create(path, world_uid=world_uid, authorities=authorities, ports=items)

    @staticmethod
    def initial_port(port):
        if port.kind in {"C", "D", "G"}:
            return CivilReturn.initial_port(port)
        return WorldServices.initial_port(port)
