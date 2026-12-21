"""Identity and residence balances for the P11 reference population port."""

from collections import defaultdict

from . import _p05j_e as population
from .world_ports import PERSON, WorldPorts


def mobility_balance(world: WorldPorts, authority_key: str) -> dict:
    """Read the E projection and its resident ledgers from one committed snapshot.

    While an H receipt awaits consumption, this view reflects E's last commit.
    Institutional membership is outside the population port's state.
    """
    port = world.read(authority_key)
    if port["kind"] != "E":
        raise ValueError("mobility balance requires a population port")
    state = port["state"]["population"]
    present = defaultdict(list)
    residents = defaultdict(list)
    in_transit = {}
    unlocated = []
    without_residence = []

    for uid, person in sorted(state["people"].items()):
        if not (person["alive"] and person["in_world"]):
            continue
        if person["journey"] is not None:
            in_transit[uid] = port["state"]["active_departures"][uid]
        elif person["location"] is None:
            unlocated.append(uid)
        else:
            present[person["location"]].append(uid)
        if person["residence"] is None:
            without_residence.append(uid)
        else:
            residents[person["residence"]].append(uid)

    # Keep ledgers visible for territories whose residents have all moved out.
    territories = set(residents)
    for event in state["events"]:
        territories.update(event[key] for key in ("residence", "destination")
                           if event.get(key) is not None)
    world_total = population.count_world(state)
    return {
        "unit": PERSON,
        "world": world_total,
        "present": dict(sorted(present.items())),
        "in_transit": in_transit,
        "unlocated": unlocated,
        "physical_residual": world_total - sum(map(len, present.values())) - len(in_transit),
        "residences": {
            site: {"people": residents.get(site, []), **population.resident_ledger(state, site)}
            for site in sorted(territories)
        },
        "without_residence": without_residence,
    }
