"""IMP-02 contrasts over actual P07 routine, H service and inherited P08."""

from contextlib import closing
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns
import unittest

from test_g5_mobility_presence import ARRIVAL, DEPARTURE, DISPATCH, advance
from test_g5_shared_agenda import ACTOR, CHILD, OTHER, SPOUSE, scenario, receipt_data
from test_world_ports import fixture
from worldfit.mobility_presence import mobility_balance
from worldfit.shared_agenda import HOUR_US, KIND, PARTICIPATE, RESERVE, STEP
from worldfit.world_boundary import Authority, Interval, Refusal
from worldfit.world_ports import Command, Permission, Port
from worldfit.world_services import INSPECT, NETWORK, SERVICE, SET, WorldServices


AGENDA, SERVICES, REGISTRY = "D-foyer", "H-water", "G-foyer"
HOME, LOCATION, OPERATOR = "family_home", "imp-02-reference", "utility"
END = 24 * HOUR_US
SOURCE = "P05-J:H:synthetic-service-projection"


def compose(path, *, late=False, binding=None):
    world = scenario(late=late)
    offers = {
        uid: {"source": f"P07-v2:agenda:{uid}", "actor": ACTOR, "participants": participants,
              "consents": {actor: f"{uid}:{actor}" for actor in participants}, "kind": kind,
              "site": HOME, "resource": uid, "cost": 0, "payee": None, "start": 19, "end": 20,
              "cancellation_source": "fixture:EXP-09A-zero-cost-withdrawal"}
        for uid, kind, participants in (("film", "leisure", [ACTOR, SPOUSE, CHILD]),
                                         ("garde", "care", [ACTOR, CHILD]))
    }
    rights, mandates, rule = {}, {}, []

    def authorize(actor, mandate, actions):
        scopes = [[action, LOCATION, target] for action, target in actions]
        rule.extend(scopes)
        for target in sorted({target for _, target in actions}):
            rights[actor, target] = {"id": target, "subject": actor, "jurisdiction": LOCATION,
                                     "status": "recognized", "start": 0, "end": END}
        mandates[mandate] = {"principal": actor, "agent": actor, "start": 0, "end": END,
                             "scope": scopes, "parent": None, "root_authorized": True,
                             "source": "fixture:IMP-02:" + mandate}

    authorize(ACTOR, "D-acts", [(STEP, "foyer"), (RESERVE, "film"), (RESERVE, "garde"), (INSPECT, HOME)])
    authorize(OTHER, "outside", [(INSPECT, HOME)])
    authorize(OPERATOR, "H-acts", [(SET, HOME)])
    for uid, offer in offers.items():
        for actor, mandate in offer["consents"].items():
            authorize(actor, mandate, [(PARTICIPATE, uid)])
    d = Port(KIND, AGENDA, "foyer", None,
             {"snapshot": world.snapshot(), "bookings": {}, "origin_tick": 0, "horizon": 24,
              "offers": offers, "resources": {"film": 3, "garde": 2},
              "registry_key": REGISTRY, "jurisdiction": LOCATION})
    g = Port("G", REGISTRY, "foyer-registry", None,
             {"version": 0, "rights": list(rights.values()), "mandates": mandates,
              "rule": {"start": 0, "end": END, "scope": rule}, "revocation_effect": "emit"})
    h = Port(SERVICE, SERVICES, "home-service", None, {
        "agenda_key": AGENDA, "required_offers": ["film"],
        "sites": {HOME: {"source": SOURCE, "pump_w": 7, "supply_w": 7,
                         "road_open": True, "receipt": None}},
    } | (binding or {}))
    inherited, owners = fixture()
    own = tuple(Authority(port.authority_key, port.authority_key, port.instance_uid, Interval(0, END))
                for port in (d, g, h))
    return WorldServices.create(path, world_uid="imp-02-reference", ports=(*inherited, d, g, h),
                                authorities=(*owners, *own))


def write_row(variable, data):
    if path := os.environ.get(variable):
        with Path(path).open("a", encoding="utf-8") as out:
            print(json.dumps(data, sort_keys=True, ensure_ascii=False), file=out)


class WorldServicesTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "imp-02.sqlite"
        self.cohort = "control"

    def start(self, cohort="control", *, late=False):
        self.cohort = cohort
        self.world = compose(self.path, late=late)
        self.addCleanup(lambda: self.world.close())

    def witness(self, status, **data):
        write_row("P11_WORLD_SERVICES_EVIDENCE", {"case": self._testMethodName, "cohort": self.cohort,
                                                "status": status, **data})

    def request(self, uid, action, *, actor=ACTOR, mandate="D-acts", **payload):
        key = SERVICES if action == SET else AGENDA
        return Command(uid, key, key, self.world.read(key)["version"], action, actor, payload,
                       Permission(REGISTRY, self.world.read(REGISTRY)["version"], mandate, LOCATION))

    def apply(self, command, tick, *, reject=None, hook=None):
        before = self.world.head()
        wall, cpu = perf_counter_ns(), process_time_ns()

        def dispatch():
            proposed = self.world.propose(command, tick=tick)
            resolved = self.world.resolve(proposed)
            return self.world.engage(resolved, tick=tick, **({"hook": hook} if hook else {}))

        if reject:
            with self.assertRaises(Refusal) as failure:
                dispatch()
            self.assertEqual(failure.exception.code, reject)
            result = None
        else:
            result = dispatch()
        after_wall, after_cpu = perf_counter_ns(), process_time_ns()
        after = self.world.head()
        if reject:
            self.assertEqual(after, before)
        write_row("P11_WORLD_SERVICES_TIMINGS", {"case": self._testMethodName, "cohort": self.cohort,
                                                "action": command.action, "refusal": reject, "tick": tick,
                                                "head_before": before[0], "head_after": after[0],
                                                "wall_ns": after_wall - wall, "cpu_ns": after_cpu - cpu})
        self.witness("refused" if reject else "replayed" if before == after else "committed",
                     command=asdict(command), tick=tick, before=before, after=after,
                     code=reject, receipt=receipt_data(result) if result else None)
        return result

    def service(self, uid, hour, watts, road=True):
        return self.apply(self.request(uid, SET, actor=OPERATOR, mandate="H-acts",
                                       site=HOME, supply_w=watts, road_open=road), hour * HOUR_US)

    def advance_to(self, end):
        start = self.world.read(AGENDA)["state"]["snapshot"]["tick"]
        hours = []
        for hour in range(start, end):
            self.apply(self.request(f"step:{hour}", STEP), hour * HOUR_US)
            snap = self.world.read(AGENDA)["state"]["snapshot"]
            person = snap["persons"][ACTOR]
            social = snap["environment"]["social_life"]
            hours.append({"hour": hour, "attendance_total": social["attendance_hours"][ACTOR],
                          "position": person["position"], "income": person["flows"]["income"],
                          "expense": person["flows"]["expense"], "balance": snap["accounts"][ACTOR]})
        self.witness("work_and_budget", actor=ACTOR, hours=hours)
        return hours

    def state(self):
        binding = self.world.read(AGENDA)["state"]
        snap = binding["snapshot"]
        social = snap["environment"]["social_life"]
        actor = snap["persons"][ACTOR]
        return {
            "hour": snap["tick"], "bookings": binding["bookings"], "accounts": snap["accounts"],
            "home": actor["home"], "position": actor["position"],
            "work": social["profiles"][ACTOR]["work"],
            "attendance": social["attendance_hours"][ACTOR],
            "missed_work": social["missed_work_hours"][ACTOR],
            "obligations": actor["social"]["obligations"],
            "care_deficit": {uid: value for uid, value in social["care_deficit"].items()
                             if ACTOR in social["profiles"][uid]["parents"]},
            "housing": self.world.dwelling(SERVICES, HOME),
        }

    def endpoint(self):
        summary = self.state()
        self.witness("endpoint", summary=summary, head=self.world.head())
        write_row("P11_WORLD_SERVICES_TIMINGS", {"case": self._testMethodName, "cohort": self.cohort,
                                                "journal_main_file_bytes": self.path.stat().st_size,
                                                "commits": self.world.head()[0], "hours": summary["hour"]})
        return summary

    def test_ordinary_work_home_service_and_observers(self):
        self.start("usual")
        initial = self.state()
        booking = self.apply(self.request("film", RESERVE, offer="film"), 0)
        self.assertIn(NETWORK, [read.schema_uid for read in booking.reads])
        self.assertEqual(booking.fact["dwelling_dependencies"]["film"],
                         {"site": HOME, "source": SOURCE, "receipt": None})
        hours = self.advance_to(20)
        due = self.world.receipt("step:19")
        self.assertEqual(due.fact["activities"][0]["reservation"], "film")
        self.assertIn(NETWORK, [read.schema_uid for read in due.reads])
        actor_view = [event for event in self.world.household_view(ACTOR)
                      if event["type"] == "social_agenda_activity"]
        child_view = [event for event in self.world.household_view(CHILD)
                      if event["type"] == "social_agenda_activity"]
        outsider_view = [event for event in self.world.household_view(OTHER)
                         if event["type"] == "social_agenda_activity"]
        self.assertEqual(len(actor_view), 1)
        self.assertEqual(actor_view[0]["id"], due.fact["activities"][0]["event"])
        self.assertEqual(actor_view[0]["id"], child_view[0]["id"])
        self.assertEqual(outsider_view, [])
        self.witness("views", actor=actor_view, child=child_view, outsider=outsider_view)
        after = self.endpoint()
        self.assertGreater(after["attendance"], 0)
        profile = self.world.read(AGENDA)["state"]["snapshot"]["environment"]["social_life"]["profiles"][ACTOR]
        previous_attendance = 0
        for row in hours:
            if row["attendance_total"] > previous_attendance:
                self.assertEqual(row["position"], profile["work"]["place"])
                self.assertEqual(row["income"], profile["hourly_wage"])
            previous_attendance = row["attendance_total"]
        self.assertEqual(after["accounts"][ACTOR], initial["accounts"][ACTOR]
                         + sum(row["income"] - row["expense"] for row in hours))
        self.assertEqual(sum(after["accounts"].values()), sum(initial["accounts"].values()))
        self.assertEqual((after["home"], after["position"]), (HOME, HOME))
        self.assertEqual(after["bookings"]["film"]["status"], "completed")
        self.assertEqual(after["obligations"], initial["obligations"])
        self.assertTrue(after["housing"]["habitable"])
        self.assertFalse(after["housing"]["vacant"])

    def test_late_work_refuses_same_offer(self):
        self.start("usual", late=True)
        self.apply(self.request("film", RESERVE, offer="film"), 0, reject="work_conflict")
        self.advance_to(20)
        after = self.endpoint()
        self.assertGreater(after["attendance"], 0)
        self.assertEqual(after["work"]["end"], 21)
        self.assertEqual(after["bookings"], {})

    def test_care_reservation_excludes_same_actor(self):
        self.start()
        self.apply(self.request("garde", RESERVE, offer="garde"), 0)
        self.apply(self.request("film", RESERVE, offer="film"), 0, reject="person_conflict")
        self.assertEqual(self.state()["bookings"]["garde"]["status"], "reserved")

    def test_right_censored_before_due(self):
        self.start("right_censored")
        self.apply(self.request("film", RESERVE, offer="film"), 0)
        self.advance_to(18)
        after = self.endpoint()
        self.assertEqual(after["bookings"]["film"]["status"], "reserved")
        self.assertIsNone(self.world.receipt("step:19"))

    def test_interruption_preserves_obligations_and_restoration_has_a_cause(self):
        self.start("stress")
        self.apply(self.request("film", RESERVE, offer="film"), 0)
        self.advance_to(18)
        before = self.state()
        outage = self.service("outage", 18, 6)
        interrupted = self.state()
        self.assertEqual({key: value for key, value in interrupted.items() if key != "housing"},
                         {key: value for key, value in before.items() if key != "housing"})
        self.assertEqual(interrupted["housing"]["source_receipt"], "outage")
        self.assertTrue(interrupted["housing"]["occupied"])
        self.assertFalse(interrupted["housing"]["habitable"])
        self.assertFalse(interrupted["housing"]["vacant"])
        self.witness("interruption", before=before, after=interrupted)
        self.apply(self.request("away", INSPECT, site=HOME), 18 * HOUR_US, reject="resident_not_present")
        self.advance_to(19)
        degraded = self.state()
        self.assertEqual(degraded["position"], HOME)
        self.assertFalse(degraded["housing"]["habitable"])
        tick = 19 * HOUR_US
        step = self.request("step:19", STEP)
        self.apply(step, tick, reject="dwelling_service_unavailable")
        self.assertIsNone(self.world.receipt("step:19"))

        self.apply(self.request("outside", INSPECT, actor=OTHER, mandate="outside", site=HOME),
                   tick, reject="resident_not_present")
        inspect = self.apply(self.request("inspection", INSPECT, site=HOME), tick)
        self.assertEqual(inspect.fact["source_receipt"], outage.occurrence_uid)
        self.assertEqual(self.world.read(SERVICES)["version"], outage.version)
        prior = self.world.observe(ACTOR, tick=tick - 1)
        local = [row for row in self.world.observe(ACTOR, tick=tick) if row["fact"]["action"] == INSPECT]
        self.assertEqual([row for row in prior if row["fact"]["action"] == INSPECT], [])
        self.assertEqual(local[0]["fact"]["local_service"],
                         {"site": HOME, "water": False, "maintenance_access": True})
        self.assertEqual(local[0]["received"], tick)
        self.assertNotIn("source_receipt", local[0]["fact"])
        outside = self.world.observe(OTHER, tick=tick)
        self.assertEqual(outside, [])
        self.assertEqual(self.world.observe(SPOUSE, tick=tick), [])
        self.assertEqual(self.world.notify(inspect, tick=tick - 1), "not-due")
        self.assertEqual(self.world.notify(inspect, tick=tick), "received")
        self.assertEqual(self.world.notify(inspect, tick=tick), "duplicate")
        self.witness("views", resident=local, outsider=outside, received_tick=tick)

        anchor, head = self.world.source_anchor, self.world.head()
        self.world.close()
        self.world = WorldServices(self.path, expected_anchor=anchor)
        self.assertEqual(self.world.head(), head)
        self.assertEqual(self.state(), degraded)
        self.apply(self.request("step:19", STEP), tick, reject="dwelling_service_unavailable")
        self.service("restored", 19, 7)
        request = self.request("step:19", STEP)
        receipt = self.apply(request, tick)
        self.assertEqual(receipt.fact["dwelling_dependencies"]["film"]["receipt"], "restored")
        self.assertEqual(receipt.fact["activities"][0]["reservation"], "film")
        self.assertEqual(self.apply(request, tick), receipt)
        self.assertEqual(self.world.notify(inspect, tick=tick), "duplicate")
        self.assertEqual([row for row in self.world.observe(ACTOR, tick=tick)
                          if row["fact"]["action"] == INSPECT], local)
        after = self.endpoint()
        self.assertEqual(after["obligations"], before["obligations"])
        self.assertEqual(after["bookings"]["film"]["status"], "completed")

    def test_stale_service_resolution_and_separate_access_interruptions(self):
        self.start()
        request = self.request("film", RESERVE, offer="film")
        resolved = self.world.resolve(self.world.propose(request, tick=0))
        self.service("still-ready", 0, 8)
        head = self.world.head()
        with self.assertRaisesRegex(Refusal, "^stale_read$"):
            self.world.engage(resolved, tick=0)
        self.assertEqual(self.world.head(), head)
        self.witness("refused", code="stale_read", before=head, after=self.world.head(),
                     reads=[asdict(read) for read in resolved.reads])
        self.service("road-closed", 0, 8, road=False)
        self.assertEqual(self.world.dwelling(SERVICES, HOME)["inhabitability_reasons"], ["access"])
        self.apply(request, 0, reject="dwelling_service_unavailable")
        self.apply(self.request("garde", RESERVE, offer="garde"), 0)
        self.assertEqual(self.state()["bookings"]["garde"]["status"], "reserved")

    def test_unauthorized_service_change_and_atomic_failure(self):
        self.start("stress")
        loss = self.request("loss", SET, actor=OPERATOR, mandate="H-acts", site=HOME,
                            supply_w=0, road_open=True)
        self.apply(replace(loss, permission=None), 0, reject="permission_missing")
        self.apply(replace(loss, actor_uid=ACTOR), 0, reject="permission_denied")
        self.apply(replace(loss, owner_uid="unbound"), 0, reject="foreign_owner")
        before = self.world.head()

        def fault(stage):
            if stage == "before_commit":
                raise RuntimeError("cut")

        with self.assertRaisesRegex(RuntimeError, "^cut$"):
            self.apply(loss, 0, hook=fault)
        self.assertEqual(self.world.head(), before)
        self.assertTrue(self.world.dwelling(SERVICES, HOME)["habitable"])
        self.assertIsNone(self.world.receipt("loss"))
        self.witness("rolled_back", command=asdict(loss), before=before, after=self.world.head())
        self.apply(loss, 0)
        self.apply(replace(loss, payload=loss.payload | {"supply_w": 7}), 0, reject="occurrence_conflict")

    def test_inherited_mobility_and_agenda_share_one_journal(self):
        self.start()
        reserve = self.apply(self.request("film", RESERVE, offer="film"), 0)
        departure = self.apply(DISPATCH, 0)
        self.advance_to(1)
        self.apply(DEPARTURE, 1)
        self.apply(advance("H:progress", 1), 10)
        before = mobility_balance(self.world, "E")
        self.assertEqual(before["in_transit"], {"b": departure.occurrence_uid})
        self.apply(advance("H:arrive", 2), 20)
        arrival = self.apply(ARRIVAL, 21)
        after = mobility_balance(self.world, "E")
        self.assertEqual(arrival.fact["location"], "S")
        self.assertEqual(arrival.fact["residence"], "N")
        self.assertEqual(after["physical_residual"], 0)
        self.assertEqual(after["residences"]["N"]["residual"], 0)
        self.assertEqual(self.world.head()[0], 7)
        self.assertEqual(self.world.receipt("film"), reserve)
        self.witness("mobility", before=before, after=after, head=self.world.head())

    def test_unbound_service_offers_fail_at_composition(self):
        with self.assertRaisesRegex(ValueError, "service offer must bind"):
            with closing(compose(self.path, binding={"required_offers": ["unknown"]})):
                pass
        self.assertFalse(self.path.exists())
        self.witness("refused", code="invalid_service_binding")
