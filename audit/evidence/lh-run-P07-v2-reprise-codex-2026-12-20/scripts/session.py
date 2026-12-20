"""Experimental browser state. World transitions stay in the published P07 adapter."""

from copy import deepcopy

from agenda import Agenda, PROPOSALS
from p07_delta import Game, Refusal
from store import Store

ACTOR = "person-0001"
PROFILE = "P07.browser-session.v1"


class Session:
    def __init__(self, base, store_path, seed, case, *, resume=False,
                 period=16):
        self.agenda = Agenda(case == "garde")
        self.profile = {"version": PROFILE, "seed": seed, "case": case, "actor": ACTOR}
        self.game = Game(base, seed, case)
        self.store = Store(store_path, create=not resume,
                                 initial=None if resume else self.snapshot(), period=period)
        if resume:
            try:
                self.load(self.store.restore())
            except Exception:
                self.store.close()
                raise

    def snapshot(self):
        return {
            "profile": self.profile,
            "world": self.game.world.snapshot(),
            "agenda": self.agenda.view(),
        }

    def load(self, saved):
        if saved["profile"] != self.profile:
            raise ValueError("Le profil ou la graine ne correspondent pas à cette sauvegarde.")
        self.game.world = self.game.cls.from_snapshot(saved["world"])
        self.agenda.state = saved["agenda"]

    def menu(self):
        actor = self.game.world.persons[ACTOR]
        profile = self.game.world.profile(ACTOR)
        actions = {
            "travail": ("move", {"destination": profile["work"]["place"]}),
            "domicile": ("move", {"destination": actor["home"]}),
            "candidature": ("social.job_join", {}),
        }
        if spouse := profile.get("spouse"):
            actions["question"] = ("social.ask", {"target": spouse})
            actions["soutien"] = ("social.support", {"target": spouse, "amount": 20})
        if profile["children"]:
            actions["garde"] = ("social.childcare", {"hours": 4})
        return actions

    def view(self):
        return {
            **self.game.view(ACTOR),
            "revision": self.store.head()[0],
            "case": self.profile["case"],
            "menu": list(self.menu()),
            "agenda": self.agenda.view()["obligations"],
            "proposals": deepcopy(PROPOSALS),
        }

    def apply(self, revision, kind, value, hook=lambda _phase: None):
        prior, _, _ = self.store.head()
        if type(revision) is not int or revision != prior:
            raise Refusal("État périmé. Relisez la partie avant d’agir.")
        before = self.snapshot()
        tick = self.game.world.tick
        previous_receipts = {row["id"] for row in self.game.view(ACTOR)["receipts"]}
        try:
            if kind == "act":
                verb, args = self.menu()[value]
                result = self.game.command(ACTOR, ACTOR, verb, args)
                if not result["admitted"]:
                    raise Refusal(result["reason"])
            elif kind in ("advance", "interrupt"):
                self.game.advance(value, ACTOR, kind == "interrupt")
                result = {}
            elif kind == "reserve":
                name, accept_fixture = value
                participants = PROPOSALS[name]["participants"] if accept_fixture is True else []
                result = self.agenda.propose(name, participants)
                if result["status"] == "REFUSED":
                    raise Refusal(result["reason"])
            else:
                raise Refusal("Commande indisponible.")
            received = [row["id"] for row in self.game.view(ACTOR)["receipts"]
                        if row["id"] not in previous_receipts]
            fact = {"kind": kind, "value": value, "result": result,
                    "tick_before": tick, "tick_after": self.game.world.tick,
                    "actor_receipt_ids": received}
            self.store.append(f"p07-browser:{prior + 1}", before, self.snapshot(),
                              self.game.world.tick, fact, hook)
        except Exception:
            # Even a storage failure immediately after commit has a single durable outcome.
            self.load(self.store.restore())
            raise
        return fact

