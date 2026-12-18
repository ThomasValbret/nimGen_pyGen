"""Entrée de jeu bornée pour un SocialWorld existant."""
from dataclasses import dataclass

from worldfit.social_life import SocialWorld


ACTS = {
    "social.ask": {"target"},
    "social.childcare": {"hours"},
    "social.job_join": set(),
    "move": {"destination"},
}


@dataclass(frozen=True)
class Session:
    principal: str


@dataclass(frozen=True)
class Mandate:
    """Mandat de la fixture fourni par l'hôte; sa référence n'est pas un UID G2."""
    holder: str
    actor: str
    verb: str
    start: int
    end: int
    target: str | None = None

    def permits(self, principal, action, tick):
        return (
            (principal, action["actor"], action["kind"], action.get("target"))
            == (self.holder, self.actor, self.verb, self.target)
            and self.start <= tick < self.end
        )


class Refusal(ValueError):
    """Refus avant toute avance ou écriture dans le monde."""


class Game:
    """Adaptateur de banc mono-processus. L'hôte porte sessions et mandats."""

    def __init__(self, world):
        if type(world) is not SocialWorld:
            raise TypeError("Le profil SocialWorld est requis")
        self._world = SocialWorld.from_snapshot(world.snapshot())

    @property
    def tick(self):
        return self._world.tick

    def save_world(self):
        return self._world.snapshot()

    def view(self, session):
        principal = session.principal
        if principal not in self._world.persons:
            raise Refusal("observateur inconnu")
        return {"tick": self.tick, "actor": principal,
                "received": self._world.observer_events(principal)}

    def _translate(self, session, intent, mandates):
        if type(intent) is not dict:
            raise Refusal("intention invalide")
        fields = {"id", "actor", "role", "verb", "time", "knowledge", "args"}
        if intent.keys() != fields:
            raise Refusal("champs d'intention invalides")
        actor, verb, args = intent["actor"], intent["verb"], intent["args"]
        if not isinstance(verb, str) or verb not in ACTS:
            raise Refusal("verbe indisponible en jeu")
        if type(args) is not dict or args.keys() != ACTS[verb]:
            raise Refusal("arguments non autorisés")
        role = intent["role"]
        if type(intent["time"]) is not int or intent["time"] != self.tick:
            raise Refusal("intention périmée ou future")
        if not isinstance(intent["id"], str) or not intent["id"].strip():
            raise Refusal("identifiant de commande requis")
        if not isinstance(actor, str) or actor not in self._world.persons:
            raise Refusal("acteur inconnu")
        if not self._world.persons[actor]["alive"]:
            raise Refusal("acteur indisponible")
        principal = session.principal
        own_view = self.view(session)
        if not self._world.persons[principal]["alive"]:
            raise Refusal("titulaire indisponible")
        action = {"id": intent["id"], "actor": actor, "kind": verb, "tick": self.tick, **args}
        if role == "direct":
            if actor != principal:
                raise Refusal("acteur non contrôlé")
        elif role == "delegated":
            if verb == "move" or not any(m.permits(principal, action, self.tick) for m in mandates):
                raise Refusal("mandat absent, révoqué ou hors portée")
        else:
            raise Refusal("rôle inconnu")
        knowledge = intent["knowledge"]
        if type(knowledge) is not list or any(type(key) is not str for key in knowledge):
            raise Refusal("références d'information invalides")
        visible = {event["id"] for event in own_view["received"]}
        if actor != principal:
            visible &= {event["id"] for event in self._world.observer_events(actor)}
        if not set(knowledge) <= visible:
            raise Refusal("information hors audience ou prématurée")
        if verb == "social.ask":
            target = args["target"]
            known = {self._world.profile(actor).get("spouse")}
            for event in self._world.observer_events(actor):
                known.update((event["actor"], event["target"]))
            if not isinstance(target, str) or target not in known:
                raise Refusal("destinataire hors du contexte connu")
        if verb == "move":
            person = self._world.persons[actor]
            locations = {person["home"], person["position"], self._world.profile(actor)["work"]["place"]}
            if not isinstance(args["destination"], str) or args["destination"] not in locations:
                raise Refusal("destination hors du contexte connu")
        action["admission"] = {"principal": principal, "role": role, "knowledge": sorted(set(knowledge))}
        if verb == "social.childcare":
            person = self._world.persons[actor]
            if person["age_years"] < 18 or not self._world.profile(actor)["children"]:
                raise Refusal("garde hors du foyer de l'acteur")
            hours = args["hours"]
            rate = self._world.social_parameters["childcare_cost_per_hour"]
            if type(hours) is not int or hours < 1 or rate * hours > self._world.accounts[actor]:
                raise Refusal("durée ou budget de garde inadmissible")
        try:
            return self._world.validate_input(action)
        except (ValueError, TypeError) as error:
            raise Refusal(str(error)) from error

    def step(self, requests=(), *, mandates=()):
        """Valider au tick de commit, et refuser le lot entier en cas de contention."""
        actions = [self._translate(session, intent, mandates) for session, intent in requests]
        occupied = {a.get("actor") for a in self._world.scheduled_inputs if a["tick"] == self.tick}
        actors = {a["actor"] for a in actions}
        if len(actors) != len(actions) or actors & occupied:
            raise Refusal("plus d'une commande pour le même acteur au tick")
        if len({a["id"] for a in actions}) != len(actions):
            raise Refusal("identifiant de commande dupliqué")
        trial = SocialWorld.from_snapshot(self._world.snapshot())
        try:
            trial.schedule_inputs(actions)
        except (ValueError, TypeError) as error:
            raise Refusal(str(error)) from error
        trial.step()
        self._world = trial
        return {"tick": self.tick, "admitted": sorted(a["id"] for a in actions)}
