"""P11 reference household acceptance and reproducible owner-journal witnesses."""

from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import test_g5_shared_agenda as exp09a
from test_world_ports import fixture, slot
from worldfit._p08_store import state_hash
from worldfit.shared_agenda import CANCEL, PARTICIPATE, RESERVE, STEP
from worldfit.social_life import SocialWorld
from worldfit.world_actions import EmbodiedWorld, HOUR_US, HOUSEHOLD, VIEW, WAIT, WorldActions
from worldfit.world_boundary import Authority, Interval, Refusal
from worldfit.world_ports import Command, Permission, Port


ACTOR, SPOUSE, CANDIDATE, OTHER = (f"person-{index:04d}" for index in (1, 0, 2, 3))
ORIGIN = 10
END = ORIGIN + 48 * HOUR_US
KEY, REGISTRY, JURISDICTION = "p07", "local-G", "household-reference"


def reference(seed="p11-household", late=False):
    options = {"initial_inputs": []}
    if late:
        persons = SocialWorld(seed, config=options).social_config["persons"]
        for person in persons[:2]:
            person["work"]["end"] = 21  # P07 v2's garde scene.
        options["persons"] = persons
    return SocialWorld(seed, config=options)


def permission(actor=ACTOR):
    return Permission(REGISTRY, 0, "grant:" + actor, JURISDICTION)


def compose(path, source, *, owner_end=END, expires=END):
    original, owners = fixture()
    rights, mandates, rule = [], {}, []
    for actor in (ACTOR, SPOUSE, CANDIDATE, OTHER):
        home, profile = source.persons[actor]["home"], source.profile(actor)
        spouse, work = profile["spouse"], profile["work"]["place"]
        targets = {VIEW: [actor], WAIT: ["p07-instance"], "social.childcare": [home],
                   "move": [home, work], "social.job_join": [work]}
        if spouse is not None:
            targets |= {"social.ask": [spouse], "social.support": [spouse]}
        scope = [[action, JURISDICTION, target] for action, ids in targets.items() for target in ids]
        rule.extend(scope)
        rights.extend({"id": target, "subject": actor, "jurisdiction": JURISDICTION,
                       "status": "recognized", "start": 0, "end": expires}
                      for target in sorted({s[2] for s in scope}))
        mandates["grant:" + actor] = {"principal": "registrar", "agent": actor, "start": 0,
                                      "end": END, "scope": scope, "parent": None, "root_authorized": True}
    mandates["relay-root"] = mandates["grant:" + ACTOR] | {"agent": SPOUSE}
    mandates["delegated"] = mandates["grant:" + ACTOR] | {"principal": SPOUSE, "parent": "relay-root"}
    extra = (
        Port(HOUSEHOLD, KEY, "p07-instance", None, {"snapshot": source.snapshot(),
             "registry_key": REGISTRY, "jurisdiction": JURISDICTION, "origin_tick": ORIGIN}),
        Port("G", REGISTRY, "local-registry", None, {"version": 0, "rights": rights, "mandates": mandates,
             "rule": {"start": 0, "end": END, "scope": rule}, "revocation_effect": "emit"}),
    )
    return WorldActions.create(path, world_uid="household-fixture", ports=original + extra,
                               authorities=owners + (
                                   Authority(KEY, KEY, "fixture:P07-v2", Interval(0, owner_end)),
                                   Authority(REGISTRY, REGISTRY, "fixture:P05-J-G", Interval(0, END)),
                               ))


def commit(world, command, tick):
    return world.engage(world.resolve(world.propose(command, tick=tick)), tick=tick)


def command(hour, action=WAIT, actor=ACTOR, **payload):
    return Command(f"p07:{hour}", KEY, KEY, hour, action, actor, payload, permission(actor))


def step(world, hour, action=WAIT, **payload):
    return commit(world, command(hour, action, **payload), ORIGIN + hour * HOUR_US)


def witness(case, status, *, evidence_env="P11_HOUSEHOLD_EVIDENCE", **data):
    if path := os.environ.get(evidence_env):
        with Path(path).open("a", encoding="utf-8") as out:
            print(json.dumps({"case": case, "status": status, **data}, sort_keys=True), file=out)


def receipt_data(receipt):
    data = asdict(receipt)
    del data["_fact"]
    return data | {"fact": receipt.fact}


def snapshot(world):
    return world.read(KEY)["state"]["snapshot"]


class WorldViewsActions(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)
        self.world = self.open_world("p07")

    def open_world(self, name, *, source=None, **options):
        world = compose(self.path / (name + ".sqlite"), source or reference(), **options)
        self.addCleanup(world.close)
        return world

    def reject(self, code, request, tick=ORIGIN, *, world=None):
        world = world or self.world
        before = world.head()
        with self.assertRaises(Refusal) as failure:
            commit(world, request, tick)
        self.assertEqual(failure.exception.code, code)
        self.assertEqual(world.head(), before)
        witness(self._testMethodName, "refused", code=code, before=before, after=world.head(),
                command=asdict(request), tick=tick)

    def test_passive_views_leave_replay_identical(self):
        control = self.open_world("control")
        for hour in range(14):
            before = self.world.head()
            with patch.object(SocialWorld, "step", side_effect=AssertionError("view ran a transition")), \
                    patch.object(SocialWorld, "_hash_int", side_effect=AssertionError("view made a draw")):
                view = self.world.view(KEY, ACTOR, permission())
                self.assertEqual(view["hour"], hour)
                self.assertEqual(view, self.world.view(KEY, ACTOR, permission()))
                spouse = self.world.view(KEY, SPOUSE, permission(SPOUSE))
                self.assertEqual(spouse["actor"], SPOUSE)
                if hour == 8:
                    self.assertIsNone(view["meals"]["last_hour_consumed"])
                if hour == 13:
                    self.assertGreater(view["meals"]["last_hour_consumed"]["food_kj"], 0)
                    self.assertFalse(any(n["type"] == "social_meal" and n["actor"] != ACTOR
                                         for n in view["notices"]))
                view["work"]["schedule"]["start"] = 0
                self.assertEqual(self.world.view(KEY, ACTOR, permission())["work"]["schedule"]["start"], 8)
            self.assertEqual(self.world.head(), before)
            action = "social.support" if hour == 8 else WAIT
            data = {"target": SPOUSE, "amount": 20} if hour == 8 else {}
            self.assertEqual(step(self.world, hour, action, **data), step(control, hour, action, **data))
        self.assertEqual(self.world.head(), control.head())
        self.assertEqual(snapshot(self.world), snapshot(control))
        witness(self._testMethodName, "neutral", both_heads=[self.world.head(), control.head()],
                snapshot_sha256=state_hash(snapshot(self.world)), view=self.world.view(KEY, ACTOR, permission()))

    def test_reception_and_audience(self):
        question = step(self.world, 0, "social.ask", target=SPOUSE)
        before_reception = self.world.view(KEY, ACTOR, permission())["notices"]
        self.assertTrue(any(event["type"] == "social_question_sent" for event in before_reception))
        self.assertFalse(any(event["type"] == "social_observation" for event in before_reception))
        self.assertEqual(self.world.observe(ACTOR, tick=ORIGIN - 1), [])
        self.assertEqual(self.world.observe(OTHER, tick=ORIGIN), [])
        self.assertEqual(self.world.observe(ACTOR, tick=ORIGIN)[0]["fact"]["occurrence_uid"], question.occurrence_uid)
        self.assertEqual(self.world.notify(question, tick=ORIGIN - 1), "not-due")
        self.assertEqual(self.world.notify(question, tick=ORIGIN), "received")
        self.assertEqual(self.world.notify(question, tick=ORIGIN), "duplicate")
        for hour in (1, 2):
            step(self.world, hour)
        notices = self.world.view(KEY, ACTOR, permission())["notices"]
        observations = [n for n in notices if n["type"] == "social_observation"]
        self.assertEqual([(n["tick"], n["details"]) for n in observations], [
            (2, {"proposition": "declared_schedule", "source": SPOUSE, "work_end": 17}),
        ])
        for actor in (SPOUSE, OTHER):
            foreign = self.world.view(KEY, actor, permission(actor))
            self.assertTrue({o["id"] for o in notices}.isdisjoint(n["id"] for n in foreign["notices"]))
        witness(self._testMethodName, "received", question=receipt_data(question), before=before_reception,
                after=notices, outsider=self.world.view(KEY, OTHER, permission(OTHER))["notices"])

    def test_move_and_job_use_socialworld_effects(self):
        self.reject("unknown_destination", command(0, "move", destination="flat_c"))
        depart = step(self.world, 0, "move", destination="administration")
        in_transit = self.world.view(KEY, ACTOR, permission())
        self.assertEqual(in_transit["position"], "transit")
        self.assertEqual(in_transit["housing"], {"home": "family_home", "at_home": False})
        request = command(1, "social.job_join", actor=CANDIDATE)
        accepted = commit(self.world, request, ORIGIN + HOUR_US)
        arrived = self.world.view(KEY, ACTOR, permission())
        applied = self.world.view(KEY, CANDIDATE, permission(CANDIDATE))
        self.assertTrue(applied["work"]["schedule"]["active"])
        self.assertIn("social_employment_started", [n["type"] for n in applied["notices"]])
        self.assertEqual(arrived["position"], "administration")
        self.assertNotIn("social_employment_started", [n["type"] for n in arrived["notices"]])
        witness(self._testMethodName, "committed", move=receipt_data(depart), job=receipt_data(accepted),
                in_transit=in_transit, arrived=arrived, applied=applied)

    def test_situated_rights_and_unavailable_actions(self):
        req = command(0, "social.support", target=SPOUSE, amount=20)
        self.reject("permission_missing", replace(req, permission=None))
        self.reject("permission_denied", replace(req, permission=permission(SPOUSE)))
        self.reject("delegation_unqualified", replace(req, permission=replace(permission(), mandate_uid="delegated")))
        self.reject("wrong_jurisdiction", replace(req, permission=replace(permission(), jurisdiction="foreign")))
        self.reject("wrong_jurisdiction", replace(req, permission=replace(permission(), registry_key="G")))
        self.reject("stale_permission", replace(req, permission=replace(permission(), expected_version=1)))
        self.reject("unknown_recipient", replace(req, payload=req.payload | {"target": OTHER}))
        self.reject("support_unaffordable", replace(req, payload=req.payload | {"amount": 10**8}))
        self.reject("invalid_payload", replace(req, payload=req.payload | {"principal": SPOUSE}))
        self.reject("childcare_inadmissible", command(0, "social.childcare", actor=OTHER, hours=4))
        for act in ("leisure.reserve", "clinical.care", "housing.allocate"):
            self.reject("unsupported_action", command(0, act))
        before = self.world.head()
        for grant, code in ((permission(SPOUSE), "permission_denied"), (None, "permission_missing"),
                            (replace(permission(), mandate_uid="delegated"), "delegation_unqualified")):
            with self.assertRaises(Refusal) as failure:
                self.world.view(KEY, ACTOR, grant)
            self.assertEqual(failure.exception.code, code)
        self.assertEqual(before, self.world.head())

    def test_revocation_between_resolution_and_commit(self):
        req = command(0, "social.support", target=SPOUSE, amount=20)
        resolved = self.world.resolve(self.world.propose(req, tick=ORIGIN))
        revocation = Command("revoke", REGISTRY, REGISTRY, 0, "revoke_mandate", "registrar",
                             {"mandate_uid": permission().mandate_uid, "receipt_tick": ORIGIN})
        receipt = commit(self.world, revocation, ORIGIN)
        before = self.world.head()
        with self.assertRaisesRegex(Refusal, "stale_permission"):
            self.world.engage(resolved, tick=ORIGIN)
        updated = replace(permission(), expected_version=1)
        self.reject("permission_denied", replace(req, permission=updated))
        with self.assertRaisesRegex(Refusal, "permission_denied"):
            self.world.view(KEY, ACTOR, updated)
        self.assertEqual(before, self.world.head())
        self.assertIsNone(self.world.receipt(req.occurrence_uid))
        witness(self._testMethodName, "revoked", receipt=receipt_data(receipt), before=before, after=self.world.head())

    def test_tick_and_interval_guards(self):
        self.reject("household_tick_mismatch", command(0), ORIGIN + 1)
        unbound = self.open_world("unbound", owner_end=ORIGIN + HOUR_US - 1)
        self.reject("authority_inactive", command(0), world=unbound)
        expired = self.open_world("expired", expires=ORIGIN)
        self.reject("permission_denied", command(0), world=expired)

    def test_failure_retry_and_occurrence_conflict(self):
        req = command(0, "social.support", target=SPOUSE, amount=20)
        result = self.world.resolve(self.world.propose(req, tick=ORIGIN))
        before = self.world.head()

        def fail(stage):
            if stage == "before_commit":
                raise RuntimeError("cut")

        with self.assertRaisesRegex(RuntimeError, "cut"):
            self.world.engage(result, tick=ORIGIN, hook=fail)
        self.assertEqual(before, self.world.head())
        self.assertIsNone(self.world.receipt(req.occurrence_uid))
        with WorldActions(self.path / "p07.sqlite", expected_anchor=self.world.source_anchor) as reopened:
            self.assertEqual(before, reopened.head())
            received = reopened.engage(result, tick=ORIGIN)
            pending = snapshot(reopened)["pending"]
            self.assertEqual(len([p for p in pending if p["kind"] == "transfer"]), 1)
            after = reopened.head()
            self.assertEqual(commit(reopened, req, ORIGIN + 1), received)
            self.assertEqual(after, reopened.head())
            self.reject("occurrence_conflict", replace(req, payload=req.payload | {"amount": 21}), world=reopened)
        witness(self._testMethodName, "recovered", before=before, after=after, pending=pending,
                receipt=receipt_data(received))

    def test_inherited_agenda_and_household_use_one_journal(self):
        booked = commit(self.world, slot(), 0)
        self.assertEqual(self.world.head()[0], 1)
        waited = step(self.world, 0)
        self.assertEqual(self.world.head()[0], 2)
        self.assertEqual(self.world.receipt(booked.occurrence_uid), booked)
        self.assertEqual(self.world.receipt(waited.occurrence_uid), waited)
        self.assertEqual(self.world.balance("D", tick=20)["available"], 0)
        self.assertEqual(self.world.view(KEY, ACTOR, permission())["leisure"],
                         {"status": "candidate", "dependency": "EXP-09A"})
        witness(self._testMethodName, "committed", receipts=list(map(receipt_data, (booked, waited))),
                head=self.world.head(), agenda=self.world.read("D"))

    def test_two_proposals_cannot_both_advance_the_hour(self):
        first = self.world.resolve(self.world.propose(command(0), tick=ORIGIN))
        req = replace(command(0, "social.childcare", hours=4), occurrence_uid="competing")
        other = self.world.resolve(self.world.propose(req, tick=ORIGIN))
        self.world.engage(first, tick=ORIGIN)
        before = self.world.head()
        with self.assertRaisesRegex(Refusal, "stale_version"):
            self.world.engage(other, tick=ORIGIN)
        self.assertEqual(before, self.world.head())
        self.assertEqual(snapshot(self.world)["book"], [])
        witness(self._testMethodName, "refused", code="stale_version", before=before, after=self.world.head(),
                command=asdict(req))

    def test_paired_support_wait_childcare_and_renunciation(self):
        arms = {name: self.open_world(name, source=reference(late=True))
                for name in ("wait", "support", "care", "renounce")}
        self.assertEqual(len({w.source_anchor for w in arms.values()}), 1)
        for world in arms.values():
            for hour in range(17):
                step(world, hour)
        start = arms["wait"].head()
        self.assertTrue(all(w.head() == start for w in arms.values()))
        baseline = snapshot(arms["wait"])
        choices = {"wait": (WAIT, {}), "support": ("social.support", {"target": SPOUSE, "amount": 20}),
                   "care": ("social.childcare", {"hours": 4}), "renounce": (WAIT, {})}
        final = {}
        for arm, world in arms.items():
            action, payload = choices[arm]
            if arm == "renounce":
                # The player drops the candidate without submitting an act.
                self.assertEqual(world.view(KEY, ACTOR, permission())["leisure"]["status"], "candidate")
                self.assertEqual(world.head(), start)
            receipts = [step(world, 17, action, **payload)]
            after_act = snapshot(world)
            for hour in range(18, 22):
                receipts.append(step(world, hour))
            final[arm] = end = snapshot(world)
            report = SocialWorld.from_snapshot(end).conservation_report()
            residuals = {key: value["residual"] for key, value in report.items() if isinstance(value, dict)}
            self.assertTrue(all(value == 0 for value in residuals.values()))
            witness(self._testMethodName, "paired", policy=arm, origin=world.source_anchor, start=start,
                    end=world.head(), before={"hour": 17, "accounts": baseline["accounts"],
                    "care_deficit": baseline["environment"]["social_life"]["care_deficit"]},
                    after_action={"accounts": after_act["accounts"], "pending": after_act["pending"]},
                    after={"hour": 22, "accounts": end["accounts"], "residuals": residuals,
                           "care_deficit": end["environment"]["social_life"]["care_deficit"],
                           "attendance": end["environment"]["social_life"]["attendance_hours"]},
                    receipts=list(map(receipt_data, receipts)),
                    raw_events=end["events"][len(baseline["events"]):])
        self.assertEqual(arms["wait"].head(), arms["renounce"].head())
        self.assertEqual(final["wait"], final["renounce"])
        self.assertEqual(final["support"]["accounts"][ACTOR] - final["wait"]["accounts"][ACTOR], -20)
        self.assertEqual(final["support"]["accounts"][SPOUSE] - final["wait"]["accounts"][SPOUSE], 20)
        wait_care = final["wait"]["environment"]["social_life"]["care_deficit"]
        paid_care = final["care"]["environment"]["social_life"]["care_deficit"]
        self.assertLess(sum(paid_care.values()), sum(wait_care.values()))
        notice = arms["care"].view(KEY, ACTOR, permission())["childcare"]["last_own_booking_notice"]
        self.assertEqual(notice["details"], {"hours": 4, "cost": 4 * baseline["social_parameters"]["childcare_cost_per_hour"],
                                             "until": 21})
        self.assertIsNone(arms["care"].view(KEY, SPOUSE, permission(SPOUSE))["childcare"]["last_own_booking_notice"])


def compose_embodied(path, *, future_booking=False):
    """Use EXP-09A's fixture and add ENGINE-03's explicit session grants."""
    def create(path, *, world_uid, ports, authorities):
        def grant(actor, uid, allowed, *, consent=False):
            scope = [[action, exp09a.JURISDICTION, target] for action, target in allowed]
            registry["rule"]["scope"].extend(scope)
            for target in sorted({s[2] for s in scope}):
                right = {"id": target, "subject": actor, "jurisdiction": exp09a.JURISDICTION,
                         "status": "recognized", "start": 0, "end": exp09a.END}
                if right not in registry["rights"]:
                    registry["rights"].append(right)
            registry["mandates"][uid] = {"principal": actor if consent else "fixture-registrar", "agent": actor,
                "scope": scope, "parent": None, "root_authorized": True, "start": 0, "end": exp09a.END,
                "source": "fixture:ENGINE-03:" + uid}

        registry = next(p.state for p in ports if p.authority_key == exp09a.REGISTRY)
        for actor in (exp09a.ACTOR, exp09a.SPOUSE, exp09a.OTHER):
            grant(actor, "view:" + actor, [(VIEW, actor)])
        grant(exp09a.ACTOR, "household-acts", [(WAIT, "foyer"), ("social.support", exp09a.SPOUSE),
              ("social.ask", exp09a.SPOUSE), ("move", "studio")])
        if future_booking:
            offers = next(p.state["offers"] for p in ports if p.authority_key == exp09a.KEY)
            offers["atelier"] = offers["bar"] | {"actor": exp09a.OTHER, "participants": [exp09a.OTHER],
                "consents": {exp09a.OTHER: "consent:atelier"}, "start": 12, "end": 13, "site": "flat_a",
                "cost": 0, "payee": None, "source": "fixture:ENGINE-03:atelier"}
            grant(exp09a.OTHER, "consent:atelier", [(PARTICIPATE, "atelier")], consent=True)
            grant(exp09a.OTHER, "atelier-acts", [(RESERVE, "atelier"), ("social.job_join", "studio")])
        return EmbodiedWorld.create(path, world_uid=world_uid, ports=ports, authorities=authorities)

    with patch.object(exp09a, "SharedAgenda", SimpleNamespace(create=create)):
        return exp09a.compose(path)


class EmbodiedWorldTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.path = self.root / "shared.sqlite"

    def open(self, **options):
        world = compose_embodied(self.path, **options)
        self.addCleanup(world.close)
        return world

    def witness(self, status, **data):
        witness(self._testMethodName, status, evidence_env="P11_EMBODIED_EVIDENCE", **data)

    @staticmethod
    def permission(uid, version=0):
        return Permission(exp09a.REGISTRY, version, uid, exp09a.JURISDICTION)

    def view(self, world, actor=exp09a.ACTOR, **options):
        return world.view(exp09a.KEY, actor, self.permission("view:" + actor), **options)

    def request(self, world, uid, action, *, actor=exp09a.ACTOR, grant=None, **payload):
        if grant is None:
            grant = "acts" if action in {RESERVE, CANCEL, STEP} else "household-acts"
        return Command(uid, exp09a.KEY, exp09a.KEY, world.read(exp09a.KEY)["version"], action, actor,
                       payload, self.permission(grant))

    @staticmethod
    def binding(world):
        return world.read(exp09a.KEY)["state"]

    def advance_to(self, world, stop):
        for hour in range(self.binding(world)["snapshot"]["tick"], stop):
            commit(world, self.request(world, f"step:{hour}", STEP), hour * HOUR_US)

    def test_household_act_and_booked_film_commit_in_one_hour(self):
        world = self.open()
        booked = commit(world, self.request(world, "film", RESERVE, offer="film"), 0)
        self.advance_to(world, 19)
        self.assertEqual(self.view(world)["agenda"]["bookings"][0]["status"], "reserved")
        self.assertEqual(self.view(world, exp09a.SPOUSE)["agenda"]["bookings"], [])
        self.assertFalse(any(n["type"] == "social_agenda_activity" for n in self.view(world)["notices"]))
        tick = 19 * HOUR_US
        before = world.head()
        move = self.request(world, "leave", "move", destination="studio")
        with self.assertRaisesRegex(Refusal, "execution_context_unavailable"):
            commit(world, move, tick)
        self.assertEqual(world.head(), before)
        self.assertIsNone(world.receipt("leave"))
        request = self.request(world, "support", "social.support", target=exp09a.SPOUSE, amount=20)
        effect = commit(world, request, tick)
        self.assertEqual(effect.authority, booked.authority)
        self.assertEqual(world.head()[0], before[0] + 1)
        self.assertEqual(effect.fact["activities"][0]["reservation"], booked.occurrence_uid)
        self.assertIn("social.support", effect.fact["input_id"])
        self.assertEqual(self.binding(world)["bookings"]["film"]["status"], "completed")
        self.assertEqual(len([p for p in self.binding(world)["snapshot"]["pending"] if p["kind"] == "transfer"]), 1)
        seen = {actor: [n for n in self.view(world, actor)["notices"] if n["type"] == "social_agenda_activity"]
                for actor in (exp09a.ACTOR, exp09a.SPOUSE, exp09a.OTHER)}
        self.assertEqual(seen[exp09a.ACTOR], seen[exp09a.SPOUSE])
        self.assertEqual(seen[exp09a.ACTOR][0]["details"]["reservation"], "film")
        self.assertEqual(seen[exp09a.OTHER], [])
        self.assertEqual(world.observe(exp09a.OTHER, tick=tick), [])
        self.assertEqual(world.notify(effect, tick=tick - 1), "not-due")
        self.assertEqual(world.notify(effect, tick=tick), "received")
        self.assertEqual(world.notify(effect, tick=tick), "duplicate")
        after = world.head()
        with EmbodiedWorld(self.path, expected_anchor=world.source_anchor) as reopened:
            self.assertEqual(commit(reopened, request, tick), effect)
            self.assertEqual(reopened.head(), after)
        self.witness("shared_effect", before=before, after=after, refused_move=asdict(move),
                     booking=receipt_data(booked), receipt=receipt_data(effect), audiences=seen,
                     exact_replay=True, delivery=["not-due", "received", "duplicate"])

    def test_shared_options_follow_free_cancellation_without_writes(self):
        world = self.open()
        commit(world, self.request(world, "film", RESERVE, offer="film"), 0)
        commit(world, self.request(world, "call", RESERVE, offer="appel"), 0)

        def options():
            return self.view(world, requests=[self.request(world, uid, RESERVE, offer=offer)
                for uid, offer in (("guard", "garde"), ("call2", "appel"))])["agenda"]["options"]

        initial = world.head()
        self.assertEqual(options(), {"admissible": [], "refused": {"guard": "person_conflict",
                                                                 "call2": "person_conflict"}, "next": None})
        self.assertEqual(world.head(), initial)
        cancel = commit(world, self.request(world, "withdraw", CANCEL, reservation="film"), 0)
        after = world.head()
        with patch.object(SocialWorld, "step", side_effect=AssertionError("options advanced the world")), \
                patch.object(SocialWorld, "_hash_int", side_effect=AssertionError("options made a draw")):
            result = options()
            self.assertEqual(options(), result)
        self.assertEqual(result, {"admissible": ["guard"], "refused": {"call2": "person_conflict"}, "next": "guard"})
        self.assertEqual(cancel.fact["money"]["net_cost"], 0)
        self.assertEqual(world.head(), after)
        commit(world, self.request(world, "bar", RESERVE, offer="bar"), 0)
        paid = world.head()
        with self.assertRaisesRegex(Refusal, "cancellation_terms_unbound"):
            commit(world, self.request(world, "withdraw-paid", CANCEL, reservation="bar"), 0)
        self.assertEqual(world.head(), paid)
        self.witness("shared_options", cancellation=receipt_data(cancel), options=result,
                     passive_head=after, paid_head=paid, paid_refusal="cancellation_terms_unbound")

    def test_shared_view_requires_rights_on_actor_and_offers(self):
        world = self.open()
        before = world.head()
        with self.assertRaisesRegex(Refusal, "permission_denied"):
            world.view(exp09a.KEY, exp09a.ACTOR, self.permission("view:" + exp09a.SPOUSE))
        film = self.request(world, "film", RESERVE, offer="film")
        with self.assertRaisesRegex(Refusal, "foreign_options"):
            self.view(world, exp09a.SPOUSE, requests=[film])
        options = self.view(world, requests=[replace(film, permission=self.permission("view:" + exp09a.ACTOR))])
        self.assertEqual(options["agenda"]["options"], {"admissible": [], "refused": {"film": "permission_denied"},
                                                        "next": None})
        self.assertEqual(options["agenda"]["bookings"], [])
        self.assertEqual(world.head(), before)
        self.witness("shared_access", head=before, foreign_view="permission_denied",
                     foreign_options="foreign_options", preview=options["agenda"])

    def test_new_work_cannot_displace_a_confirmed_booking(self):
        world = self.open(future_booking=True)
        actor = exp09a.OTHER
        request = self.request(world, "atelier", RESERVE, actor=actor, grant="atelier-acts", offer="atelier")
        booked = commit(world, request, 0)
        before = world.head()
        join = self.request(world, "job", "social.job_join", actor=actor, grant="atelier-acts")
        with self.assertRaisesRegex(Refusal, "work_conflict"):
            commit(world, join, 0)
        view = self.view(world, actor)
        self.assertFalse(view["work"]["schedule"]["active"])
        self.assertEqual(self.binding(world)["snapshot"]["environment"]["social_life"]["jobs"]["studio"]["vacancies"], 1)
        self.assertEqual(view["agenda"]["bookings"][0]["status"], "reserved")
        self.assertEqual(world.head(), before)
        self.witness("refused", code="work_conflict", command=asdict(join), booking=receipt_data(booked),
                     before=before, after=world.head(), view=view)

    def test_shared_policies_start_from_the_same_prefix(self):
        with compose_embodied(self.path) as base:
            self.advance_to(base, 19)
            prefix, anchor = base.head(), base.source_anchor
        arms = {}
        for policy in ("wait", "support", "care", "renounce"):
            path = self.root / (policy + ".sqlite")
            copyfile(self.path, path)
            with EmbodiedWorld(path, expected_anchor=anchor) as world:
                self.assertEqual(world.head(), prefix)
                tick = 19 * HOUR_US
                before = self.binding(world)["snapshot"]
                journal = []
                if policy == "care":
                    journal.append(commit(world, self.request(world, "guard", RESERVE, offer="garde"), tick))
                if policy == "renounce":
                    journal.append(commit(world, self.request(world, "film", RESERVE, offer="film"), tick))
                    journal.append(commit(world, self.request(world, "withdraw", CANCEL, reservation="film"), tick))
                command = (self.request(world, "step:19", "social.support", target=exp09a.SPOUSE, amount=20)
                           if policy == "support" else self.request(world, "step:19", WAIT))
                journal.append(commit(world, command, tick))
                journal.append(commit(world, self.request(world, "step:20", WAIT), 20 * HOUR_US))
                snapshot = self.binding(world)["snapshot"]
                ledger = SocialWorld.from_snapshot(snapshot).conservation_report()
                self.assertTrue(ledger["ok"])
                arms[policy] = snapshot
                self.witness("shared_pair", policy=policy, prefix=prefix, anchor=anchor, final_head=world.head(),
                             before=before["accounts"], after=snapshot["accounts"],
                             activities=snapshot["persons"][exp09a.ACTOR]["activity"]["time_spent"],
                             care_deficit=snapshot["environment"]["social_life"]["care_deficit"], ledger=ledger,
                             bookings=self.binding(world)["bookings"], receipts=list(map(receipt_data, journal)))
        self.assertEqual(arms["wait"], arms["renounce"])
        self.assertEqual(arms["support"]["accounts"][exp09a.ACTOR], arms["wait"]["accounts"][exp09a.ACTOR] - 20)
        self.assertEqual(arms["support"]["accounts"][exp09a.SPOUSE], arms["wait"]["accounts"][exp09a.SPOUSE] + 20)
        care = arms["care"]["persons"][exp09a.ACTOR]["activity"]["time_spent"]
        wait = arms["wait"]["persons"][exp09a.ACTOR]["activity"]["time_spent"]
        self.assertEqual(care["care"], wait.get("care", 0) + 1)


if __name__ == "__main__":
    unittest.main()
