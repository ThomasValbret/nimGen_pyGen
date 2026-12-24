import json
import unittest

from worldfit.game_core import canonical_bytes
from worldfit.town_rules import CATALOG, generate, route, travel_hours, point_at, utility, LOT
from worldfit.town_life import create_town, TownWorld


class TestTownRules(unittest.TestCase):
    def test_population_and_generation(self):
        a,b=generate("test",166),generate("test",166)
        self.assertEqual(a,b)
        self.assertEqual(len(a["persons"]),166)
        self.assertEqual(a["initial_inputs"],[])
        self.assertNotEqual(a,generate("other",166))
        self.assertEqual(len({p["id"] for p in a["persons"]}),166)
        self.assertTrue(all(p["home"] in a["buildings"] for p in a["persons"]))
        self.assertTrue(any(p["age"]<18 for p in a["persons"]))
        self.assertTrue(any(b["kind"]=="private_school" for b in a["buildings"].values()))
        self.assertTrue(any(b["kind"]=="clinic" for b in a["buildings"].values()))
        self.assertTrue(any(b["kind"]=="bank" for b in a["buildings"].values()))
        self.assertTrue(any(p["tenants"] for p in a["properties"].values()))

    def test_roads_and_affordances(self):
        a,b=[1,0],[17,24]
        path=route(a,b)
        self.assertEqual(path[0],a)
        self.assertEqual(path[-1],b)
        self.assertTrue(all(x%LOT==0 or y%LOT==0 for x,y in path))
        self.assertTrue(all(abs(p[0]-q[0])+abs(p[1]-q[1])==1 for p,q in zip(path,path[1:])))
        h=travel_hours(path)
        self.assertEqual(point_at(path,0,h,0),a)
        self.assertEqual(point_at(path,0,h,h),b)
        self.assertGreater(h,0)
        self.assertIn("eat",CATALOG["apple"]["affordances"])
        self.assertNotIn("eat",CATALOG["pistol"]["affordances"])
        self.assertGreater(utility(500,200,600,300,0,10,100)["desire"],
                           utility(-500,200,600,300,0,10,100)["desire"])
        self.assertFalse(utility(500,200,600,300,0,10,0)["affordable"])


class TestTownWorld(unittest.TestCase):
    def test_empty_book_and_replay(self):
        w=create_town("town-test",166)
        self.assertEqual(len(w.persons),166)
        self.assertEqual(w.scheduled_inputs,[])
        self.assertEqual(w.book,[])
        self.assertTrue(w.conservation_report()["ok"])
        self.assertEqual(canonical_bytes(w.snapshot()),canonical_bytes(create_town("town-test",166).snapshot()))
        w.run(24)
        self.assertEqual(w.book,[])
        self.assertTrue(w.conservation_report()["ok"])
        self.assertGreater(w.town["route_count"],0)
        c=TownWorld.from_snapshot(w.snapshot())
        self.assertEqual(canonical_bytes(w.snapshot()),canonical_bytes(c.snapshot()))
        w.step();c.step()
        self.assertEqual(canonical_bytes(w.snapshot()),canonical_bytes(c.snapshot()))

    def test_refused_input_preserves_busy_participants(self):
        world = create_town("town-refusal", 18)
        actor = next(iter(world.persons))
        world.town["busy_participants"] = [actor]
        before = canonical_bytes(world.snapshot())
        batch = [{"kind": "move", "actor": actor, "destination": world.persons[actor]["home"]},
                 {"kind": "invalid", "actor": actor}]
        with self.assertRaises(ValueError):
            world.step(batch)
        self.assertEqual(canonical_bytes(world.snapshot()), before)

    def test_old_snapshot_requires_explicit_migration_and_preserves_contacts(self):
        world = create_town("town-legacy", 18)
        world.run(3)
        snapshot = world.snapshot()
        contacts = snapshot["environment"]["town"]["contacts"]
        for people in contacts.values():
            people.reverse()
        snapshot["version"] = TownWorld.LEGACY_VERSION
        with self.assertRaisesRegex(ValueError, "migrate_legacy"):
            TownWorld.from_snapshot(snapshot)
        restored = TownWorld.from_snapshot(snapshot, migrate_legacy=True)
        self.assertEqual(restored.snapshot(), snapshot | {"version": TownWorld.VERSION})
        self.assertEqual(snapshot["version"], TownWorld.LEGACY_VERSION)
        world_from_snapshot = TownWorld.from_snapshot(restored.snapshot())
        world_from_snapshot.step()
        restored.step()
        self.assertEqual(restored.snapshot(), world_from_snapshot.snapshot())

    def test_debt_and_object_transfer(self):
        w=create_town("town-debt",166)
        uid=next(u for u,p in w.persons.items() if w.profile(u)["work"]["active"] and p["age_years"]>=18)
        old=w.accounts[uid];reserve=w.accounts["bank-reserve"]
        paid=w._loan(uid,100)
        self.assertGreater(paid,0)
        self.assertEqual(w.accounts[uid],old+paid)
        self.assertEqual(w.accounts["bank-reserve"],reserve-paid)
        self.assertTrue(w.conservation_report()["ok"])
        o=next(o for o in w.objects.values() if o.get("town_type")=="apple")
        total=w._raw_totals()
        w._transfer_object(o,uid,w.persons[uid]["home"])
        self.assertEqual(total,w._raw_totals())
        w.assert_invariants()

    def test_routes_from_actual_location(self):
        w=create_town("town-route",166)
        uid=next(iter(w.persons)); origin=w.persons[uid]["position"]
        self.assertTrue(w._travel(uid,"park-0","test"))
        j=w.social["journeys"][uid]
        self.assertEqual(j["path"][0],w.town["buildings"][origin]["door"])
        self.assertEqual(j["path"][-1],w.town["buildings"]["park-0"]["door"])
        self.assertEqual(w.persons[uid]["position"],"transit")
        self.assertGreater(j["due"],w.tick)
        w.assert_invariants()


if __name__=="__main__":
    unittest.main()
