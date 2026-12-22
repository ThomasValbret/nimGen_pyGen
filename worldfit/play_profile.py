"""Declared initial household and its single agenda owner."""

import json
from pathlib import Path

from ._p08_store import state_hash
from .shared_agenda import CANCEL, HOUR_US, KIND, PARTICIPATE, RESERVE, STEP
from .social_life import SocialWorld
from .world_actions import EmbodiedWorld, VIEW
from .world_boundary import Authority, Interval
from .world_ports import Port


PROFILE_PATH = Path(__file__).with_name("profiles") / "household-v1.json"
OWNER = "D-foyer"
REGISTRY = "G-foyer"
INSTANCE = "foyer"
JURISDICTION = "foyer-v1"


class HouseholdPlay(EmbodiedWorld):
    profile = "LH.product.household.v1"

    @property
    def world_uid(self):
        return self._store.restore()["world_uid"]

    def verify_resume(self, expected):
        """Check the acknowledged prefix and the exact durable audience index."""
        sequence, _, _ = self.head()
        if expected[0] > sequence:
            raise ValueError("Le journal est plus court que la tête attendue.")
        database = self._store.db
        table = "checkpoints" if expected[0] == 0 else "journal"
        row = database.execute(f"SELECT seq,row_hash,state_hash FROM {table} WHERE seq=?",
                               (expected[0],)).fetchone()
        if row is None or tuple(row) != tuple(expected):
            raise ValueError("La tête attendue n’appartient pas à ce journal.")
        indexed = {tuple(row) for row in database.execute("SELECT audience,received,seq FROM access")}
        declared = {
            (actor, tick, sequence)
            for sequence, fact in database.execute("SELECT seq,fact FROM journal")
            for actor, tick in json.loads(fact).get("audience", {}).items()
        }
        if not self._store.index or indexed != declared:
            raise ValueError("Les destinataires du journal et son index divergent.")


def read_profile():
    config = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    if config["profile"] != HouseholdPlay.profile:
        raise ValueError("Version de profil de foyer inconnue.")
    return config


def world_id(config, seed):
    return "foyer:" + state_hash([config, seed])


def create_household(path, config, seed):
    actor = config["actor"]
    horizon = config["horizon_hours"]
    # The boundary can read the last hour even after stepping has stopped.
    interval = Interval(0, horizon * HOUR_US + 1)
    world = SocialWorld(seed, config={"initial_inputs": []})
    offers, rights, mandates = {}, {}, {}
    scopes = set()

    def grant(agent, mandate, pairs, source):
        scope = sorted({(action, JURISDICTION, target) for action, target in pairs})
        scopes.update(scope)
        for _, _, target in scope:
            rights[agent, target] = {"id": target, "subject": agent, "jurisdiction": JURISDICTION,
                                     "status": "recognized", "start": 0, "end": interval.end}
        mandates[mandate] = {"principal": agent, "agent": agent, "start": 0, "end": interval.end,
                             "scope": [list(item) for item in scope], "parent": None,
                             "root_authorized": True, "source": source}

    action_scopes = [(STEP, INSTANCE)]
    for entry in config["actions"].values():
        payload = entry["payload"]
        action_scopes.append((entry["action"], payload.get("target", payload.get("destination"))))
    for uid, definition in config["offers"].items():
        assents = definition["assents"]
        consents = {}
        for person, source in assents.items():
            mandate = f"assent:{uid}:{person}"
            grant(person, mandate, [(PARTICIPATE, uid)], source)
            consents[person] = mandate
        offer = {field: definition[field] for field in
                 ("site", "start", "end", "resource", "cost", "payee", "cancellation_source")}
        if offer["payee"] is not None:
            world.accounts.setdefault(offer["payee"], 0)
        offers[uid] = offer | {"source": f"household-v1:offer:{uid}", "actor": actor,
                               "participants": list(assents), "consents": consents, "kind": "leisure"}
        action_scopes.append((RESERVE, uid))
        if offer["cancellation_source"] is not None:
            action_scopes.append((CANCEL, uid))
    grant(actor, "play", action_scopes, "household-v1:personnage")
    grant(actor, "view", [(VIEW, actor)], "household-v1:vue-située")

    registry = Port("G", REGISTRY, "registre-du-foyer", None, {
        "version": 0, "rights": list(rights.values()), "mandates": mandates,
        "rule": {"start": 0, "end": interval.end, "scope": [list(item) for item in sorted(scopes)]},
        "revocation_effect": "emit",
    })
    owner = Port(KIND, OWNER, INSTANCE, None, {
        "snapshot": world.snapshot(), "bookings": {}, "origin_tick": 0, "horizon": horizon,
        "offers": offers, "resources": config["resources"], "registry_key": REGISTRY,
        "jurisdiction": JURISDICTION,
    })
    owners = tuple(Authority(port.authority_key, port.authority_key, "household-v1:instance", interval)
                   for port in (owner, registry))
    return HouseholdPlay.create(path, world_uid=world_id(config, seed), ports=(owner, registry), authorities=owners)
