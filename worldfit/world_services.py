"""IMP-02 reference composition on the shared agenda and P08 journal.

The composition root binds completed dwellings, the service operator and the
offers that require those services. Existing P07 homes, work and obligations
remain under D.social. This profile supplies no allocation or succession rule.
"""

from dataclasses import asdict

from . import _p05j_h as infrastructure, world_ports as ports
from .shared_agenda import HOUR_US, KIND as AGENDA, RESERVE, STEP, SharedAgenda
from .social_life import SocialWorld
from .world_boundary import CALENDAR, Interval, Refusal, _identifiers, _integer, _owner

NETWORK = "p02:a0d471cce587ed78"
SERVICE = "H.service"
SET = "services.set_conditions"
INSPECT = "services.inspect"


def _agenda(state, service):
    return ports._required_port(state, service["state"]["agenda_key"], AGENDA)


def _permission(state, service, command, site, tick):
    binding = _agenda(state, service)["state"]
    permission = command.get("permission")
    if permission is not None and (permission["registry_key"], permission["jurisdiction"]) != (
        binding["registry_key"], binding["jurisdiction"]
    ):
        raise Refusal("wrong_jurisdiction")
    return ports._authorize(state, command, site, tick)


def _project(uid, supply, occupied):
    status = infrastructure.service_projection(supply["supply_w"], supply["pump_w"], supply["road_open"])
    ready = {uid} if not status["inhabitability_reasons"] else set()
    habitable, vacant = infrastructure.dwelling_views({uid}, ready, {uid} if occupied else set())
    return status | {"habitable": uid in habitable, "vacant": uid in vacant, "occupied": occupied}


def _set_conditions(state, row, command, tick):
    data = command["payload"]
    site = data["site"]
    current = row["state"]
    if site not in current["sites"]:
        raise Refusal("unbound_dwelling")
    reads, dependencies = _permission(state, row, command, site, tick)
    _integer(data["supply_w"])
    if type(data["road_open"]) is not bool:
        raise Refusal("invalid_service_conditions")
    updated = current["sites"][site] | {"supply_w": data["supply_w"], "road_open": data["road_open"],
                                        "receipt": command["occurrence_uid"]}
    return (current | {"sites": current["sites"] | {site: updated}},
            {"site": site, "previous": current["sites"][site], "conditions": updated}, reads, dependencies)


def _service(state):
    return next(row for row in state["ports"].values() if row["kind"] == SERVICE)


def _inspect(state, agenda, command, tick):
    service = _service(state)
    site = command["payload"]["site"]
    if site not in service["state"]["sites"]:
        raise Refusal("unbound_dwelling")
    reads, dependencies = _permission(state, service, command, site, tick)
    binding = agenda["state"]
    snapshot = binding["snapshot"]
    person = snapshot["persons"].get(command["actor_uid"])
    owner = _owner(state["authorities"], service["authority_key"], Interval(tick, tick + 1), tick)
    if tick != binding["origin_tick"] + snapshot["tick"] * HOUR_US:
        raise Refusal("presence_time_unqualified")
    if (person is None or not person["alive"] or person["home"] != site or person["position"] != site
            or command["actor_uid"] in snapshot["environment"]["social_life"]["journeys"]):
        raise Refusal("resident_not_present")
    supply = service["state"]["sites"][site]
    local = _project(site, supply, occupied=True)
    view = {"site": site, "water": local["water"], "maintenance_access": local["maintenance_access"]}
    # Journal the observation under D. The H conditions and version are unchanged.
    return binding, {"view": view, "source_receipt": supply["receipt"]}, (
        *reads, ports._read(service, NETWORK),
    ), (*dependencies, owner)


class WorldServices(SharedAgenda):
    """D.social and a separately owned H service on a single reference journal."""

    profile = "LH.P11-IMP-02.world-services-reference.v1"
    actions = SharedAgenda.actions | {SET: (SERVICE, NETWORK, _set_conditions),
                                      INSPECT: (AGENDA, CALENDAR, _inspect)}
    payloads = SharedAgenda.payloads | {SET: {"site", "supply_w", "road_open"}, INSPECT: {"site"}}

    @classmethod
    def create(cls, path, *, world_uid, authorities, ports):
        items = tuple(ports)
        agenda = [port for port in items if port.kind == AGENDA]
        service = [port for port in items if port.kind == SERVICE]
        if len(agenda) != 1 or len(service) != 1:
            raise ValueError("declare one agenda and one service operator")
        social = agenda[0].state
        binding = service[0].state
        if binding.get("agenda_key") != agenda[0].authority_key:
            raise ValueError("service must bind the shared agenda")
        if any(site not in social["snapshot"]["environment"]["locations"] for site in binding["sites"]):
            raise ValueError("completed dwelling outside the SocialWorld")
        for uid in binding["required_offers"]:
            offer = social["offers"].get(uid)
            if (offer is None or offer["site"] not in binding["sites"]
                    or social["snapshot"]["persons"][offer["actor"]]["home"] != offer["site"]):
                raise ValueError("service offer must bind the actor's completed dwelling")
        return super().create(path, world_uid=world_uid, authorities=authorities, ports=items)

    @staticmethod
    def initial_port(port):
        if port.kind != SERVICE:
            return SharedAgenda.initial_port(port)
        binding = port.state
        if (port.unit_uid is not None or set(binding) != {"agenda_key", "sites", "required_offers"}
                or not binding["sites"] or not binding["required_offers"]
                or len(set(binding["required_offers"])) != len(binding["required_offers"])):
            raise ValueError("invalid service binding")
        _identifiers(binding["agenda_key"], *binding["sites"], *binding["required_offers"])
        for site in binding["sites"].values():
            if (set(site) != {"source", "pump_w", "supply_w", "road_open", "receipt"}
                    or site["receipt"] is not None or type(site["road_open"]) is not bool):
                raise ValueError("invalid initial service conditions")
            _identifiers(site["source"])
            _integer(site["pump_w"], 1)
            _integer(site["supply_w"])
        return asdict(port) | {"version": 0}

    def _transition(self, state, command, tick):
        owner, reads, dependencies, updated, fact = super()._transition(state, command, tick)
        if command["action"] not in (RESERVE, STEP):
            return owner, reads, dependencies, updated, fact

        service = _service(state)
        binding = service["state"]
        offers = [fact["reservation"]["offer"]] if command["action"] == RESERVE else [
            event["offer"] for event in fact["activities"]
        ]
        required = sorted(set(offers).intersection(binding["required_offers"]))
        if not required:
            return owner, reads, dependencies, updated, fact
        producer = _owner(state["authorities"], service["authority_key"], Interval(tick, tick + 1), tick)
        evidence = {}
        for uid in required:
            offer = updated["offers"][uid]
            site = offer["site"]
            person = updated["snapshot"]["persons"][offer["actor"]]
            if not person["alive"] or person["home"] != site:
                raise Refusal("dwelling_binding_changed")
            supply = binding["sites"][site]
            status = _project(site, supply, occupied=True)
            if not status["habitable"]:
                raise Refusal("dwelling_service_unavailable")
            evidence[uid] = {"site": site, "source": supply["source"], "receipt": supply["receipt"]}
        return owner, (*reads, ports._read(service, NETWORK)), (*dependencies, producer), updated, (
            fact | {"dwelling_dependencies": evidence}
        )

    def dwelling(self, service_key, site):
        """Operator projection of occupancy and habitability from one committed head."""
        state = self._store.restore()
        row = ports._required_port(state, service_key, SERVICE)
        people = _agenda(state, row)["state"]["snapshot"]["persons"]
        residents = sorted(uid for uid, person in people.items() if person["alive"] and person["home"] == site)
        supply = row["state"]["sites"][site]
        return _project(site, supply, bool(residents)) | {"residents": residents, "version": row["version"],
                                                           "source_receipt": supply["receipt"]}

    def observe(self, actor_uid, *, tick):
        """Add local readings only to the observing actor's dated P08 notices."""
        observations = super().observe(actor_uid, tick=tick)
        for notice in observations:
            fact = notice["fact"]
            if fact["action"] == INSPECT:
                observation = self.receipt(fact["occurrence_uid"]).fact["view"]
                notice["fact"] = fact | {"local_service": observation}
        return observations

    def household_view(self, actor_uid):
        """P07's embodied view at the current committed agenda head."""
        state = self._store.restore()
        row = next(port for port in state["ports"].values() if port["kind"] == AGENDA)
        snapshot = row["state"]["snapshot"]
        return SocialWorld.from_snapshot(snapshot).observer_events(actor_uid)
