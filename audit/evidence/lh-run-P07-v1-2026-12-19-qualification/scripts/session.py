"""Experimental local P07 view over the pinned SocialWorld and v1 adapter."""
from copy import deepcopy
from dataclasses import dataclass
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parents[2]
PARENT = HERE / "lh-run-P07-v1-2026-12-18-production"

# The raw actor event can contain private employer conditions and hidden parents.
# Only these fields are retained for the text interface.
VISIBLE = {
    "social_intention": ("action",),
    "social_question_sent": (),
    "social_observation": ("proposition", "value", "source"),
    "social_childcare_reserved": ("hours", "cost", "until"),
    "social_application_rejected": ("workplace",),
    "social_employment_started": ("workplace",),
    "social_departure": ("origin", "hour", "purpose"),
    "social_arrival": ("place",),
    "social_expected_return_missing": ("hour",),
    "social_care_missing": ("care_deficit_hours",),
}


def load_worldfit(base):
    sys.path[:0] = [str(base), str(PARENT / "scripts")]


def config_for(base, case):
    config = json.loads((base / "data/game/social_household.json").read_text())
    if case == "garde":
        config["initial_inputs"] = []
        # Reuse the late-work counterexample from the BASE social contracts.
        for person in config["persons"][:2]:
            person["work"]["end"] = 21
    return config


@dataclass
class SessionGame:
    game: object
    session: object
    actor: str
    other: str | None
    work: str
    home: str

    def view(self):
        raw = self.game.view(self.session)
        own = self.game.save_world()["persons"][self.session.principal]
        events = []
        for event in raw["received"]:
            fields = VISIBLE.get(event["type"])
            if fields is None:
                continue
            facts = event["facts"]
            visible = {key: deepcopy(facts[key]) for key in fields if key in facts}
            events.append({"id": event["id"], "type": event["type"], "tick": event["tick"],
                           "actor": event["actor"], "target": event["target"], "details": visible})
        return {"heure": raw["tick"], "acteur_du_point_de_vue": self.session.principal,
                "position": own["position"], "occupation": own["activity"]["current"], "reçus": events}

    def submit(self, verb, args, *, delegate=False, knowledge=()):
        from incarnation import Mandate, Session
        tick = self.game.tick
        target = args.get("target")
        holder = self.other if delegate else self.actor
        mandates = [Mandate(holder, self.actor, verb, tick, tick + 1, target)] if delegate else []
        intent = {"id": f"p07-fixture-{self.actor}-{tick}", "actor": self.actor, "verb": verb, "args": args,
                  "time": tick, "role": "delegated" if delegate else "direct", "knowledge": list(knowledge)}
        return self.game.step([(Session(holder), intent)], mandates=mandates)


def new_session(base, seed, case, perspective="foyer"):
    from incarnation import Game, Session
    from worldfit.social_life import create_social_world
    config = config_for(base, case)
    relative, player, applicant = config["persons"][:3]
    person = applicant if perspective == "travail" else player
    actor = person["id"]
    game = Game(create_social_world(seed=seed, config=config))
    return SessionGame(game, Session(actor), actor, relative["id"], person["work"]["place"], person["home"])
