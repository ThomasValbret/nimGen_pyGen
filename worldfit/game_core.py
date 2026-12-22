"""Deterministic, approximate individual-layer GAME, not a population forecast.

All new numerical coefficients are declared game conventions in data/game.
The engine uses a small set of common forms: balance, limiting capacity,
bounded relaxation, hysteresis, weighted multicourse decisions, transmission,
learning, and delayed exclusive allocation. The named catalogue is projected by
game_links; a new catalogue item does not entail a new constitutive formula.

One tick is one game hour. Stocks and fixed-point intensities are integers.
Division floors; prices round up. The seed is an immutable addressing key,
inputs have their own append-only book, and observations do not advance RNG.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SCALE = 1000
ACTIVITIES = ("care", "drink", "eat", "explore", "fetch_water", "learn", "rest", "socialize", "steal", "wait", "work")
RESOURCES = ("water_ml", "food_kj", "medicine_doses")
COURSES = ("survival", "comfort", "attachment", "duty", "autonomy", "curiosity", "equity", "identity", "reciprocity", "status")
INPUT_KINDS = ("assign", "deliver_water", "deliver_food", "deliver_medicine", "break_channel", "repair_channel", "inform", "transfer", "lend", "repay", "promise", "set_policy", "move", "care")
OCCUPYING_EVENTS = frozenset({"begin_action", "action", "move", "water"})


def canonical_bytes(value: Any) -> bytes:
    """Portable canonical JSON: no floats, string keys, UTF-8, sorted keys."""
    def check(v):
        if isinstance(v, float):
            raise TypeError("Floating point values are not part of the game state")
        if isinstance(v, dict):
            if any(not isinstance(k, str) for k in v):
                raise TypeError("Canonical dictionaries require string keys")
            for x in v.values():
                check(x)
        elif isinstance(v, (list, tuple)):
            for x in v:
                check(x)
        elif not isinstance(v, (str, int, bool, type(None))):
            raise TypeError("Unsupported canonical value: " + type(v).__name__)
    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _merge(base, patch):
    out = deepcopy(base)
    for k, v in (patch or {}).items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else deepcopy(v)
    return out


def clamp(value, lower=0, upper=SCALE):
    return max(lower, min(upper, int(value)))


def relax(value, target, rate):
    return clamp(value + (target - value) * rate // SCALE)


def weighted_course_score(weights, courses, habit_bonus=0, extension_bonus=0,
                          risk=0, switch_cost=0):
    """Common integer arbitration kernel for all layers' action proposals.

    Courses are already discounted; callers specify concrete consequences.
    This is exactly the original individual score, not a new city utility.
    """
    return (sum(weights[c] * courses[c] for c in COURSES) // SCALE
            + habit_bonus + extension_bonus - risk - switch_cost)


def _integer(value, name, minimum=None):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + " must be an integer")
    if minimum is not None and value < minimum:
        raise ValueError(name + " below its allowed minimum")
    return value


def _parent(path, value, category="state"):
    return {"path": path, "value": deepcopy(value), "category": category}


def _links():
    # Optional at installation time; available in the integrated deliverable.
    try:
        from . import game_links
        return game_links
    except ImportError as exc:
        if exc.name not in {"worldfit.game_links", "game_links"} and "game_links" not in str(exc):
            raise
        return None


class GameWorld:
    """Mutable mechanical state; use snapshot()/from_snapshot() at checkpoints."""

    VERSION = "individual-game-prototype-2"

    def __init__(self, seed="demo", population=40, scenario="village", parameters=None):
        _integer(population, "population", 1)
        self._seed = str(seed)
        self.tick = 0
        self.parameters = _merge(json.loads((ROOT / "data/game/default_parameters.json").read_text()), parameters)
        canonical_bytes(self.parameters)
        catalog = json.loads((ROOT / "data/game/scenarios.json").read_text())
        if isinstance(scenario, dict):
            self.scenario = "custom"
            scenario_spec = deepcopy(scenario)
        else:
            self.scenario = catalog["aliases"].get(scenario, scenario)
            if self.scenario not in catalog["scenarios"]:
                raise ValueError("Unknown scenario: " + str(scenario))
            scenario_spec = catalog["scenarios"][self.scenario]
        self.scenario_spec = deepcopy(scenario_spec)
        p = self.parameters
        initial = p["initial"]
        e = scenario_spec.get("environment", {})
        self.environment = {
            "temperature_mc": 20000, "pressure_pa": 101325, "oxygen_fraction": 210,
            "contamination": e.get("contamination", 8), "danger": e.get("danger", 80),
            "light": 700, "noise": 200,
            "resource_pool": {"water_ml": e.get("pool_water_ml", initial["pool_water_ml"]),
                              "food_kj": e.get("pool_food_kj", initial["pool_food_kj"]),
                              "medicine_doses": e.get("pool_medicine_doses", initial["pool_medicine_doses"])},
            "water_channel": {"open": e.get("channel_open", True),
                              "capacity_ml": e.get("channel_capacity_ml", p["transport"]["channel_capacity_ml"]),
                              "travel_hours": p["transport"]["water_hours"]},
            "water_source": {"remaining_ml": e.get("source_budget_ml", p["transport"]["source_budget_ml"]),
                             "flow_ml_per_hour": e.get("source_flow_ml_per_hour", p["transport"]["source_flow_ml_per_hour"]),
                             "buffer_target_ml": e.get("water_buffer_target_ml", p["transport"]["water_buffer_target_ml"]),
                             "scope": "finite upstream port outside the active stock boundary"},
            "locations": {name: {"capacity": population, "noise": 200, "light": 700, "temperature_mc": 20000}
                          for name in ("well", "workshop", "clinic", "commons")},
            "policy": deepcopy(p["policy"]),
            "service_stock": 0,
            "institution": {"active": True, "office_holder": "person-0000", "vacant_since": None,
                            "doctrine": "care_and_work", "legitimacy": p["policy"]["institution_legitimacy"]},
        }
        self.persons = {}
        self.accounts = {"institution": initial["treasury"]}
        self.contracts = {}
        self.objects = {}
        self.pending = []
        self.book = []
        self.events = []
        self.scheduled_inputs = []
        self._event_seq = 0
        self._pending_seq = 0
        self._input_seq = 0
        self._contract_seq = 0
        self._applied_ids = []
        self._book_hashes = []
        self._water_requests = []
        self._external = {k: 0 for k in ("water_ml", "energy_kj", "medicine_doses", "money_tokens")}
        self._sinks = {k: 0 for k in ("water_ml", "energy_kj", "medicine_doses", "money_tokens")}
        self._initial_totals = {}
        for i in range(population):
            uid = f"person-{i:04d}"
            home = f"home-{i // 4:03d}"
            self.environment["locations"].setdefault(home, {"capacity": 4, "noise": 100, "light": 600, "temperature_mc": 20000})
            def draw(key, lo, hi):
                return lo + self._hash_int("initial", uid, key) % (hi - lo + 1)
            weights = {c: draw("weight:" + c, 100, 650) for c in COURSES}
            weights["survival"] = draw("weight:survival", 550, 900)
            bpatch = scenario_spec.get("person", {})
            self.persons[uid] = {
                "uid": uid, "name": f"Habitant {i + 1:02d}", "age_years": draw("age", 20, 64),
                "sex": "female" if i % 2 else "male", "mass_kg": draw("mass", 55, 90),
                "position": home, "home": home, "alive": True,
                "body": {"water_ml": bpatch.get("water_ml", initial["water_ml"]),
                         "energy_kj": bpatch.get("energy_kj", initial["energy_kj"]),
                         "oxygen": SCALE, "micronutrients": 850, "temperature_mc": 37000,
                         "integrity": draw("integrity", 850, 1000), "fatigue": draw("fatigue", 80, 260),
                         "sleep_debt": draw("sleep", 0, 100), "pathogen": 0, "toxin": 0,
                         "immunity": 0, "exposure": 0},
                "inventory": {"water_ml": bpatch.get("inventory_water_ml", initial["inventory_water_ml"]),
                              "food_kj": bpatch.get("inventory_food_kj", initial["inventory_food_kj"]),
                              "medicine_doses": 0},
                "mind": {"stress": 100, "fear": e.get("danger", 80) // 2, "anger": 0, "joy": 300,
                         "pain": 0, "boredom": 100, "guilt": 0, "shame": 0, "curiosity": draw("curiosity", 100, 800),
                         "autonomy": 700, "safety": 800, "skill": draw("skill", 200, 700),
                         "beliefs": {"threat": e.get("danger", 80), "shortage": 100, "institution": 650},
                         "habits": {a: 0 for a in ACTIVITIES}, "knowledge": {"work": 500, "care": 250},
                         "belief_provenance": {}, "last_information": {}},
                "traits": {"weights": weights, "reactivity": draw("reactivity", 250, 750),
                           "learning": draw("learning", 250, 750), "forgetting": draw("forgetting", 1, 4),
                           "risk_aversion": draw("risk", 250, 800), "attachment_plasticity": draw("attachment_plasticity", 100, 500),
                           "trust_plasticity": draw("trust_plasticity", 150, 600)},
                "relations": {},
                "social": {"rights": ["water", "food", "work", "clinic"], "job": "village_worker",
                           "mandates": ["village_office"] if i == 0 else [], "legal_status": "resident",
                           "memberships": [home, "village"], "identities": ["resident"], "obligations": [],
                           "reservations": [], "secrets": [], "evidence": [], "restrictions": []},
                "activity": {"current": "wait", "previous": "wait", "busy_until": 0, "target": None,
                             "destination": None, "scores": {}, "counts": {a: 0 for a in ACTIVITIES},
                             "time_spent": {a: 0 for a in ACTIVITIES}, "override": None, "last_outcome": None,
                             "intended": None, "deliberation_until": 0, "deliberation_hours_spent": 0,
                             "move_requests": []},
                "needs": {name: {"active": False, "entered_tick": None, "confirmation": 0, "refractory": 0}
                          for name in ("water", "energy", "rest")},
                "flows": {}, "memory": [], "counters": {"decisions": 0, "counterfactuals": 0},
                "extension": {},
            }
            self._reset_flows(self.persons[uid])
            self.accounts[uid] = initial["money"]
            self.objects["tool:" + uid] = {"uid": "tool:" + uid, "kind": "tool", "owner": uid,
                                          "location": home, "active": True, "durability": 900}
        for uid, person in self.persons.items():
            for other, op in self.persons.items():
                if other == uid:
                    continue
                same = person["home"] == op["home"]
                person["relations"][other] = {"attachment": 750 if same else 180,
                                              "trust": 700 if same else 450, "aversion": 0,
                                              "reputation": 500, "promises_kept": 0, "promises_broken": 0,
                                              "dependent": same and other.endswith("0001")}
        for uid, load in scenario_spec.get("infected", {}).items():
            if uid in self.persons:
                self.persons[uid]["body"]["pathogen"] = load
        if scenario_spec.get("special") and population > 1:
            a, b = self.persons["person-0000"], self.persons["person-0001"]
            b["body"]["integrity"], b["body"]["pathogen"] = 350, 600
            b["inventory"]["water_ml"] = 1800
            a["relations"][b["uid"]]["attachment"] = 950 if scenario_spec["special"] == "attachment" else 80
            a["traits"]["weights"]["attachment"] = 950 if scenario_spec["special"] == "attachment" else 50
            a["traits"]["weights"]["duty"] = 650 if scenario_spec["special"] == "attachment" else 50
            a["social"]["obligations"].append({"kind": "care", "target": b["uid"], "strength": 800})
        hooks = _links()
        if hooks and hasattr(hooks, "initialize_links"):
            hooks.initialize_links(self)
        self._initial_totals = self._raw_totals()

    @property
    def seed(self):
        return self._seed

    @property
    def people(self):
        return self.persons

    def _hash_int(self, *address):
        return int.from_bytes(hashlib.sha256(canonical_bytes([self.seed, *address])).digest(), "big")

    def _reset_flows(self, p):
        p["flows"] = {key: 0 for key in ("ingestion_water_ml", "ingestion_food_kj", "excretion_water_ml", "metabolism_kj", "income", "expense", "messages", "exposure", "pathogen_growth", "pathogen_clearance", "care_received", "care_given", "toxin_absorbed")}

    def _emit(self, kind, actor=None, target=None, facts=None, parents=None):
        parents = parents or []
        if len({x["path"] for x in parents}) < 2:
            raise AssertionError("An emitted game event needs at least two distinct causal parent paths: " + kind)
        self._event_seq += 1
        record = {"id": f"event-{self._event_seq:09d}", "tick": self.tick, "type": kind, "kind": kind,
                  "actor": actor, "target": target, "facts": deepcopy(facts or {}), "payload": deepcopy(facts or {}), "parents": deepcopy(parents)}
        self.events.append(record)
        if actor in self.persons:
            m = self.persons[actor]["memory"]
            m.append({k: deepcopy(record[k]) for k in ("id", "tick", "type", "target", "facts")})
            del m[:-self.parameters["learning"]["memory_limit"]]
        return record

    def emit(self, kind, actor=None, target=None, facts=None, parents=None):
        """Public extension port; extensions must supply real parent evidence."""
        return self._emit(kind, actor, target, facts, parents)

    def _schedule(self, kind, delay, payload, cargo=None):
        _integer(delay, "delay", 1)
        self._pending_seq += 1
        event = {"id": f"pending-{self._pending_seq:09d}", "due": self.tick + delay,
                 "kind": kind, "payload": deepcopy(payload), "cargo": deepcopy(cargo or {})}
        self.pending.append(event)
        return event

    def validate_input(self, action):
        if not isinstance(action, dict):
            raise ValueError("An action must be a mapping")
        canonical_bytes(action)
        kind = action.get("kind", action.get("type"))
        if not isinstance(kind, str):
            raise ValueError("Missing input kind")
        tick = action.get("tick", self.tick)
        _integer(tick, "tick", self.tick)
        if "amount" in action:
            _integer(action["amount"], "amount", 0)
        if "delay" in action:
            _integer(action["delay"], "delay", 1)
        if "due" in action:
            _integer(action["due"], "due", tick + 1)
        global_kinds = {"deliver_water", "deliver_food", "deliver_medicine", "break_channel", "repair_channel", "set_policy"}
        actor = action.get("actor", action.get("person"))
        if kind not in global_kinds and actor not in self.persons:
            raise ValueError("Unknown input actor: " + str(actor))
        if kind in INPUT_KINDS and action.get("target") is not None and action["target"] not in self.persons:
            raise ValueError("Unknown input target: " + str(action["target"]))
        if action.get("target") == actor and actor is not None and kind in {"inform", "transfer", "lend", "repay", "promise", "care", "assign"}:
            raise ValueError("This interpersonal action needs another target")
        if kind in {"inform", "transfer", "lend", "repay", "promise", "care"} and action.get("target") is None:
            raise ValueError(kind + " needs a target")
        if kind == "inform":
            _integer(action.get("value", 0), "belief value", 0)
            for flag in ("secret", "disclose"):
                if flag in action and not isinstance(action[flag], bool):
                    raise ValueError(flag + " must be a boolean")
        if kind == "assign" and action.get("activity") not in ACTIVITIES:
            raise ValueError("Unknown activity")
        if kind == "move" and action.get("destination") not in self.environment["locations"]:
            raise ValueError("Unknown destination")
        if kind in {"transfer", "promise"} and action.get("resource", "water_ml") not in (*RESOURCES, "money"):
            raise ValueError("Unknown resource")
        if kind == "set_policy":
            if action.get("key") not in self.environment["policy"]:
                raise ValueError("Unknown policy key")
            _integer(action.get("value"), "policy value", 0)
        hooks = _links()
        extension_kinds = set(getattr(hooks, "LINK_ACTIONS", ())) if hooks else set()
        if kind.startswith("extension."):
            if not hooks or not hasattr(hooks, "validate_link_action"):
                # Until the optional adapter exposes a validator, validate its
                # dispatch on a detached world before committing any input.
                if not hooks or not hasattr(hooks, "apply_link_action"):
                    raise ValueError("Extension adapter unavailable")
                trial = GameWorld.from_snapshot(self.snapshot())
                if not hooks.apply_link_action(trial, deepcopy(action)):
                    raise ValueError("Unknown extension action: " + kind)
            elif not hooks.validate_link_action(self, action):
                raise ValueError("Unknown extension action: " + kind)
        if kind not in INPUT_KINDS and not (kind.startswith("link_") or kind.startswith("extension_") or kind.startswith("extension.") or kind in extension_kinds):
            # An extension may publish a validator instead of a static set.
            if not (hooks and hasattr(hooks, "validate_link_action") and hooks.validate_link_action(self, action)):
                raise ValueError("Unknown input kind: " + kind)
        return {**deepcopy(action), "kind": kind, "tick": tick, **({"actor": actor} if actor is not None else {})}

    def _prepare_inputs(self, actions):
        validated = [self.validate_input(a) for a in actions]
        existing = {a["id"] for a in self.scheduled_inputs} | set(self._applied_ids)
        new = []
        next_seq = self._input_seq
        for a in validated:
            if "id" not in a:
                next_seq += 1
                a["id"] = f"input-{next_seq:09d}"
            if a["id"] in existing:
                raise ValueError("Duplicate input id: " + str(a["id"]))
            existing.add(a["id"])
            new.append(a)
        return new, next_seq

    def schedule_inputs(self, actions):
        new, next_seq = self._prepare_inputs(actions)
        self._input_seq = next_seq
        self.scheduled_inputs.extend(new)
        self.scheduled_inputs.sort(key=lambda a: (a["tick"], a["id"]))

    def _apply_input(self, a):
        kind, actor, target = a["kind"], a.get("actor"), a.get("target")
        p = self.persons.get(actor)
        if kind.startswith("deliver_"):
            key = {"deliver_water": "water_ml", "deliver_food": "food_kj", "deliver_medicine": "medicine_doses"}[kind]
            quantity = a.get("amount", 0)
            ledger = "energy_kj" if key == "food_kj" else key
            self._external[ledger] += quantity
            self._schedule("supply", a.get("delay", self.parameters["transport"]["external_delivery_hours"]),
                           {"input_id": a["id"], "destination": "village"}, {key: quantity})
        elif kind in {"break_channel", "repair_channel"}:
            old = self.environment["water_channel"]["open"]
            self.environment["water_channel"]["open"] = kind == "repair_channel"
            self._emit("channel_changed", actor, facts={"open": kind == "repair_channel", "previous": old},
                       parents=[_parent("input." + a["id"], kind, "input"), _parent("environment.water_channel.open", old)])
        elif kind == "set_policy":
            key, value = a["key"], a["value"]
            old = self.environment["policy"][key]
            self.environment["policy"][key] = value
            self._emit("policy_changed", actor, facts={"key": key, "previous": old, "value": value},
                       parents=[_parent("input." + a["id"], value, "input"), _parent("environment.policy." + key, old)])
        elif kind in {"assign", "care"}:
            p["activity"]["override"] = {"activity": a.get("activity", "care"), "target": target, "input_id": a["id"]}
        elif kind == "move":
            # Input admission and occupancy admission are different phases.
            # A due begin_action may still acquire the actor later in this tick.
            # Keep the request until all current resolutions have completed.
            p["activity"].setdefault("move_requests", []).append({"input_id": a["id"],
                "destination": a["destination"], "delay": a.get("delay", self.parameters["transport"]["default_hours"]),
                "requested_tick": self.tick})
        elif kind == "inform":
            if target is None:
                raise ValueError("inform needs a target")
            value = a.get("value", 0)
            _integer(value, "belief value", 0)
            proposition = a.get("proposition", "threat")
            hooks = _links()
            disclose = a.get("disclose", False)
            if hooks and hasattr(hooks, "message_permitted") and not hooks.message_permitted(self, actor, target, proposition, disclose=disclose):
                private = [o for o in p["extension"].get("observations", []) if o.get("proposition") == proposition and o.get("secret")]
                self._emit("secret_withheld", actor, target, {"proposition": proposition, "disclose": disclose},
                           [_parent(f"persons.{actor}.extension.private_observations", private),
                            _parent("input." + a["id"] + ".disclose", disclose, "input")])
                return
            claim = p.get("extension", {}).get("credentials", {}).get("civil_name", p["name"])
            self._schedule("message", a.get("delay", self.parameters["transport"]["message_hours"]),
                           {"actor": actor, "target": target, "proposition": proposition, "value": clamp(value),
                            "claimed_identity": claim, "secret": a.get("secret", False), "disclose": disclose,
                            "channel": "addressed_delivery"})
        elif kind in {"transfer", "lend", "repay"}:
            if target is None:
                raise ValueError(kind + " needs a target")
            amount = a.get("amount", 0)
            resource = "money" if kind in {"lend", "repay"} else a.get("resource", "water_ml")
            available = self.accounts[actor] if resource == "money" else p["inventory"][resource]
            actual = min(amount, available)
            if resource == "money":
                event = self._schedule(kind, a.get("delay", 1), {"actor": actor, "target": target, "resource": resource, "amount": actual, "due": a.get("due", self.tick + 24)})
                self.accounts[actor] -= actual
                self.accounts["escrow:" + event["id"]] = actual
            else:
                p["inventory"][resource] -= actual
                self._schedule("transfer", a.get("delay", 1), {"actor": actor, "target": target, "resource": resource, "amount": actual}, {resource: actual})
        elif kind == "promise":
            if target is None:
                raise ValueError("promise needs a target")
            self._contract_seq += 1
            uid = f"promise-{self._contract_seq:08d}"
            self.contracts[uid] = {"uid": uid, "kind": "promise", "actor": actor, "target": target,
                                   "resource": a.get("resource", "water_ml"), "amount": a.get("amount", 0),
                                   "due": a.get("due", self.tick + 4), "status": "open"}
            p["social"]["obligations"].append({"kind": "promise", "contract": uid, "target": target, "strength": 800})
        else:
            hooks = _links()
            if not hooks or not hasattr(hooks, "apply_link_action") or not hooks.apply_link_action(self, a):
                raise ValueError("Extension did not handle: " + kind)

    def _modifiers(self, uid):
        result = {k: SCALE for k in ("mobility", "capacity", "perception", "learning", "metabolism")}
        hooks = _links()
        if hooks and hasattr(hooks, "physics_modifiers"):
            result.update(hooks.physics_modifiers(self, uid))
        return {k: clamp(v) for k, v in result.items()}

    def effective_capacity(self, uid):
        p = self.persons[uid]
        b = p["body"]
        capacity = min(b["integrity"], SCALE - b["fatigue"] * 3 // 4,
                       clamp(b["water_ml"] * SCALE // self.parameters["initial"]["water_capacity_ml"]), b["oxygen"])
        return capacity * self._modifiers(uid)["capacity"] // SCALE

    def effective_skill(self, uid, skill="craft"):
        hooks = _links()
        if hooks and hasattr(hooks, "skill_effective"):
            return clamp(hooks.skill_effective(self, uid, skill))
        p = self.persons[uid]
        base = p["mind"]["knowledge"].get("care", p["mind"]["skill"]) if skill == "care" else p["mind"]["skill"]
        return base * self.effective_capacity(uid) // SCALE

    def _need_severity(self, p, need):
        b, prm = p["body"], self.parameters
        if need == "water":
            return clamp((prm["needs"]["water"]["exit"] - b["water_ml"]) * SCALE // max(1, prm["needs"]["water"]["exit"] - prm["body"]["critical_water_ml"]))
        if need == "energy":
            return clamp((prm["needs"]["energy"]["exit"] - b["energy_kj"]) * SCALE // max(1, prm["needs"]["energy"]["exit"] - prm["body"]["critical_energy_kj"]))
        return clamp(max(b["fatigue"], b["sleep_debt"]))

    def _theft_opportunity(self, uid, target):
        """Value a concrete resource acquisition, not the mere label 'steal'.

        The prototype treats carried resources at the same site as visible.
        Remote inventories are never queried here.  The survival benefit is
        limited to the next consumption portion not already held by the actor;
        taking another bottle cannot repeatedly relieve the same thirst while
        an available bottle remains undrunk.  Future trade/hoarding motives
        would need their own consequences, rather than a free comfort bonus.
        """
        p, prm = self.persons[uid], self.parameters
        if target not in self.persons or p["position"] == "transit":
            return None
        op = self.persons[target]
        if not op["alive"] or op["position"] != p["position"]:
            return None
        capacity = self.effective_capacity(uid)
        candidates = []
        for resource, need, portion_key, limit_key, amount_key in (
            ("water_ml", "water", "drink_ml", "water_inventory_capacity_ml", "theft_amount_ml"),
            ("food_kj", "energy", "eat_kj", "food_inventory_capacity_kj", "theft_amount_kj"),
        ):
            held = p["inventory"][resource]
            portion = prm["consumption"][portion_key]
            available = op["inventory"][resource]
            room = max(0, prm["consumption"][limit_key] - held)
            amount = min(available, prm["social"][amount_key] * capacity // SCALE, room)
            uncovered = max(0, portion - held)
            useful = min(amount, uncovered)
            coverage = useful * SCALE // max(1, portion)
            severity = self._need_severity(p, need)
            survival = severity * prm["social"].get("theft_survival_gain", 2000) * coverage // (SCALE * SCALE)
            comfort = prm["social"].get("theft_comfort_gain", 100) * coverage // SCALE
            candidates.append({"resource": resource, "expected_amount": amount,
                               "visible_target_stock": available, "held_stock": held,
                               "consumption_portion": portion, "uncovered_portion": uncovered,
                               "useful_amount": useful, "need_severity": severity,
                               "survival": survival, "comfort": comfort,
                               "observation": "co_present_visible_carried_stock"})
        return max(candidates, key=lambda x: (x["survival"], x["expected_amount"] > 0,
                   x["expected_amount"] * SCALE // max(1, x["consumption_portion"]), x["resource"]))

    def _best_target(self, uid, activity):
        p = self.persons[uid]
        choices = []
        for other in sorted(p["relations"]):
            op = self.persons[other]
            if not op["alive"] or p["position"] == "transit" or op["position"] != p["position"]:
                continue
            relation = p["relations"][other]
            hooks = _links()
            if activity == "socialize" and hooks and hasattr(hooks, "relation_permits") and not hooks.relation_permits(self, uid, other, activity):
                continue
            if activity == "care":
                consent = op.get("extension", {}).get("consent", {}).get(uid + "|medical_treatment")
                if consent and consent.get("start", 0) <= self.tick < consent.get("expires", 0) and not consent.get("agreed", False):
                    continue
                distress = max(SCALE - op["body"]["integrity"], op["body"]["pathogen"], self._need_severity(op, "water"))
                score = distress * (relation["attachment"] + (500 if relation["dependent"] else 0))
            elif activity == "steal":
                opportunity = self._theft_opportunity(uid, other)
                if opportunity is None or opportunity["expected_amount"] == 0:
                    continue
                weights = p["traits"]["weights"]
                emergency = max(self._need_severity(p, "water"), self._need_severity(p, "energy"))
                survival_weight = weights["survival"] + emergency * self.parameters["decision"]["emergency_weight_gain"]
                score = (survival_weight * opportunity["survival"] + weights["comfort"] * opportunity["comfort"]
                         - weights["attachment"] * relation["attachment"] - weights["reciprocity"] * relation["trust"])
            else:
                score = relation["attachment"] + relation["trust"]
            choices.append((score, other))
        return max(choices, default=(0, None))[1]

    def decision_options(self, uid):
        """Pure evaluation: one shared weighted rule for all candidate acts.

        Values are expected game deltas, not probabilities estimated from data.
        The feasible set is physically and institutionally limited. Even under
        emergency there is no lexicographic veto of attachment or duty.
        """
        p, prm = self.persons[uid], self.parameters
        if not p["alive"]:
            return []
        b, m, inv, weights = p["body"], p["mind"], p["inventory"], deepcopy(p["traits"]["weights"])
        water, energy, tired = (self._need_severity(p, n) for n in ("water", "energy", "rest"))
        capacity = self.effective_capacity(uid)
        physical_modifiers = self._modifiers(uid)
        wealth_need = clamp((1200 - self.accounts[uid]) * SCALE // 1200)
        weights["survival"] += max(water, energy) * prm["decision"]["emergency_weight_gain"]
        options = []
        hooks = _links()
        bonuses = hooks.decision_inputs(self, uid) if hooks and hasattr(hooks, "decision_inputs") else {}
        repertoire = set(hooks.known_actions(self, uid)) if hooks and hasattr(hooks, "known_actions") else set(ACTIVITIES)
        for action in ACTIVITIES:
            if action not in repertoire and action != "wait":
                continue
            target = self._best_target(uid, action) if action in {"care", "socialize", "steal"} else None
            feasible = True
            expected = {c: 0 for c in COURSES}
            risk = 0
            context = {}
            if action == "drink":
                feasible = inv["water_ml"] > 0 and b["water_ml"] < prm["initial"]["water_capacity_ml"]
                expected.update(survival=water + 100, comfort=water // 3)
            elif action == "eat":
                # The actor knows their rights and money, not the live remote
                # pantry stock. Lack of stock is discovered after an attempt.
                can_buy = "food" in p["social"]["rights"] and self.accounts[uid] >= self.environment["policy"]["food_price"]
                feasible = (inv["food_kj"] > 0 or can_buy) and b["energy_kj"] < prm["initial"]["energy_capacity_kj"]
                availability = SCALE if inv["food_kj"] else SCALE - m["beliefs"].get("food_shortage", 0) * 3 // 4
                expected.update(survival=(energy + 80) * availability // SCALE, comfort=energy // 3)
            elif action == "fetch_water":
                feasible = "water" in p["social"]["rights"] and inv["water_ml"] < prm["consumption"]["water_inventory_capacity_ml"] and capacity > 50
                availability = max(120, SCALE - m["beliefs"].get("shortage", 100))
                expected.update(survival=(water + 200) * availability // SCALE, comfort=-70, duty=50)
            elif action == "rest":
                expected.update(survival=tired // 2, comfort=tired + b["sleep_debt"] // 2, autonomy=100)
            elif action == "work":
                feasible = "work" in p["social"]["rights"] and capacity > 100 and not p["social"]["restrictions"]
                expected.update(survival=wealth_need * capacity // SCALE, comfort=80 - tired // 4,
                                duty=250, identity=150, status=200, equity=80)
                risk = m["beliefs"]["threat"] // 4
            elif action == "learn":
                feasible = capacity > 100
                expected.update(comfort=150 - m["boredom"] // 3, curiosity=SCALE - m["skill"],
                                autonomy=150, status=200)
                expected["survival"] = -max(water, energy) // 4
            elif action == "socialize":
                feasible = target is not None
                rel = p["relations"].get(target, {})
                expected.update(comfort=m["stress"] // 2 + m["boredom"] // 2,
                                attachment=rel.get("attachment", 0) // 2,
                                reciprocity=rel.get("trust", 0) // 3, identity=150)
                expected["survival"] = -max(water, energy) // 5
            elif action == "care":
                feasible = target is not None and capacity > 80
                if target:
                    op, rel = self.persons[target], p["relations"][target]
                    distress = max(SCALE - op["body"]["integrity"], op["body"]["pathogen"], self._need_severity(op, "water"))
                    expected.update(survival=-max(water, energy) // 3,
                                    comfort=-tired // 3, attachment=distress * rel["attachment"] * 2 // SCALE,
                                    duty=distress * (SCALE if rel["dependent"] else 400) // SCALE,
                                    reciprocity=rel["trust"] // 3, identity=200, equity=distress // 2)
                    if any(o.get("target") == target for o in p["social"]["obligations"]):
                        expected["duty"] += prm["decision"]["obligation_gain"]
            elif action == "steal":
                feasible = target is not None and capacity > 100
                if target:
                    rel = p["relations"][target]
                    context = self._theft_opportunity(uid, target)
                    feasible = feasible and context is not None and context["expected_amount"] > 0
                    expected.update(survival=context["survival"], comfort=context["comfort"],
                                    attachment=-rel["attachment"], duty=-800, identity=-400,
                                    reciprocity=-rel["trust"], equity=-600)
                    risk = self.environment["policy"]["law_enforcement"] * p["traits"]["risk_aversion"] // SCALE
            elif action == "explore":
                feasible = capacity > 200 and not p["social"]["restrictions"]
                expected.update(curiosity=m["curiosity"], autonomy=350, comfort=m["boredom"] // 2,
                                survival=-max(water, energy) // 3)
                risk = m["beliefs"]["threat"] * p["traits"]["risk_aversion"] // SCALE
            else:
                expected.update(comfort=-100, survival=-max(water, energy) // 4)
            if action in {"work", "fetch_water", "explore"} and physical_modifiers["mobility"] == 0:
                feasible = False
            if action in {"learn", "explore", "socialize"} and physical_modifiers["perception"] == 0:
                feasible = False
            discounts = {c: SCALE for c in COURSES}
            if hooks and hasattr(hooks, "consequence_discount"):
                self_discount = clamp(hooks.consequence_discount(self, uid, action, None))
                other_discount = clamp(hooks.consequence_discount(self, uid, action, target)) if target else self_discount
                for course in COURSES:
                    discounts[course] = other_discount if course in {"attachment", "equity", "reciprocity"} else self_discount
            undiscounted = deepcopy(expected)
            expected = {course: value * discounts[course] // SCALE for course, value in expected.items()}
            score = weighted_course_score(
                weights, expected, m["habits"].get(action, 0) // 5,
                int(bonuses.get(action, 0)), risk,
                prm["decision"]["switch_cost"] if action != p["activity"]["previous"] else 0)
            options.append({"action": action, "target": target, "feasible": bool(feasible), "score": score,
                            "courses": expected, "weights": deepcopy(weights), "risk": risk,
                            "undiscounted_courses": undiscounted, "discounts": discounts,
                            "extension_bonus": int(bonuses.get(action, 0)), "context": context})
        return options

    def _choose(self, uid):
        p = self.persons[uid]
        options = self.decision_options(uid)
        available = [o for o in options if o["feasible"]]
        if not available:
            return None
        chosen = max(available, key=lambda o: (o["score"], -self._hash_int("tie", uid, self.tick, o["action"])))
        override = p["activity"]["override"]
        if override:
            possible = next((o for o in available if o["action"] == override["activity"]), None)
            requested_target = override.get("target")
            if requested_target is not None and self.persons[requested_target]["position"] != p["position"]:
                possible = None
            if possible:
                chosen = deepcopy(possible)
                if override.get("target") is not None:
                    chosen["target"] = override["target"]
                    if chosen["action"] == "steal":
                        chosen["context"] = self._theft_opportunity(uid, chosen["target"])
            p["activity"]["override"] = None
        p["activity"]["scores"] = {o["action"]: o["score"] for o in available}
        p["counters"]["decisions"] += 1
        p["activity"]["counts"][chosen["action"]] += 1
        self._emit("decision", uid, chosen["target"],
                   {"action": chosen["action"], "score": chosen["score"], "courses": chosen["courses"],
                    "alternatives": [o["action"] for o in available], "forced": bool(override),
                    "context": chosen.get("context", {})},
                   [_parent(f"persons.{uid}.traits.weights", chosen["weights"]),
                    _parent(f"persons.{uid}.expected_consequences", chosen["courses"]),
                    _parent(f"persons.{uid}.mind.habits", p["mind"]["habits"])])
        return chosen

    def _start_action(self, uid, choice, deliberated=False):
        p, prm = self.persons[uid], self.parameters
        action, target = choice["action"], choice["target"]
        hooks = _links()
        planning = max(0, int(hooks.deliberation_hours(self, uid))) if not deliberated and hooks and hasattr(hooks, "deliberation_hours") else 0
        p["activity"]["intended"] = action
        if planning:
            planned_choice = deepcopy(choice)
            if target:
                planned_choice["target_position"] = self.persons[target]["position"]
            event = self._schedule("begin_action", planning, {"actor": uid, "choice": planned_choice})
            p["activity"].update(previous=p["activity"]["current"], current="wait", target=target,
                                 busy_until=event["due"], deliberation_until=event["due"])
            self._emit("deliberation_started", uid, target, {"action": action, "hours": planning, "ends": event["due"]},
                       [_parent(f"persons.{uid}.known_actions", hooks.known_actions(self, uid)),
                        _parent(f"persons.{uid}.attention_factors", {"fatigue": p["body"]["fatigue"], "stress": p["mind"]["stress"], "habits": p["mind"]["habits"]})])
            return
        if not deliberated:
            p["activity"]["previous"] = p["activity"]["current"]
        p["activity"].update(current=action, target=target, deliberation_until=self.tick)
        if action == "steal":
            # Keep the chosen object through deliberation and execution.
            # A changed situation can make the attempt fail, not silently
            # turn a plan to take water into a theft of somebody's food.
            p["activity"]["theft_plan"] = deepcopy(choice.get("context") or self._theft_opportunity(uid, target) or {})
        if action == "fetch_water":
            amount = min(prm["consumption"]["fetch_water_ml"], self.environment["policy"]["ration_ml"],
                         prm["consumption"]["water_inventory_capacity_ml"] - p["inventory"]["water_ml"])
            self._water_requests.append({"actor": uid, "amount": amount, "urgency": self._need_severity(p, "water"),
                                         "waiting": p["activity"]["counts"]["fetch_water"]})
            p["activity"]["busy_until"] = self.tick + 1
            return
        cargo = {}
        if action == "eat" and p["inventory"]["food_kj"] == 0:
            price = self.environment["policy"]["food_price"]
            affordable = self.accounts[uid] * 1000 // max(1, price)
            amount = min(prm["consumption"]["purchase_food_kj"], self.environment["resource_pool"]["food_kj"], affordable)
            cost = (amount * price + 999) // 1000
            if amount > 0:
                self.environment["resource_pool"]["food_kj"] -= amount
                self._payment(uid, "institution", cost)
                cargo["food_kj"] = amount
        destination = {"work": "workshop", "learn": "commons", "explore": "commons", "rest": p["home"]}.get(action, p["position"])
        if target:
            destination = choice.get("target_position", self.persons[target]["position"])
        if destination == "transit":
            destination = "commons"
        travel = prm["transport"]["default_hours"] if destination != p["position"] else 0
        duration = prm["action_duration"][action] + travel
        event = self._schedule("action", duration, {"actor": uid, "action": action, "target": target,
                                                    "destination": destination, "origin": p["position"]}, cargo)
        p["activity"]["busy_until"] = event["due"]
        p["activity"]["destination"] = destination
        if travel:
            p["position"] = "transit"

    def _payment(self, source, target, amount):
        actual = min(max(0, amount), self.accounts.get(source, 0))
        self.accounts[source] -= actual
        self.accounts[target] = self.accounts.get(target, 0) + actual
        if source in self.persons:
            self.persons[source]["flows"]["expense"] += actual
        if target in self.persons:
            self.persons[target]["flows"]["income"] += actual
        return actual

    def _admit_move(self, uid):
        """Consume one queued input only after this actor's existing occupation."""
        p = self.persons[uid]
        requests = p["activity"].get("move_requests", [])
        if not requests or not p["alive"] or p["activity"]["busy_until"] > self.tick:
            return False
        request = requests.pop(0)
        origin = p["position"]
        event = self._schedule("move", request["delay"], {"actor": uid, "destination": request["destination"],
                                                        "origin": origin, "input_id": request["input_id"]})
        p["position"] = "transit"
        p["activity"].update(previous=p["activity"]["current"], current="wait", intended="move", target=None,
                             destination=request["destination"], busy_until=event["due"], deliberation_until=self.tick)
        self._emit("move_started", uid, facts={"origin": origin, "destination": request["destination"], "arrival_tick": event["due"],
                                               "requested_tick": request["requested_tick"]},
                   parents=[_parent("queued_move." + request["input_id"], request, "input"),
                            _parent(f"persons.{uid}.position", origin)])
        return True

    def _allocate_water(self):
        channel, pool = self.environment["water_channel"], self.environment["resource_pool"]
        capacity = channel["capacity_ml"] if channel["open"] else 0
        requests = sorted(self._water_requests, key=lambda r: (-r["urgency"], -r["waiting"], self._hash_int("water_tie", self.tick, r["actor"])))
        for request in requests:
            uid, asked = request["actor"], request["amount"]
            price = self.environment["policy"]["water_price"]
            affordable = self.accounts[uid] * 1000 // max(1, price) if price else asked
            amount = min(asked, capacity, pool["water_ml"], affordable)
            before = {"capacity": capacity, "pool": pool["water_ml"], "asked": asked, "affordable": affordable}
            if amount:
                cost = (amount * price + 999) // 1000
                self._payment(uid, "institution", cost)
                pool["water_ml"] -= amount
                capacity -= amount
                event = self._schedule("water", channel["travel_hours"], {"actor": uid, "origin": "well"}, {"water_ml": amount})
                self.persons[uid]["activity"]["busy_until"] = event["due"]
                self.persons[uid]["social"]["reservations"].append(event["id"])
            if amount < asked:
                self._schedule("allocation_notice", max(1, channel["travel_hours"]),
                               {"actor": uid, "asked": asked, "amount": amount, "resource": "water_ml"})
            self._emit("water_allocation", uid, facts={"requested": asked, "amount": amount, "denied": asked - amount,
                                                       "contenders": len(requests), "channel_open": channel["open"]},
                       parents=[_parent(f"persons.{uid}.water_request", request),
                                _parent("environment.water_channel.available_capacity", before["capacity"]),
                                _parent("environment.resource_pool.water_ml", before["pool"]),
                                _parent(f"accounts.{uid}.affordability", before["affordable"])])
        self._water_requests.clear()

    def _upstream_water(self):
        """Finite territorial port: replenishment can stop and can be exhausted.

        No protected village trajectory. The upstream reserve is outside the
        active conservation boundary, and each arriving ml is booked as import.
        The shared channel limits flow and a buffer target limits demand.
        """
        source, channel = self.environment["water_source"], self.environment["water_channel"]
        pool = self.environment["resource_pool"]
        already_in_transit = sum(e["cargo"].get("water_ml", 0) for e in self.pending
                                 if e["kind"] == "supply" and e["payload"].get("source") == "upstream")
        demand = max(0, source["buffer_target_ml"] - pool["water_ml"] - already_in_transit)
        capacity = min(source["flow_ml_per_hour"], channel["capacity_ml"]) if channel["open"] else 0
        amount = min(source["remaining_ml"], capacity, demand)
        if amount <= 0:
            return
        before, remaining = pool["water_ml"], source["remaining_ml"]
        source["remaining_ml"] -= amount
        self._external["water_ml"] += amount
        shipment = self._schedule("supply", self.parameters["transport"]["default_hours"],
                                  {"source": "upstream", "destination": "village"}, {"water_ml": amount})
        self._emit("water_source_flow", facts={"amount": amount, "source_before": remaining, "source_after": source["remaining_ml"],
                                                "arrival_tick": shipment["due"], "buffer_demand_ml": demand},
                   parents=[_parent("environment.water_source.remaining_ml", remaining),
                            _parent("environment.water_channel.effective_capacity", capacity),
                            _parent("environment.resource_pool.water_ml", before),
                            _parent("pending.upstream_water_ml", already_in_transit),
                            _parent("environment.water_source.buffer_target_ml", source["buffer_target_ml"])])

    def _process_pending(self):
        due = sorted((e for e in self.pending if e["due"] <= self.tick), key=lambda e: (e["due"], e["kind"], e["id"]))
        due_ids = {e["id"] for e in due}
        self.pending = [e for e in self.pending if e["id"] not in due_ids]
        for e in due:
            q, kind = e["payload"], e["kind"]
            actor, target = q.get("actor"), q.get("target")
            if kind == "supply":
                before = deepcopy(self.environment["resource_pool"])
                for resource, amount in e["cargo"].items():
                    self.environment["resource_pool"][resource] += amount
                self._emit("supply_arrived", facts={"cargo": e["cargo"], "before": before, "after": deepcopy(self.environment["resource_pool"])},
                           parents=[_parent("pending." + e["id"] + ".cargo", e["cargo"]),
                                    _parent("environment.resource_pool", before)])
            elif kind == "water":
                p = self.persons[actor]
                before = p["inventory"]["water_ml"]
                p["inventory"]["water_ml"] += e["cargo"]["water_ml"]
                p["social"]["reservations"] = [r for r in p["social"]["reservations"] if r != e["id"]]
                p["mind"]["beliefs"]["shortage"] = relax(p["mind"]["beliefs"]["shortage"], 0, 500)
                self._emit("water_arrived", actor, facts={"amount": e["cargo"]["water_ml"], "before": before, "after": p["inventory"]["water_ml"]},
                           parents=[_parent("pending." + e["id"] + ".cargo", e["cargo"]),
                                    _parent(f"persons.{actor}.inventory.water_ml", before)])
            elif kind == "allocation_notice":
                p = self.persons[actor]
                prior = p["mind"]["beliefs"].get("shortage", 100)
                observed = clamp((q["asked"] - q["amount"]) * SCALE // max(1, q["asked"]))
                p["mind"]["beliefs"]["shortage"] = relax(prior, observed, 700)
                self._emit("allocation_failure_observed", actor, facts={"requested": q["asked"], "amount": q["amount"], "shortage_belief": p["mind"]["beliefs"]["shortage"]},
                           parents=[_parent("pending." + e["id"] + ".allocation", q), _parent(f"persons.{actor}.mind.beliefs.shortage", prior)])
            elif kind == "move":
                p = self.persons[actor]
                origin = p["position"]
                if p["alive"]:
                    p["position"] = q["destination"]
                self._emit("arrival", actor, facts={"destination": p["position"]},
                           parents=[_parent("pending." + e["id"] + ".route", q), _parent(f"persons.{actor}.alive", p["alive"])])
            elif kind == "message":
                source, recipient = self.persons[actor], self.persons[target]
                if not recipient["alive"]:
                    continue
                proposition, value = q["proposition"], q["value"]
                prior = recipient["mind"]["beliefs"].get(proposition, 500)
                communication = self.effective_skill(actor, "communication")
                trust = recipient["relations"][actor]["trust"]
                hooks = _links()
                recognition = clamp(hooks.recognition_reliability(self, target, actor, q.get("claimed_identity"))) if hooks and hasattr(hooks, "recognition_reliability") else SCALE
                reliability = trust * (SCALE + communication) * recognition // (2 * SCALE * SCALE)
                revision = self.parameters["social"]["belief_revision"] * reliability // SCALE
                posterior = relax(prior, value, revision)
                recipient["mind"]["beliefs"][proposition] = posterior
                if proposition in {"threat", "danger"}:
                    recipient["mind"]["beliefs"]["danger"] = posterior
                    recipient["mind"]["beliefs"]["threat"] = posterior
                recipient["mind"]["belief_provenance"][proposition] = {"source": actor, "tick": self.tick, "event": e["id"]}
                recipient["mind"]["last_information"][proposition] = self.tick
                recipient["flows"]["messages"] += 1
                if "observations" in recipient.get("extension", {}):
                    recipient["extension"]["observations"].append({"id": e["id"], "source": actor,
                        "proposition": proposition, "value": value, "secret": q.get("secret", False),
                        "received_tick": self.tick, "precision": reliability, "unit": "game_probability/1000",
                        "claimed_identity": q.get("claimed_identity"), "channel": q.get("channel", "addressed_delivery")})
                self._emit("belief_updated", target, actor, {"proposition": proposition, "before": prior, "after": posterior},
                           [_parent("pending." + e["id"] + ".value", value), _parent(f"persons.{target}.mind.beliefs.{proposition}", prior),
                            _parent(f"persons.{target}.relations.{actor}.trust", trust),
                            _parent(f"persons.{actor}.communication_skill", communication),
                            _parent(f"persons.{target}.recognition_of.{actor}", recognition)])
            elif kind == "death_notice":
                p = self.persons[target]
                if p["alive"]:
                    attachment = p["relations"][actor]["attachment"]
                    before = p["mind"]["stress"]
                    p["mind"]["beliefs"]["alive:" + actor] = 0
                    p["mind"]["stress"] = clamp(before + attachment // 3)
                    self._emit("death_observed", target, actor, {"deceased": actor, "stress_before": before, "stress_after": p["mind"]["stress"]},
                               [_parent("pending." + e["id"] + ".death_report", q), _parent(f"persons.{target}.relations.{actor}.attachment", attachment)])
            elif kind == "promise_notice":
                c = self.contracts[q["contract"]]
                p, op = self.persons[actor], self.persons[target]
                rel, kept = op["relations"][actor], q["kept"]
                before = rel["trust"]
                rel["promises_kept" if kept else "promises_broken"] += 1
                rel["trust"] = clamp(before + (self.parameters["social"]["promise_gain"] if kept else -self.parameters["social"]["promise_loss"]))
                c["status"] = "kept" if kept else "broken"
                self._emit("promise_resolved", actor, target, {"kept": kept, "amount": c["amount"], "resource": c["resource"], "trust_before": before, "trust_after": rel["trust"]},
                           [_parent("pending." + e["id"] + ".kept", kept), _parent(f"persons.{target}.relations.{actor}.trust", before)])
            elif kind in {"transfer", "lend", "repay"}:
                resource, amount = q["resource"], q["amount"]
                receiving_before = self.accounts[target] if resource == "money" else self.persons[target]["inventory"][resource]
                if resource == "money":
                    amount = self.accounts.pop("escrow:" + e["id"], 0)
                    self.accounts[target] += amount
                    self.persons[target]["flows"]["income"] += amount
                    self.persons[actor]["flows"]["expense"] += amount
                else:
                    self.persons[target]["inventory"][resource] += e["cargo"].get(resource, 0)
                if kind == "lend" and amount:
                    self._contract_seq += 1
                    cid = f"debt-{self._contract_seq:08d}"
                    self.contracts[cid] = {"uid": cid, "kind": "debt", "creditor": actor, "debtor": target,
                                           "principal": amount, "credit": amount, "debit": -amount,
                                           "due": q["due"], "status": "open"}
                elif kind == "repay":
                    remaining = amount
                    for cid in sorted(self.contracts):
                        c = self.contracts[cid]
                        if c["kind"] == "debt" and c["debtor"] == actor and c["creditor"] == target and c["status"] == "open":
                            settled = min(c["principal"], remaining)
                            c["principal"] -= settled
                            c["credit"] -= settled
                            c["debit"] += settled
                            remaining -= settled
                            if c["principal"] == 0:
                                c["status"] = "settled"
                receiving_after = self.accounts[target] if resource == "money" else self.persons[target]["inventory"][resource]
                self._emit(kind + "_completed", actor, target, {"resource": resource, "amount": amount, "before": receiving_before, "after": receiving_after},
                           [_parent("pending." + e["id"] + ".amount", q["amount"]), _parent(f"persons.{target}.receiving_balance.{resource}", receiving_before)])
            elif kind == "begin_action":
                if self.persons[actor]["alive"]:
                    self._start_action(actor, q["choice"], deliberated=True)
            elif kind == "action":
                p = self.persons[actor]
                # Reserved food is still delivered to an estate if death intervenes.
                for resource, amount in e["cargo"].items():
                    p["inventory"][resource] += amount
                if p["alive"]:
                    p["position"] = q["destination"]
                    self._finish_action(actor, q["action"], target)

    def _finish_action(self, uid, action, target):
        p, prm = self.persons[uid], self.parameters
        b, inv, m = p["body"], p["inventory"], p["mind"]
        capacity = self.effective_capacity(uid)
        facts = {"action": action, "amount": 0}
        parents = [_parent(f"persons.{uid}.capacity", capacity), _parent(f"persons.{uid}.activity.current", action)]
        if action in {"care", "socialize", "steal"} and target in self.persons:
            recipient = self.persons[target]
            if not recipient["alive"] or p["position"] == "transit" or recipient["position"] != p["position"]:
                facts.update(failed=True, reason="target_unavailable_at_completion")
                p["activity"]["last_outcome"] = {"tick": self.tick, **facts}
                self._emit("action_failed", uid, target, facts,
                           [_parent(f"persons.{uid}.position", p["position"]),
                            _parent(f"persons.{target}.position", recipient["position"]),
                            _parent(f"persons.{target}.alive", recipient["alive"])])
                return
        if action == "drink":
            before = b["water_ml"]
            amount = min(inv["water_ml"], prm["consumption"]["drink_ml"], prm["initial"]["water_capacity_ml"] - before)
            inv["water_ml"] -= amount
            b["water_ml"] += amount
            p["flows"]["ingestion_water_ml"] += amount
            facts["amount"] = amount
            parents = [_parent(f"persons.{uid}.inventory.water_ml", inv["water_ml"] + amount), _parent(f"persons.{uid}.body.water_ml", before)]
        elif action == "eat":
            before = b["energy_kj"]
            amount = min(inv["food_kj"], prm["consumption"]["eat_kj"], prm["initial"]["energy_capacity_kj"] - before)
            inv["food_kj"] -= amount
            b["energy_kj"] += amount
            p["flows"]["ingestion_food_kj"] += amount
            m["beliefs"]["food_shortage"] = relax(m["beliefs"].get("food_shortage", 0), SCALE if amount == 0 else 0, 700)
            b["micronutrients"] = clamp(b["micronutrients"] + amount // 100)
            facts["amount"] = amount
            parents = [_parent(f"persons.{uid}.inventory.food_kj", inv["food_kj"] + amount), _parent(f"persons.{uid}.body.energy_kj", before)]
        elif action == "rest":
            before = b["fatigue"]
            recovery = prm["body"]["rest_recovery"] * max(200, b["integrity"]) // SCALE
            b["fatigue"] = clamp(b["fatigue"] - recovery)
            b["sleep_debt"] = clamp(b["sleep_debt"] - prm["body"]["sleep_debt_recovery"])
            facts["recovered"] = before - b["fatigue"]
            parents = [_parent(f"persons.{uid}.body.fatigue", before), _parent(f"persons.{uid}.body.integrity", b["integrity"])]
        elif action == "work":
            effective = self.effective_skill(uid, "craft")
            wage = self.environment["policy"]["wage"] * (SCALE + effective) // SCALE
            treasury = self.accounts["institution"]
            paid = self._payment("institution", uid, wage)
            self.environment["service_stock"] += effective
            gain = prm["learning"]["practice_gain"] * p["traits"]["learning"] * (SCALE - m["skill"]) // (SCALE * SCALE)
            m["skill"] = clamp(m["skill"] + gain)
            facts.update(amount=paid, service=effective)
            parents = [_parent(f"persons.{uid}.mind.skill", m["skill"] - gain), _parent(f"persons.{uid}.capacity", capacity),
                       _parent("accounts.institution", treasury)]
        elif action == "learn":
            before = m["skill"]
            gain = max(1, prm["learning"]["lesson_gain"] * p["traits"]["learning"] * (SCALE - before) * self._modifiers(uid)["learning"] // (SCALE ** 3))
            m["skill"] = clamp(before + gain)
            m["knowledge"]["care"] = clamp(m["knowledge"].get("care", 0) + gain)
            facts["amount"] = gain
            parents = [_parent(f"persons.{uid}.mind.skill", before), _parent(f"persons.{uid}.traits.learning", p["traits"]["learning"])]
        elif action == "socialize" and target in self.persons and self.persons[target]["alive"]:
            rel = p["relations"][target]
            before = rel["trust"]
            communication = self.effective_skill(uid, "communication")
            rel["trust"] = clamp(before + prm["social"]["trust_gain"] * p["traits"]["trust_plasticity"] * (SCALE + communication) // (2 * SCALE * SCALE))
            rel["attachment"] = clamp(rel["attachment"] + prm["social"]["attachment_gain"] * _links().attachment_plasticity(self, uid) // SCALE)
            m["stress"] = clamp(m["stress"] - prm["social"]["interaction_gain"])
            m["joy"] = clamp(m["joy"] + prm["social"]["interaction_gain"])
            m["boredom"] = clamp(m["boredom"] - 100)
            hooks = _links()
            if not hooks or not hasattr(hooks, "message_permitted") or hooks.message_permitted(self, uid, target, "threat", disclose=False):
                claim = p.get("extension", {}).get("credentials", {}).get("civil_name", p["name"])
                self._schedule("message", prm["transport"]["message_hours"], {"actor": uid, "target": target, "proposition": "threat", "value": m["beliefs"]["threat"],
                               "claimed_identity": claim, "secret": False, "channel": "addressed_delivery"})
            facts["trust_change"] = rel["trust"] - before
            parents = [_parent(f"persons.{uid}.relations.{target}.trust", before), _parent(f"persons.{uid}.traits.trust_plasticity", p["traits"]["trust_plasticity"])]
        elif action == "care" and target in self.persons and self.persons[target]["alive"]:
            op = self.persons[target]
            consent = op.get("extension", {}).get("consent", {}).get(uid + "|medical_treatment")
            if consent and consent.get("start", 0) <= self.tick < consent.get("expires", 0) and not consent.get("agreed", False):
                self._emit("care_refused", uid, target, {"action": action, "reason": "active_explicit_refusal"},
                           [_parent(f"persons.{target}.extension.consent.{uid}", consent),
                            _parent(f"persons.{uid}.activity.current", action)])
                p["activity"]["last_outcome"] = {"tick": self.tick, "action": action, "refused": True}
                return
            before = op["body"]["pathogen"]
            stock = self.environment["resource_pool"]["medicine_doses"]
            skill = self.effective_skill(uid, "care")
            if stock > 0:
                self.environment["resource_pool"]["medicine_doses"] -= 1
                self._sinks["medicine_doses"] += 1
                clearance = prm["infection"]["care_clearance"] * (SCALE + skill) // SCALE
            else:
                clearance = prm["infection"]["care_clearance"] * skill // (SCALE * 4)
            op["body"]["pathogen"] = max(0, before - clearance)
            op["body"]["integrity"] = clamp(op["body"]["integrity"] + prm["infection"]["care_integrity"] * max(100, skill) // SCALE)
            gift = min(inv["water_ml"], prm["consumption"]["drink_ml"], max(0, prm["initial"]["water_capacity_ml"] - op["body"]["water_ml"]))
            inv["water_ml"] -= gift
            op["body"]["water_ml"] += gift
            op["flows"]["ingestion_water_ml"] += gift
            op["flows"]["care_received"] += 1
            p["flows"]["care_given"] += 1
            op["relations"][uid]["trust"] = clamp(op["relations"][uid]["trust"] + prm["social"]["trust_gain"])
            p["relations"][target]["attachment"] = clamp(p["relations"][target]["attachment"] + prm["social"]["attachment_gain"] * _links().attachment_plasticity(self, uid) // SCALE)
            facts.update(pathogen_reduced=before - op["body"]["pathogen"], water_given=gift, medicine_used=int(stock > 0))
            parents = [_parent(f"persons.{target}.body.pathogen", before), _parent(f"persons.{uid}.effective_care_skill", skill),
                       _parent("environment.resource_pool.medicine_doses", stock)]
        elif action == "steal" and target in self.persons and self.persons[target]["alive"]:
            op, rel = self.persons[target], p["relations"][target]
            plan = p["activity"].get("theft_plan") or self._theft_opportunity(uid, target) or {}
            resource = plan.get("resource", "water_ml")
            nominal = prm["social"]["theft_amount_ml"] if resource == "water_ml" else prm["social"]["theft_amount_kj"]
            before = op["inventory"][resource]
            owned_before = inv[resource]
            limit_key = "water_inventory_capacity_ml" if resource == "water_ml" else "food_inventory_capacity_kj"
            room = max(0, prm["consumption"][limit_key] - owned_before)
            amount = min(before, nominal * capacity // SCALE, room)
            op["inventory"][resource] -= amount
            inv[resource] += amount
            if amount:
                op["relations"][uid]["trust"] = clamp(op["relations"][uid]["trust"] - prm["social"]["betrayal_loss"])
                op["relations"][uid]["aversion"] = clamp(op["relations"][uid]["aversion"] + prm["social"]["betrayal_loss"])
                op["mind"]["anger"] = clamp(op["mind"]["anger"] + 150)
                m["guilt"] = clamp(m["guilt"] + p["traits"]["weights"]["duty"] // 5)
                p["social"]["evidence"].append({"type": "theft", "witness": target, "tick": self.tick, "amount": amount})
                detection = self.environment["policy"]["law_enforcement"]
                if self._hash_int("detection", uid, self.tick) % SCALE < detection:
                    fine = self._payment(uid, "institution", min(self.accounts[uid], amount // 20))
                    facts["fine"] = fine
            facts.update(resource=resource, amount=amount, betrayal=bool(amount),
                         held_before=owned_before, held_after=inv[resource], planned=deepcopy(plan))
            if not amount:
                facts.update(failed=True, reason="planned_resource_unavailable_or_no_carrying_space")
            parents = [_parent(f"persons.{target}.inventory.{resource}", before), _parent(f"persons.{uid}.capacity", capacity),
                       _parent(f"persons.{uid}.inventory.{resource}", owned_before),
                       _parent(f"persons.{uid}.activity.theft_plan", plan)]
        elif action == "explore":
            prior = m["beliefs"]["threat"]
            perception = self._modifiers(uid)["perception"] * (SCALE + self.effective_skill(uid, "navigation")) // (2 * SCALE)
            m["beliefs"]["threat"] = relax(prior, self.environment["danger"], perception // 2)
            m["last_information"]["threat"] = self.tick
            m["boredom"] = clamp(m["boredom"] - 200)
            facts["threat_observed"] = m["beliefs"]["threat"]
            parents = [_parent("environment.danger", self.environment["danger"]), _parent(f"persons.{uid}.perception", perception), _parent(f"persons.{uid}.mind.beliefs.threat", prior)]
        for other in m["habits"]:
            m["habits"][other] = clamp(m["habits"][other] + (prm["learning"]["habit_gain"] if other == action else -prm["learning"]["habit_decay"]))
        p["activity"]["last_outcome"] = {"tick": self.tick, **facts}
        self._emit("action_completed", uid, target, facts, parents)

    def _physiology(self):
        prm = self.parameters
        before_loads = {uid: p["body"]["pathogen"] for uid, p in self.persons.items()}
        contacts = {}
        for uid in sorted(self.persons):
            p = self.persons[uid]
            if p["alive"] and p["position"] != "transit":
                contacts.setdefault(p["position"], []).append(uid)
        for uid in sorted(self.persons):
            p = self.persons[uid]
            if not p["alive"]:
                continue
            b, m = p["body"], p["mind"]
            local_environment = {**self.environment, **self.environment["locations"].get(p["position"], {})}
            action = p["activity"]["current"]
            effort = prm["effort"].get(action, 0)
            modifiers = self._modifiers(uid)
            gestation_multiplier = p.get("extension", {}).get("gestation", {}).get("needs_multiplier", SCALE)
            needed_energy = (prm["body"]["basal_kj_per_hour"] + prm["body"]["effort_kj_per_hour"] * effort // SCALE) * max(100, modifiers["metabolism"]) // SCALE
            needed_energy = needed_energy * max(SCALE, int(gestation_multiplier)) // SCALE
            thermal_protection = p.get("extension", {}).get("protection", {}).get("thermal", 0)
            ambient_difference = local_environment["temperature_mc"] - prm["body"]["comfortable_ambient_mc"]
            unprotected_thermal = ambient_difference * (SCALE - clamp(thermal_protection)) // SCALE
            needed_energy += abs(unprotected_thermal) * prm["body"]["thermal_cost_kj_per_celsius"] // 1000
            needed_water = prm["body"]["water_loss_ml_per_hour"] + prm["body"]["effort_water_ml_per_hour"] * effort // SCALE
            spent_energy, spent_water = min(b["energy_kj"], needed_energy), min(b["water_ml"], needed_water)
            b["energy_kj"] -= spent_energy
            b["water_ml"] -= spent_water
            self._sinks["energy_kj"] += spent_energy
            self._sinks["water_ml"] += spent_water
            p["flows"]["metabolism_kj"], p["flows"]["excretion_water_ml"] = spent_energy, spent_water
            p["activity"]["time_spent"][action] = p["activity"]["time_spent"].get(action, 0) + 1
            if p["activity"].get("deliberation_until", 0) > self.tick:
                p["activity"]["deliberation_hours_spent"] += 1
            if action != "rest":
                b["fatigue"] = clamp(b["fatigue"] + prm["body"]["fatigue_gain"] * (SCALE + effort) // SCALE)
                b["sleep_debt"] = clamp(b["sleep_debt"] + prm["body"]["sleep_debt_gain"])
            b["oxygen"] = clamp(local_environment["oxygen_fraction"] * local_environment["pressure_pa"] * SCALE //
                                (prm["body"]["reference_oxygen_fraction"] * prm["body"]["reference_pressure_pa"]) - effort // 10)
            desired_temp = prm["body"]["temperature_target_mc"] + b["pathogen"] * 2 + unprotected_thermal // prm["body"]["ambient_to_core_divisor"]
            b["temperature_mc"] += (desired_temp - b["temperature_mc"]) * prm["body"]["temperature_relaxation"] // SCALE
            b["micronutrients"] = clamp(b["micronutrients"] - 1)
            peers = [x for x in contacts.get(p["position"], []) if x != uid]
            contact_dose = sum(before_loads[other] * prm["infection"]["contact_dose"] // SCALE for other in peers)
            environment_dose = self.environment["contamination"] * prm["infection"]["environment_dose"] // SCALE
            protection = p.get("extension", {}).get("protection", 0)
            if isinstance(protection, dict):
                protection = protection.get("infection", 0)
            if not isinstance(protection, int):
                protection = 0
            dose = (contact_dose + environment_dose) * (SCALE - clamp(protection)) // SCALE
            memory_response = max((int(v.get("response", 0)) for v in p.get("extension", {}).get("immune_memory", {}).values()), default=0)
            susceptibility = max(prm["infection"]["susceptibility_floor"], SCALE - max(b["immunity"], memory_response))
            b["exposure"] += dose
            p["flows"]["exposure"] = dose
            old_load = b["pathogen"]
            if old_load == 0 and dose > 0:
                hazard = min(SCALE, dose * susceptibility // max(1, prm["infection"]["dose_threshold"]))
                sample = self._hash_int("infection", uid, self.tick) % SCALE
                if sample < hazard:
                    b["pathogen"] = min(SCALE, max(1, dose))
                    self._emit("infection", uid, facts={"dose": dose, "load": b["pathogen"]},
                               parents=[_parent(f"persons.{uid}.exposure_dose", dose), _parent(f"persons.{uid}.susceptibility", susceptibility),
                                        _parent("addressed_sample.infection", sample, "seed")])
            elif old_load > 0:
                growth = old_load * prm["infection"]["growth"] * (SCALE - old_load) // (SCALE * SCALE)
                clearance = prm["infection"]["clearance"] * (b["integrity"] + max(b["immunity"], memory_response)) // SCALE
                b["pathogen"] = clamp(old_load + growth + dose // 10 - clearance)
                b["immunity"] = clamp(b["immunity"] + prm["infection"]["immunity_gain"])
                p["flows"]["pathogen_growth"], p["flows"]["pathogen_clearance"] = growth, min(old_load + growth, clearance)
            shortage = b["water_ml"] < prm["body"]["critical_water_ml"] or b["energy_kj"] < prm["body"]["critical_energy_kj"]
            injury = prm["body"]["need_damage"] if shortage else 0
            injury += prm["body"]["infection_damage"] * b["pathogen"] // SCALE
            injury += max(0, 500 - b["oxygen"]) // 100
            b["integrity"] = clamp(b["integrity"] - injury + (prm["body"]["integrity_recovery"] if not shortage and b["pathogen"] < 300 else 0))
            self._update_needs(uid)
            severity = max(self._need_severity(p, n) for n in ("water", "energy", "rest"))
            target_stress = max(severity, m["beliefs"].get("threat", 0))
            m["stress"] = relax(m["stress"], target_stress, prm["social"]["stress_relaxation"] * p["traits"]["reactivity"] // SCALE)
            m["fear"] = relax(m["fear"], m["beliefs"].get("threat", 0), prm["social"]["affect_relaxation"])
            m["pain"] = clamp((SCALE - b["integrity"]) + b["pathogen"] // 3)
            m["safety"] = SCALE - max(m["fear"], severity)
            m["autonomy"] = clamp(800 - (400 if p["social"]["restrictions"] else 0) - m["stress"] // 4)
            m["boredom"] = clamp(m["boredom"] + (5 if action in {"work", "wait", "rest"} else -5))
            m["joy"] = relax(m["joy"], max(0, 800 - m["stress"] - m["pain"]), prm["social"]["affect_relaxation"])
            m["anger"] = relax(m["anger"], 0, 10)
            if self.tick % 24 == 23 and action != "learn":
                m["skill"] = clamp(m["skill"] - p["traits"]["forgetting"])
            if b["integrity"] == 0:
                self._death(uid, shortage)

    def _update_needs(self, uid):
        p = self.persons[uid]
        for need in ("water", "energy", "rest"):
            state, thresholds = p["needs"][need], self.parameters["needs"][need]
            value = p["body"][{"water": "water_ml", "energy": "energy_kj", "rest": "fatigue"}[need]]
            entered = value >= thresholds["enter"] if need == "rest" else value <= thresholds["enter"]
            exited = value <= thresholds["exit"] if need == "rest" else value >= thresholds["exit"]
            old = state["active"]
            if state["refractory"]:
                state["refractory"] -= 1
            if not old and entered and state["refractory"] == 0:
                state["confirmation"] += 1
                if state["confirmation"] >= thresholds["confirmation"]:
                    state.update(active=True, entered_tick=self.tick, confirmation=0)
            elif old and exited:
                state.update(active=False, confirmation=0, refractory=thresholds["refractory"])
            else:
                state["confirmation"] = 0
            if state["active"] != old:
                self._emit("need_transition", uid, facts={"need": need, "active": state["active"]},
                           parents=[_parent(f"persons.{uid}.body.{need}", value), _parent(f"persons.{uid}.needs.{need}.previous_regime", old),
                                    _parent(f"parameters.needs.{need}", thresholds, "parameter")])

    def _death(self, uid, shortage):
        p = self.persons[uid]
        p["alive"] = False
        p["social"]["legal_status"] = "estate"
        # A dead body remains a compartment: no matter vanishes at death.
        self._emit("death", uid, facts={"shortage": shortage, "pathogen": p["body"]["pathogen"]},
                   parents=[_parent(f"persons.{uid}.body.integrity", p["body"]["integrity"]),
                            _parent(f"persons.{uid}.body.pathogen", p["body"]["pathogen"]),
                            _parent(f"persons.{uid}.body.water_ml", p["body"]["water_ml"])])
        for other, op in self.persons.items():
            if other != uid and op["alive"]:
                if op["position"] == p["position"] and p["position"] != "transit":
                    rel = op["relations"][uid]
                    op["mind"]["beliefs"]["alive:" + uid] = 0
                    op["mind"]["stress"] = clamp(op["mind"]["stress"] + rel["attachment"] // 3)
                else:
                    self._schedule("death_notice", max(1, self.parameters["transport"]["message_hours"]),
                                   {"actor": uid, "target": other, "reported_death_tick": self.tick})
        institution = self.environment["institution"]
        if institution["office_holder"] == uid:
            institution["office_holder"], institution["vacant_since"] = None, self.tick

    def _contracts_and_succession(self):
        for cid in sorted(self.contracts):
            c = self.contracts[cid]
            if c["kind"] != "promise" or c["status"] != "open" or c["due"] > self.tick:
                continue
            actor, target, resource, amount = c["actor"], c["target"], c["resource"], c["amount"]
            p, op = self.persons[actor], self.persons[target]
            available = self.accounts[actor] if resource == "money" else p["inventory"][resource]
            kept = p["alive"] and available >= amount
            if kept:
                if resource == "money":
                    event = self._schedule("transfer", 1, {"actor": actor, "target": target, "resource": resource, "amount": amount})
                    self.accounts[actor] -= amount
                    self.accounts["escrow:" + event["id"]] = amount
                else:
                    p["inventory"][resource] -= amount
                    self._schedule("transfer", 1, {"actor": actor, "target": target, "resource": resource, "amount": amount}, {resource: amount})
            c["status"] = "notice_pending"
            p["social"]["obligations"] = [o for o in p["social"]["obligations"] if o.get("contract") != cid]
            self._schedule("promise_notice", max(2, self.parameters["transport"]["message_hours"] + 1),
                           {"actor": actor, "target": target, "contract": cid, "kept": kept})
            self._emit("promise_dispatched", actor, target, {"kept": kept, "amount": amount, "resource": resource},
                       [_parent(f"persons.{actor}.available.{resource}", available), _parent("contracts." + cid + ".amount", amount)])
        institution = self.environment["institution"]
        if institution["active"] and institution["office_holder"] is None and institution["vacant_since"] is not None and self.tick > institution["vacant_since"]:
            candidates = []
            for uid, p in self.persons.items():
                if p["alive"] and "village" in p["social"]["memberships"]:
                    support = sum(op["relations"][uid]["trust"] for oid, op in self.persons.items() if oid != uid and op["alive"])
                    # Doctrine values reliability of duty as well as skill, so a less
                    # productive institution/office holder can persist endogenously.
                    score = support + p["traits"]["weights"]["duty"] + p["mind"]["skill"]
                    candidates.append((score, uid, support))
            if candidates:
                score, uid, support = max(candidates)
                institution["office_holder"], institution["vacant_since"] = uid, None
                self.persons[uid]["social"]["mandates"].append("village_office")
                self._emit("succession", uid, facts={"office": "village_office", "score": score},
                           parents=[_parent(f"persons.{uid}.support", support), _parent(f"persons.{uid}.traits.weights.duty", self.persons[uid]["traits"]["weights"]["duty"]),
                                    _parent(f"persons.{uid}.mind.skill", self.persons[uid]["mind"]["skill"])])
            else:
                institution["active"] = False

    def step(self, actions=None):
        if actions:
            self.schedule_inputs(actions)
        for uid, p in self.persons.items():
            self._reset_flows(p)
        due_inputs = [a for a in self.scheduled_inputs if a["tick"] == self.tick]
        self.scheduled_inputs = [a for a in self.scheduled_inputs if a["tick"] != self.tick]
        for a in sorted(due_inputs, key=lambda x: x["id"]):
            self.book.append(deepcopy(a))
            self._applied_ids.append(a["id"])
            previous_hash = self._book_hashes[-1] if self._book_hashes else ""
            self._book_hashes.append(hashlib.sha256(previous_hash.encode() + canonical_bytes(a)).hexdigest())
            self._apply_input(a)
        self._upstream_water()
        self._process_pending()
        self._physiology()
        self._contracts_and_succession()
        hooks = _links()
        if hooks and hasattr(hooks, "advance_links"):
            hooks.advance_links(self)
        for uid in sorted(self.persons):
            p = self.persons[uid]
            if p["alive"] and p["activity"]["busy_until"] <= self.tick:
                if self._admit_move(uid):
                    continue
                choice = self._choose(uid)
                if choice:
                    self._start_action(uid, choice)
        self._allocate_water()
        self.tick += 1
        self.assert_invariants()
        return self

    def run(self, steps, actions=None):
        _integer(steps, "steps", 0)
        if actions:
            self.schedule_inputs(actions)
        for _ in range(steps):
            self.step()
        return self

    def _raw_totals(self):
        totals = {"water_ml": self.environment["resource_pool"]["water_ml"],
                  "energy_kj": self.environment["resource_pool"]["food_kj"],
                  "medicine_doses": self.environment["resource_pool"]["medicine_doses"],
                  "money_tokens": sum(self.accounts.values())}
        for p in self.persons.values():
            totals["water_ml"] += p["body"]["water_ml"] + p["inventory"]["water_ml"]
            totals["energy_kj"] += p["body"]["energy_kj"] + p["inventory"]["food_kj"]
            totals["medicine_doses"] += p["inventory"]["medicine_doses"]
        for event in self.pending:
            for resource, amount in event["cargo"].items():
                key = "energy_kj" if resource == "food_kj" else resource
                totals[key] += amount
        return totals

    def conservation_report(self):
        totals = self._raw_totals()
        result = {key: {"initial": self._initial_totals[key], "current": totals[key],
                        "external": self._external[key], "sink": self._sinks[key],
                        "residual": totals[key] + self._sinks[key] - self._external[key] - self._initial_totals[key]}
                  for key in sorted(totals)}
        debt_residual = sum(c["credit"] + c["debit"] for c in self.contracts.values() if c["kind"] == "debt")
        result["debt"] = {"residual": debt_residual, "open_principal": sum(c["principal"] for c in self.contracts.values() if c["kind"] == "debt")}
        result["ok"] = all(r["residual"] == 0 for r in result.values() if isinstance(r, dict))
        return result

    def assert_invariants(self):
        report = self.conservation_report()
        if not report["ok"]:
            raise AssertionError("Conservation failed: " + json.dumps(report))
        for uid, p in self.persons.items():
            if any(v < 0 for v in p["inventory"].values()) or p["body"]["water_ml"] < 0 or p["body"]["energy_kj"] < 0:
                raise AssertionError("Negative physical stock")
            if p["uid"] != uid:
                raise AssertionError("Identity changed")
        if any(v < 0 for v in self.accounts.values()):
            raise AssertionError("Uncontracted negative monetary account")
        ids = [e["id"] for e in self.pending]
        if len(ids) != len(set(ids)):
            raise AssertionError("Duplicated active deferred instance")
        occupying = Counter(e["payload"]["actor"] for e in self.pending if e["kind"] in OCCUPYING_EVENTS)
        if any(count > 1 for count in occupying.values()):
            raise AssertionError("An individual has multiple concurrent occupying actions")
        if [a["id"] for a in self.book] != self._applied_ids:
            raise AssertionError("Input book was rewritten")
        previous_hash = ""
        for index, entry in enumerate(self.book):
            previous_hash = hashlib.sha256(previous_hash.encode() + canonical_bytes(entry)).hexdigest()
            if previous_hash != self._book_hashes[index]:
                raise AssertionError("Input book contents were rewritten")
        object_ids = [obj["uid"] for obj in self.objects.values() if obj.get("active", True)]
        if len(object_ids) != len(set(object_ids)):
            raise AssertionError("A unique object has multiple active instances")
        for contract in self.contracts.values():
            if contract["kind"] == "debt" and not (contract["credit"] == contract["principal"] == -contract["debit"] >= 0):
                raise AssertionError("An individual debt lost its double-entry counterpart")
        return True

    def snapshot(self):
        state = {"version": self.VERSION, "seed": self.seed, "tick": self.tick,
                 "parameters": self.parameters, "scenario": self.scenario, "scenario_spec": self.scenario_spec,
                 "persons": self.persons, "environment": self.environment, "accounts": self.accounts,
                 "contracts": self.contracts, "objects": self.objects, "pending": self.pending,
                 "book": self.book, "events": self.events, "scheduled_inputs": self.scheduled_inputs,
                 "event_seq": self._event_seq, "pending_seq": self._pending_seq, "input_seq": self._input_seq,
                 "contract_seq": self._contract_seq, "applied_ids": self._applied_ids,
                 "book_hashes": self._book_hashes,
                 "water_requests": self._water_requests, "external": self._external, "sinks": self._sinks,
                 "initial_totals": self._initial_totals}
        # Also rejects accidental inexact/new unsupported state introduced by hooks.
        canonical_bytes(state)
        return deepcopy(state)

    @classmethod
    def from_snapshot(cls, snapshot):
        s = deepcopy(snapshot)
        canonical_bytes(s)
        if s.get("version") != cls.VERSION:
            raise ValueError("Unsupported game snapshot version")
        world = cls.__new__(cls)
        world._seed = s.pop("seed")
        s.pop("version")
        private = {"event_seq", "pending_seq", "input_seq", "contract_seq", "applied_ids", "book_hashes", "water_requests", "external", "sinks", "initial_totals"}
        for k, v in s.items():
            setattr(world, "_" + k if k in private else k, v)
        world.assert_invariants()
        return world

    def mechanical_snapshot(self):
        """Outcome comparison without input records, traces or audit counters.

        Memories containing witnessed events remain mechanical information, but
        event IDs/provenance are removed. A counterfactual should additionally
        inspect concrete affected stocks/actions, not rely on this hash alone.
        """
        out = self.snapshot()
        for key in ("book", "events", "applied_ids", "book_hashes", "event_seq", "input_seq", "scheduled_inputs"):
            out.pop(key, None)
        for p in out["persons"].values():
            p.pop("counters", None)
            p["memory"] = [{k: v for k, v in x.items() if k != "id"} for x in p["memory"]]
            p["mind"].pop("belief_provenance", None)
        return out

    def summary(self, include_hash=True):
        """Pure observation; omit the expensive whole-state hash for sampling."""
        living = [p for p in self.persons.values() if p["alive"]]
        count = max(1, len(living))
        event_counts = dict(sorted(Counter(e.get("type", e.get("kind", "unknown")) for e in self.events).items()))
        decisions = Counter()
        for p in self.persons.values():
            decisions.update(p["activity"]["counts"])
        trusts = [r["trust"] for p in living for r in p["relations"].values()]
        return {"tick": self.tick, "population": len(self.persons), "alive": len(living),
                "mean_fatigue": sum(p["body"]["fatigue"] for p in living) // count,
                "mean_integrity": sum(p["body"]["integrity"] for p in living) // count,
                "mean_trust": sum(trusts) // max(1, len(trusts)),
                "infected": sum(p["body"]["pathogen"] > self.parameters["infection"]["ill_threshold"] for p in living),
                "resources": deepcopy(self.environment["resource_pool"]),
                "decision_counts": dict(sorted(decisions.items())), "event_counts": event_counts,
                "conservation": self.conservation_report(), "inputs": len(self.book),
                "pending": len(self.pending),
                **({"hash": hashlib.sha256(canonical_bytes(self.mechanical_snapshot())).hexdigest()} if include_hash else {}),
                "status": "APPROXIMATE_GAME_NOT_EMPIRICAL_FORECAST"}


def create_world(seed="demo", population=40, scenario="village", parameters=None):
    return GameWorld(seed=seed, population=population, scenario=scenario, parameters=parameters)


def simulate(seed="demo", steps=48, scenario="village", actions=None, population=40, parameters=None):
    return create_world(seed, population, scenario, parameters).run(steps, actions)
