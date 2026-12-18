"""Contract checks and paired interventions, sharing the production fixture inputs."""

from dataclasses import asdict, replace
from math import exp, sin
from pathlib import Path
import json
import unittest

from domain import (
    Asset, Link, Site, Transport, ac_lossless_two_bus, branch_flux, delayed_delivery,
    dwelling_views, ecology, energy_balance, resistive_branch, service_projection,
)


ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "fixtures/campaign.json").read_text())


def transport_state(config):
    return Transport(0, {k: Link(*v) for k, v in config["links"].items()},
                     {k: tuple(v) for k, v in config["cargo"].items()}, {},
                     config["energy_j"])


def transport_counterfactual(config):
    before = transport_state(config)
    committed, status = before.admit("load", config["route"], permitted=True)
    branches = {
        "open": committed,
        "closed_after_dispatch": committed,
    }
    trace = []
    for case, state in branches.items():
        for tick in range(5):
            if case == "closed_after_dispatch" and tick in (1, 2):
                state = state.toggle("b-c", tick == 2)
            trace.append((case, tick, state))
            state = state.advance()
    return status, trace


def maintenance_counterfactual(config):
    before = Asset(config["initial_wear"], parts=1)
    results = {}
    for case, request_at in (("immediate", 0), ("deferred", 3)):
        state = before
        entries = []
        for tick in range(7):
            if tick == request_at:
                state, status = state.request(tick, config["repair_ticks"], access=True, inspected=True)
                if status != "committed":
                    raise AssertionError(status)
            entries.append({"tick": tick, **asdict(state),
                            "function_available": state.wear < config["failure_wear"]})
            state = state.advance(tick + 1, config["usage_per_tick"])
        results[case] = entries
    return results


def network_comparison(config):
    susceptance = config["susceptance_pu"]
    limits = config["dc_limits"]
    rows = []
    for load in config["loads_pu"]:
        dc_angle = load / susceptance
        dc_physical_p = susceptance * sin(dc_angle)
        dc_p_error = abs(dc_physical_p - load) / abs(load)
        if load < susceptance:
            angle, reactive = ac_lossless_two_bus(load, susceptance)
            valid_dc = (abs(angle) <= limits["angle_rad"]
                        and dc_p_error <= limits["relative_p_error"]
                        and reactive <= limits["reactive_pu"])
        else:
            angle, reactive, valid_dc = None, None, False
        rows.append({
            "load_pu": load, "capacity_only_accepts": load <= susceptance,
            "dc_angle_rad": dc_angle, "ac_angle_rad": angle,
            "ac_reactive_pu": reactive, "dc_relative_active_error": dc_p_error,
            "dc_admissible_for_fixture": valid_dc,
        })
    return rows


def traffic_comparison(config):
    a0, a1 = config["duration_ticks"]
    c0, c1 = config["capacity_per_tick"]
    step = config["grid_step"]
    power = config["fixture_cost_power"]

    def costs(x, y):
        return a0 * (1 + (x / c0) ** power), a1 * (1 + (y / c1) ** power)

    rows = []
    for volume in config["volume"]:
        # For separable costs, at equilibrium the used paths have equal minimal cost.
        if costs(volume, 0)[0] <= a1:
            wardrop = volume
        else:
            wardrop = min((i * step for i in range(round(volume / step) + 1)),
                          key=lambda x: abs(costs(x, volume - x)[0] - costs(x, volume - x)[1]))
        c_a, c_b = costs(wardrop, volume - wardrop)
        for closure in (False, True):
            candidates = [] if closure else [c_a]
            candidates.append(c_b)
            logit_b = exp(-c_b) / sum(exp(-cost) for cost in candidates)
            rows.append({
                "volume_per_tick": volume, "primary_closed": closure,
                "wardrop_new_flow_primary": 0.0 if closure else wardrop,
                "wardrop_new_flow_secondary": volume if closure else volume - wardrop,
                "logit_secondary_probability_for_new_request": logit_b,
                "event_first_dispatch_delay": None if closure else a0,
                "event_in_flight_policy": "wait_same_route" if closure else "advance",
                "secondary_capacity_shortfall": max(0, volume - c1) if closure else 0,
            })
    return rows


class ContractChecks(unittest.TestCase):
    def setUp(self):
        self.cfg = CONFIG["transport"]
        self.state = transport_state(self.cfg)
        self.route = self.cfg["route"]

    def test_transport_closure_preserves_custody_and_route(self):
        status, trace = transport_counterfactual(self.cfg)
        self.assertEqual(status, "committed")
        lookup = {(case, tick): state for case, tick, state in trace}
        self.assertEqual(lookup["open", 3].custody["load"], ("c", 5))
        delayed = lookup["closed_after_dispatch", 3]
        self.assertNotIn("load", delayed.custody)
        self.assertEqual(delayed.trips["load"].route, tuple(self.route))
        self.assertEqual(delayed.trips["load"].remaining, 1)
        self.assertEqual(lookup["closed_after_dispatch", 4].custody["load"], ("c", 5))
        self.assertTrue(all(state.mass() == self.state.mass() for _, _, state in trace))
        self.assertTrue(all(state.energy == 12 for _, _, state in trace))
        self.assertEqual(lookup["closed_after_dispatch", 4].advance().lost, 1)

    def test_admission_guards_are_atomic(self):
        committed, _ = self.state.admit("load", self.route, True)
        meager = replace(self.state, energy=0)
        cases = ((self.state, "load", self.route, False, "right"),
                 (self.state, "load", ["b-c"], True, "route"),
                 (meager, "load", self.route, True, "energy"),
                 (committed, "load", self.route, True, "custody"),
                 (committed, "second", self.route, True, "capacity"),
                 (self.state.toggle("a-b", False), "second", self.route, True, "capacity"))
        for state, cargo, route, right, expected in cases:
            with self.subTest(reason=expected):
                after, reason = state.admit(cargo, route, right)
                self.assertIs(after, state)
                self.assertEqual(reason, expected)

    def test_releasing_capacity_admits_next_request(self):
        first, _ = self.state.admit("load", self.route, True)
        self.assertEqual(first.capacity("b-c"), 1)
        done = first.advance().advance().advance()
        second, reason = done.admit("second", self.route, True)
        self.assertEqual(reason, "committed")
        self.assertEqual(done.capacity("b-c"), 7)
        self.assertEqual(second.mass(), self.state.mass())

    def test_passive_views_leave_world_and_obligation_unchanged(self):
        state, _ = self.state.admit("load", self.route, True)
        initial = asdict(state)
        for order in (self.route, reversed(self.route)):
            for edge in order:
                state.capacity(edge)
                state.mass()
        self.assertEqual(asdict(state), initial)
        self.assertEqual(state.advance(), state.advance())

    def test_unrelated_route_action_has_no_effect(self):
        state = replace(self.state, links={**self.state.links, "z-w": Link("z", "w", 3, 5, 1, 0)})
        committed, _ = state.admit("load", self.route, True)
        self.assertEqual(committed.advance().trips, committed.toggle("z-w", False).advance().trips)

    def test_exact_energy_and_typed_flux(self):
        self.assertEqual(energy_balance(30, 10, 9, 1, 7), 30)
        self.assertEqual(energy_balance(0, 0, 0, 0, 3), 0)
        with self.assertRaises(ValueError):
            energy_balance(0, 0, 1, 0, 1)
        self.assertEqual(resistive_branch(2, 5, 3), (4, 8))
        self.assertEqual(resistive_branch(2, 3, 5), (-4, 8))
        self.assertEqual(branch_flux(2, 5, 5), 0)

    def test_dc_domain_rejects_high_load_and_boundary(self):
        rows = network_comparison(CONFIG["network"])
        self.assertTrue(all(row["dc_admissible_for_fixture"] for row in rows[:3]))
        self.assertTrue(all(not row["dc_admissible_for_fixture"] for row in rows[3:]))
        self.assertTrue(rows[-1]["capacity_only_accepts"])
        self.assertIsNone(rows[-1]["ac_angle_rad"])

    def test_traffic_views_cannot_resolve_in_flight_obligation(self):
        rows = traffic_comparison(CONFIG["elastic_traffic"])
        self.assertEqual(rows[0]["wardrop_new_flow_primary"], 2)
        closed_high = rows[-1]
        self.assertEqual(closed_high["logit_secondary_probability_for_new_request"], 1)
        self.assertEqual(closed_high["secondary_capacity_shortfall"], 2)
        self.assertEqual(closed_high["event_in_flight_policy"], "wait_same_route")

    def test_ecology_mass_and_no_harvest_overdraw(self):
        after, growth = ecology(5, 2, 1, 3, 12)
        self.assertEqual(after, 5 + 2 - 1 + growth)
        self.assertEqual(ecology(8, 0, 0, 4, 9), (9, 1))
        with self.assertRaises(ValueError):
            ecology(5, 0, 6, 0, 8)

    def test_repair_delayed_needs_material_and_access(self):
        outcomes = maintenance_counterfactual(CONFIG["maintenance"])
        immediate, deferred = outcomes["immediate"], outcomes["deferred"]
        self.assertGreater(sum(row["function_available"] for row in immediate),
                           sum(row["function_available"] for row in deferred))
        self.assertEqual(immediate[1]["wear"], 7)
        self.assertEqual(immediate[2]["wear"], 0)
        for state, access, inspected, expected in ((Asset(5, 0), True, True, "parts"),
                                                  (Asset(5, 1), False, True, "access"),
                                                  (Asset(5, 1), True, False, "inspection")):
            after, reason = state.request(0, 2, access, inspected)
            self.assertIs(after, state)
            self.assertEqual(reason, expected)

    def test_service_couplings_and_m25_projection(self):
        site = Site(50, 20, 100, 8)
        costs = (40, 15, 70, 7)
        project, result = site.start(0, 2, True, costs)
        self.assertEqual(result, "committed")
        self.assertEqual(project.advance(1).built, 0)
        self.assertEqual(project.advance(2).material_kg, 10)
        complete = project.advance(2)
        self.assertEqual(complete.advance(3).built, 1)
        self.assertEqual(complete.dwellings([True, True], 0), (1, 1))
        self.assertEqual(complete.dwellings([True, True], 1), (1, 0))
        self.assertEqual(complete.dwellings([False, True], 0), (0, 0))
        self.assertFalse(service_projection(0, 5, True)["water"])
        self.assertTrue(service_projection(0, 5, True)["maintenance_access"])
        self.assertTrue(service_projection(6, 5, False)["water"])
        self.assertFalse(service_projection(6, 5, False)["maintenance_access"])
        self.assertEqual(replace(site, water_l=10).start(0, 2, True, costs)[1], "resources")
        self.assertEqual(site.start(0, 2, False, costs)[1], "right")

    def test_construction_transport_maintenance_network_composition(self):
        def simulate(available):
            world, status = self.state.toggle("b-c", available).admit("load", self.route, True)
            self.assertEqual(status, "committed" if available else "capacity")
            for _ in range(3):
                world = world.advance()
            delivered = world.custody.get("load") == ("c", 5)
            asset, _ = Asset(wear=10, parts=int(delivered)).request(3, 2, access=True, inspected=True)
            released = asset.advance(5, 0).wear < 10
            water = service_projection(6 if released else 0, 5, True)["water"]
            project, _ = Site(50, 20 if water else 0, 100, 8).start(5, 2, True, (40, 15, 70, 7))
            completed = {"fixture-home"} if project.advance(7).built else set()
            return dwelling_views(completed, {"fixture-home"} if water else set(), set())

        self.assertEqual(simulate(True), ({"fixture-home"}, {"fixture-home"}))
        self.assertEqual(simulate(False), (set(), set()))
        self.assertEqual(dwelling_views({"a", "b"}, {"a", "b"}, {"a"}), ({"a", "b"}, {"b"}))
        with self.assertRaises(ValueError):
            dwelling_views({"a"}, {"a"}, {"b"})

    def test_other_lot_request_needs_m04_and_remote_delay(self):
        blocked, reason = self.state.toggle("a-b", False).admit("load", self.route, True)
        self.assertEqual(reason, "capacity")
        self.assertEqual(blocked.custody["load"], ("a", 6))
        self.assertFalse(delayed_delivery(5, 3, 7))
        self.assertTrue(delayed_delivery(5, 3, 8))
        with self.assertRaises(ValueError):
            delayed_delivery(5, 0, 5)


if __name__ == "__main__":
    unittest.main()
