"""EXP-09A contrasts on the same P07 people, with raw P08 receipt witnesses."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from test_world_ports import fixture
from worldfit._p08_store import state_hash
from worldfit.shared_agenda import CANCEL, HOUR_US, KIND, PARTICIPATE, RESERVE, STEP, SharedAgenda
from worldfit.social_life import SocialWorld
from worldfit.world_boundary import Authority, Interval, Refusal
from worldfit.world_ports import Command, Permission, Port


ACTOR, SPOUSE, OTHER, CHILD = (f"person-{i:04d}" for i in (0, 1, 2, 4))
KEY, REGISTRY, JURISDICTION = "D-foyer", "G-foyer", "p07-reference"
HORIZON = 24
END = HORIZON * HOUR_US


def scenario(*, late=False, poor=False):
    world = SocialWorld("exp-09a", config={"initial_inputs": []})
    config = world.social_config
    if late:
        config["persons"][0]["work"]["end"] = 21  # P07 v2's late-care end.
    if poor:
        config["persons"][0]["money"] = 5
    return SocialWorld("exp-09a", config=config)


def compose(path, *, late=False, poor=False, no_consent=False):
    source = scenario(late=late, poor=poor)
    source.accounts["venue"] = 0

    def offer(uid, participants, start, end, resource, *, kind="leisure", cost=0, cancel=None):
        return {"source": "P07-v2:agenda:" + uid, "actor": ACTOR, "participants": participants,
                "consents": {actor: f"consent:{uid}:{actor}" for actor in participants},
                "kind": kind, "resource": resource, "site": "family_home", "cost": cost,
                "payee": "venue" if cost else None, "start": start, "end": end,
                "cancellation_source": cancel}

    offers = {
        "film": offer("film", [ACTOR, SPOUSE, CHILD], 19, 20, "screen",
                      cancel="fixture:EXP-09A-zero-cost-withdrawal"),
        "bar": offer("bar", [ACTOR, SPOUSE], 19, 20, "bar", cost=6),
        "garde": offer("garde", [ACTOR, CHILD], 19, 20, "room", kind="care"),
        "appel": offer("appel", [ACTOR, SPOUSE], 20, 21, "channel",
                       cancel="fixture:EXP-09A-zero-cost-withdrawal"),
    }
    rights, mandates, rule = [], {}, []

    def authorize(actor, uid, scopes, *, direct=False, expires=END):
        rule.extend(scopes)
        for target in sorted({item[2] for item in scopes}):
            right = {"id": target, "subject": actor, "jurisdiction": JURISDICTION,
                     "status": "recognized", "start": 0, "end": END}
            if right not in rights:
                rights.append(right)
        mandates[uid] = {"principal": actor if direct else "fixture-registrar", "agent": actor,
                         "start": 0, "end": expires, "scope": scopes, "parent": None,
                         "root_authorized": True, "source": "fixture:EXP-09A:" + uid}

    authorize(ACTOR, "acts", [[action, JURISDICTION, uid]
                              for action in (RESERVE, CANCEL) for uid in offers if (action, uid) != (CANCEL, "appel")]
              + [[STEP, JURISDICTION, "foyer"]])
    for uid, item in offers.items():
        for actor, mandate in item["consents"].items():
            authorize(actor, mandate, [[PARTICIPATE, JURISDICTION, uid]], direct=True,
                      expires=19 * HOUR_US if no_consent and (uid, actor) == ("film", SPOUSE) else END)
    g = Port("G", REGISTRY, "foyer-registry", None,
             {"version": 0, "rights": rights, "mandates": mandates,
              "rule": {"start": 0, "end": END, "scope": rule}, "revocation_effect": "emit"})
    d = Port(KIND, KEY, "foyer", None,
             {"snapshot": source.snapshot(), "bookings": {}, "origin_tick": 0, "horizon": HORIZON,
              "offers": offers, "resources": {"screen": 3, "bar": 2, "room": 2, "channel": 2},
              "registry_key": REGISTRY, "jurisdiction": JURISDICTION})
    inherited, owners = fixture()
    return SharedAgenda.create(path, world_uid="exp-09a-reference", ports=(*inherited, g, d),
        authorities=(*owners, Authority(KEY, KEY, "fixture:P07-P05J-EXP09A", Interval(0, END)),
                     Authority(REGISTRY, REGISTRY, "fixture:P05J-G-EXP09A", Interval(0, END))))


def commit(world, command, tick):
    return world.engage(world.resolve(world.propose(command, tick=tick)), tick=tick)


def receipt_data(receipt):
    data = asdict(receipt)
    del data["_fact"]
    return data | {"fact": receipt.fact}


class SharedAgendaTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def open(self, name="world", **options):
        world = compose(self.root / (name + ".sqlite"), **options)
        self.addCleanup(world.close)
        return world

    def witness(self, status, **data):
        if path := os.environ.get("P11_SHARED_AGENDA_EVIDENCE"):
            with Path(path).open("a", encoding="utf-8") as out:
                print(json.dumps({"case": self._testMethodName, "status": status, **data},
                                 sort_keys=True, ensure_ascii=False), file=out)

    def situation(self, world):
        row = world.read(KEY)
        binding = row["state"]
        snap = binding["snapshot"]
        social = snap["environment"]["social_life"]
        return {"head": world.head(), "digest": state_hash(row), "version": row["version"],
                "hour": snap["tick"], "bookings": binding["bookings"], "accounts": snap["accounts"],
                "persons": {actor: {"position": p["position"], "activity": p["activity"]["current"],
                                    "time": p["activity"]["time_spent"],
                                    "work": social["profiles"][actor]["work"],
                                    "attendance": social["attendance_hours"][actor],
                                    "care_deficit": social["care_deficit"][actor]}
                            for actor, p in snap["persons"].items()},
                "executions": [event for event in snap["events"] if event["type"] == "social_agenda_activity"]}

    def command(self, world, uid, action=RESERVE, *, actor=ACTOR, **payload):
        return Command(uid, KEY, KEY, world.read(KEY)["version"], action, actor, payload,
                       Permission(REGISTRY, world.read(REGISTRY)["version"], "acts", JURISDICTION))

    def apply(self, world, cmd, tick=0):
        before = self.situation(world)
        receipt = commit(world, cmd, tick)
        self.witness("committed", before=before, after=self.situation(world), command=asdict(cmd),
                     receipt=receipt_data(receipt))
        return receipt

    def refuse(self, world, command, code, tick=0):
        before = self.situation(world)
        with self.assertRaises(Refusal) as failure:
            commit(world, command, tick)
        self.assertEqual(failure.exception.code, code)
        after = self.situation(world)
        self.assertEqual(after, before)
        self.witness("refused", code=code, command=asdict(command), tick=tick, before=before, after=after)

    def step_to(self, world, hour):
        start = world.read(KEY)["state"]["snapshot"]["tick"]
        for current in range(start, hour):
            request = self.command(world, f"step:{current}", STEP)
            tick = current * HOUR_US
            if current + 1 == hour:
                self.apply(world, request, tick)
            else:
                commit(world, request, tick)

    def test_paid_activity_commits_once_and_is_executed_after_reopen(self):
        world = self.open()
        command = self.command(world, "bar", offer="bar")
        before = self.situation(world)
        receipt = self.apply(world, command)
        after = self.situation(world)
        self.assertEqual(after["accounts"][ACTOR], before["accounts"][ACTOR] - 6)
        self.assertEqual(after["accounts"]["venue"], before["accounts"]["venue"] + 6)
        self.assertEqual(sum(after["accounts"].values()), sum(before["accounts"].values()))
        self.assertEqual(len(after["bookings"]), 1)
        self.assertEqual(after["executions"], [])
        self.refuse(world, self.command(world, "cancel-paid", CANCEL, reservation="bar"),
                    "cancellation_terms_unbound")
        self.refuse(world, replace(command, payload={"offer": "film"}), "occurrence_conflict")

        anchor = world.source_anchor
        world.close()
        with SharedAgenda(self.root / "world.sqlite", expected_anchor=anchor) as reopened:
            self.assertEqual(commit(reopened, command, 0), receipt)
            self.assertEqual(self.situation(reopened), after)
            self.witness("replayed", head=reopened.head(), receipt=receipt_data(receipt))
            self.step_to(reopened, 20)
            current = self.situation(reopened)
            self.assertEqual(current["bookings"]["bar"]["status"], "completed")
            self.assertEqual(current["executions"][0]["facts"]["reservation"], "bar")
            self.assertEqual(current["persons"][ACTOR]["time"]["socialize"], 1)
            self.assertEqual(commit(reopened, command, 20 * HOUR_US), receipt)
            self.assertEqual(self.situation(reopened), current)

    def test_cancellation_releases_time_and_yields_one_next_option(self):
        world = self.open()
        initial = self.situation(world)
        receipt = self.apply(world, self.command(world, "film", offer="film"))
        self.assertEqual(world.observe(OTHER, tick=0), [])
        visible = world.observe(ACTOR, tick=0)
        self.assertEqual([x["fact"]["occurrence_uid"] for x in visible], ["film"])
        received = [world.notify(receipt, tick=0), world.notify(receipt, tick=0)]
        self.assertEqual(received, ["received", "duplicate"])
        self.witness("received", receipt=receipt_data(receipt), audience={ACTOR: visible, OTHER: []},
                     deliveries=received, head=world.head())

        self.apply(world, self.command(world, "call", offer="appel"))
        self.refuse(world, self.command(world, "cancel-call", CANCEL, reservation="call"), "permission_denied")
        guard = self.command(world, "guard", offer="garde")
        next_call = self.command(world, "other-call", offer="appel")
        self.assertEqual(world.options([guard, next_call], tick=0)["admissible"], [])
        self.refuse(world, guard, "person_conflict")
        cancel = self.command(world, "cancel-film", CANCEL, reservation="film")
        self.apply(world, cancel)
        self.assertEqual(self.situation(world)["accounts"], initial["accounts"])
        head = world.head()
        self.assertEqual(commit(world, cancel, 0), world.receipt("cancel-film"))
        self.assertEqual(world.head(), head)
        self.refuse(world, self.command(world, "cancel-again", CANCEL, reservation="film"),
                    "reservation_unavailable")

        guard, next_call = (replace(cmd, expected_version=world.read(KEY)["version"])
                            for cmd in (guard, next_call))
        options = world.options([next_call, guard], tick=0)
        self.assertEqual(options, {"admissible": ["guard"], "refused": {"other-call": "person_conflict"},
                                   "next": "guard"})
        self.assertEqual(world.head(), head)
        self.witness("options", before=head, after=world.head(), result=options)
        self.apply(world, guard)
        self.refuse(world, self.command(world, "new-film", offer="film"), "person_conflict")
        self.step_to(world, 20)
        after = self.situation(world)
        self.assertEqual([e["facts"]["reservation"] for e in after["executions"]], ["guard"])
        self.assertEqual(after["persons"][ACTOR]["time"]["care"], 1)
        self.assertEqual(after["persons"][CHILD]["position"], "family_home")
        self.assertEqual(after["persons"][CHILD]["care_deficit"], 0)

    def test_declared_late_work_blocks_same_film_at_same_time(self):
        ordinary, late = self.open("ordinary"), self.open("late", late=True)
        for world in (ordinary, late):
            self.step_to(world, 19)
        tick = 19 * HOUR_US
        receipt = self.apply(ordinary, self.command(ordinary, "film", offer="film"), tick)
        self.assertEqual(ordinary.observe(ACTOR, tick=tick - 1)[-1]["fact"]["occurrence_uid"], "step:18")
        self.assertEqual(ordinary.notify(receipt, tick=tick - 1), "not-due")
        self.assertEqual(ordinary.notify(receipt, tick=tick), "received")
        self.assertEqual(ordinary.observe(ACTOR, tick=tick)[-1]["fact"]["occurrence_uid"], "film")
        self.refuse(late, self.command(late, "film", offer="film"), "work_conflict", tick)
        self.step_to(ordinary, 20)
        self.step_to(late, 20)
        self.assertEqual(self.situation(ordinary)["persons"][ACTOR]["activity"], "socialize")
        self.assertEqual(self.situation(late)["persons"][ACTOR]["activity"], "work")
        self.assertEqual(self.situation(late)["executions"], [])
        self.assertGreater(self.situation(late)["persons"][ACTOR]["attendance"],
                           self.situation(ordinary)["persons"][ACTOR]["attendance"])

    def test_rights_consent_cost_and_legacy_bypass_refuse_atomically(self):
        world = self.open(no_consent=True, poor=True)
        request = self.command(world, "film", offer="film")
        self.refuse(world, replace(request, permission=None), "permission_missing")
        self.refuse(world, request, "consent_unavailable")
        self.refuse(world, self.command(world, "paid", offer="bar"), "cost_unavailable")
        self.refuse(world, Command("bypass", "D", "D", 0, "reserve_slot", ACTOR,
                                   {"start": 20, "end": 50, "quantity": 1, "unit_uid": "place"}),
                    "use_shared_agenda")

    def test_revocation_between_resolution_and_commit(self):
        world = self.open()
        command = self.command(world, "film", offer="film")
        resolution = world.resolve(world.propose(command, tick=0))
        revoke = Command("revoke", REGISTRY, REGISTRY, 0, "revoke_mandate", SPOUSE,
                         {"mandate_uid": f"consent:film:{SPOUSE}", "receipt_tick": 0})
        self.apply(world, revoke)
        before = self.situation(world)
        with self.assertRaises(Refusal) as failure:
            world.engage(resolution, tick=0)
        self.assertEqual(failure.exception.code, "stale_permission")
        self.assertEqual(self.situation(world), before)
        self.witness("refused", code=failure.exception.code, command=asdict(command), tick=0,
                     before=before, after=self.situation(world))
        self.refuse(world, self.command(world, "fresh", offer="film"), "consent_unavailable")

    def test_racing_writers_commit_only_one_claim_with_neutral_loser(self):
        world = self.open()
        commands = [self.command(world, uid, offer=uid) for uid in ("film", "garde")]
        options = world.options(commands, tick=0)
        self.assertEqual(options, {"admissible": ["film", "garde"], "refused": {}, "next": None})
        barrier = Barrier(2)
        anchor = world.source_anchor
        path = self.root / "world.sqlite"

        def write(command):
            with SharedAgenda(path, expected_anchor=anchor) as writer:
                resolved = writer.resolve(writer.propose(command, tick=0))
                barrier.wait(timeout=10)
                try:
                    return ("committed", receipt_data(writer.engage(resolved, tick=0)))
                except Refusal as exc:
                    return (exc.code, asdict(command))

        before = self.situation(world)
        with ThreadPoolExecutor(max_workers=2) as pool:
            result = list(pool.map(write, commands))
        self.assertEqual(Counter(status for status, _ in result), {"committed": 1, "stale_version": 1})
        after = self.situation(world)
        self.assertEqual(after["version"], 1)
        self.assertEqual(len(after["bookings"]), 1)
        self.assertEqual(after["accounts"], before["accounts"])
        self.witness("race", before=before, after=after, options=options, outcomes=result)

    def test_cut_before_commit_leaves_snapshot_money_and_capacity_intact(self):
        world = self.open()
        before = self.situation(world)
        cmd = self.command(world, "paid", offer="bar")
        resolution = world.resolve(world.propose(cmd, tick=0))

        def cut(stage):
            if stage == "before_commit":
                raise RuntimeError("cut")

        with self.assertRaisesRegex(RuntimeError, "^cut$"):
            world.engage(resolution, tick=0, hook=cut)
        after = self.situation(world)
        self.assertEqual(after, before)
        self.assertIsNone(world.receipt("paid"))
        self.witness("rolled_back", before=before, after=after, command=asdict(cmd))
        self.apply(world, cmd)
