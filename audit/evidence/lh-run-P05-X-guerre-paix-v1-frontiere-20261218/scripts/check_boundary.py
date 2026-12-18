"""Compare a passive civil access view with a time-dependent transport fixture."""

from fractions import Fraction
import json
from pathlib import Path
import sys
import unittest

WORK = Path(__file__).resolve().parents[1]
INPUTS = WORK.parent / "inputs"
sys.path.insert(0, str(INPUTS / "x_models"))
import pilot


def read(path):
    return json.loads(path.read_bytes())


def service_inputs(fixture, fit):
    repair = fixture["restoration_inputs"]
    gain = Fraction(pilot.restoration(
        **repair, shape=fit["selected_form"], coefficient=Fraction(fit["coefficient"]["exact"])
    ))
    if gain.denominator != 1:
        raise ValueError("Le témoin exige le stock entier de la fixture publiée.")
    stock = repair["stock"] + int(gain)
    fleet = pilot.operational_fleet(fixture["assets"])
    places = fleet["navette"] * fixture["places_per_operational_unit"]
    return (stock, fixture["support_capacity"]), places


def corridor(links, route, origin, destination):
    current = origin
    edges = []
    visited = {origin}
    if set(route) != set(links) or len(route) != len(links):
        raise ValueError("Le témoin exige le corridor complet et sans branchement.")
    for name in route:
        link = links[name]
        if link["start"] != current or link["end"] in visited:
            raise ValueError("Le témoin exige un corridor orienté simple.")
        current = link["end"]
        visited.add(current)
        if link["available"]:
            edges.append((link["start"], link["end"], link["duration"]))
    if current != destination:
        raise ValueError("Destination hors du corridor du témoin.")
    return edges


def observe(trace, protocol, stocks, places):
    origin, destination = protocol["origin"], protocol["destination"]
    cargo = protocol["cargo"]
    samples = []
    for sample in sorted(trace, key=lambda row: (row["case"], row["sample_tick"])):
        state = sample["state"]
        edges = corridor(state["links"], protocol["directed_route"], origin, destination)
        view = pilot.observe_service(stocks, places, edges, [origin], destination)
        trip = state["trips"].get(cargo)
        samples.append({
            "case": sample["case"],
            "tick": sample["sample_tick"],
            "open_links": sorted(name for name, link in state["links"].items() if link["available"]),
            "service_capacity_x": view["capacity"],
            "static_access_ticks_h": view["access_times"][origin],
            "committed_trip_remaining_ticks_h": trip["remaining"] if trip else None,
            "cargo_custody_h": state["custody"].get(cargo),
        })
    return samples


class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = read(WORK / "fixtures/protocol.json")
        cls.trace = read(INPUTS / "h_results/transport_trace.json")["trace"]
        fixture = read(INPUTS / "x_fixtures/composition.json")
        fit = read(INPUTS / "x_results/results.json")["fits"]["restoration"]
        cls.stocks, cls.places = service_inputs(fixture, fit)
        cls.samples = observe(cls.trace, cls.protocol, cls.stocks, cls.places)
        cls.by_case = {(row["case"], row["tick"]): row for row in cls.samples}

    def test_closure_changes_access_at_constant_capacity(self):
        for case in self.protocol["cases"]:
            self.assertEqual(self.by_case[case, 0]["static_access_ticks_h"], 3)
        closed = self.by_case["closed_after_dispatch", 1]
        self.assertIsNone(closed["static_access_ticks_h"])
        self.assertEqual({row["service_capacity_x"] for row in self.samples}, {5})

    def test_same_reopened_view_does_not_determine_arrival(self):
        open_at_two = self.by_case["open", 2]
        reopened_at_two = self.by_case["closed_after_dispatch", 2]
        for field in ("open_links", "service_capacity_x", "static_access_ticks_h"):
            self.assertEqual(open_at_two[field], reopened_at_two[field])
        self.assertEqual(reopened_at_two["static_access_ticks_h"], 3)
        self.assertEqual(open_at_two["committed_trip_remaining_ticks_h"], 1)
        self.assertEqual(reopened_at_two["committed_trip_remaining_ticks_h"], 2)
        arrivals = {
            case: min(row["tick"] for row in self.samples
                      if row["case"] == case and row["cargo_custody_h"] == ["c", 5])
            for case in self.protocol["cases"]
        }
        self.assertEqual(arrivals, {"open": 3, "closed_after_dispatch": 4})

    def test_observation_is_passive_and_order_invariant(self):
        trace = read(INPUTS / "h_results/transport_trace.json")["trace"]
        before = json.dumps(trace)
        self.assertEqual(observe(trace, self.protocol, self.stocks, self.places), self.samples)
        self.assertEqual(json.dumps(trace), before)
        for sample in trace:
            links = sample["state"]["links"]
            sample["state"]["links"] = dict(reversed(list(links.items())))
        self.assertEqual(observe(trace[::-1], self.protocol, self.stocks, self.places), self.samples)

    def test_reverse_direction_is_outside_the_fixture(self):
        links = self.trace[0]["state"]["links"]
        with self.assertRaises(ValueError):
            corridor(links, self.protocol["directed_route"][::-1], "c", "a")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BoundaryTests)
    outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    if not outcome.wasSuccessful():
        sys.exit(1)
    result = {"synthetic": True, "checks_passed": outcome.testsRun, "observations": BoundaryTests.samples}
    data = json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    with (WORK.parent / "boundary_trace.json").open("x", encoding="utf-8") as file:
        file.write(data)
