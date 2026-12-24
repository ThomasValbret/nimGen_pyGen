"""One local player session, backed by the household's P08 journal."""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from ._p08_store import state_hash
from .play_profile import HouseholdPlay, JURISDICTION, OWNER, REGISTRY, create_household, read_profile, world_id
from .shared_agenda import CANCEL, HOUR_US, RESERVE, STEP
from .world_boundary import Refusal
from .world_ports import Command, Permission


INTERRUPT_NOTICES = {
    "social_agenda_activity", "social_arrival", "social_expected_return_missing",
    "social_care_missing", "social_observation",
}


class PlaySession:
    def __init__(self, world, config, seed, bookmark):
        self.world = world
        self.config = config
        self.seed = seed
        self.actor = config["actor"]
        self.bookmark = bookmark
        self.acknowledged = None

    def _record_head(self):
        head = self.world.head()
        if head == self.acknowledged:
            return
        payload = {"profile": self.world.profile, "world_uid": self.world.world_uid,
                   "seed": self.seed, "anchor": self.world.source_anchor, "head": head}
        # Replace the acknowledgement only after the journal commit is durable.
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.bookmark.parent,
                                prefix=self.bookmark.name + ".", delete=False) as handle:
            temp = Path(handle.name)
            try:
                json.dump(payload, handle, ensure_ascii=False)
                handle.flush()
                os.fsync(handle.fileno())
                os.replace(temp, self.bookmark)
            finally:
                temp.unlink(missing_ok=True)
        directory = os.open(self.bookmark.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        self.acknowledged = head

    def _command(self, occurrence, version, action, payload):
        return Command(occurrence, OWNER, OWNER, version, action, self.actor, payload,
                       self._permission("play"))

    def _permission(self, mandate):
        return Permission(REGISTRY, self.world.read(REGISTRY)["version"], mandate, JURISDICTION)

    def view(self):
        row = self.world.read(OWNER)
        binding = row["state"]
        hour = binding["snapshot"]["tick"]
        revision = self.world.head()[0]
        reserved = {booking["offer"] for booking in binding["bookings"].values()
                    if booking["status"] == "reserved"}
        offers = {uid: offer for uid, offer in binding["offers"].items()
                  if hour <= offer["start"] and uid not in reserved}
        commands = [self._command(f"option:{uid}", row["version"], RESERVE, {"offer": uid}) for uid in offers]
        view = self.world.view(OWNER, self.actor, self._permission("view"), requests=commands)
        options = view["agenda"].get("options", {"admissible": [], "refused": {}})
        visible_offers = []
        for uid, offer in offers.items():
            option = f"option:{uid}"
            visible_offers.append({key: offer[key] for key in ("start", "end", "cost")}
                                  | {"id": uid, "label": self.config["offers"][uid]["label"],
                                     "available": option in options["admissible"],
                                     "reason": options["refused"].get(option)})
        bookings = view["agenda"]["bookings"]
        for booking in bookings:
            offer = binding["offers"][booking["offer"]]
            booking["label"] = self.config["offers"][booking["offer"]]["label"]
            booking["can_cancel"] = (booking["status"] == "reserved" and hour <= booking["start"]
                                     and offer["cancellation_source"] is not None)
        return {"title": self.config["title"], "profile": self.world.profile,
                "actor": self.actor, "revision": revision, "hour": hour,
                "ended": hour >= binding["horizon"] or not view["alive"],
                "position": self.config["places"].get(view["position"], view["position"]),
                "activity": view["activity"], "balance": view["balance_tokens"],
                "menu": {uid: entry["label"] for uid, entry in self.config["actions"].items()},
                "offers": visible_offers, "bookings": bookings, "notices": view["notices"]}

    def _action(self, kind, value):
        if kind == "advance" and value is None:
            return STEP, {}
        if not isinstance(value, str) or not value:
            raise Refusal("invalid_input")
        if kind == "act" and value in self.config["actions"]:
            entry = self.config["actions"][value]
            return entry["action"], entry["payload"]
        if kind == "reserve" and value in self.config["offers"]:
            return RESERVE, {"offer": value}
        if kind == "cancel":
            return CANCEL, {"reservation": value}
        raise Refusal("invalid_input")

    def apply(self, revision, kind, value, *, hook=lambda _phase: None):
        if type(revision) is not int or revision < 0:
            raise Refusal("invalid_revision")
        action, payload = self._action(kind, value)
        occurrence = "play:" + state_hash([self.actor, revision, action, payload])
        receipt = self.world.receipt(occurrence)
        if receipt is None:
            if self.world.head()[0] != revision:
                raise Refusal("stale_revision")
            row = self.world.read(OWNER)
            binding = row["state"]
            tick = binding["origin_tick"] + binding["snapshot"]["tick"] * HOUR_US
            command = self._command(occurrence, row["version"], action, payload)
            proposal = self.world.propose(command, tick=tick)
            receipt = self.world.engage(self.world.resolve(proposal), tick=tick, hook=hook)
        self.world.notify(receipt, tick=receipt.committed_at.tick)
        self._record_head()
        view = self.view()
        fact = receipt.fact
        interrupted = any(notice["tick"] == fact.get("hour") and notice["type"] in INTERRUPT_NOTICES
                          for notice in view["notices"])
        return {"occurrence": receipt.occurrence_uid, "interrupted": interrupted, "state": view}


def _bookmark(path):
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        head = payload["head"]
        if (len(head) != 3 or type(head[0]) is not int or head[0] < 0
                or any(not isinstance(value, str) or len(value) != 64
                       for value in [payload["anchor"], *head[1:]])):
            raise ValueError("invalid expected head")
        return payload
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError("Reprise impossible sans le témoin .resume.json intact de cette partie.") from error


@contextmanager
def open_play(path, seed, *, resume=False):
    path = Path(path).resolve()
    bookmark = path.with_name(path.name + ".resume.json")
    lock_path = path.with_name(path.name + ".lock")
    config = read_profile()
    with lock_path.open("a+b") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("Cette partie est déjà ouverte.") from error
        if resume:
            expected = _bookmark(bookmark)
            if (expected.get("profile"), expected.get("world_uid"), expected.get("seed")) != (
                    HouseholdPlay.profile, world_id(config, seed), seed):
                raise ValueError("La sauvegarde attend le profil foyer v1 et sa graine d’origine.")
            with HouseholdPlay(path, expected_anchor=expected.get("anchor")) as world:
                if world.world_uid != expected["world_uid"]:
                    raise ValueError("L’identité enregistrée de la partie diffère du témoin.")
                world.verify_resume(expected["head"])
                session = PlaySession(world, config, seed, bookmark)
                session.acknowledged = tuple(expected["head"])
                session._record_head()
                yield session
        else:
            if path.exists() or bookmark.exists():
                raise ValueError("Cette sauvegarde existe déjà. Utilisez --resume avec sa graine.")
            with create_household(path, config, seed) as world:
                session = PlaySession(world, config, seed, bookmark)
                session._record_head()
                yield session
