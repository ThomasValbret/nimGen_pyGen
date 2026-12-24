"""Contrasts of service recovery and attested handover on the shared P08 journal."""

from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_g5_civil_return import DECISION, NOTICE, SOURCE, fixture as civil_fixture
from test_g5_mobility_presence import ARRIVAL, DEPARTURE, DISPATCH, advance, receipt_data
from test_g5_world_services import (
    ACTOR, AGENDA, END, HOME, LOCATION, OPERATOR, OTHER, REGISTRY, SERVICES, compose, write_row,
)
from test_world_ports import order
from worldfit.institutional_services import HANDOVER, RESUME, InstitutionalServices
from worldfit.mobility_presence import mobility_balance
from worldfit.shared_agenda import HOUR_US, RESERVE, STEP
from worldfit.world_boundary import Authority, Interval, Refusal, _authority
from worldfit.world_ports import Command, Permission, Port
from worldfit.world_services import INSPECT, SET

CIVIL, INBOX = "D-civil", "C-civil"
DELEGATE, NEXT = "delegate", "fixture:next-carrier"
ACTIVITY, RECEIVE = "D.activity:1", "C.receive:1"
OUTAGE, CHANGE = "H:outage", "G:handover"
DUE, LOSS = 19 * HOUR_US, 18 * HOUR_US
DEBT = {
    "fixture:instrument": {"debtor_uid": "fixture:utility-institution", "creditor_uid": "fixture:creditor",
                           "principal": 17, "unit_uid": "fixture:currency", "due_tick": 21 * HOUR_US,
                           "source_uid": "fixture:instrument-record"},
}


def composition(directory, *, attested=True, adjudication=None):
    """Reuse the IMP-02 initial world and the EXP-03 source prefix."""
    with compose(directory / "imp02.sqlite") as origin:
        initial = origin._store.restore()
    inherited = [Port(**{k: v for k, v in row.items() if k != "version"}) for row in initial["ports"].values()]
    owners = [_authority(row) for rows in initial["authorities"].values() for row in rows]
    (source_g, source_c, source_d), _ = civil_fixture()
    receiver = replace(source_c, authority_key=INBOX, state={"registry_key": REGISTRY})
    activity = replace(source_d, authority_key=CIVIL)
    civil = activity.state["civil_binding"]
    civil["receiver_key"] = INBOX
    civil["consent"].update(start=DUE, end=DUE + HOUR_US)
    g = next(port for port in inherited if port.authority_key == REGISTRY)
    h = next(port for port in inherited if port.authority_key == SERVICES)
    g.state["civil_source"] = source_g.state["civil_source"] | {"jurisdiction": LOCATION}
    for actor, mandate, action, target in (
        (DELEGATE, "fixture:M", "civil_activity", activity.instance_uid),
        (REGISTRY, "fixture:adjudicator", HANDOVER, h.instance_uid),
        (NEXT, "fixture:repair", RESUME, HOME),
    ):
        scope = [[action, LOCATION, target]]
        g.state["rule"]["scope"].extend(scope)
        g.state["rights"].append({"id": target, "subject": actor, "jurisdiction": LOCATION,
                                  "status": "recognized", "start": 0, "end": END})
        g.state["mandates"][mandate] = {"principal": REGISTRY, "agent": actor, "start": 0, "end": END,
                                         "scope": scope, "parent": None, "root_authorized": True}

    if attested:
        g.state["titles"] = {h.instance_uid: OPERATOR}
        g.state["service_succession"] = {
            "site": HOME, "service_key": SERVICES, "activity_key": CIVIL,
            "institution_uid": "fixture:utility-institution", "instruments": DEBT,
            "adjudication": {"source_uid": "fixture:adjudication", "occurrence_uid": CHANGE,
                             "effective_tick": DUE, "previous_holder": OPERATOR, "successor_uid": NEXT,
                             "candidates": [OPERATOR, NEXT], "instrument_uids": list(DEBT),
                             "activity_uid": ACTIVITY, "outage_uid": OUTAGE} | (adjudication or {}),
        }
    for port in (receiver, activity):
        owners.append(Authority(port.authority_key, port.authority_key, "fixture:civil", Interval(0, END)))
    return InstitutionalServices.create(directory / "services.sqlite", world_uid="ENGINE-04:reference",
                                        ports=(*inherited, receiver, activity), authorities=owners)


class InstitutionalServiceTests(unittest.TestCase):
    def open(self, **config):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.world = composition(self.directory, **config)
        self.addCleanup(lambda: self.world.close())
        self.trace = []

    def req(self, uid, key, action, actor, mandate=None, **data):
        permission = (Permission(REGISTRY, self.world.read(REGISTRY)["version"], mandate, LOCATION)
                      if mandate else None)
        return Command(uid, key, key, self.world.read(key)["version"], action, actor, data, permission)

    def commit(self, request, tick, *, reject=None, cut=False):
        before = self.world.head()

        def hook(stage):
            if cut and stage == "before_commit":
                raise RuntimeError("cut before commit")

        def attempt():
            proposal = self.world.propose(request, tick=tick)
            return self.world.engage(self.world.resolve(proposal), tick=tick, hook=hook)

        receipt = None
        if reject:
            with self.assertRaises(Refusal) as failure:
                attempt()
            self.assertEqual(failure.exception.code, reject)
        elif cut:
            with self.assertRaisesRegex(RuntimeError, "^cut before commit$"):
                attempt()
        else:
            receipt = attempt()

        after = self.world.head()
        if reject or cut:
            self.assertEqual(before, after)
        self.trace.append({
            "command": asdict(request),
            "tick": tick, "head_before": before, "head_after": after, "refusal": reject,
            "cut_before_commit": cut, "receipt": receipt_data(receipt) if receipt else None,
        })
        return receipt

    def prefix(self):
        for uid, phase in ((DECISION, "decision"), (NOTICE, "effect")):
            self.commit(self.req(uid, REGISTRY, "record_civil_" + phase, REGISTRY), SOURCE[phase + "_tick"])

    def activity(self):
        return self.req(ACTIVITY, CIVIL, "civil_activity", DELEGATE, "fixture:M",
                        start=DUE, end=DUE + 1, quantity=1, unit_uid="place", receipt_uid=RECEIVE,
                        attestation_uid="fixture:activity-attestation")

    def handover(self, uid=CHANGE):
        return self.req(uid, REGISTRY, HANDOVER, REGISTRY, "fixture:adjudicator")

    def resume(self, *, actor=NEXT, watts=7, road=True, handover=CHANGE):
        return self.req("H:resume", SERVICES, RESUME, actor, "fixture:repair",
                        handover_uid=handover, site=HOME, supply_w=watts, road_open=road)

    def outage(self, *, watts=6, road=True):
        return self.commit(self.req(OUTAGE, SERVICES, SET, OPERATOR, "H-acts",
                                    site=HOME, supply_w=watts, road_open=road), LOSS)

    def observe_state(self):
        social = self.world.read(AGENDA)["state"]
        snapshot = social["snapshot"]
        indiv = snapshot["persons"][ACTOR]
        social_data = snapshot["environment"]["social_life"]
        g = self.world.read(REGISTRY)["state"]
        return {
            "resident_uid": indiv["uid"], "dwelling": self.world.dwelling(SERVICES, HOME),
            "accounts": snapshot["accounts"], "obligations": indiv["social"]["obligations"],
            "job": social_data["profiles"][ACTOR]["work"], "worked_hours": social_data["attendance_hours"][ACTOR],
            "bookings": social["bookings"], "titles": g.get("titles"),
            "instruments": g.get("service_succession", {}).get("instruments"),
            "market": self.world.balance("F"), "population": mobility_balance(self.world, "E"),
        }

    def prepare(self):
        self.commit(self.req("film", AGENDA, RESERVE, ACTOR, "D-acts", offer="film"), 0)
        self.commit(order(), 0)
        self.commit(DISPATCH, 0)
        self.commit(self.req("step:0", AGENDA, STEP, ACTOR, "D-acts"), 0)
        self.commit(DEPARTURE, 1)
        self.prefix()
        self.commit(self.req(RECEIVE, INBOX, "receive_civil_notice", DELEGATE, origin=NOTICE),
                    4, reject="notice_not_due")
        self.commit(advance("H:progress", 1), 10)
        self.commit(advance("H:arrive", 2), 20)
        arrival = self.commit(ARRIVAL, 21)
        self.assertEqual((arrival.fact["person_uid"], arrival.fact["location"], arrival.fact["residence"]),
                         ("b", "S", "N"))
        self.assertEqual(self.world.presence("E", "S")["physical"], 1)
        self.assertEqual(self.world.presence("E", "S")["residents"], 0)
        population = mobility_balance(self.world, "E")
        self.assertEqual(population["physical_residual"], 0)
        self.assertTrue(all(r["residual"] == 0 for r in population["residences"].values()))

    def through_outage(self, *, watts=6, road=True):
        self.prepare()
        for hour in range(1, 18):
            self.commit(self.req(f"step:{hour}", AGENDA, STEP, ACTOR, "D-acts"), hour * HOUR_US)
        before = self.observe_state()
        outage = self.outage(watts=watts, road=road)
        after = self.observe_state()
        self.assertEqual({k: v for k, v in before.items() if k != "dwelling"},
                         {k: v for k, v in after.items() if k != "dwelling"})
        self.assertEqual(after["dwelling"]["source_receipt"], outage.occurrence_uid)
        self.assertTrue(after["dwelling"]["occupied"])
        self.assertFalse(after["dwelling"]["habitable"])
        self.commit(self.req("step:18", AGENDA, STEP, ACTOR, "D-acts"), LOSS)
        return before, after

    def deliver(self):
        self.commit(self.req(RECEIVE, INBOX, "receive_civil_notice", OTHER, origin=NOTICE), DUE,
                    reject="outside_notice_audience")
        delivered = self.commit(self.req(RECEIVE, INBOX, "receive_civil_notice", DELEGATE, origin=NOTICE), DUE)
        act = self.commit(self.activity(), DUE)
        self.assertEqual(act.fact["activity"]["notice_receipt_uid"], delivered.occurrence_uid)
        self.assertEqual(act.fact["activity"]["effect_uid"], NOTICE)
        self.assertEqual(act.fact["activity"]["decision_uid"], DECISION)
        self.assertLess(delivered.committed_at.microstep, act.committed_at.microstep)
        self.assertEqual(self.world.civil_view(INBOX, DELEGATE, tick=DUE - 1), [])
        self.assertEqual(self.world.civil_view(INBOX, OTHER, tick=DUE), [])
        views = self.world.civil_view(INBOX, DELEGATE, tick=DUE)
        self.assertEqual([r["observation"]["delivery_tick"] for r in views], [DUE])
        return views

    def witness(self, **data):
        self.assertEqual(self.world._store.verify_archive(), self.world.head()[0])
        write_row("P11_ENGINE04_EVIDENCE", {"case": self._testMethodName, "trace": self.trace, **data})

    def test_attested_handover_and_recovery(self):
        self.open()
        before, interrupted = self.through_outage()
        step = self.req("step:19", AGENDA, STEP, ACTOR, "D-acts")
        self.commit(step, DUE, reject="dwelling_service_unavailable")
        self.commit(self.activity(), DUE, reject="addressed_receipt_missing")
        self.commit(self.handover(), DUE, reject="succession_activity_missing")
        self.commit(self.resume(), DUE, reject="service_handover_missing")
        resident = self.commit(self.req("resident:reading", AGENDA, INSPECT, ACTOR, "D-acts", site=HOME), DUE)
        self.assertFalse(resident.fact["view"]["water"])
        views = self.deliver()
        at_handover = self.observe_state()
        cases = self.world.cases(REGISTRY)
        self.assertEqual(cases[0]["decision"], SOURCE["decision"])
        self.assertEqual(cases[0]["effect"], SOURCE["effect"])
        self.commit(replace(self.handover(), permission=None), DUE, reject="succession_jurisdiction_missing")
        self.commit(self.handover(), DUE, cut=True)
        request = self.handover()
        changed = self.commit(request, DUE)
        self.assertEqual(changed.fact["instruments"], DEBT)
        self.assertEqual(changed.fact["previous_holder"], OPERATOR)
        self.assertEqual(changed.fact["holder"], NEXT)
        self.assertEqual(changed.fact["service_uid"], "home-service")
        after_handover = self.observe_state()
        self.assertEqual(after_handover, at_handover | {"titles": {"home-service": NEXT}})
        self.assertEqual(self.commit(request, DUE), changed)
        self.commit(self.handover("G:second"), DUE, reject="succession_already_applied")
        self.commit(self.resume(actor=OPERATOR), DUE, reject="service_holder_mismatch")
        self.commit(self.resume(handover=NOTICE), DUE, reject="service_handover_missing")
        self.commit(self.resume(watts=6), DUE, reject="restoration_unconfirmed")

        head, anchor = self.world.head(), self.world.source_anchor
        self.world.close()
        self.world = InstitutionalServices(self.directory / "services.sqlite", expected_anchor=anchor)
        self.assertEqual(self.world.head(), head)
        self.assertEqual(self.observe_state(), after_handover)
        recovery = self.resume()
        self.commit(recovery, DUE, cut=True)
        restored = self.commit(recovery, DUE)
        self.assertEqual(restored.fact["interruption_us"], HOUR_US)
        self.assertEqual(restored.fact["outage_uid"], OUTAGE)
        self.assertEqual(restored.fact["handover_uid"], CHANGE)
        self.assertEqual(self.commit(recovery, DUE), restored)
        step = self.req("step:19", AGENDA, STEP, ACTOR, "D-acts")
        completed = self.commit(step, DUE)
        self.assertEqual(self.commit(step, DUE), completed)
        self.assertEqual([r["reservation"] for r in completed.fact["activities"]], ["film"])
        self.assertEqual(completed.fact["dwelling_dependencies"]["film"]["receipt"], restored.occurrence_uid)
        final = self.observe_state()
        self.assertGreater(final["worked_hours"], 0)
        self.assertEqual(final["obligations"], before["obligations"])
        self.assertEqual(final["instruments"], DEBT)
        self.assertEqual(final["market"], before["market"])
        self.assertEqual(final["job"], before["job"])
        self.assertEqual(final["resident_uid"], before["resident_uid"])
        self.assertEqual(final["population"], before["population"])
        self.assertEqual(final["bookings"]["film"]["status"], "completed")
        self.assertEqual(self.world.cases(REGISTRY), cases)
        self.assertLess(changed.committed_at.microstep, restored.committed_at.microstep)
        self.assertLess(restored.committed_at.microstep, completed.committed_at.microstep)
        resident_view = [row for row in self.world.observe(ACTOR, tick=DUE)
                         if row["fact"]["occurrence_uid"] == resident.occurrence_uid]
        self.assertEqual(resident_view[0]["fact"]["local_service"],
                         {"site": HOME, "water": False, "maintenance_access": True})
        self.assertEqual(self.world.observe(OTHER, tick=DUE), [])
        self.witness(before=before, interrupted=interrupted, after_handover=after_handover, final=final,
                     civil_views=views, resident_view=resident_view, case_prefix=self.world.cases(REGISTRY))

    def test_missing_instance_order_leaves_outage_and_commitments_open(self):
        self.open(attested=False)
        before, interrupted = self.through_outage(watts=7, road=False)
        self.assertEqual(interrupted["dwelling"]["inhabitability_reasons"], ["access"])
        views = self.deliver()
        self.commit(self.handover(), DUE, reject="succession_unqualified")
        self.commit(self.resume(), DUE, reject="service_handover_missing")
        self.commit(self.req("step:19", AGENDA, STEP, ACTOR, "D-acts"), DUE,
                    reject="dwelling_service_unavailable")
        final = self.observe_state()
        self.assertEqual(final["bookings"]["film"]["status"], "reserved")
        self.assertEqual(final["obligations"], before["obligations"])
        self.assertEqual(final["market"], before["market"])
        self.assertIsNone(self.world.receipt("step:19"))
        self.witness(before=before, interrupted=interrupted, final=final, civil_views=views,
                     right_censored_at_us=DUE, elapsed_at_cut_us=DUE - LOSS)

    def test_competing_claims_without_attested_candidate_have_no_effect(self):
        self.open(adjudication={"candidates": [OPERATOR, "fixture:other-claimant"]})
        before, interrupted = self.through_outage()
        self.deliver()
        self.commit(self.handover(), DUE, reject="owner_refused")
        final = self.observe_state()
        self.assertEqual(final["titles"], before["titles"])
        self.assertEqual(final["instruments"], before["instruments"])
        self.assertFalse(final["dwelling"]["habitable"])
        self.witness(before=before, interrupted=interrupted, final=final)

    def test_same_booking_runs_at_due_without_the_service_cut(self):
        self.open()
        self.prepare()
        for hour in range(1, 20):
            self.commit(self.req(f"step:{hour}", AGENDA, STEP, ACTOR, "D-acts"), hour * HOUR_US)
        final = self.observe_state()
        due = self.world.receipt("step:19")
        self.assertEqual(due.committed_at.tick, DUE)
        self.assertEqual([r["reservation"] for r in due.fact["activities"]], ["film"])
        self.assertEqual(final["bookings"]["film"]["status"], "completed")
        self.assertIsNone(final["dwelling"]["source_receipt"])
        self.assertEqual(final["titles"], {"home-service": OPERATOR})
        self.assertEqual(final["instruments"], DEBT)
        self.assertEqual(self.world.civil_view(INBOX, DELEGATE, tick=DUE), [])
        self.witness(final=final, interruption_us=0)

    def test_missing_instrument_in_order_is_refused_at_configuration(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            with self.assertRaisesRegex(ValueError, "unqualified service succession binding"):
                composition(directory, adjudication={"instrument_uids": []})
            self.assertFalse((directory / "services.sqlite").exists())
            write_row("P11_ENGINE04_EVIDENCE", {"case": self._testMethodName,
                      "configuration_refusal": "unqualified service succession binding", "journal_created": False})
