"""Pairwise contrasts on the published P11 reference circuits."""
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_world_circuits import SHIP, act, seat, settle, setup_world
from test_world_ports import command, order
from worldfit.world_boundary import CALENDAR, Refusal
from worldfit.world_circuits import ACTIVITY
from worldfit.world_ports import CUSTODY


def execute(world, request, tick):
    return world.engage(world.resolve(world.propose(request, tick=tick)), tick=tick)


def receipt_data(receipt):
    data = asdict(receipt)
    del data["_fact"]
    return data | {"fact": receipt.fact}


def advance(world, tick, availability):
    request = command(f"h{tick}", "cargo", tick - 1, "advance", {"availability": availability})
    return execute(world, replace(request, owner_uid="H"), tick)


class SelectionDiscriminators(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = None
        if path := os.environ.get("SEL01_EVIDENCE"):
            cls.evidence = Path(path).open("x", encoding="utf-8")
            cls.addClassCleanup(cls.evidence.close)

    def witness(self, **data):
        if self.evidence is not None:
            print(json.dumps({"case": self._testMethodName, **data}, ensure_ascii=False, sort_keys=True),
                  file=self.evidence)

    def paired_worlds(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        return tuple(self.enterContext(setup_world(directory / f"{arm}.sqlite"))
                     for arm in ("control", "intervention"))

    def refuse(self, world, request, tick, code):
        head = world.head()
        with self.assertRaises(Refusal) as failure:
            execute(world, request, tick)
        self.assertEqual(failure.exception.code, code)
        self.assertEqual(world.head(), head)
        self.assertIsNone(world.receipt(request.occurrence_uid))
        return {"command": asdict(request), "tick": tick, "code": code,
                "head_before": head, "head_after": world.head()}

    def test_inventory_and_custody_diverge_at_arrival_and_settlement(self):
        open_route, interrupted = self.paired_worlds()
        for world in (open_route, interrupted):
            execute(world, order("o1"), 1)
            shipment = execute(world, SHIP, 1)
            advance(world, 2, {})
        common_head = open_route.head()
        self.assertEqual(common_head, interrupted.head())

        open_schedule = {3: {}, 4: {}}
        interrupted_schedule = {3: {"bc": False}, 4: {"bc": True}}
        route_open = [advance(open_route, tick, availability)
                      for tick, availability in open_schedule.items()]
        route_interrupted = [advance(interrupted, tick, availability)
                             for tick, availability in interrupted_schedule.items()]
        arrived_f, delayed_f = open_route.read("F"), interrupted.read("F")
        arrived_h, delayed_h = open_route.read("cargo"), interrupted.read("cargo")
        self.assertEqual(arrived_f, delayed_f)
        self.assertEqual(open_route.balance("F"), interrupted.balance("F"))
        self.assertEqual(open_route.balance("F")["goods"]["food"]["in_transit"], 2)
        self.assertEqual(arrived_h["state"]["transport"]["custody"]["o1"], ["c", 2])
        self.assertIn("o1", delayed_h["state"]["transport"]["trips"])
        self.assertEqual(route_open[-1].fact["arrivals"]["o1"],
                         {"departure": "shipment", "destination": "c", "quantity": 2, "unit": "food"})
        self.assertEqual(route_interrupted[-1].fact["arrivals"], {})
        self.assertEqual(route_open[-1].authority.owner_uid, "H")

        refused = self.refuse(interrupted, settle("h4"), 4, "arrival_unconfirmed")
        paid = execute(open_route, settle("h4"), 4)
        settled_f = open_route.read("F")
        self.assertEqual(paid.authority.owner_uid, "F")
        self.assertIn(CUSTODY, {read.schema_uid for read in paid.reads})
        self.assertEqual(open_route.read("cargo"), arrived_h)
        self.assertEqual(settled_f["state"]["stock"]["b|food"], 2)
        self.assertEqual(paid.fact["amount"], 6)
        self.assertEqual(paid.fact["currency"], "X")

        delayed_arrival = advance(interrupted, 5, {})
        delayed_payment = execute(interrupted, settle("h5"), 5)
        self.assertEqual(delayed_arrival.fact["arrivals"], route_open[-1].fact["arrivals"])
        self.assertEqual(open_route.balance("F"), interrupted.balance("F"))
        self.assertEqual(settled_f["state"]["stock"], interrupted.read("F")["state"]["stock"])
        self.assertEqual(open_route.balance("F")["goods"]["food"],
                         {"available": 2, "in_transit": 0, "reserved": 0, "total": 2})
        self.witness(common_head=common_head, shipment=receipt_data(shipment),
                     availability={"open": open_schedule, "interrupted": interrupted_schedule},
                     open_route_advance=list(map(receipt_data, route_open)),
                     interrupted_route_advance=list(map(receipt_data, route_interrupted)),
                     F_at_tick_4_before_settlement={"open": arrived_f, "interrupted": delayed_f},
                     H_at_tick_4={"open": arrived_h, "interrupted": delayed_h},
                     refusal=refused, settlement_at_4=receipt_data(paid),
                     F_after_settlement=settled_f, H_after_settlement=open_route.read("cargo"),
                     arrival_at_5=receipt_data(delayed_arrival),
                     settlement_at_5=receipt_data(delayed_payment),
                     final_F_balances={"open": open_route.balance("F"),
                                       "interrupted": interrupted.balance("F")})

    def test_same_calendar_and_tick_allow_different_activity_histories(self):
        completed, incomplete = self.paired_worlds()
        for world in (completed, incomplete):
            execute(world, seat("seat1", 0, 1, 5), 0)
            execute(world, act("first", 0, "seat1"), 3)
            agenda_before_enrollment = world.read("D")
            skill_before_enrollment = world.read("B")
            enrolled = execute(world, seat("seat2", 1, 6, 9), 6)
            self.assertEqual(world.read("B"), skill_before_enrollment)
            self.assertEqual(world.read("D")["version"], agenda_before_enrollment["version"] + 1)
        common_head = completed.head()
        self.assertEqual(common_head, incomplete.head())
        agenda_before = completed.read("D")
        skill_before = completed.read("B")

        refused = self.refuse(incomplete, act(completed=False), 7, "practice_unavailable")
        completed_act = act()
        result = execute(completed, completed_act, 7)
        self.assertEqual(enrolled.authority.owner_uid, "D")
        self.assertEqual(result.authority.owner_uid, "B")
        self.assertIn(CALENDAR, {read.schema_uid for read in result.reads})
        self.assertEqual(result.fact["activity"],
                         {"uid": "second", "holder": "b", "tick": 7, "enrollment": "seat2",
                          "enrollment_version": enrolled.version, "schema_uid": ACTIVITY})

        self.assertEqual(completed.read("D"), agenda_before)
        self.assertEqual(incomplete.read("D"), agenda_before)
        self.assertEqual(completed.balance("D", tick=7), incomplete.balance("D", tick=7))
        self.assertEqual(completed.balance("D", tick=7)["unit"], "place")
        self.assertEqual(incomplete.read("B"), skill_before)
        self.assertEqual(skill_before["state"]["score"], "1/2")
        self.assertEqual(completed.read("B")["state"]["score"], "2/3")
        self.assertEqual({row["uid"] for row in completed.read("B")["state"]["activities"].values()},
                         {"first", "second"})
        self.assertEqual({row["uid"] for row in incomplete.read("B")["state"]["activities"].values()},
                         {"first"})

        head = completed.head()
        replay = execute(completed, act(), 8)
        self.assertEqual(replay, result)
        self.assertEqual(completed.head(), head)
        duplicate = self.refuse(completed, act("duplicate", 2), 8, "already_consumed")
        self.witness(common_head=common_head, enrollment=receipt_data(enrolled),
                     evaluated_at=7, D_before_enrollment=agenda_before_enrollment,
                     B_before_enrollment=skill_before_enrollment,
                     D_before=agenda_before, B_before=skill_before,
                     D_after={"completed": completed.read("D"), "incomplete": incomplete.read("D")},
                     D_balance=completed.balance("D", tick=7),
                     B_after={"completed": completed.read("B"), "incomplete": incomplete.read("B")},
                     refusal=refused, completion_request=asdict(completed_act),
                     completion=receipt_data(result), replay=receipt_data(replay),
                     duplicate_refusal=duplicate)


if __name__ == "__main__":
    unittest.main(verbosity=2)
