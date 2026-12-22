"""Hourly social-life experiment on the existing individual world.

This module implements generic routines, directed relationships, reciprocal
invitations, local observations, declarations and costly investigations. The
fixture chooses people and dispositions; it contains no dates of romance,
discovery or separation. Numerical coefficients are explicit game conventions.

The original physiology, stock ledger, identities, money ledger, event sequence
and input book are retained. The routine policy replaces the village's free
activity selector. Meals and household deliveries are reduced scheduled acts,
not an implementation of every original individual mechanism.
"""
from __future__ import annotations

from copy import deepcopy
from collections import Counter
import hashlib
import json

from .game_core import GameWorld, ROOT, SCALE, canonical_bytes, clamp, _merge, _parent, _integer


SOCIAL_ACTIONS = {
    "social.job_join", "social.change_schedule", "social.consent", "social.ask",
    "social.check_exit", "social.follow", "social.confront", "social.disclose",
    "social.childcare", "social.change_values", "social.support",
}


class EmploymentContention(ValueError):
    """The due applications exceed capacity without an instance policy."""


class SocialWorld(GameWorld):
    VERSION = "individual-social-life-prototype-1"

    def __init__(self, seed="social-a", config=None, parameters=None):
        cfg = _merge(json.loads((ROOT / "data/game/social_household.json").read_text()), config)
        prm = _merge(json.loads((ROOT / "data/game/social_parameters.json").read_text()), parameters)
        canonical_bytes([cfg, prm])
        specs = cfg["persons"]
        expected = [f"person-{i:04d}" for i in range(len(specs))]
        if [p["id"] for p in specs] != expected:
            raise ValueError("The social adapter requires ordered existing person IDs")
        super().__init__(seed, population=len(specs), parameters={
            "initial": {"pool_food_kj": prm["initial_pool_food_kj"],
                        "pool_water_ml": prm["initial_pool_water_ml"],
                        "treasury": prm["initial_treasury"]},
            "transport": {"source_flow_ml_per_hour": 0},
        })
        self.social_config = cfg
        self.social_parameters = prm
        self.environment["contamination"] = 0
        self.environment["danger"] = 0
        self.environment["social_life"] = {
            "profiles": {}, "knowledge": {u: [] for u in expected},
            "plans": {}, "appointments": [], "journeys": {}, "messages": [],
            "investigations": {}, "absence_checks": {}, "witness_departures": {},
            "last_shared": {}, "last_ask": {}, "last_confront": {},
            "childcare_until": {}, "care_deficit": {u: 0 for u in expected},
            "attendance_hours": {u: 0 for u in expected},
            "missed_work_hours": {u: 0 for u in expected},
            "last_return": {}, "last_statement": {}, "post_conflict": {},
            "serial": 0, "occupation": {},
            "jobs": deepcopy(cfg.get("jobs", {})),
            "housing_offers": deepcopy(cfg.get("housing_offers", {})),
            "known_routines": {u: {} for u in expected},
            "routine_revisions": {u: [] for u in expected},
            "material_support": {u: {} for u in expected}, "support_payments": [],
            "external_moves": {},
            "scope": "routine policy with original physiology; simplified meals, commuting, care and employment",
        }
        for spec in specs:
            uid = spec["id"]
            p = self.persons[uid]
            profile = deepcopy(spec)
            initial_values = _merge(prm["defaults"], profile.pop("values", {}))
            profile["initial_disposition_conventions"] = deepcopy(initial_values)
            profile.setdefault("parents", [])
            profile.setdefault("children", [])
            profile["separated"] = False
            profile["claimed_work_end"] = spec["work"]["end"]
            self.social["profiles"][uid] = profile
            self._set_values(uid, initial_values)
            for index, value in enumerate(profile["interests"]):
                p["extension"]["preferences"]["interest_" + str(index)] = (value - 500) // 2
            p.update(name=spec["name"], age_years=spec["age"], home=spec["home"], position=spec["home"])
            p["extension"]["birth_tick"] = -spec["age"] * self.parameters["links"]["hours_per_design_year"]
            maturity = min(SCALE, spec["age"] * SCALE // self.parameters["links"]["adult_age_years"])
            p["extension"]["development"] = {key: maturity for key in p["extension"]["development"]}
            p["social"]["job"] = "student" if spec["age"] < 18 else "employee"
            p["social"]["memberships"] = [spec["home"], spec["work"]["place"]]
            p["social"]["obligations"] = [{"kind": "parental_care", "target": c, "strength": initial_values["parental_care"]} for c in profile["children"]]
            p["mind"]["beliefs"]["threat"] = 0
            p["activity"]["current"] = "rest"
            self.accounts[uid] = spec["money"]
            for place in (spec["home"], spec["work"]["place"], prm["date_place"]):
                self.environment["locations"][place] = {"capacity": len(specs), "noise": 100, "light": 700, "temperature_mc": 20000}
            for target, rel in p["relations"].items():
                partner = spec.get("spouse") == target
                rel.update(deepcopy(cfg["initial_partners"] if partner else cfg["initial_others"]))
                rel.update(intimacy=500 if partner else 0, romance=partner,
                           consent=True, dependent=target in profile["children"],
                           last_contact=None, contact_hours=0, exclusive=partner)
        self._initial_totals = self._raw_totals()
        # Declared routines belong to each observer's t0 dossier. A later
        # undisclosed job change does not rewrite somebody else's map.
        for observer in expected:
            for subject in expected:
                self.social["known_routines"][observer][subject] = deepcopy(self.profile(subject)["work"])
        self.schedule_inputs(cfg.get("initial_inputs", []))
        self.assert_invariants()

    @property
    def social(self):
        return self.environment["social_life"]

    def profile(self, uid):
        return self.social["profiles"][uid]

    def _set_values(self, uid, values):
        """Initialisation/intervention writes the original catalogue authorities.

        The convenient names in the fixture are views, not independent hidden
        coefficients. New indexed norms/preferences reuse the same mechanism.
        """
        p = self.persons[uid]
        weights = {"affiliation": "attachment", "curiosity": "curiosity", "home_comfort": "comfort", "independence": "autonomy"}
        norms = {"honesty": "truthfulness", "privacy": "respect_privacy", "commitment": "exclusive_commitment", "parental_care": "care_for_dependents"}
        for key, value in values.items():
            if key in weights:
                p["traits"]["weights"][weights[key]] = value
            elif key in norms:
                p["extension"]["norms"][norms[key]] = {"strength": value, "exceptions": []}
            elif key == "directness":
                p["traits"]["reactivity"] = value
            elif key == "romantic_openness":
                p["extension"]["preferences"]["romantic_contact"] = (value - 500) // 2

    def _values(self, uid):
        p = self.persons[uid]
        return {"affiliation": p["traits"]["weights"]["attachment"],
                "honesty": p["extension"]["norms"]["truthfulness"]["strength"],
                "directness": p["traits"]["reactivity"],
                "privacy": p["extension"]["norms"]["respect_privacy"]["strength"],
                "curiosity": p["traits"]["weights"]["curiosity"],
                "commitment": p["extension"]["norms"]["exclusive_commitment"]["strength"],
                "parental_care": p["extension"]["norms"]["care_for_dependents"]["strength"],
                "romantic_openness": clamp(p["extension"]["preferences"]["romantic_contact"] * 2 + 500),
                "home_comfort": p["traits"]["weights"]["comfort"],
                "independence": p["traits"]["weights"]["autonomy"]}

    def _social_emit(self, kind, actor=None, target=None, text="", observers=None,
                     causes=None, facts=None, causal_event_ids=None):
        data = deepcopy(facts or {})
        data.update(text=text, observers=sorted(set(observers or [])),
                    causal_event_ids=list(dict.fromkeys(causal_event_ids or [])))
        record = self._emit("social_" + kind, actor, target, data, causes)
        record["audience"] = data["observers"]
        return record

    def _name(self, uid):
        return self.persons[uid]["name"]

    def _present(self, place, exclude=()):
        return [u for u in sorted(self.persons) if u not in exclude and self.persons[u]["alive"] and self.persons[u]["position"] == place and place != "transit"]

    def _is_workday(self, uid):
        work = self.profile(uid)["work"]
        return work["active"] and self.tick // 24 % 7 in work["weekdays"]

    def work_window(self, uid, day):
        """Return the declared work and outbound travel window in local hours."""
        work = self.profile(uid)["work"]
        if work["active"] and day % 7 in work["weekdays"]:
            start = max(0, work["start"] - self.social_parameters["travel_hours"])
            return (day * 24 + start, day * 24 + work["end"])
        return None

    def _known_workday(self, observer, subject):
        work = self.social["known_routines"][observer][subject]
        return work["active"] and self.tick // 24 % 7 in work["weekdays"]

    def _social_causes(self, a, av, b, bv):
        return [_parent(a, av), _parent(b, bv)]

    def validate_input(self, action):
        kind = action.get("kind", action.get("type")) if isinstance(action, dict) else None
        if kind not in SOCIAL_ACTIONS:
            if kind not in {"move", "inform", "transfer", "lend", "repay", "deliver_water", "deliver_food", "deliver_medicine", "set_policy"}:
                raise ValueError("This primitive is not implemented by the social routine adapter")
            return super().validate_input(action)
        canonical_bytes(action)
        actor = action.get("actor")
        if actor not in self.persons:
            raise ValueError("Unknown social actor")
        tick = action.get("tick", self.tick)
        _integer(tick, "tick", self.tick)
        target = action.get("target")
        if kind in {"social.consent", "social.ask", "social.check_exit", "social.follow", "social.confront", "social.disclose"}:
            if target not in self.persons or target == actor:
                raise ValueError("Social act requires a different existing target")
        if kind == "social.consent" and not isinstance(action.get("allowed"), bool):
            raise ValueError("Consent must be boolean")
        if kind == "social.change_schedule":
            work = _merge(self.profile(actor)["work"], {k: action[k] for k in ("start", "end", "place", "weekdays", "active") if k in action})
            for k in ("start", "end"):
                _integer(work[k], k, 0)
                if work[k] > 23:
                    raise ValueError("Hour outside daily clock")
            if work["start"] >= work["end"] or work["place"] not in self.environment["locations"] or not isinstance(work["active"], bool):
                raise ValueError("Invalid work schedule")
            if not isinstance(work["weekdays"], list) or any(type(d) is not int or d < 0 or d > 6 for d in work["weekdays"]):
                raise ValueError("Invalid weekdays")
        if kind == "social.childcare":
            _integer(action.get("hours"), "hours", 1)
        if kind == "social.support":
            if target not in self.persons or actor == target:
                raise ValueError("Support needs another person")
            _integer(action.get("amount"), "amount", 0)
        if kind == "social.change_values":
            if not isinstance(action.get("values"), dict):
                raise ValueError("Expected a values mapping")
            for k, v in action["values"].items():
                if k not in self.social_parameters["defaults"] or type(v) is not int or not 0 <= v <= SCALE:
                    raise ValueError("Unknown value or value outside 0..1000")
        return {**deepcopy(action), "kind": kind, "tick": tick}

    def _prepare_inputs(self, actions):
        new, next_seq = super()._prepare_inputs(actions)
        due = [action for batch in (self.scheduled_inputs, new) for action in batch
               if action["tick"] == self.tick]
        self._check_employment_contention(due)
        return new, next_seq

    def _check_employment_contention(self, due):
        # G4-D04: refuse before applying any inputs when the P07 capacity
        # guard would otherwise leave the choice to transport order.
        applicants = [action["actor"] for action in due if action["kind"] == "social.job_join"]
        if len(applicants) < 2:
            return
        workplaces = {uid: {self.profile(uid)["work"]["place"]} for uid in applicants}
        for action in due:
            if (action["kind"] == "social.change_schedule" and action["actor"] in workplaces
                    and "place" in action):
                # Check all destinations the applicant could use within this tick.
                workplaces[action["actor"]].add(action["place"])
        demand = Counter(place for uid in applicants for place in workplaces[uid])
        for place, count in demand.items():
            if count > 1 and count > self.social["jobs"].get(place, {}).get("vacancies", 0):
                raise EmploymentContention("contention de poste sans politique ratifiée")

    def _apply_input(self, a):
        if a["kind"] == "move":
            self.social["external_moves"].setdefault(a["actor"], []).append(deepcopy(a))
            return
        if a["kind"] not in SOCIAL_ACTIONS:
            return super()._apply_input(a)
        kind, uid, target = a["kind"], a["actor"], a.get("target")
        pr = self.profile(uid)
        causes = [_parent("input." + a["id"], a, "input"), _parent("persons." + uid + ".alive", self.persons[uid]["alive"])]
        if not self.persons[uid]["alive"]:
            self._social_emit("input_unavailable", uid, target, "L'acteur n'est plus disponible.", [uid], causes)
            return
        if kind == "social.job_join":
            old = pr["work"]["active"]
            job = self.social["jobs"].get(pr["work"]["place"], {})
            offered = job.get("hourly_wage", 0)
            skill = self.effective_skill(uid, "craft")
            living_cost = pr.get("daily_housing_and_food_cost", 120)
            reservation_wage = (living_cost + 7) // 8
            conditions = {"vacancy": job.get("vacancies", 0) > 0, "not_already_employed": not old,
                          "budget": self.accounts.get(job.get("employer", "institution"), 0) >= offered * job.get("reserve_hours", 8),
                          "qualified": skill >= job.get("minimum_skill", SCALE + 1),
                          "candidate_accepts": offered >= reservation_wage and self.persons[uid]["age_years"] >= 18}
            accepted = all(conditions.values())
            if accepted:
                pr["work"]["active"] = True
                pr["hourly_wage"] = offered
                job["vacancies"] -= 1
                self._contract_seq += 1
                cid = f"employment-{self._contract_seq:08d}"
                self.contracts[cid] = {"uid": cid, "kind": "employment", "employee": uid, "employer": job.get("employer", "institution"),
                    "hourly_wage": offered, "workplace": pr["work"]["place"], "status": "active"}
            self._social_emit("employment_started" if accepted else "application_rejected", uid,
                              text=f"La candidature de {self._name(uid)} à {pr['work']['place']} est {'acceptée' if accepted else 'refusée'}.", observers=[uid],
                              causes=[causes[0], _parent("job_conditions", conditions), _parent("candidate_skill_and_reservation_wage", {"skill": skill, "reservation_wage": reservation_wage})],
                              facts={"workplace": pr["work"]["place"], "conditions": conditions, "accepted": accepted})
        elif kind == "social.change_schedule":
            before = deepcopy(pr["work"])
            pr["work"].update({k: a[k] for k in ("start", "end", "place", "weekdays", "active") if k in a})
            self._social_emit("schedule_changed", uid, text=f"{self._name(uid)} change son horaire de travail.", observers=[uid],
                              causes=[causes[0], _parent(f"profiles.{uid}.work", before)], facts={"before": before, "after": deepcopy(pr["work"])})
        elif kind == "social.consent":
            rel = self.persons[uid]["relations"][target]
            before = rel["consent"]
            rel["consent"] = a["allowed"]
            self.persons[uid]["extension"]["consent"][target + "|romantic_contact"] = {"agreed": a["allowed"], "start": self.tick, "expires": self.tick + 876000}
            self._social_emit("consent_changed", uid, target, f"{self._name(uid)} {'accepte' if a['allowed'] else 'refuse'} une relation intime avec {self._name(target)}.",
                              [uid, target], [causes[0], _parent(f"relations.{uid}.{target}.consent", before)], facts={"allowed": a["allowed"]})
        elif kind in {"social.ask", "social.check_exit", "social.follow", "social.confront"}:
            self.social["plans"][uid] = {"kind": kind.split(".")[1], "target": target, "input_id": a["id"], "requested": self.tick}
            self._social_emit("intention", uid, target, f"{self._name(uid)} décide : {kind.split('.')[1]}.", [uid], causes,
                              facts={"action": kind.split(".")[1], "forced": True})
        elif kind == "social.disclose":
            self._confess(uid, target, causes)
        elif kind == "social.childcare":
            cost = a["hours"] * self.social_parameters["childcare_cost_per_hour"]
            actual = self._payment(uid, "institution", min(self.accounts[uid], cost))
            hours = actual // max(1, self.social_parameters["childcare_cost_per_hour"])
            old_end = self.social["childcare_until"].get(self.persons[uid]["home"], self.tick)
            until = max(old_end, self.tick) + hours
            self.social["childcare_until"][self.persons[uid]["home"]] = until
            self._social_emit("childcare_reserved", uid, text=f"{self._name(uid)} réserve une garde pour {hours} heures.", observers=[uid], causes=causes,
                              facts={"hours": hours, "cost": actual, "until": until})
        elif kind == "social.change_values":
            before = self._values(uid)
            self._set_values(uid, a["values"])
            self._social_emit("values_changed", uid, text="Modification expérimentale des dispositions.", observers=[uid],
                              causes=[causes[0], _parent(f"profiles.{uid}.values", before)], facts={"status": "author_intervention"})
        elif kind == "social.support":
            self._schedule("transfer", 1, {"actor": uid, "target": target, "resource": "money", "amount": min(a["amount"], self.accounts[uid])})
            event = self.pending[-1]
            amount = event["payload"]["amount"]
            self.accounts[uid] -= amount
            self.accounts["escrow:" + event["id"]] = amount

    def _observe(self, observer, subject, proposition, value, source, source_event, text, reliability=SCALE):
        if not self.persons[observer]["alive"]:
            return None
        records = self.social["knowledge"][observer]
        if any(o["source_event"] == source_event and o["proposition"] == proposition for o in records):
            return None
        previous = self.persons[observer]["mind"]["beliefs"].get("inconsistency:" + subject, 0)
        ev = self._social_emit("observation", observer, subject, text, [observer],
            [_parent("received_evidence", {"proposition": proposition, "value": value, "reliability": reliability}),
             _parent(f"persons.{observer}.mind.beliefs.inconsistency:{subject}", previous)],
            facts={"proposition": proposition, "value": value, "source": source, "reliability": reliability}, causal_event_ids=[source_event] if source_event else [])
        obs = {"id": ev["id"], "tick": self.tick, "type": "observation", "observer": observer,
               "subject": subject, "proposition": proposition, "value": deepcopy(value), "source": source,
               "source_event": source_event, "reliability": reliability}
        records.append(obs)
        del records[:-self.social_parameters["knowledge_limit"]]
        beliefs = self.persons[observer]["mind"]["beliefs"]
        if proposition == "late_return":
            beliefs["inconsistency:" + subject] = clamp(previous + self.social_parameters["late_evidence_gain"] * reliability // SCALE)
        elif proposition == "withdrawn_exchange":
            beliefs["inconsistency:" + subject] = clamp(previous + self.social_parameters["withdrawal_evidence_gain"] * reliability // SCALE)
        elif proposition == "departure_time_report":
            own_statement = self._latest_evidence(observer, subject, "declared_schedule")
            claimed = own_statement["value"]["work_end"] if own_statement else self.social["known_routines"][observer][subject]["end"]
            if value["hour"] < claimed:
                beliefs["inconsistency:" + subject] = clamp(previous + self.social_parameters["contradiction_evidence_gain"] * reliability // SCALE)
        elif proposition in {"intimate_contact_seen", "confession_received"}:
            beliefs["infidelity:" + subject] = self.social_parameters["direct_evidence_belief"] * reliability // SCALE
            beliefs["inconsistency:" + subject] = max(previous, 800)
        if proposition == "declared_schedule":
            self._revise_declared_routine(obs)
        return obs

    def _revise_declared_routine(self, observation):
        """Learn a claimed current routine from a received statement only.

        Credibility is a game guard, not an oracle of truth. A credible lie
        can therefore change the expected schedule. A dated departure report
        remains evidence about that day and never silently becomes a routine.
        """
        observer, subject = observation["observer"], observation["subject"]
        claim = observation["value"]
        if not isinstance(claim, dict):
            return
        hour = claim.get("work_end")
        if type(hour) is not int or not 0 <= hour <= 23:
            return
        if observation["reliability"] < self.social_parameters["routine_revision_min_reliability"]:
            return
        routine = self.social["known_routines"][observer][subject]
        if hour <= routine["start"]:
            return
        previous = routine["end"]
        provenance = {"observation_id": observation["id"], "source": observation["source"],
                      "source_event": observation["source_event"], "received_tick": observation["tick"],
                      "reliability": observation["reliability"], "status": "received_claim_not_verified_fact"}
        routine["end"] = hour
        routine["end_provenance"] = deepcopy(provenance)
        if previous == hour:
            return
        revision = {"subject": subject, "field": "end", "before": previous, "after": hour, **provenance}
        self.social["routine_revisions"][observer].append(revision)
        self._social_emit("routine_revised", observer, subject,
            f"{self._name(observer)} s'attend désormais à ce que {self._name(subject)} termine le travail à {hour} h, d'après sa déclaration reçue.",
            [observer], [_parent("previous_expected_work_end", previous),
                         _parent("received_claim_and_credibility", {"hour": hour, "reliability": observation["reliability"]})],
            facts={"before": previous, "after": hour, "status": "belief_from_statement", "source": observation["source"]},
            causal_event_ids=[observation["id"]])

    def _latest_evidence(self, observer, target, proposition=None):
        return next((o for o in reversed(self.social["knowledge"][observer]) if o["subject"] == target and (proposition is None or o["proposition"] == proposition)), None)

    def _travel(self, uid, destination, purpose, target=None, causal_event_ids=None, duration=None):
        p = self.persons[uid]
        if uid in self.social["journeys"] or not p["alive"]:
            return False
        origin = p["position"]
        if origin == destination:
            return True
        if origin == "transit":
            return False
        witnesses = self._present(origin, exclude=[uid])
        ev = self._social_emit("departure", uid, target, f"{self._name(uid)} quitte {origin} à {self.tick % 24} h.",
            observers=[uid] + witnesses, causes=[_parent(f"persons.{uid}.position", origin), _parent(f"persons.{uid}.destination_intent", destination)],
            facts={"origin": origin, "hour": self.tick % 24, "day": self.tick // 24, "purpose": purpose if purpose in {"work", "home", "school"} else "personal"},
            causal_event_ids=causal_event_ids)
        for witness in witnesses:
            self.social["witness_departures"].setdefault(witness, []).append({"subject": uid, "hour": self.tick % 24,
                "tick": self.tick, "place": origin, "source_event": ev["id"]})
            del self.social["witness_departures"][witness][:-200]
        p["position"] = "transit"
        travel_time = self.social_parameters["travel_hours"] if duration is None else duration
        p["activity"].update(current="explore", busy_until=self.tick + travel_time, destination=destination)
        self.social["journeys"][uid] = {"origin": origin, "destination": destination, "due": self.tick + travel_time,
                                        "purpose": purpose, "target": target, "cause": ev["id"]}
        # A follower must physically be present at this departure and have a
        # prior intention. They observe the route, not a remote private plan.
        followers = [w for w in witnesses if self.social["investigations"].get(w, {}).get("kind") == "follow"
                     and self.social["investigations"][w].get("target") == uid]
        for w in followers:
            self._observe(w, uid, "departure_seen", {"hour": self.tick % 24, "place": origin}, w, ev["id"], f"{self._name(w)} voit {self._name(uid)} partir.")
            if w not in self.social["journeys"]:
                self._travel(w, destination, "following", uid, [ev["id"]])
        return True

    def _arrivals(self):
        for uid, journey in sorted(list(self.social["journeys"].items())):
            if journey["due"] > self.tick:
                continue
            del self.social["journeys"][uid]
            p = self.persons[uid]
            if not p["alive"]:
                continue
            p["position"] = journey["destination"]
            p["activity"]["current"] = "wait"
            witnesses = self._present(p["position"])
            ev = self._social_emit("arrival", uid, journey.get("target"), f"{self._name(uid)} arrive à {p['position']} à {self.tick % 24} h.",
                witnesses, [_parent("journey", journey), _parent(f"persons.{uid}.alive", p["alive"])],
                facts={"place": p["position"], "hour": self.tick % 24}, causal_event_ids=[journey["cause"]])
            if p["position"] == p["home"]:
                self.social["last_return"][uid] = {"tick": self.tick, "event": ev["id"]}

    def _sponsors(self, uid):
        """Authorised spending on existing accounts, never a duplicate balance."""
        pr = self.profile(uid)
        sponsors = [uid]
        spouse = pr.get("spouse")
        if spouse and not pr["separated"] and pr.get("pooling_consent", True) and self.profile(spouse).get("pooling_consent", True):
            sponsors.append(spouse)
        sponsors.extend(pr.get("parents", []))
        return [s for s in dict.fromkeys(sponsors) if self.persons[s]["alive"]]

    def _pay_supplies(self, beneficiary, cost):
        left = cost
        paid = {}
        for payer in self._sponsors(beneficiary):
            amount = self._payment(payer, "institution", left)
            if amount:
                paid[payer] = amount
                self.social["material_support"][beneficiary][payer] = self.social["material_support"][beneficiary].get(payer, 0) + amount
                self.social["support_payments"].append({"tick": self.tick, "beneficiary": beneficiary, "payer": payer, "amount": amount})
            left -= amount
            if not left:
                break
        if left:
            raise AssertionError("Supply payment exceeded authorised funds")
        return paid

    def _dispatch_supply(self):
        if self.tick % 24 != 0:
            return
        for uid in sorted(self.persons):
            p = self.persons[uid]
            if not p["alive"]:
                continue
            cargo = {}
            payments = {}
            for resource, desired in (("food_kj", self.social_parameters["supply_food_kj"]), ("water_ml", self.social_parameters["supply_water_ml"])):
                incoming = sum(e["cargo"].get(resource, 0) for e in self.pending if e["kind"] == "social_provision" and e["payload"]["actor"] == uid)
                funds = sum(self.accounts[s] for s in self._sponsors(uid))
                price = self.environment["policy"]["food_price" if resource == "food_kj" else "water_price"]
                amount = min(max(0, desired - p["inventory"][resource] - incoming), self.environment["resource_pool"][resource], funds * 1000 // max(1, price))
                cost = (amount * price + 999) // 1000
                for payer, value in self._pay_supplies(uid, cost).items():
                    payments[payer] = payments.get(payer, 0) + value
                self.environment["resource_pool"][resource] -= amount
                cargo[resource] = amount
            if any(cargo.values()):
                self._schedule("social_provision", self.social_parameters["travel_hours"], {"actor": uid, "destination": p["home"], "payments": payments}, cargo)

    def _process_pending(self):
        own = [e for e in self.pending if e["kind"] == "social_provision" and e["due"] <= self.tick]
        own_ids = {e["id"] for e in own}
        self.pending = [e for e in self.pending if e["id"] not in own_ids]
        for e in sorted(own, key=lambda x: x["id"]):
            uid = e["payload"]["actor"]
            p = self.persons[uid]
            if p["position"] != e["payload"]["destination"] and p["alive"]:
                e["due"] = self.tick + 1
                self.pending.append(e)
                continue
            for resource, amount in e["cargo"].items():
                p["inventory"][resource] += amount
            self._social_emit("provisions_arrived", uid, text=f"Les provisions de {self._name(uid)} arrivent après transport.", observers=[uid],
                causes=[_parent("reserved_cargo", e["cargo"]), _parent(f"persons.{uid}.position", p["position"])], facts={"cargo": e["cargo"], "payments": e["payload"].get("payments", {})})
        super()._process_pending()

    def _meals(self):
        if self.tick % 24 not in self.social_parameters["meal_hours"]:
            return
        for uid, p in sorted(self.persons.items()):
            if not p["alive"] or p["position"] == "transit":
                continue
            # A meeting or a surveillance operation occupies the meal window.
            if p["position"] == self.social_parameters["date_place"] or uid in self.social["investigations"]:
                continue
            before = {k: p["body"][k] for k in ("energy_kj", "water_ml")}
            amounts = {}
            for resource, body_key, desired, cap in (("food_kj", "energy_kj", self.social_parameters["meal_energy_kj"], self.parameters["initial"]["energy_capacity_kj"]),
                                                    ("water_ml", "water_ml", self.social_parameters["meal_water_ml"], self.parameters["initial"]["water_capacity_ml"])):
                actual = min(desired, p["inventory"][resource], max(0, cap - p["body"][body_key]))
                p["inventory"][resource] -= actual
                p["body"][body_key] += actual
                amounts[resource] = actual
            self._social_emit("meal", uid, text=f"{self._name(uid)} prend son repas à {p['position']}.", observers=self._present(p["position"]),
                causes=[_parent(f"persons.{uid}.body.before", before), _parent(f"persons.{uid}.food_and_water_consumed", amounts)], facts={"consumed": amounts})

    def _compatibility(self, a, b):
        x = [self.persons[a]["extension"]["preferences"]["interest_" + str(i)] * 2 + 500 for i in range(len(self.profile(a)["interests"]))]
        y = [self.persons[b]["extension"]["preferences"]["interest_" + str(i)] * 2 + 500 for i in range(len(self.profile(b)["interests"]))]
        return clamp(SCALE - sum(abs(i - j) for i, j in zip(x, y)) // max(1, len(x)))

    def _shared_work(self):
        if self.tick % 24 not in {10, 14}:
            return
        people = sorted(self.persons)
        for i, uid in enumerate(people):
            p, pr = self.persons[uid], self.profile(uid)
            if p["age_years"] < 18 or not p["alive"] or not self._is_workday(uid) or p["position"] != pr["work"]["place"] or not pr["work"]["start"] <= self.tick % 24 < pr["work"]["end"] or uid in self.social["investigations"]:
                continue
            for target in people[i + 1:]:
                q, qr = self.persons[target], self.profile(target)
                if q["age_years"] < 18 or not q["alive"] or q["position"] != p["position"] or not self._is_workday(target) or q["position"] != qr["work"]["place"] or not qr["work"]["start"] <= self.tick % 24 < qr["work"]["end"] or target in self.social["investigations"]:
                    continue
                compatibility = self._compatibility(uid, target)
                # The encounter has an experienced content: a jointly
                # performed task. Its quality follows capacities and skill,
                # instead of every hour of proximity being equally positive.
                capacities = {u: self.effective_capacity(u) for u in (uid, target)}
                skills = {u: self.effective_skill(u, "craft") for u in (uid, target)}
                quality = (min(capacities.values()) + min(skills.values())) // 2
                experienced_match = compatibility * (SCALE + quality) // (2 * SCALE)
                before = {}
                for a, b in ((uid, target), (target, uid)):
                    rel = self.persons[a]["relations"][b]
                    before[a] = {k: rel[k] for k in ("familiarity", "attraction", "attachment")}
                    rel["familiarity"] = clamp(rel["familiarity"] + self.social_parameters["familiarity_gain"] * (SCALE - rel["familiarity"]) // SCALE)
                    attraction_target = experienced_match * self._values(a)["romantic_openness"] // SCALE
                    rel["attraction"] = clamp(rel["attraction"] + self.social_parameters["attraction_gain"] * (attraction_target - rel["attraction"]) // SCALE)
                    rel["attachment"] = clamp(rel["attachment"] + experienced_match * 12 // SCALE)
                    rel["contact_hours"] += 1
                    rel["last_contact"] = self.tick
                ev = self._social_emit("shared_task", uid, target, f"{self._name(uid)} et {self._name(target)} travaillent ensemble à {p['position']}.",
                    self._present(p["position"]), [_parent("co_presence", {uid: p["position"], target: q["position"]}), _parent("shared_activity_preferences", compatibility),
                        _parent("cooperative_task_capacity_and_skill", {"capacities": capacities, "skills": skills})],
                    facts={"place": p["position"], "task_quality": quality})
                for a, b in ((uid, target), (target, uid)):
                    rel = self.persons[a]["relations"][b]
                    old = before[a]
                    self.social["last_shared"][a + "|" + b] = ev["id"]
                    if old["attraction"] < self.social_parameters["interest_threshold"] <= rel["attraction"]:
                        self._social_emit("interest", a, b, f"{self._name(a)} souhaite mieux connaître {self._name(b)}.", [a],
                            [_parent("relationship_before", old), _parent("experienced_compatibility", experienced_match)],
                            facts={"attraction": rel["attraction"], "familiarity": rel["familiarity"]}, causal_event_ids=[ev["id"]])

    def _meeting_score(self, uid, target):
        rel, pr = self.persons[uid]["relations"][target], self.profile(uid)
        values = self._values(uid)
        terms = {"attraction": rel["attraction"] * values["affiliation"] // SCALE,
                 "familiarity": rel["familiarity"] // 3,
                 "lost_wage": -max(0, pr["work"]["end"] - max(pr["work"]["start"], self.social_parameters["early_leave_hour"])) * pr["hourly_wage"] * self.social_parameters["work_value_per_token"] if self._is_workday(uid) else 0,
                 "commitment": -values["commitment"] // 2 if pr.get("spouse") and not pr["separated"] else 0,
                 "parental_time": -values["parental_care"] // 5 if pr["children"] else 0,
                 "fatigue": -self.persons[uid]["body"]["fatigue"] // 5}
        due_commitments = [c for c in self.contracts.values() if c["kind"] == "repair_evening" and c["target"] == uid and c["status"] == "accepted" and c["due"] // 24 == self.tick // 24]
        terms["promised_family_time"] = -sum(c["strength"] * values["commitment"] // SCALE for c in due_commitments)
        return sum(terms.values()), terms

    def _plan_meetings(self):
        if self.tick % 24 != 14:
            return
        busy = {a for meeting in self.social["appointments"] if meeting["status"] == "planned" and meeting["end"] > self.tick for a in meeting["actors"]}
        candidates = []
        for uid, p in sorted(self.persons.items()):
            if not p["alive"] or p["age_years"] < 18 or uid in busy or self.social["post_conflict"].get(uid, 0) > self.tick:
                continue
            for target in sorted(p["relations"]):
                if target <= uid or target in busy or self.persons[target]["age_years"] < 18 or not self.persons[target]["alive"]:
                    continue
                rel, back = p["relations"][target], self.persons[target]["relations"][uid]
                if self.profile(uid).get("spouse") == target or not rel["consent"] or not back["consent"]:
                    continue
                if p["position"] == "transit" or p["position"] != self.persons[target]["position"]:
                    continue
                if min(rel["attraction"], back["attraction"]) < self.social_parameters["interest_threshold"]:
                    continue
                a, at = self._meeting_score(uid, target)
                b, bt = self._meeting_score(target, uid)
                if min(a, b) > self.social_parameters["appointment_min_score"]:
                    candidates.append((min(a, b), uid, target, a, b, at, bt))
        for _, uid, target, a, b, at, bt in sorted(candidates, reverse=True):
            if uid in busy or target in busy:
                continue
            self.social["serial"] += 1
            mid = "appointment-" + str(self.social["serial"])
            start = self.tick // 24 * 24 + self.social_parameters["meeting_hour"]
            m = {"id": mid, "actors": [uid, target], "place": self.social_parameters["date_place"],
                 "start": start, "end": start + self.social_parameters["meeting_duration"], "status": "planned", "cause_ids": []}
            for actor, other, score, terms in ((uid, target, a, at), (target, uid, b, bt)):
                cause = self.social["last_shared"].get(actor + "|" + other)
                ev = self._social_emit("meeting_choice", actor, other, f"{self._name(actor)} choisit de rencontrer {self._name(other)} après avoir comparé ses engagements.", [actor],
                    [_parent("relationship", self.persons[actor]["relations"][other]), _parent("values_and_costs", terms)],
                    facts={"decision": {"chosen": "meet", "alternatives": [{"action": "meet", "target": other, "score": score, "terms": terms},
                        {"action": "keep_routine", "score": self.social_parameters["appointment_min_score"], "terms": {"schedule_continuity": self.social_parameters["appointment_min_score"]}}]}},
                    causal_event_ids=[cause] if cause else [])
                m["cause_ids"].append(ev["id"])
            self.social["appointments"].append(m)
            busy.update([uid, target])
            self._social_emit("meeting_agreed", uid, target, f"{self._name(uid)} et {self._name(target)} conviennent d'un rendez-vous à {start % 24} h.",
                [uid, target], [_parent("first_acceptance", {"score": a, "consent": True}), _parent("second_acceptance", {"score": b, "consent": True})],
                facts={"appointment": mid, "place": m["place"], "start": start, "end": m["end"]}, causal_event_ids=m["cause_ids"])

    def _active_appointment(self, uid):
        return next((m for m in self.social["appointments"] if uid in m["actors"] and m["status"] == "planned" and self.tick <= m["end"]), None)

    def _resolve_meetings(self):
        for meeting in self.social["appointments"]:
            if meeting["status"] == "planned" and self.tick >= meeting["end"]:
                meeting["status"] = "completed"
            if meeting["status"] != "planned" or self.tick != meeting["start"]:
                continue
            a, b = meeting["actors"]
            pa, pb = self.persons[a], self.persons[b]
            mutual = pa["relations"][b]["consent"] and pb["relations"][a]["consent"]
            present = pa["alive"] and pb["alive"] and pa["position"] == pb["position"] == meeting["place"]
            if not present or not mutual:
                meeting["status"] = "failed"
                self._social_emit("meeting_failed", a, b, "Le rendez-vous n'a pas lieu : disponibilité ou accord absent.", [a, b],
                    [_parent("co_presence", {a: pa["position"], b: pb["position"]}), _parent("mutual_consent", mutual)], facts={"appointment": meeting["id"]})
                continue
            choices = {}
            for actor, other in ((a, b), (b, a)):
                rel = self.persons[actor]["relations"][other]
                values = self._values(actor)
                terms = {"attraction": rel["attraction"], "attachment": rel["attachment"] // 2,
                         "exclusivity_cost": -values["commitment"] // 2 if self.profile(actor).get("spouse") and not self.profile(actor)["separated"] else 0}
                choices[actor] = {"score": sum(terms.values()), "terms": terms}
            intimate = all(c["score"] >= self.social_parameters["intimacy_threshold"] for c in choices.values())
            participants = [a, b]
            event = self._social_emit("private_meeting", a, b, f"{self._name(a)} et {self._name(b)} passent un moment ensemble.", participants,
                [_parent("present_appointment", meeting), _parent("reciprocal_choices", choices)], facts={"appointment": meeting["id"], "intimate": intimate}, causal_event_ids=meeting["cause_ids"])
            if intimate:
                for actor, other in ((a, b), (b, a)):
                    rel = self.persons[actor]["relations"][other]
                    rel["romance"] = True
                    rel["intimacy"] = clamp(rel["intimacy"] + 150)
                    rel["attachment"] = clamp(rel["attachment"] + 70)
                for witness in self._present(meeting["place"], exclude=participants):
                    plan = self.social["investigations"].get(witness, {})
                    subject = plan.get("target") if plan.get("target") in participants else a
                    other = b if subject == a else a
                    self._observe(witness, subject, "intimate_contact_seen", {"with": other, "place": meeting["place"]}, witness, event["id"],
                                  f"{self._name(witness)} voit un geste intime entre {self._name(subject)} et {self._name(other)}.")
                for actor in participants:
                    spouse = self.profile(actor).get("spouse")
                    if spouse and not self.profile(actor)["separated"]:
                        self._household_choice(actor, spouse, event["id"])

    def _household_choice(self, uid, spouse, cause):
        pr, values = self.profile(uid), self._values(uid)
        rel = self.persons[uid]["relations"][spouse]
        sponsors = [s for s in self._sponsors(uid) if s != uid]
        accessible_reserve = sum(self.accounts[s] for s in sponsors)
        support = sum(r["amount"] for r in self.social["support_payments"] if r["beneficiary"] == uid and r["payer"] != uid and self.tick - r["tick"] <= 7 * 24)
        partner_income = min(SCALE, accessible_reserve // 30 + support // 7)
        exit_need = max(0, self.social_parameters["housing_exit_cost"] - self.accounts[uid])
        terms = {"material_security": partner_income * values["home_comfort"] // SCALE,
                 "attachment": rel["attachment"] * values["commitment"] // SCALE,
                 "children": len(pr["children"]) * values["parental_care"] // 3,
                 "exit_cost": exit_need // 5,
                 "dishonesty_cost": -values["honesty"]}
        conceal = sum(terms.values())
        disclose = values["honesty"] * 2 - partner_income // 2
        leave = values["independence"] - exit_need // 2 - len(pr["children"]) * values["parental_care"] // 2
        choices = [{"action": "conceal", "score": conceal, "terms": terms},
                   {"action": "disclose", "score": disclose, "terms": {"honesty": values["honesty"] * 2, "material_risk": -partner_income // 2}},
                   {"action": "leave", "score": leave, "terms": {"independence": values["independence"], "housing_and_care": leave - values["independence"]}}]
        chosen = max(choices, key=lambda o: (o["score"], o["action"]))
        ev = self._social_emit("household_choice", uid, spouse, f"{self._name(uid)} choisit {chosen['action']} en tenant compte du foyer et de ses autres liens.", [uid],
            [_parent("household_resources", {"own": self.accounts[uid], "authorised_sponsors": sponsors, "accessible_reserve": accessible_reserve, "recent_support": support}), _parent("attachments_values_exit", terms)],
            facts={"decision": {"chosen": chosen["action"], "alternatives": choices}}, causal_event_ids=[cause])
        pr["conceal"] = chosen["action"] == "conceal"
        if chosen["action"] == "disclose":
            self._confess(uid, spouse, [_parent("decision", chosen), _parent("spouse_channel", spouse)], [ev["id"]])
        elif chosen["action"] == "leave":
            self._separate(uid, spouse, [ev["id"]])

    def _confess(self, uid, target, causes, event_ids=None):
        partners = [u for u, r in self.persons[uid]["relations"].items() if r.get("romance") and u != self.profile(uid).get("spouse")]
        if not partners:
            self._social_emit("disclosure_empty", uid, target, "Aucune relation intime extérieure à déclarer.", [uid], causes)
            return
        event = self._social_emit("confession_sent", uid, target, f"{self._name(uid)} décide d'avouer une liaison à {self._name(target)}.", [uid], causes,
                                  facts={"with": partners}, causal_event_ids=event_ids)
        self.social["messages"].append({"due": self.tick + self.social_parameters["message_hours"], "kind": "confession", "sender": uid, "receiver": target,
                                        "subject": uid, "value": {"with": partners}, "source_event": event["id"]})

    def _separate(self, uid, spouse, causes):
        offer = next((o for o in self.social["housing_offers"].values() if o["vacancies"] > 0 and self.accounts[uid] >= o["entry_cost"]), None)
        if offer is None:
            self._social_emit("housing_unavailable", uid, spouse, f"{self._name(uid)} ne peut pas encore financer un logement disponible.", [uid],
                [_parent("housing_offers", self.social["housing_offers"]), _parent("own_money", self.accounts[uid])], causal_event_ids=causes)
            return False
        home = "separate_home:" + uid
        self.environment["locations"].setdefault(home, {"capacity": len(self.persons), "noise": 100, "light": 700, "temperature_mc": 20000})
        cost = self._payment(uid, "institution", offer["entry_cost"])
        offer["vacancies"] -= 1
        old_home = self.persons[uid]["home"]
        self.persons[uid]["home"] = home
        self.profile(uid)["home"] = home
        self.profile(uid)["separated"] = self.profile(spouse)["separated"] = True
        ev = self._social_emit("separation", uid, spouse, f"{self._name(uid)} organise un logement séparé ; la garde et les budgets changent.", [uid, spouse],
            [_parent("prior_home", old_home), _parent("housing_payment", cost)], facts={"cost": cost, "new_home": home}, causal_event_ids=causes)
        for child in self.profile(uid)["children"]:
            if self.persons[child]["position"] in {old_home, self.persons[spouse]["position"]}:
                self._observe(child, uid, "parent_moves_home", {"new_home": home}, spouse, ev["id"], f"{self._name(child)} apprend que {self._name(uid)} habitera ailleurs.")
                self.persons[child]["mind"]["stress"] = clamp(self.persons[child]["mind"]["stress"] + 120)
        return True

    def _investigation_options(self, uid, target):
        values = self._values(uid)
        beliefs = self.persons[uid]["mind"]["beliefs"]
        doubt = beliefs.get("inconsistency:" + target, 0)
        evidence = beliefs.get("infidelity:" + target, 0)
        lead = self._latest_evidence(uid, target, "departure_time_report")
        lost_wage = self.profile(uid)["hourly_wage"] * self.social_parameters["work_value_per_token"]
        care_cost = len(self.profile(uid)["children"]) * values["parental_care"] // 8
        previous_ask = self.social["last_ask"].get(uid + "|" + target, -1000)
        options = [
            {"action": "routine", "score": 120 + care_cost // 2, "terms": {"routine": 120, "family_time": care_cost // 2}},
            {"action": "ask", "score": doubt * 2 - (500 if self.tick - previous_ask < 48 else 0), "terms": {"uncertainty": doubt * 2, "recent_question": -(500 if self.tick - previous_ask < 48 else 0)}},
            {"action": "check_exit", "score": doubt * 3 * values["curiosity"] // SCALE - lost_wage - (900 if lead else 0), "terms": {"information": doubt * 3 * values["curiosity"] // SCALE, "lost_wage": -lost_wage, "already_known": -900 if lead else 0}},
            {"action": "follow", "score": (doubt * 3 if lead else -2000) - values["privacy"] - lost_wage - care_cost, "terms": {"lead": doubt * 3 if lead else -2000, "privacy": -values["privacy"], "work": -lost_wage, "care": -care_cost}},
            {"action": "confront", "score": evidence * 3 + doubt * values["directness"] // SCALE - (SCALE - evidence) * (SCALE - values["directness"]) // SCALE,
             "terms": {"direct_evidence": evidence * 3, "directness": doubt * values["directness"] // SCALE, "false_accusation": -(SCALE - evidence) * (SCALE - values["directness"]) // SCALE}},
        ]
        return options

    def _plan_investigations(self):
        if self.tick % 24 != 6:
            return
        for uid, pr in sorted(self.social["profiles"].items()):
            target = pr.get("spouse")
            if not target or pr["separated"] or not self.persons[uid]["alive"] or uid in self.social["plans"]:
                continue
            if self.tick - self.social["last_confront"].get(uid + "|" + target, -1000) < 72:
                continue
            last_confront = self.social["last_confront"].get(uid + "|" + target, -1)
            if last_confront >= 0 and not any(o["subject"] == target and o["tick"] > last_confront and o["proposition"] in {"late_return", "intimate_contact_seen", "departure_time_report"} for o in self.social["knowledge"][uid]):
                continue
            options = self._investigation_options(uid, target)
            choice = max(options, key=lambda o: (o["score"], o["action"]))
            if choice["action"] == "routine":
                continue
            evidence = self._latest_evidence(uid, target)
            ev = self._social_emit("investigation_choice", uid, target, f"{self._name(uid)} choisit {choice['action']} à partir de ses observations.", [uid],
                [_parent(f"persons.{uid}.beliefs", deepcopy(self.persons[uid]["mind"]["beliefs"])), _parent(f"persons.{uid}.values_from_catalogue", self._values(uid))],
                facts={"decision": {"chosen": choice["action"], "alternatives": options}}, causal_event_ids=[evidence["id"]] if evidence else [])
            self.social["plans"][uid] = {"kind": choice["action"], "target": target, "requested": self.tick, "cause": ev["id"]}

    def _ask(self, uid, target, cause=None):
        # A question takes one hour to reach its addressee; the answer takes a
        # further hour. Content is chosen by the speaker, not by the hearer.
        ev = self._social_emit("question_sent", uid, target, f"{self._name(uid)} demande à {self._name(target)} d'expliquer ses horaires.", [uid],
            [_parent("observed_inconsistency", self.persons[uid]["mind"]["beliefs"].get("inconsistency:" + target, 0)), _parent("chosen_question", target)],
            causal_event_ids=[cause] if cause else [])
        self.social["messages"].append({"due": self.tick + self.social_parameters["message_hours"], "kind": "question", "sender": uid, "receiver": target,
                                        "subject": target, "source_event": ev["id"]})
        self.social["last_ask"][uid + "|" + target] = self.tick

    def _messages(self):
        due = [m for m in self.social["messages"] if m["due"] <= self.tick]
        self.social["messages"] = [m for m in self.social["messages"] if m["due"] > self.tick]
        for msg in due:
            sender, receiver, subject = msg["sender"], msg["receiver"], msg["subject"]
            if not self.persons[receiver]["alive"]:
                continue
            if msg["kind"] == "question":
                pr = self.profile(receiver)
                intimate = any(r.get("romance") for t, r in self.persons[receiver]["relations"].items() if t != pr.get("spouse"))
                lying = bool(intimate and pr.get("conceal", False))
                if intimate and not lying:
                    self._confess(receiver, sender, [_parent("received_question", msg), _parent("honesty_choice", self._values(receiver)["honesty"])])
                    continue
                hour = pr["work"]["end"] + (1 if lying else 0)
                claim = {"work_end": hour, "explanation": "overtime" if lying else "ordinary_schedule"}
                self.social["last_statement"][receiver] = {**claim, "tick": self.tick}
                ev = self._social_emit("statement_sent", receiver, sender, f"{self._name(receiver)} déclare terminer le travail à {hour} h.", [receiver],
                    [_parent("speaker_intention", {"conceal": pr.get("conceal", False)}), _parent("received_question", msg)],
                    facts={"claim": claim, "lie": lying}, causal_event_ids=[msg["source_event"]])
                self.social["messages"].append({"due": self.tick + self.social_parameters["message_hours"], "kind": "statement", "sender": receiver, "receiver": sender,
                                               "subject": receiver, "value": claim, "source_event": ev["id"]})
            elif msg["kind"] == "statement":
                self._observe(receiver, subject, "declared_schedule", msg["value"], sender, msg["source_event"],
                              f"{self._name(sender)} dit à {self._name(receiver)} terminer le travail à {msg['value']['work_end']} h.", self.persons[receiver]["relations"][sender]["trust"])
            elif msg["kind"] == "testimony":
                self._observe(receiver, subject, "departure_time_report", msg["value"], sender, msg["source_event"],
                              f"{self._name(sender)} rapporte avoir vu {self._name(subject)} partir à {msg['value']['hour']} h.", self.social_parameters["gossip_reliability"])
            elif msg["kind"] == "confession":
                self._observe(receiver, subject, "confession_received", msg["value"], sender, msg["source_event"],
                              f"{self._name(sender)} avoue une liaison à {self._name(receiver)}.")
            elif msg["kind"] == "repair_offer":
                contract = self.contracts[msg["contract"]]
                rel = self.persons[receiver]["relations"][sender]
                values = self._values(receiver)
                home_value = rel["attachment"] * values["commitment"] // SCALE + len(self.profile(receiver)["children"]) * values["parental_care"] // 2
                other_scores = [self._meeting_score(receiver, u)[0] for u, r in self.persons[receiver]["relations"].items() if r.get("romance") and u != sender]
                opportunity = max(other_scores, default=0)
                accepted = home_value >= opportunity
                contract["status"] = "accepted" if accepted else "refused"
                event = self._social_emit("repair_offer_answer", receiver, sender, f"{self._name(receiver)} {'accepte' if accepted else 'refuse'} de réserver une soirée familiale.", [receiver],
                    [_parent("family_value", home_value), _parent("other_opportunity", opportunity)], facts={"accepted": accepted, "due": contract["due"]}, causal_event_ids=[msg["source_event"]])
                self.social["messages"].append({"due": self.tick + self.social_parameters["message_hours"], "kind": "repair_answer", "sender": receiver, "receiver": sender,
                                               "subject": receiver, "value": {"accepted": accepted, "due": contract["due"]}, "source_event": event["id"]})
            elif msg["kind"] == "repair_answer":
                self._observe(receiver, subject, "repair_answer", msg["value"], sender, msg["source_event"],
                              f"{self._name(sender)} répond à la proposition de soirée familiale.")

    def _check_exit(self, uid, target):
        plan = self.social["investigations"].get(uid)
        if not plan or self.persons[uid]["position"] != plan["workplace"] or plan.get("checked"):
            return
        hour = self.tick % 24
        if hour < plan["expected_hour"]:
            return
        plan["checked"] = True
        visible = self.persons[target]["position"] == plan["workplace"]
        ev = self._social_emit("exit_checked", uid, target, f"{self._name(uid)} attend à la sortie ; {'voit la personne attendue' if visible else 'ne la voit pas'}.", [uid],
            [_parent("expected_departure_hour", plan["expected_hour"]), _parent("visible_presence", visible)], facts={"expected_hour": plan["expected_hour"], "seen": visible})
        if not visible:
            witnesses = self._present(plan["workplace"], exclude=[uid, target])
            found = False
            for witness in witnesses:
                records = [r for r in self.social["witness_departures"].get(witness, []) if r["subject"] == target and r["tick"] // 24 == self.tick // 24 and r["place"] == plan["workplace"]]
                if records:
                    record = records[-1]
                    statement = self._social_emit("testimony_sent", witness, uid, f"{self._name(witness)} répond sur un départ qu'il a observé.", [witness],
                        [_parent("witness_memory", record), _parent("present_questioner", uid)], facts={"subject": target, "hour": record["hour"]}, causal_event_ids=[record["source_event"], ev["id"]])
                    self.social["messages"].append({"due": self.tick + self.social_parameters["message_hours"], "kind": "testimony", "sender": witness, "receiver": uid,
                        "subject": target, "value": {"hour": record["hour"], "day": record["tick"] // 24, "place": record["place"]}, "source_event": statement["id"]})
                    found = True
                    break
            if not found:
                self._social_emit("no_witness", uid, target, "Aucun témoin présent ne peut donner une heure de départ observée.", [uid],
                    [_parent("present_witnesses", witnesses), _parent("searched_departure", {"subject": target, "day": self.tick // 24})], causal_event_ids=[ev["id"]])

    def _confront(self, uid, target, cause=None):
        if not self.persons[uid]["alive"] or not self.persons[target]["alive"] or self.persons[uid]["position"] == "transit" or self.persons[uid]["position"] != self.persons[target]["position"]:
            return False
        beliefs = self.persons[uid]["mind"]["beliefs"]
        evidence = beliefs.get("infidelity:" + target, 0)
        doubt = beliefs.get("inconsistency:" + target, 0)
        ev = self._social_emit("confrontation", uid, target, f"{self._name(uid)} confronte {self._name(target)} à {'ce qu’il a observé' if evidence else 'ses doutes'}.",
            self._present(self.persons[uid]["position"]), [_parent("accuser_evidence_belief", evidence), _parent("accuser_inconsistency_belief", doubt)],
            facts={"evidence_strength": evidence, "doubt": doubt, "accusation_is_not_truth": True}, causal_event_ids=[cause] if cause else [])
        self.social["last_confront"][uid + "|" + target] = self.tick
        before = self.persons[uid]["relations"][target]["trust"]
        if evidence:
            self.persons[uid]["relations"][target]["trust"] = clamp(before - self.social_parameters["discovery_trust_loss"])
            self.persons[uid]["mind"]["anger"] = clamp(self.persons[uid]["mind"]["anger"] + 250)
            pr = self.profile(uid)
            values = self._values(uid)
            terms = {"family_commitment": values["commitment"], "children": len(pr["children"]) * values["parental_care"] // 2,
                     "attachment": self.persons[uid]["relations"][target]["attachment"], "injury": -evidence}
            negotiate = sum(terms.values())
            leave = values["independence"] + evidence - values["commitment"] // 2
            choice = "negotiate" if negotiate >= leave else "separate"
            outcome = self._social_emit("household_response", uid, target, f"{self._name(uid)} choisit {'une négociation' if choice == 'negotiate' else 'la séparation'}.", [uid, target],
                [_parent("remaining_attachment_and_care", terms), _parent("exit_option_value", leave)],
                facts={"decision": {"chosen": choice, "alternatives": [{"action": "negotiate", "score": negotiate, "terms": terms}, {"action": "separate", "score": leave, "terms": {"exit_value": leave}}]}}, causal_event_ids=[ev["id"]])
            if choice == "separate":
                self._separate(uid, target, [outcome["id"]])
            else:
                self._contract_seq += 1
                cid = f"repair-{self._contract_seq:08d}"
                due = (self.tick // 24 + 1) * 24 + 19
                self.contracts[cid] = {"uid": cid, "kind": "repair_evening", "actor": uid, "target": target,
                    "status": "offered", "due": due, "strength": values["commitment"], "home": self.persons[uid]["home"]}
                self.social["messages"].append({"due": self.tick + self.social_parameters["message_hours"], "kind": "repair_offer", "sender": uid, "receiver": target,
                    "subject": target, "contract": cid, "source_event": outcome["id"]})
        else:
            # Suspicion may be wrong. It costs trust but creates no adultery
            # fact and never upgrades the accuser's belief to proof.
            self.persons[target]["relations"][uid]["trust"] = clamp(self.persons[target]["relations"][uid]["trust"] - 60)
            self._ask(uid, target, ev["id"])
        for child in self._present(self.persons[uid]["position"], exclude=[uid, target]):
            if self.persons[child]["age_years"] < 18:
                self.persons[child]["mind"]["stress"] = clamp(self.persons[child]["mind"]["stress"] + 120)
                self._observe(child, uid, "argument_heard", {"with": target}, child, ev["id"], f"{self._name(child)} entend une dispute entre adultes.")
        return True

    def _routines(self):
        hour = self.tick % 24
        for uid in sorted(self.persons):
            p, pr = self.persons[uid], self.profile(uid)
            if not p["alive"] or uid in self.social["journeys"]:
                continue
            p["activity"]["current"] = "rest" if hour >= 22 or hour < 6 else "wait"
            requests = self.social["external_moves"].get(uid, [])
            if requests:
                request = requests.pop(0)
                self._travel(uid, request["destination"], "player_movement", causal_event_ids=[], duration=request.get("delay"))
                continue
            plan = self.social["plans"].get(uid)
            if plan:
                target = plan["target"]
                if plan["kind"] == "ask":
                    self._ask(uid, target, plan.get("cause"))
                    del self.social["plans"][uid]
                elif plan["kind"] == "confront":
                    if self._confront(uid, target, plan.get("cause")):
                        del self.social["plans"][uid]
                        self.social["investigations"].pop(uid, None)
                    elif hour >= 18:
                        self._travel(uid, p["home"], "home")
                        continue
                elif plan["kind"] in {"check_exit", "follow"} and self._known_workday(uid, target):
                    known = self._latest_evidence(uid, target, "departure_time_report")
                    routine = self.social["known_routines"][uid][target]
                    expected = known["value"]["hour"] if plan["kind"] == "follow" and known else routine["end"]
                    if expected - self.social_parameters["travel_hours"] <= hour <= expected:
                        self.social["investigations"][uid] = {"kind": plan["kind"], "target": target,
                            "workplace": routine["place"], "expected_hour": expected, "day": self.tick // 24}
                        self._travel(uid, routine["place"], "investigate", target, [plan["cause"]] if plan.get("cause") else [])
                        del self.social["plans"][uid]
                        continue
            inv = self.social["investigations"].get(uid)
            if inv:
                if inv["kind"] == "check_exit":
                    self._check_exit(uid, inv["target"])
                if hour >= max(20, inv["expected_hour"] + 3):
                    self.social["investigations"].pop(uid, None)
                    self._travel(uid, p["home"], "home")
                continue
            meeting = self._active_appointment(uid)
            if meeting and hour >= self.social_parameters["early_leave_hour"] and self.tick < meeting["end"]:
                self._travel(uid, meeting["place"], "meeting", next(a for a in meeting["actors"] if a != uid), meeting["cause_ids"])
                if p["position"] == meeting["place"]:
                    p["activity"]["current"] = "socialize"
                continue
            work = pr["work"]
            window = self.work_window(uid, self.tick // 24)
            if window is not None and window[0] <= self.tick < window[1]:
                if p["body"]["integrity"] < self.social_parameters["illness_incapacitation"]:
                    p["activity"]["current"] = "rest"
                    continue
                self._travel(uid, work["place"], "school" if p["age_years"] < 18 else "work")
                if p["position"] == work["place"]:
                    p["activity"]["current"] = "learn" if p["age_years"] < 18 else "work"
                continue
            if hour >= work["end"] or not self._is_workday(uid):
                self._travel(uid, p["home"], "home")
            if p["position"] == p["home"] and hour >= 22:
                p["activity"]["current"] = "rest"

    def _attendance(self):
        hour = self.tick % 24
        for uid, p in self.persons.items():
            pr, work = self.profile(uid), self.profile(uid)["work"]
            if not p["alive"] or not self._is_workday(uid) or not work["start"] <= hour < work["end"]:
                continue
            if p["position"] == work["place"] and p["activity"]["current"] in {"work", "learn"} and uid not in self.social["investigations"]:
                self.social["attendance_hours"][uid] += 1
                self._payment("institution", uid, pr["hourly_wage"])
                if p["age_years"] >= 18:
                    self.environment["service_stock"] += self.effective_skill(uid, "craft")
                    gain = self.parameters["learning"]["practice_gain"] * p["traits"]["learning"] * (SCALE - p["mind"]["skill"]) // (SCALE * SCALE)
                    p["mind"]["skill"] = clamp(p["mind"]["skill"] + gain)
            else:
                self.social["missed_work_hours"][uid] += 1

    def _household_observation(self):
        hour = self.tick % 24
        for uid, pr in sorted(self.social["profiles"].items()):
            target = pr.get("spouse")
            if not target or pr["separated"] or not self.persons[uid]["alive"]:
                continue
            p, tp = self.persons[uid], self.persons[target]
            target_expected = self.social["known_routines"][uid][target]["end"] + self.social_parameters["travel_hours"]
            key = uid + "|" + target + "|" + str(self.tick // 24)
            if hour == target_expected and self._known_workday(uid, target) and p["position"] == p["home"] and tp["position"] != p["home"] and key not in self.social["absence_checks"]:
                self.social["absence_checks"][key] = True
                source = self._social_emit("expected_return_missing", uid, target, f"{self._name(uid)} constate l'absence de {self._name(target)} à l'heure habituelle.", [uid],
                    [_parent("habitual_return_hour", target_expected), _parent("home_occupants", self._present(p["home"]))], facts={"hour": hour})
                self._observe(uid, target, "late_return", {"expected_hour": target_expected}, uid, source["id"], f"{self._name(target)} n'est pas rentré à l'heure habituelle ; la raison reste inconnue.")

    def _children(self):
        hour = self.tick % 24
        if not 18 <= hour <= 21:
            return
        for uid, pr in sorted(self.social["profiles"].items()):
            if self.persons[uid]["age_years"] >= 18 or not self.persons[uid]["alive"]:
                continue
            p = self.persons[uid]
            if p["position"] != p["home"]:
                continue
            present_parents = [a for a in pr["parents"] if self.persons[a]["alive"] and self.persons[a]["position"] == p["home"]]
            covered = bool(present_parents) or self.social["childcare_until"].get(p["home"], -1) > self.tick
            before = self.social["care_deficit"][uid]
            self.social["care_deficit"][uid] = max(0, before - 1) if covered else before + 1
            if not covered:
                p["mind"]["stress"] = clamp(p["mind"]["stress"] + 35)
                self._social_emit("care_missing", uid, text=f"{self._name(uid)} attend un adulte au domicile.", observers=[uid],
                    causes=[_parent("care_window", hour), _parent("present_parents_or_reserved_care", {"parents": present_parents, "reserved_until": self.social["childcare_until"].get(p["home"], -1)})], facts={"care_deficit_hours": before + 1})
            else:
                for parent in present_parents:
                    self.persons[parent]["body"]["fatigue"] = clamp(self.persons[parent]["body"]["fatigue"] + 8)
                    p["relations"][parent]["attachment"] = clamp(p["relations"][parent]["attachment"] + 5)

    def _repair_commitments(self):
        for contract in self.contracts.values():
            if contract["kind"] != "repair_evening" or contract["status"] != "accepted" or contract["due"] != self.tick:
                continue
            actor, target = contract["actor"], contract["target"]
            if self.persons[actor]["position"] != contract["home"]:
                contract["status"] = "outcome_not_observed"
                continue
            kept = self.persons[target]["position"] == contract["home"]
            before = self.persons[actor]["relations"][target]["trust"]
            gain = self.social_parameters["repair_trust_gain"] if kept else -self.parameters["social"]["promise_loss"]
            self.persons[actor]["relations"][target]["trust"] = clamp(before + gain)
            contract["status"] = "kept" if kept else "broken"
            self._social_emit("repair_commitment_observed", actor, target, f"{self._name(actor)} constate que la soirée promise est {'tenue' if kept else 'manquée'}.", [actor] + ([target] if kept else []),
                [_parent("accepted_commitment", contract), _parent("observed_home_presence", self._present(contract["home"]))],
                facts={"kept": kept, "trust_before": before, "trust_after": self.persons[actor]["relations"][target]["trust"]})

    def step(self, actions=None):
        if actions:
            self.schedule_inputs(actions)
        due = [a for a in self.scheduled_inputs if a["tick"] == self.tick]
        if not actions:
            self._check_employment_contention(due)
        self._before_social_hour()
        for p in self.persons.values():
            self._reset_flows(p)
        self.scheduled_inputs = [a for a in self.scheduled_inputs if a["tick"] != self.tick]
        for a in sorted(due, key=lambda x: x["id"]):
            self.book.append(deepcopy(a))
            self._applied_ids.append(a["id"])
            last = self._book_hashes[-1] if self._book_hashes else ""
            self._book_hashes.append(hashlib.sha256(last.encode() + canonical_bytes(a)).hexdigest())
            self._apply_input(a)
        self._arrivals()
        self._process_pending()
        self._messages()
        self._dispatch_supply()
        self._plan_investigations()
        self._shared_work()
        self._plan_meetings()
        self._routines()
        self._resolve_meetings()
        self._attendance()
        self._meals()
        self._physiology()
        for uid, person in self.persons.items():
            if person["alive"] and person["activity"]["current"] == "rest" and person["position"] == person["home"]:
                self._finish_action(uid, "rest", None)
        self._household_observation()
        self._children()
        self._repair_commitments()
        self._after_social_hour()
        self.tick += 1
        self.assert_invariants()
        return self

    def _before_social_hour(self):
        """Extension phase after admission and before hourly mutations."""

    def _after_social_hour(self):
        """Extension phase; the historical six-person fixture is unchanged."""
        return None

    def snapshot(self):
        state = super().snapshot()
        state["social_config"] = deepcopy(self.social_config)
        state["social_parameters"] = deepcopy(self.social_parameters)
        return state

    def assert_invariants(self):
        super().assert_invariants()
        if "social_life" not in self.environment:
            return True
        for uid, journey in self.social["journeys"].items():
            if self.persons[uid]["position"] != "transit":
                raise AssertionError("A moving individual has two positions")
            if journey["due"] < self.tick:
                raise AssertionError("Unresolved social journey")
        for uid, p in self.persons.items():
            if p["age_years"] < 18 and any(r.get("romance") for r in p["relations"].values()):
                raise AssertionError("Romantic action with a child is outside this model")
        return True

    def observer_events(self, observer=None):
        """Author view is explicit. Character view omits hidden events/parents.

        An observation cites a private source only in the author trace; the
        character receives the witnessed proposition, never private motivation.
        """
        if observer is not None and observer not in self.persons:
            raise ValueError("Unknown observer")
        events = [e for e in self.events if e["type"].startswith("social_")]
        if observer is None:
            return deepcopy(events)
        visible = [e for e in events if observer in e["facts"].get("observers", [])]
        ids = {e["id"] for e in visible}
        output = []
        for e in visible:
            facts = deepcopy(e["facts"])
            facts["causal_event_ids"] = [i for i in facts.get("causal_event_ids", []) if i in ids]
            facts.pop("observers", None)
            if e["actor"] != observer:
                for private in ("decision", "trust_before", "trust_after", "evidence_strength", "doubt"):
                    facts.pop(private, None)
            row = {k: deepcopy(e[k]) for k in ("id", "tick", "type", "kind", "actor", "target")}
            row["facts"] = facts
            row["payload"] = deepcopy(facts)
            row["audience"] = [observer]
            output.append(row)
        return output

    def social_summary(self):
        romances = []
        for a, p in sorted(self.persons.items()):
            for b, rel in sorted(p["relations"].items()):
                if a < b and rel.get("romance") and self.profile(a).get("spouse") != b:
                    romances.append({"actors": [a, b], "intimacy": rel["intimacy"]})
        return {"tick": self.tick, "days": self.tick // 24, "alive": sum(p["alive"] for p in self.persons.values()),
                "romances": romances, "separated": [u for u in sorted(self.persons) if self.profile(u)["separated"]],
                "knowledge_counts": {u: len(k) for u, k in self.social["knowledge"].items()},
                "attendance_hours": deepcopy(self.social["attendance_hours"]), "missed_work_hours": deepcopy(self.social["missed_work_hours"]),
                "care_deficit_hours": deepcopy(self.social["care_deficit"]), "accounts": deepcopy(self.accounts),
                "event_counts": dict(sorted(Counter(e["type"] for e in self.events if e["type"].startswith("social_")).items())),
                "conservation": self.conservation_report(), "physical_mode": self.social_parameters["physical_mode"],
                "status": "APPROXIMATE_SOCIAL_GAME_FIXTURE"}


def create_social_world(seed="social-a", config=None, parameters=None):
    return SocialWorld(seed=seed, config=config, parameters=parameters)
