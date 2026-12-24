"""Procedural town adapter over the existing SocialWorld/GameWorld.

Prototype, not a population forecast. All residents, establishments and
objects are generated from t0 roots; there is no privileged protagonist and
no future plot or player action in the default input book.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path

from .game_core import GameWorld, COURSES, SCALE, canonical_bytes, clamp, _parent, weighted_course_score
from . import game_links
from .social_life import SocialWorld
from .town_rules import (CATALOG, LEISURE, PARAMETERS, TOPICS, assign_job, ascii_map,
                         draw, generate, point_at, route, travel_hours, utility)


class TownWorld(SocialWorld):
    VERSION = "town-social-economy-prototype-2"
    LEGACY_VERSION = "town-social-economy-prototype-1"

    def __init__(self, seed="town-a", population=166, parameters=None):
        root = generate(seed, population)
        params = {**PARAMETERS, **(parameters or {})}
        canonical_bytes(params)
        for k, v in PARAMETERS.items():
            if isinstance(v, int) and (type(params[k]) is not int or params[k] <= 0):
                raise ValueError("Invalid town parameter: " + k)
        super().__init__(seed, config={"persons": root["persons"], "initial_inputs": []},
                         parameters={"date_place": "park-0",
                                     "initial_pool_food_kj": population * 120 * params["food_target_kj"],
                                     "initial_pool_water_ml": population * 120 * params["water_target_ml"],
                                     "initial_treasury": params["initial_treasury"]})
        self.environment["town"] = {
            "parameters": params, "buildings": root["buildings"], "firms": root["firms"],
            "households": root["households"], "properties": root["properties"],
            "vacancies": root["vacancies"], "intentions": {}, "contacts": {},
            "recent": {}, "subscriptions": {}, "messages": [], "inboxes": {},
            "orders": [], "serial": 0, "observed_prices": {}, "daily_attendance": {},
            "care_requests": {}, "trade_counts": {}, "route_count": 0, "appointments": [],
            "status": "UNMEASURED_GAME_CONVENTIONS",
        }
        self.social["jobs"] = {}
        self.social["housing_offers"] = {}
        for bid, b in self.town["buildings"].items():
            self.environment["locations"][bid] = {
                "capacity": b["capacity"], "noise": 100, "light": 700, "temperature_mc": 20000}
        self.accounts["bank-reserve"] = params["initial_bank_reserve"]
        self.accounts["outside-buyer"] = params["initial_outside_reserve"]
        self.accounts["wholesaler"] = params["initial_firm_reserve"]
        for bid, firm in self.town["firms"].items():
            self.accounts[firm["account"]] = params["initial_firm_reserve"]
        for uid, p in self.persons.items():
            pr = self.profile(uid)
            p["social"]["job"] = pr["profession"]
            # The root was constructed before the first tick. Do not count
            # town placement and initial wealth as events of a life.
            ext = p["extension"]
            ext["last_position"] = p["position"]
            ext["route"] = {"nodes": [p["position"]], "departure_tick": None,
                            "arrival_tick": None, "reservations": []}
            ext["last_account"] = self.accounts[uid]
            self.objects["tool:"+uid]["location"] = p["home"]
            p["mind"]["skill"] = pr["education"]
            if pr["profession"] == "doctor":
                p["mind"]["knowledge"]["care"] = pr["education"]
            p["social"]["memberships"] = [p["home"], "village", pr["work"]["place"]]
            self.town["inboxes"][uid] = []
            self.town["recent"][uid] = {}
            self.town["contacts"][uid] = []
            self.town["observed_prices"][uid] = {}
            self.town["daily_attendance"][uid] = 0
            # Existing family relationships are t0 history; non-family starts
            # without a named desired person, invitation or secret.
            family = set(pr["children"] + pr["parents"] + ([pr["spouse"]] if pr.get("spouse") else []))
            for other in sorted(family):
                rel = p["relations"][other]
                rel["familiarity"] = SCALE
                rel["attachment"] = max(rel["attachment"], 650)
                rel["trust"] = max(rel["trust"], 600)
                self.town["contacts"][uid].append(other)
            # Known routines are not omniscient. Keep family/colleagues only.
            local = family | {v for v in self.persons if self.profile(v)["work"]["place"] == pr["work"]["place"]
                              and pr["work"]["active"] and self.profile(v)["work"]["active"]}
            self.social["known_routines"][uid] = {
                v: deepcopy(self.profile(v)["work"]) for v in sorted(local)}
        self._initial_assets()
        self._reindex()
        self._initial_totals = self._raw_totals()
        self.assert_invariants()

    @property
    def town(self):
        return self.environment["town"]

    @property
    def tp(self):
        return self.town["parameters"]

    def _raw_totals(self):
        totals = super()._raw_totals()
        # A food object has energy in one authority until it is consumed.
        totals["energy_kj"] += sum(o.get("energy_kj", 0) for o in self.objects.values()
                                    if o.get("active", True) and "town_type" in o)
        return totals

    def _asset(self, kind, owner, place, key):
        d = CATALOG[kind]
        oid = "asset:" + key
        if oid in self.objects:
            raise AssertionError("Asset identity collision")
        self.objects[oid] = {"uid": oid, "kind": kind, "town_type": kind, "owner": owner,
            "location": place, "active": True, "durability": d["durability"],
            "mass_g": d["mass_g"], "energy_kj": d.get("energy_kj", 0),
            "base_price": d["price"], "quality": 450 + draw(self.seed, oid, "quality", lo=0, hi=550),
            "topic": d["topic"], "affordances": list(d["affordances"]),
            "controlled": d.get("controlled", False), "use_count": 0}
        return oid

    def _initial_assets(self):
        for hid, h in self.town["households"].items():
            adult = h["parents"][0]
            m = h["means"]
            for kind, threshold in (("television", 280), ("board_game", 100), ("repair_kit", 350),
                                    ("ornament", 520), ("painting", 770), ("book", 150)):
                if m >= threshold:
                    self._asset(kind, adult, hid, hid + ":" + kind)
            if m >= 430:
                self.town["subscriptions"][hid] = {"payer": adult, "active_until": self.tp["subscription_period_hours"],
                                                    "renewals": 0}
            for uid in h["members"]:
                if self.persons[uid]["age_years"] >= 12 and draw(self.seed, uid, "phone") < 450 + m // 2:
                    self._asset("smartphone", uid, hid, uid + ":phone")
        for bid, f in self.town["firms"].items():
            if f["kind"] not in {"grocer", "retail"}:
                continue
            kinds = ("apple", "bread") if f["kind"] == "grocer" else tuple(k for k in CATALOG if k not in {"apple", "bread"})
            for kind in kinds:
                n = 30 if f["kind"] == "grocer" else 4
                for j in range(n):
                    self._asset(kind, f["account"], bid, f"{bid}:{kind}:{j}")
                for j in range(n * 2):
                    self._asset(kind, "wholesaler", "depot-0", f"warehouse:{bid}:{kind}:{j}")

    def _reindex(self):
        self._town_at = defaultdict(list)
        self._town_owned = defaultdict(list)
        for oid, o in sorted(self.objects.items()):
            if o.get("active") and "town_type" in o:
                self._town_at[o["location"]].append(oid)
                self._town_owned[o["owner"]].append(oid)

    def _owned(self, uid, place=None, affordance=None):
        if not hasattr(self, "_town_owned"):
            self._reindex()
        return [self.objects[i] for i in self._town_owned.get(uid, [])
                if self.objects[i]["active"] and self.objects[i]["owner"] == uid
                and (place is None or self.objects[i]["location"] == place)
                and (affordance is None or affordance in self.objects[i]["affordances"])]

    def _available(self, place, affordance=None):
        return [self.objects[i] for i in self._town_at.get(place, [])
                if self.objects[i]["active"] and self.objects[i]["location"] == place
                and (affordance is None or affordance in self.objects[i]["affordances"])]

    def _transfer_object(self, obj, owner, place):
        # Indices are disposable views; the object's owner/location are the
        # only authority. One object can never be copied by transfer.
        self._town_at[obj["location"]].remove(obj["uid"])
        self._town_owned[obj["owner"]].remove(obj["uid"])
        obj.update(owner=owner, location=place)
        self._town_at[place].append(obj["uid"])
        self._town_owned[owner].append(obj["uid"])

    def _event(self, kind, actor, target, facts, parents, observers=None, causes=None):
        return self._social_emit("town_" + kind, actor, target,
            text=f"{self.tick // 24 + 1}j {self.tick % 24:02d}h — {kind}",
            observers=observers if observers is not None else ([actor] if actor in self.persons else []),
            facts=facts, causes=[_parent(k, v) for k, v in parents],
            causal_event_ids=causes or [])

    def _known_workday(self, observer, subject):
        routine = self.social["known_routines"][observer].get(subject)
        return bool(routine and routine["active"] and self.tick // 24 % 7 in routine["weekdays"])

    def _known_person(self, uid, target):
        return target in self.town["contacts"][uid]

    def _preference(self, uid, topic):
        key = "interest_" + str(TOPICS.index(topic))
        return 2 * self.persons[uid]["extension"]["preferences"].get(key, 0)

    def _distance(self, a, b):
        if a == b:
            return 0
        places = self.town["buildings"]
        return len(route(places[a]["door"], places[b]["door"])) - 1

    def _travel(self, uid, destination, purpose, target=None, causal_event_ids=None, duration=None):
        p = self.persons[uid]
        origin = p["position"]
        places = self.town["buildings"]
        if origin == destination:
            return True
        if origin not in places or destination not in places:
            return False
        if self._modifiers(uid)["mobility"] <= 0:
            return False
        path = route(places[origin]["door"], places[destination]["door"])
        hours = travel_hours(path)
        # Player may choose a slower travel duration, not teleport.
        if duration is not None:
            hours = max(hours, duration)
        ok = super()._travel(uid, destination, purpose, target, causal_event_ids, hours)
        if ok and uid in self.social["journeys"]:
            j = self.social["journeys"][uid]
            j["path"], j["depart"] = path, self.tick
            self.town["route_count"] += 1
            self._event("route", uid, None, {"route": path, "depart": self.tick,
                "due": j["due"], "from": origin, "to": destination},
                [("departure", j["cause"]), ("street_path", path)], causes=[j["cause"]])
            # Portable personal objects follow the person, not their house.
            for o in list(self._owned(uid, origin)):
                if o["town_type"] in {"smartphone", "jacket"}:
                    self._transfer_object(o, uid, "transit")
        return ok

    def _arrivals(self):
        ready = [u for u,j in self.social["journeys"].items() if j["due"] <= self.tick]
        super()._arrivals()
        for uid in ready:
            if self.persons[uid]["alive"]:
                for o in list(self._owned(uid, "transit")):
                    self._transfer_object(o, uid, self.persons[uid]["position"])

    def positions(self):
        result = {}
        places = self.town["buildings"]
        for uid,p in self.persons.items():
            if not p["alive"]:
                continue
            j = self.social["journeys"].get(uid)
            if j and "path" in j:
                result[uid] = point_at(j["path"], j["depart"], j["due"], self.tick)
            elif p["position"] in places:
                b = places[p["position"]]
                result[uid] = [b["x"] + b["width"] // 2, b["y"] + b["height"] // 2]
        return result

    def _shop_price(self, bid, obj):
        f = self.town["firms"][bid]
        scarcity = max(0, 6 - len(self._available(bid))) * 25
        return max(1, obj["base_price"] * (f["markup"] + scarcity) // SCALE)

    def _pay_market(self, uid, target, cost, family=False):
        payers = self._sponsors(uid) if family else [uid]
        if sum(self.accounts[x] for x in payers) < cost:
            return False
        left = cost
        for x in payers:
            paid = self._payment(x, target, left)
            left -= paid
            if paid and x != uid:
                self.social["support_payments"].append({"tick": self.tick, "beneficiary": uid,
                                                       "payer": x, "amount": paid})
                m = self.social["material_support"][uid]
                m[x] = m.get(x, 0) + paid
            if left == 0:
                break
        return True

    def _dispatch_supply(self):
        # A daily staple order, separate from a visit to buy a particular
        # object. The store is a real account and the cargo travels. Bulk
        # inventory remains in the core's canonical resource pool.
        if self.tick % 24:
            return
        pool = self.environment["resource_pool"]
        shops = [(bid,f) for bid,f in self.town["firms"].items() if f["kind"] == "grocer"]
        for uid,p in sorted(self.persons.items()):
            if not p["alive"]:
                continue
            available = sum(self.accounts[x] for x in self._sponsors(uid))
            bid,f = min(shops, key=lambda x: (x[1]["markup"] + 3*self._distance(p["home"],x[0]),x[0]))
            cargo = {}
            for resource, target in (("food_kj", self.tp["food_target_kj"]), ("water_ml", self.tp["water_target_ml"])):
                already = sum(e["cargo"].get(resource, 0) for e in self.pending
                              if e["kind"] == "social_provision" and e["payload"]["actor"] == uid)
                # Price per thousand units, exact integer accounting.
                base = 7 if resource == "food_kj" else 2
                price = max(1, base * f["markup"] // SCALE)
                amount = min(max(0,target-p["inventory"][resource]-already), pool[resource], available*1000//price)
                cost = (amount * price + 999)//1000
                if amount and self._pay_market(uid, f["account"], cost, family=True):
                    pool[resource] -= amount
                    cargo[resource] = amount
                    available -= cost
                    f["daily_sales"] += cost
            if cargo:
                delay = travel_hours(route(self.town["buildings"][bid]["door"], self.town["buildings"][p["home"]]["door"]))
                self._schedule("social_provision", delay, {"actor": uid, "destination": p["home"],
                               "payments": {}, "supplier": bid}, cargo)
                self._event("staples_ordered", uid, None, {"supplier": bid,"cargo":cargo,"delay":delay},
                            [("inventory_before_order",p["inventory"]),("market_offer",f["markup"])])

    def _debt(self, creditor, debtor, amount, purpose):
        if amount <= 0:
            return
        self._contract_seq += 1
        cid = f"debt-{self._contract_seq:08d}"
        self.contracts[cid] = {"uid":cid,"kind":"debt","creditor":creditor,"debtor":debtor,
            "principal":amount,"credit":amount,"debit":-amount,"due":self.tick+self.tp["bank_repayment_period_hours"],
            "status":"open","purpose":purpose}
        return cid

    def _loan(self, uid, amount):
        # A bank lends its existing reserve; no monetary minting in this toy.
        bank = "bank-reserve"
        existing = sum(c["principal"] for c in self.contracts.values()
                       if c["kind"]=="debt" and c["debtor"]==uid and c["creditor"]==bank)
        expected = self.profile(uid)["hourly_wage"]*30
        limit = min(self.tp["bank_loan_limit"], expected*4)
        actual = min(amount, max(0, limit-existing), self.accounts[bank])
        if actual <= 0 or not self.profile(uid)["work"]["active"]:
            return 0
        before = self.accounts[bank]
        self._payment(bank,uid,actual)
        cid = self._debt(bank,uid,actual,"bank_loan")
        self._event("loan",uid,None,{"amount":actual,"contract":cid},
                    [("bank_reserve_before",before),("borrower_capacity",{"expected":expected,"existing":existing,"limit":limit})])
        return actual

    def _settle_debts(self):
        for c in list(self.contracts.values()):
            if c["kind"]!="debt" or c["status"]!="open" or c["due"]>self.tick:
                continue
            debtor, creditor = c["debtor"], c["creditor"]
            due = min(c["principal"], max(1,c["principal"]//4))
            before = self.accounts.get(debtor,0)
            paid = self._payment(debtor,creditor,due)
            c["principal"] -= paid
            c["credit"],c["debit"] = c["principal"],-c["principal"]
            c["due"] += self.tp["bank_repayment_period_hours"]
            c["status"] = "settled" if c["principal"]==0 else "open"
            self._event("debt_payment", debtor if debtor in self.persons else None,
                        creditor if creditor in self.persons else None,{"amount":paid,"remaining":c["principal"],"contract":c["uid"]},
                        [("amount_due",due),("debtor_liquidity",before)])

    def _rent(self):
        if self.tick == 0 or self.tick % self.tp["rent_period_hours"]:
            return
        for bid, prop in sorted(self.town["properties"].items()):
            tenants = [u for u in prop["tenants"] if self.persons[u]["alive"]]
            if not tenants:
                continue
            payer = next((u for u in tenants if self.persons[u]["age_years"]>=18),None)
            if payer is None:
                continue
            rent = self.town["buildings"][bid]["rent"]
            due = rent + prop["arrears"]
            adults=[u for u in tenants if self.persons[u]["age_years"]>=18]
            funds = sum(self.accounts[u] for u in adults)
            if (funds<due and self.profile(payer)["work"]["active"]
                and self._values(payer)["home_comfort"]>self.persons[payer]["traits"]["risk_aversion"]//2
                and self.profile(payer)["hourly_wage"]*30>=due-funds):
                self._loan(payer,due-funds)
            paid = 0
            for u in adults:
                paid += self._payment(u,prop["owner"],due-paid)
            prop["arrears"] = due-paid
            prop["missed_periods"] = prop["missed_periods"]+1 if prop["arrears"] else 0
            self._event("rent",payer,prop["owner"],{"property":bid,"paid":paid,"arrears":prop["arrears"]},
                        [("lease_due",due),("household_liquidity_before",funds)], observers=tenants+[prop["owner"]])
            if prop["missed_periods"] >= self.tp["rent_grace_periods"]:
                used=sum(p["alive"] and p["home"]=="shelter-0" for p in self.persons.values())
                capacity=self.town["buildings"]["shelter-0"]["capacity"]
                dest="shelter-0" if used+len(tenants)<=capacity else "park-0"
                self._relocate(tenants,dest,"rent_default",bid)
                prop["tenants"],prop["residents"] = [],[]
                prop["arrears"],prop["missed_periods"] = 0,0
                if due > paid:
                    self._debt(prop["owner"],payer,due-paid,"rent_arrears")

    def _relocate(self, people, dest, reason, old):
        for uid in people:
            self.persons[uid]["home"] = dest
            self.profile(uid)["home"] = dest
            self.town["intentions"].pop(uid,None)
            for o in list(self._owned(uid,old)):
                self._transfer_object(o,uid,"transit")
                delay=travel_hours(route(self.town["buildings"][old]["door"],self.town["buildings"][dest]["door"]))
                self.town["orders"].append({"item":o["uid"],"owner":uid,"shop":dest,"due":self.tick+delay,"paid":0})
            for order in self.town["orders"]:
                if order["owner"]==uid and order["shop"]==old:
                    order["shop"]=dest
                    order["due"]=max(order["due"],self.tick+1)
            for e in self.pending:
                if e["kind"]=="social_provision" and e["payload"]["actor"]==uid:
                    e["payload"]["destination"]=dest
                    e["due"]=max(e["due"],self.tick+1)
        self._event("relocation", people[0], None,{"residents":people,"from":old,"to":dest,"reason":reason},
                    [("prior_occupancy",old),("new_housing_access",dest)], observers=people)

    def _separate(self, uid, spouse, causes):
        # Only pre-existing dwellings can be rented.
        candidates = [b for b,p in self.town["properties"].items()
                      if not p["residents"] and self.accounts[uid]>=self.town["buildings"][b]["rent"]]
        if not candidates:
            return False
        b = min(candidates,key=lambda x:(self.town["buildings"][x]["rent"],x))
        prop = self.town["properties"][b]
        rent = self.town["buildings"][b]["rent"]
        old = self.persons[uid]["home"]
        self._payment(uid,prop["owner"],rent)
        self.profile(uid)["separated"] = self.profile(spouse)["separated"] = True
        for field in ("residents","tenants"):
            if uid in self.town["properties"].get(old,{}).get(field,[]):
                self.town["properties"][old][field].remove(uid)
        prop["residents"],prop["tenants"] = [uid],[] if prop["owner"]==uid else [uid]
        self._relocate([uid],b,"separation",old)
        self._event("separation",uid,spouse,{"home":b,"rent":rent},
                    [("available_lease",b),("paid_rent",rent)], observers=[uid,spouse],causes=causes)
        return True

    def _subscriptions(self):
        if not self.tick or self.tick % self.tp["subscription_period_hours"]:
            return
        for home,s in self.town["subscriptions"].items():
            uid = s["payer"]
            if not self.persons[uid]["alive"] or self.persons[uid]["home"]!=home:
                continue
            cost = self.tp["subscription_price"]
            demand = self._preference(uid,"screen")+self.town["recent"][uid].get("watch",0)
            funds = self.accounts[uid]
            if demand>0 and funds>=cost:
                self._payment(uid,"firm:cinema-0",cost)
                s["active_until"] = self.tick+self.tp["subscription_period_hours"]
                s["renewals"] += 1
                self._event("subscription_renewed",uid,None,{"home":home,"cost":cost},
                            [("screen_demand",demand),("liquidity_before",funds)])

    def _restock(self):
        # Paid relocation of existing warehouse items. No stock appears from a
        # price update; orders occupy transit until their due time.
        for order in list(self.town["orders"]):
            if order["due"] <= self.tick:
                self._transfer_object(self.objects[order["item"]],order["owner"],order["shop"])
                self.town["orders"].remove(order)
                self._event("stock_arrived",None,None,order,
                            [("reserved_object",order["item"]),("delivery_due",order["due"])])
        if self.tick % self.tp["market_restock_period_hours"]:
            return
        for bid,f in sorted(self.town["firms"].items()):
            if f["kind"] not in {"grocer","retail"}:
                continue
            current = Counter(o["town_type"] for o in self._available(bid) if o["owner"]==f["account"])
            ordered = Counter(self.objects[o["item"]]["town_type"] for o in self.town["orders"] if o["shop"]==bid)
            kinds = ("apple","bread") if f["kind"]=="grocer" else tuple(k for k in CATALOG if k not in {"apple","bread"})
            for kind in kinds:
                if current[kind]+ordered[kind]>=3:
                    continue
                batch = [o for o in self._owned("wholesaler","depot-0") if o["town_type"]==kind]
                for o in batch[:3]:
                    cost = max(1,o["base_price"]*2//3)
                    funds = self.accounts[f["account"]]
                    if funds<cost:
                        break
                    self._payment(f["account"],"wholesaler",cost)
                    self._transfer_object(o,f["account"],"transit")
                    order = {"item":o["uid"],"owner":f["account"],"shop":bid,
                             "due":self.tick+self.tp["warehouse_delay_hours"],"paid":cost}
                    self.town["orders"].append(order)
                    self._event("stock_ordered",None,None,order,[("shop_stock",current[kind]),("shop_funds_before",funds)])

    def _market_jobs(self):
        if self.tick % 24 != 6:
            return
        vacancies = [s for s in self.town["vacancies"] if s["employee"] is None]
        for uid,p in sorted(self.persons.items()):
            pr = self.profile(uid)
            if not p["alive"] or p["age_years"]<18 or pr["work"]["active"]:
                continue
            candidates = [s for s in vacancies if s["employee"] is None and pr["education"]>=s["min_education"]
                          and self.accounts[self.town["firms"][s["place"]]["account"]]>=s["base_wage"]*8]
            if not candidates:
                continue
            s = max(candidates,key=lambda z:(z["base_wage"]-self._distance(p["home"],z["place"])//8,z["id"]))
            score = s["base_wage"]*8 - self.accounts[uid]//100
            if score <= 0:
                continue
            assign_job(pr,s,self.town["firms"])
            p["social"]["job"] = pr["profession"]
            self._event("employment_started",uid,None,{"place":s["place"],"wage":pr["hourly_wage"],"seat":s["id"]},
                        [("available_seat",s["id"]),("education_and_choice",{"education":pr["education"],"score":score})])

    def _household_members(self, uid):
        home=self.persons[uid]["home"]
        pr=self.profile(uid)
        # Sharing a shelter or street does not create kinship or spending rights.
        family={uid,*pr["parents"],*pr["children"]}
        if pr.get("spouse") and not pr["separated"]:
            family.add(pr["spouse"])
        for parent in pr["parents"]:
            family.update(self.profile(parent)["children"])
        return sorted(v for v in family if self.persons[v]["alive"] and self.persons[v]["home"]==home)

    def _friend(self,a,b):
        ra,rb=self.persons[a]["relations"][b],self.persons[b]["relations"][a]
        return all(r["familiarity"]>=450 and r["attachment"]>=180 and r["trust"]>=450
                   and r["aversion"]<350 for r in (ra,rb))

    def _experience(self, a,b,activity,quality,causes=None):
        if a==b or not self.persons[a]["alive"] or not self.persons[b]["alive"]:
            return
        pa,pb = self.persons[a],self.persons[b]
        if pa["position"]!=pb["position"] or pa["position"]=="transit":
            return
        compatibility = self._compatibility(a,b)
        was_friend=self._friend(a,b)
        before = {}
        for uid,target in ((a,b),(b,a)):
            r = self.persons[uid]["relations"][target]
            before[uid] = {k:r[k] for k in ("familiarity","attachment","trust","attraction")}
            r["contact_hours"] += 1
            r["last_contact"] = self.tick
            r["familiarity"] = clamp(r["familiarity"]+self.tp["social_contact_gain"]*(SCALE-r["familiarity"])//SCALE)
            val = (compatibility+quality)//2
            r["attachment"] = clamp(r["attachment"]+(val-500)*self.persons[uid]["traits"]["attachment_plasticity"]//16000)
            r["trust"] = clamp(r["trust"]+(quality-500)*self.persons[uid]["traits"]["trust_plasticity"]//16000)
            r["aversion"]=clamp(r["aversion"]+(450-val)//30)
            family = set(self.profile(uid)["parents"]+self.profile(uid)["children"])
            siblings = set(self.profile(target)["parents"]) & set(self.profile(uid)["parents"])
            if pa["age_years"]>=18 and pb["age_years"]>=18 and target not in family and not siblings:
                goal = val*self._values(uid)["romantic_openness"]//SCALE
                r["attraction"] = clamp(r["attraction"]+(goal-r["attraction"])*self.tp["social_attraction_gain"]//SCALE)
            if target not in self.town["contacts"][uid]:
                self.town["contacts"][uid].append(target)
        ev = self._event("shared_experience",a,b,{"activity":activity,"quality":quality,"compatibility":compatibility},
                         [("co_presence",pa["position"]),("prior_relations",before),
                          ("task_or_activity_quality",quality)], observers=[a,b],causes=causes or [])
        self.social["last_shared"][a+"|"+b] = self.social["last_shared"][b+"|"+a] = ev["id"]
        kin=self.profile(a)["parents"]+self.profile(a)["children"]+[self.profile(a).get("spouse")]
        if not was_friend and self._friend(a,b) and b not in kin and not (set(self.profile(a)["parents"])&set(self.profile(b)["parents"])):
            self._event("friendship_emerged",a,b,{"relation":"reciprocal_familiarity_attachment_trust"},
                        [("first_relation",self.persons[a]["relations"][b]),("second_relation",self.persons[b]["relations"][a])],
                        observers=[a,b],causes=[ev["id"]])

    def _shared_work(self):
        if self.tick%24 not in {10,14,18}:
            return
        # Match local coworkers/classmates, not every pair in the town.
        groups = defaultdict(list)
        for u,p in self.persons.items():
            if p["alive"] and self._is_work_now(u) and p["position"]==self.profile(u)["work"]["place"] and p["activity"]["current"] in {"work","learn"}:
                groups[p["position"]].append(u)
        for place, ids in sorted(groups.items()):
            ordered = sorted(ids,key=lambda u:draw(self.seed,place,self.tick,u,"work_group"))
            for a,b in zip(ordered[::2],ordered[1::2]):
                quality = (min(self.effective_capacity(a),self.effective_capacity(b))
                           +min(self.effective_skill(a),self.effective_skill(b)))//2
                self._experience(a,b,"shared_work_or_school",quality)

    def _plan_meetings(self):
        # The town's free-time policy proposes all activities below; the old
        # special romantic appointment scheduler is not used.
        return

    def _resolve_meetings(self):
        for m in self.town["appointments"]:
            if m["status"]!="accepted" or m["start"]>self.tick:
                continue
            a,b=m["actors"]
            place=m["place"]
            spec=LEISURE[self.town["buildings"][place]["kind"]]
            present=all(self.persons[u]["alive"] and self.persons[u]["position"]==place for u in (a,b))
            free=all(not self._is_work_now(u) and self.persons[u]["activity"]["current"] in {"wait","socialize"} for u in (a,b))
            affordable=all(self.accounts[u]>=spec["price"] for u in (a,b))
            open_now=spec["hours"][0]<=self.tick%24<spec["hours"][1]
            if present and free and affordable and open_now:
                firm=self.town["firms"].get(place)
                if spec["price"]:
                    for u in (a,b):
                        self._payment(u,firm["account"],spec["price"])
                self._experience(a,b,"shared_outing",750)
                for u in (a,b):
                    self.persons[u]["activity"]["current"]="socialize"
                m["status"]="completed"
            else:
                m["status"]="missed"
            self._event("outing_resolved",a,b,{"appointment":m["id"],"status":m["status"],"place":place},
                        [("accepted_appointment",m["id"]),("actual_availability",{"present":present,"free":free,"affordable":affordable,"open":open_now})],observers=[a,b],causes=[m["cause"]])

    def _choose_leisure(self, uid):
        p = self.persons[uid]
        home,place = p["home"],p["position"]
        recent = self.town["recent"][uid]
        options = []
        core = {o["action"]: o for o in GameWorld.decision_options(self, uid)}
        weights = core["wait"]["weights"]
        # Explicit approximate consequences for the new offers, expressed in
        # the SAME ten courses as the individual engine. These are design
        # hypotheses, not a second set of personal weights.
        def offer(action,dest,score,target=None,item=None,terms=None):
            distance = self._distance(place,dest)
            if distance and self._modifiers(uid)["mobility"] == 0:
                return
            base = ("rest" if action=="rest" else "care" if action in {"care","clinic"}
                    else "eat" if action=="eat_object" else "learn" if action=="read"
                    else "work" if action=="repair" else "explore" if action=="browse"
                    else "socialize" if action in {"talk","play","intimate_time","home_time","message","invite"}
                    or action.startswith("visit:") else "wait")
            if base not in core:
                return
            if action=="rest":
                undiscounted=deepcopy(core["rest"]["undiscounted_courses"])
            else:
                undiscounted={c:0 for c in COURSES}
                if action=="clinic":
                    undiscounted["survival"]=score
                elif action=="care":
                    undiscounted["attachment"]=score
                    undiscounted["duty"]=score//2
                elif action=="eat_object":
                    undiscounted["survival"]=score
                elif action=="repair":
                    undiscounted["duty"]=score
                    undiscounted["comfort"]=score//3
                elif action in {"read","browse"}:
                    undiscounted["curiosity"]=score
                    undiscounted["autonomy"]=score//4
                elif action in {"talk","intimate_time","home_time","message","invite"}:
                    undiscounted["attachment"]=score
                    undiscounted["comfort"]=score//3
                    if target in p["relations"]:
                        undiscounted["reciprocity"]=p["relations"][target]["trust"]//3
                else:
                    undiscounted["comfort"]=score
                    undiscounted["curiosity"]=p["mind"]["curiosity"]//3
                undiscounted["survival"]-=max(self._need_severity(p,"water"),self._need_severity(p,"energy"))//5 if action not in {"clinic","eat_object"} else 0
            self_discount=game_links.consequence_discount(self,uid,base)
            other_discount=game_links.consequence_discount(self,uid,base,target) if target else self_discount
            discounts={c:other_discount if c in {"attachment","equity","reciprocity"} else self_discount for c in COURSES}
            courses={c:undiscounted[c]*discounts[c]//SCALE for c in COURSES}
            extension_bonus=core[base]["extension_bonus"]
            adjusted=weighted_course_score(weights,courses,p["mind"]["habits"].get(base,0)//5,
                         extension_bonus,core[base]["risk"],
                         self.parameters["decision"]["switch_cost"] if base!=p["activity"]["previous"] else 0)
            adjusted-=distance*2+recent.get(action,0)
            options.append({"action":action,"place":dest,"target":target,"item":item,
                            "score":adjusted,"base_action":base,"courses":courses,
                            "weights":deepcopy(weights),"undiscounted_courses":undiscounted,"discounts":discounts,
                            "terms":{**(terms or {"raw_offer_value":score}),"extension_bonus":extension_bonus,
                                     "distance":-distance*2,"recent":-recent.get(action,0)}})
        # Immediate bodily needs remain original choices, with original
        # scoring and execution; do not make residents wait for meal hours.
        for act in ("drink","eat"):
            o=core.get(act)
            resource="water_ml" if act=="drink" else "food_kj"
            if o and o["feasible"] and p["inventory"][resource]>0:
                options.append({**deepcopy(o),"place":place,"item":None,"base_action":act,
                                "terms":{"original_individual_score":o["score"]}})
        o=core["wait"]
        options.append({**deepcopy(o),"place":place,"item":None,"base_action":"wait",
                        "terms":{"original_individual_score":o["score"]}})
        offer("rest",home,p["body"]["fatigue"]-180+max(0,p["body"]["sleep_debt"]-100))
        offer("home_time",home,180+self._values(uid)["home_comfort"]//4)
        family = self._household_members(uid)
        here = self._present(place,exclude=[uid])
        if p["age_years"]>=18:
            # Healthcare demand follows a bodily state; no scheduled patient.
            if p["body"]["integrity"]<self.tp["care_threshold"]:
                offer("clinic","clinic-0",(SCALE-p["body"]["integrity"])*2)
            for target in here:
                q = self.persons[target]
                if q["body"]["integrity"]<self.tp["care_threshold"]:
                    r=p["relations"][target]
                    offer("care",place,(SCALE-q["body"]["integrity"])*r["attachment"]//SCALE+self._values(uid)["parental_care"]//3,target)
        for target in here:
            r = p["relations"][target]
            offer("talk",place,150+r["familiarity"]//2+r["attachment"]//3-r["aversion"]//2,target)
            # Established couples have intimate opportunities too. No
            # prescribed affair: positive reciprocal preference, consent,
            # privacy, time and shared relation are rechecked on execution.
            q=self.persons[target]
            if (p["age_years"]>=18 and q["age_years"]>=18 and target not in self.profile(uid)["parents"]+self.profile(uid)["children"]
                and not (set(self.profile(uid)["parents"]) & set(self.profile(target)["parents"]))
                and r["familiarity"]>=500 and r["attraction"]>=200 and r["consent"]):
                score=r["attraction"]+r["attachment"]//3-(0 if self.profile(uid).get("spouse")==target else self._values(uid)["commitment"]//2)
                if place==home:
                    offer("intimate_time",place,score,target)
        for b in sorted(self.town["buildings"]):
            spec=self.town["buildings"][b]
            activity=LEISURE.get(spec["kind"])
            if not activity or p["age_years"]<activity["min_age"] or self.accounts[uid]<activity["price"]:
                continue
            hour=self.tick%24
            if not activity["hours"][0]<=hour<activity["hours"][1]-1:
                continue
            pref=self._preference(uid,activity["topic"])
            offer("visit:"+spec["kind"],b,200+pref+p["mind"]["boredom"]//2-activity["price"]*2)
        for o in self._available(place):
            if o["owner"] not in family or o["durability"]<=0:
                continue
            if "watch" in o["affordances"] and self.town["subscriptions"].get(home,{}).get("active_until",0)>self.tick:
                offer("watch",place,250+self._preference(uid,"screen")+p["mind"]["boredom"]//3,item=o["uid"])
            if "play" in o["affordances"] and here:
                offer("play",place,250+self._preference(uid,"games")+p["mind"]["boredom"]//3,here[0],o["uid"])
            if "read" in o["affordances"]:
                offer("read",place,180+self._preference(uid,"art"),item=o["uid"])
            if "display" in o["affordances"] and not o["controlled"]:
                offer("appreciate",place,80+self._preference(uid,o["topic"]),item=o["uid"])
        phones=self._owned(uid,place,"message")
        if phones:
            contacts=[v for v in self.town["contacts"][uid] if self.persons[v]["alive"] and v not in here]
            if contacts:
                target=max(contacts,key=lambda v:(p["relations"][v]["attachment"],v))
                offer("message",place,170+self._preference(uid,"technology")+p["relations"][target]["attachment"]//3,target,phones[0]["uid"])
                if p["relations"][target]["familiarity"]>300 and self.tick%24<17:
                    offer("invite",place,220+self._preference(uid,"social")+p["relations"][target]["attachment"]//3,target,phones[0]["uid"])
            offer("phone_media",place,200+self._preference(uid,"screen")+p["mind"]["boredom"]//3,item=phones[0]["uid"])
        for o in self._owned(uid,place,"eat"):
            hunger=max(0,self.parameters["initial"]["energy_capacity_kj"]-p["body"]["energy_kj"])
            offer("eat_object",place,hunger//10+self._preference(uid,"food"),item=o["uid"])
        if p["age_years"]>=12:
            for bid,f in self.town["firms"].items():
                if f["kind"] not in {"grocer","retail"} or not 9<=self.tick%24<18:
                    continue
                # A public type of shop creates an opportunity to browse.
                # Exact displayed stock and prices are evaluated on arrival.
                interest=self._preference(uid,"food" if f["kind"]=="grocer" else "collecting")
                offer("browse",bid,100+interest+p["mind"]["curiosity"]//3)
        prop=self.town["properties"].get(home)
        if prop and p["age_years"]>=18 and place==home:
            condition=min(prop["pipe"],prop["paint"])
            if condition<650 and self._available(home,"repair"):
                offer("repair",home,(650-condition)+p["traits"]["weights"]["duty"]//2)
        # Every candidate has explicit terms; tie order is a declared game
        # convention, not a consequence of Python dict traversal.
        return max(options,key=lambda o:(o["score"],o["action"],o["place"],o["target"] or "")), options

    def _is_work_now(self, uid):
        w=self.profile(uid)["work"]
        return self._is_workday(uid) and w["start"]<=self.tick%24<w["end"]

    def _routines(self):
        self._reindex()
        self._market_jobs()
        for uid,p in sorted(self.persons.items()):
            if not p["alive"] or uid in self.social["journeys"]:
                continue
            home=p["home"]
            if uid in self.town["busy_participants"]:
                continue
            p["activity"]["current"]="wait"
            requests=self.social["external_moves"].get(uid,[])
            if requests:
                req=requests.pop(0)
                self.town["intentions"].pop(uid,None)
                self._travel(uid,req["destination"],"player_movement",duration=req.get("delay"))
                continue
            # Retain social question/confrontation/investigation primitives.
            plan=self.social["plans"].get(uid)
            if plan and plan["kind"] in {"ask","confront"}:
                if plan["kind"]=="ask":
                    self._ask(uid,plan["target"],plan.get("cause"))
                    del self.social["plans"][uid]
                    continue
                if self._confront(uid,plan["target"],plan.get("cause")):
                    del self.social["plans"][uid]
                    continue
                if self.tick%24>=18:
                    self._travel(uid,home,"home")
                    continue
            if plan and plan["kind"] in {"check_exit","follow"} and self._known_workday(uid,plan["target"]):
                target=plan["target"]
                r=self.social["known_routines"][uid][target]
                expected=r["end"]
                if expected-2<=self.tick%24<=expected:
                    self.social["investigations"][uid]={"kind":plan["kind"],"target":target,
                        "workplace":r["place"],"expected_hour":expected,"day":self.tick//24}
                    del self.social["plans"][uid]
                    self._travel(uid,r["place"],"investigate",target)
                    continue
            inv=self.social["investigations"].get(uid)
            if inv:
                if inv["kind"]=="check_exit":
                    self._check_exit(uid,inv["target"])
                if self.tick%24>=min(23,inv["expected_hour"]+3) or inv["day"]<self.tick//24:
                    del self.social["investigations"][uid]
                    self._travel(uid,home,"home")
                continue
            work=self.profile(uid)["work"]
            hour=self.tick%24
            commute=0 if p["position"]==work["place"] else travel_hours(route(self.town["buildings"][p["position"]]["door"],self.town["buildings"][work["place"]]["door"]))
            upcoming=self._is_workday(uid) and work["start"]-commute<=hour<work["start"]
            if (self._is_work_now(uid) or upcoming) and p["body"]["integrity"]>=self.social_parameters["illness_incapacitation"]:
                self.town["intentions"].pop(uid,None)
                self._travel(uid,work["place"],"school" if p["age_years"]<18 else "work")
                if p["position"]==work["place"] and self._is_work_now(uid):
                    p["activity"]["current"]="learn" if p["age_years"]<18 else "work"
                self.town["busy_participants"].append(uid)
                continue
            appointment=next((m for m in self.town["appointments"] if uid in m["actors"] and m["status"]=="accepted" and m["start"]-2<=self.tick<=m["start"]),None)
            if appointment:
                self._travel(uid,appointment["place"],"leisure",causal_event_ids=[appointment["cause"]])
                self.town["busy_participants"].append(uid)
                continue
            # Free activity options are constructed from actual affordances,
            # local people, contracts, budgets, needs, and open venues.
            pending=self.town["intentions"].pop(uid,None)
            if pending and pending["place"]==p["position"]:
                self._execute_free(uid,pending)
                continue
            if hour>=22 or hour<6 or p["body"]["fatigue"]>=self.tp["sleep_fatigue"]:
                if p["position"]==home:
                    p["activity"]["current"]="rest"
                else:
                    self._travel(uid,home,"home")
                continue
            choice,alternatives=self._choose_leisure(uid)
            ev=self._event("choice",uid,choice["target"],{"decision":{"chosen":choice["action"],"alternatives":alternatives}},
                            [("actual_options",len(alternatives)),("needs_and_context",{"fatigue":p["body"]["fatigue"],"position":p["position"],"funds":self.accounts[uid]})])
            choice["cause"]=ev["id"]
            p["counters"]["decisions"]+=1
            base=choice["base_action"]
            p["activity"]["scores"]={o["action"]:o["score"] for o in alternatives}
            p["activity"]["intended"]=base
            p["activity"]["counts"][base]+=1
            p["activity"]["target"]=choice["target"]
            if choice["place"]!=p["position"]:
                if self._travel(uid,choice["place"],"leisure",causal_event_ids=[ev["id"]]):
                    self.town["intentions"][uid]=choice
            else:
                self._execute_free(uid,choice)

    def _execute_free(self, uid, choice):
        p=self.persons[uid]
        action,target,item=choice["action"],choice["target"],choice["item"]
        place=p["position"]
        self.town["busy_participants"].append(uid)
        if action in {"drink","eat"}:
            resource="water_ml" if action=="drink" else "food_kj"
            if p["inventory"][resource]>0:
                p["activity"]["current"]=action
                self._finish_action(uid,action,None)
            return
        if action=="wait":
            return
        if action=="rest":
            p["activity"]["current"]="rest"
            return
        if action=="clinic":
            self.town["care_requests"][uid]={"tick":self.tick,"place":place}
            p["activity"]["current"]="wait"
            return
        if action=="care" and target in self._present(place,exclude=[uid]) and target not in self.town["busy_participants"]:
            p["activity"]["current"]="care"
            self._finish_action(uid,"care",target)
            self.town["busy_participants"].append(target)
            self._experience(uid,target,"care",800)
        elif action in {"talk","play","intimate_time"}:
            if target not in self._present(place,exclude=[uid]) or target in self.town["busy_participants"]:
                return
            q=self.persons[target]
            if self._is_work_now(target) and q["position"]==self.profile(target)["work"]["place"]:
                return
            if action=="intimate_time":
                if (p["age_years"]<18 or q["age_years"]<18 or not p["relations"][target]["consent"]
                    or not q["relations"][uid]["consent"] or self._is_work_now(target)
                    or target in self.profile(uid)["parents"]+self.profile(uid)["children"]
                    or (set(self.profile(uid)["parents"])&set(self.profile(target)["parents"]))):
                    return
                r=q["relations"][uid]
                reply=r["attraction"]+r["attachment"]//3-(0 if self.profile(target).get("spouse")==uid else self._values(target)["commitment"]//2)
                if reply<350 or q["body"]["fatigue"]>750:
                    self._event("invitation_refused",uid,target,{"kind":action},[("proposal",choice),("recipient_evaluation",reply)],observers=[uid,target])
                    return
                for a,b in ((uid,target),(target,uid)):
                    rel=self.persons[a]["relations"][b]
                    rel["romance"]=True
                    rel["intimacy"]=clamp(rel["intimacy"]+40)
                self._event("intimate_time",uid,target,{"reciprocal":True},
                            [("first_choice",choice["score"]),("second_choice",reply)],observers=[uid,target])
                # Keep the existing household arbitration when an adult has a
                # different partner. No special affair is required at t0.
                for a,b in ((uid,target),(target,uid)):
                    spouse=self.profile(a).get("spouse")
                    if spouse and spouse!=b and not self.profile(a)["separated"]:
                        self._household_choice(a,spouse,choice["cause"])
            elif action=="play":
                obj=self.objects.get(item)
                if not obj or obj["location"]!=place or "play" not in obj["affordances"] or obj["durability"]<=0:
                    return
            # Ordinary invitations require positive willingness too.
            if action!="intimate_time":
                if self._is_work_now(target):
                    return
                pref=self._preference(target,"games" if action=="play" else "social")
                reply=pref+q["relations"][uid]["attachment"]//2-q["body"]["fatigue"]//3
                if reply<0 or q["body"]["fatigue"]>850:
                    self._event("invitation_refused",uid,target,{"kind":action},[("proposal",choice["score"]),("recipient_evaluation",reply)],observers=[uid,target],causes=[choice["cause"]])
                    return
            if action=="play":
                self._use(obj)
            self._experience(uid,target,action,650,causes=[choice["cause"]])
            self.town["busy_participants"].append(target)
            q["activity"]["current"]="socialize"
            p["activity"]["current"]="socialize"
        elif action.startswith("visit:"):
            k=action.split(":")[1]
            spec=LEISURE[k]
            if len(self._present(place))>spec["capacity"] or not spec["hours"][0]<=self.tick%24<spec["hours"][1]:
                return
            firm=self.town["firms"].get(place)
            if spec["price"] and (not firm or not self._pay_market(uid,firm["account"],spec["price"])):
                return
            if firm:
                firm["daily_sales"]+=spec["price"]
            peers=[v for v in self._present(place,exclude=[uid]) if v not in self.town["busy_participants"] and not self._is_work_now(v)]
            peers=[v for v in peers if self._preference(v,spec["topic"])+self.persons[v]["relations"][uid]["attachment"]//2-self.persons[v]["body"]["fatigue"]//3>=0]
            if peers:
                target=max(peers,key=lambda v:(p["relations"][v]["attachment"],v))
                self._experience(uid,target,k,650,causes=[choice["cause"]])
                self.town["busy_participants"].append(target)
                self.persons[target]["activity"]["current"]="socialize"
            self._event("leisure",uid,None,{"kind":k,"place":place,"paid":spec["price"]},
                        [("venue_capacity",spec["capacity"]),("selected_activity",choice["score"])])
            p["activity"]["current"]="socialize"
        elif action=="browse":
            self._browse(uid,place)
        elif action=="eat_object":
            o=self.objects.get(item)
            if not o or o["owner"]!=uid or o["location"]!=place or not o["active"] or "eat" not in o["affordances"]:
                return
            energy=o["energy_kj"]
            p["inventory"]["food_kj"]+=energy
            o["energy_kj"],o["active"]=0,False
            self._finish_action(uid,"eat",None)
            self._event("object_consumed",uid,None,{"object":item,"energy_kj":energy},
                        [("edible_object_energy",energy),("consumer_body",p["body"]["energy_kj"])],causes=[choice["cause"]])
        elif action in {"watch","read","appreciate","phone_media","message","invite"}:
            o=self.objects.get(item)
            if not o or o["location"]!=place or o["durability"]<=0:
                return
            if action=="watch" and self.town["subscriptions"].get(p["home"],{}).get("active_until",0)<=self.tick:
                return
            if action in {"message","invite"}:
                if target not in self.town["contacts"][uid] or not self.persons[target]["alive"]:
                    return
                msg={"sender":uid,"receiver":target,"due":self.tick+1,"cause":choice["cause"],"kind":action}
                if action=="invite":
                    # Shared activity chosen from preferences, travel and affordability.
                    venues=[(b,k) for b,k in self.town["buildings"].items() if k["kind"] in {"park","leisure","cinema","bar"}
                            and min(p["age_years"],self.persons[target]["age_years"])>=LEISURE[k["kind"]]["min_age"]
                            and self.accounts[uid]>=LEISURE[k["kind"]]["price"]]
                    if not venues:
                        return
                    b,k=max(venues,key=lambda row:(self._preference(uid,LEISURE[row[1]["kind"]]["topic"])-self._distance(place,row[0]),row[0]))
                    msg.update(place=b,start=(self.tick//24+1)*24+19)
                self.town["messages"].append(msg)
            self._use(o)
            if action=="watch":
                peers=[v for v in self._present(place,exclude=[uid]) if self.persons[v]["home"]==p["home"]
                       and v not in self.town["busy_participants"] and not self._is_work_now(v)
                       and self._preference(v,"screen")>=0]
                if peers:
                    other=peers[0]
                    self._experience(uid,other,"watch_together",700,causes=[choice["cause"]])
                    self.town["busy_participants"].append(other)
                    self.persons[other]["activity"]["current"]="socialize"
            self._event("object_used",uid,target,{"object":item,"affordance":action},
                        [("object_properties",o["affordances"]),("activity_preference",choice["score"])],causes=[choice["cause"]])
            p["activity"]["current"]="socialize" if action in {"message","invite"} else "wait"
        elif action=="repair":
            self._repair(uid,place)
        elif action=="home_time":
            family=[v for v in self._present(place,exclude=[uid]) if v in self._household_members(uid)]
            family=[v for v in family if v not in self.town["busy_participants"] and not self._is_work_now(v)]
            family=[v for v in family if self._preference(v,"social")+self.persons[v]["relations"][uid]["attachment"]//2>=0]
            if family:
                other=family[0]
                self._experience(uid,other,"family_time",650,causes=[choice["cause"]])
                self.town["busy_participants"].append(other)
                self.persons[other]["activity"]["current"]="socialize"
            p["activity"]["current"]="socialize" if family else "wait"
        p["mind"]["boredom"]=clamp(p["mind"]["boredom"]-70)
        p["mind"]["joy"]=clamp(p["mind"]["joy"]+40)
        recent=self.town["recent"][uid]
        recent[action]=min(1000,recent.get(action,0)+170)

    def _use(self,o):
        o["use_count"] += 1
        o["durability"]=max(0,o["durability"]-CATALOG[o["town_type"]]["wear"])

    def _browse(self, uid,bid):
        f=self.town["firms"].get(bid)
        if not f:
            return
        p=self.persons[uid]
        items=[o for o in self._available(bid) if o["owner"]==f["account"] and o["durability"]>0]
        if not items:
            return
        funds=self.accounts[uid]
        candidates=[]
        counts=Counter(o["town_type"] for o in self._owned(uid))
        for o in items:
            price=self._shop_price(bid,o)
            self.town["observed_prices"][uid][bid+"|"+o["town_type"]]=price
            need=max(0,3000-p["body"]["energy_kj"])//4 if "eat" in o["affordances"] else 0
            scores=utility(self._preference(uid,o["topic"]),need,o["quality"],p["traits"]["weights"]["status"],counts[o["town_type"]],price,funds)
            candidates.append((scores["desire"],o["uid"],price,scores))
        _,oid,price,scores=max(candidates)
        o=self.objects[oid]
        # Distinct states: dislike, look, acquire, retain, use. Controlled
        # objects are displayed but not available for casual acquisition here.
        action="dislike" if scores["desire"]<0 else "window_shop"
        if not o["controlled"] and scores["affordable"] and scores["purchase"]>250:
            if self._pay_market(uid,f["account"],price):
                self._transfer_object(o,uid,bid)
                f["daily_sales"]+=price
                action="buy"
        elif not o["controlled"] and not scores["affordable"] and scores["desire"]>750:
            # Abstract property offence, not a prescribed plot. The choice
            # uses need, values and opportunity; no automatic stealing.
            norm=self._values(uid)["honesty"]
            risk=p["traits"]["risk_aversion"]
            if scores["desire"]-norm-risk>400:
                self._transfer_object(o,uid,bid)
                action="steal"
                p["mind"]["guilt"]=clamp(p["mind"]["guilt"]+norm//4)
                # A local worker witnesses only an actual event at the place.
                witnesses=[v for v in self._present(bid,exclude=[uid]) if self.profile(v)["work"]["place"]==bid]
                if witnesses:
                    v=witnesses[0]
                    self.persons[v]["relations"][uid]["trust"]=clamp(self.persons[v]["relations"][uid]["trust"]-180)
                    self._observe(v,uid,"property_offence",{"object":oid},v,
                        self._event("property_offence",uid,v,{"object":oid},[("desire",scores["desire"]),("norm_and_risk",[norm,risk])],observers=[uid,v])["id"],
                        "Transfert non autorisé observé.")
        self.town["trade_counts"][action]=self.town["trade_counts"].get(action,0)+1
        self._event("shop_choice",uid,None,{"object":oid,"type":o["town_type"],"choice":action,"price":price,"scores":scores},
                    [("object_properties",o["affordances"]),("budget_and_preference",{"funds":funds,"scores":scores})])
        if action in {"buy","steal"}:
            # Consumption is a separate choice. Durable acquisitions travel
            # to the home by an explicit reserved delivery; no object copy.
            if "eat" in o["affordances"] and p["body"]["energy_kj"]<self.parameters["initial"]["energy_capacity_kj"]//2:
                # The purchase opens an additional use opportunity; choosing
                # it occurs on a later tick. No consumption is implicit.
                pass
            else:
                self._transfer_object(o,uid,"transit")
                delay=travel_hours(route(self.town["buildings"][bid]["door"],self.town["buildings"][p["home"]]["door"]))
                self.town["orders"].append({"item":oid,"owner":uid,"shop":p["home"],"due":self.tick+delay,"paid":price if action=="buy" else 0})

    def _repair(self,uid,home):
        prop=self.town["properties"].get(home)
        kits=[o for o in self._available(home,"repair") if o["owner"] in self._household_members(uid) and o["durability"]>0]
        if not prop or not kits:
            return
        field=min(("pipe","paint"),key=lambda k:prop[k])
        before=prop[field]
        if before>=950:
            return
        skill=self.effective_skill(uid,"craft")
        prop[field]=clamp(before+100+skill//3)
        self._use(kits[0])
        self._event("maintenance",uid,None,{"home":home,"part":field,"before":before,"after":prop[field]},
                    [("defect",before),("repair_skill_and_tool",{"skill":skill,"tool":kits[0]["uid"]})])

    def _messages(self):
        super()._messages()
        for m in list(self.town["messages"]):
            if m["due"]>self.tick:
                continue
            self.town["messages"].remove(m)
            a,b=m["sender"],m["receiver"]
            if not self.persons[b]["alive"]:
                continue
            # Receipt requires a functioning device. No remote omniscience.
            if not any(o["durability"]>0 for o in self._owned(b,affordance="message")):
                continue
            self.town["inboxes"][b].append(m)
            r=self.persons[b]["relations"][a]
            old=r["familiarity"]
            r["familiarity"]=clamp(old+12)
            received=self._event("message_received",b,a,{"sender":a,"sent_cause":m["cause"],"kind":m.get("kind","message")},
                        [("addressed_message",m),("receiver_access",True)],observers=[b],causes=[m["cause"]])
            if m.get("kind")=="invite":
                rel=self.persons[b]["relations"][a]
                spec=LEISURE[self.town["buildings"][m["place"]]["kind"]]
                hour=m["start"]%24
                day=m["start"]//24%7
                work=self.profile(b)["work"]
                conflict=work["active"] and day in work["weekdays"] and work["start"]<=hour<work["end"]
                value=rel["attachment"]+self._preference(b,spec["topic"])-self.persons[b]["body"]["fatigue"]//3
                accepted=(value>300 and not conflict and self.accounts[b]>=spec["price"]
                          and not any(x["status"]=="accepted" and b in x["actors"] and x["start"]==m["start"] for x in self.town["appointments"]))
                ev=self._event("invitation_answered",b,a,{"accepted":accepted,"place":m["place"],"start":m["start"]},
                    [("received_invitation",received["id"]),("recipient_evaluation",{"value":value,"conflict":conflict,"funds":self.accounts[b]})],observers=[b],causes=[received["id"]])
                # The reply itself must travel before a common appointment.
                self.town["messages"].append({"sender":b,"receiver":a,"due":self.tick+1,"cause":ev["id"],"kind":"invite_reply",
                    "accepted":accepted,"place":m["place"],"start":m["start"]})
            elif m.get("kind")=="invite_reply" and m["accepted"]:
                if not any(x["status"]=="accepted" and x["start"]==m["start"] and set(x["actors"])&{a,b} for x in self.town["appointments"]):
                    self.town["serial"]+=1
                    self.town["appointments"].append({"id":"outing-"+str(self.town["serial"]),"actors":[a,b],"place":m["place"],"start":m["start"],"status":"accepted","cause":received["id"]})

    def _attendance(self):
        # Each firm pays its own staff; public services and production are
        # purchases by a finite budget, not unaccounted wage creation.
        for uid,p in sorted(self.persons.items()):
            pr=self.profile(uid)
            work=pr["work"]
            if not p["alive"] or not self._is_work_now(uid):
                continue
            if p["position"]!=work["place"] or p["activity"]["current"] not in {"work","learn"}:
                self.social["missed_work_hours"][uid]+=1
                continue
            self.social["attendance_hours"][uid]+=1
            self.town["daily_attendance"][uid]+=1
            firm=self.town["firms"].get(work["place"])
            if not firm:
                continue
            if p["age_years"]<18:
                gain=max(1,p["traits"]["learning"]*(SCALE-p["mind"]["skill"])//40000)
                p["mind"]["skill"]=clamp(p["mind"]["skill"]+gain)
                if self.tick%24==9:
                    fee=self.tp["private_school_daily_fee"] if firm["kind"]=="private_school" else self.tp["municipal_school_daily_fee"]
                    if firm["kind"]=="private_school":
                        if not self._pay_market(uid,firm["account"],fee,family=True):
                            pr["work"]["place"]="public_school-0"
                    else:
                        self._payment("institution",firm["account"],fee)
                continue
            wage=pr["hourly_wage"]
            source="outside-buyer" if firm["kind"] in {"factory","office","depot"} else None
            if source:
                self._payment(source,firm["account"],wage+self.effective_skill(uid)//60)
            if firm["kind"]=="clinic" and pr["profession"]=="doctor":
                patients=[v for v in self._present(work["place"],exclude=[uid]) if v in self.town["care_requests"]
                          and self.persons[v]["body"]["integrity"]<self.tp["care_threshold"]]
                if patients:
                    target=min(patients,key=lambda v:(self.persons[v]["body"]["integrity"],v))
                    self._payment("institution",firm["account"],self.tp["clinic_price"])
                    self._finish_action(uid,"care",target)
                    self.town["care_requests"].pop(target,None)
            paid=self._payment(firm["account"],uid,wage)
            if paid<wage:
                firm["arrears"]+=wage-paid
                self._debt(uid,firm["account"],wage-paid,"unpaid_wage")
            self.environment["service_stock"]+=self.effective_skill(uid)
            gain=self.parameters["learning"]["practice_gain"]*p["traits"]["learning"]*(SCALE-p["mind"]["skill"])//(SCALE*SCALE)
            p["mind"]["skill"]=clamp(p["mind"]["skill"]+gain)

    def _maintenance_tick(self):
        if self.tick%24:
            return
        for b,p in self.town["properties"].items():
            occupied=sum(self.persons[u]["alive"] for u in p["residents"])
            for part in ("pipe","paint"):
                p[part]=max(0,p[part]-self.tp["maintenance_decay"]*occupied)
            if occupied and p["pipe"]<self.tp["pipe_failure_below"]:
                # Real water loss within the core accounting boundary.
                lost=min(self.environment["resource_pool"]["water_ml"],occupied*120)
                self.environment["resource_pool"]["water_ml"]-=lost
                self._sinks["water_ml"]+=lost
                self._event("water_leak",None,None,{"home":b,"lost_ml":lost},
                            [("pipe_condition",p["pipe"]),("occupied_household",occupied)],observers=p["residents"])

    def _property_market(self):
        if self.tick%self.tp["rent_period_hours"] or self.tick==0:
            return
        for uid,p in sorted(self.persons.items()):
            if not p["alive"] or p["age_years"]<18:
                continue
            home=p["home"]
            candidates=[b for b,q in self.town["properties"].items() if not q["residents"] and q["owner"]!=uid]
            if not candidates:
                continue
            funds=self.accounts[uid]
            preference=self._values(uid)["home_comfort"]
            def value(b):
                spec=self.town["buildings"][b]
                return (preference*spec["quality"]//SCALE
                        +(self._preference(uid,"outdoors")//2 if spec["pool"] else 0)
                        +spec["rent"]//3-spec["value"]*350//max(1,funds))
            candidates=[b for b in candidates if funds>=self.town["buildings"][b]["value"]*2]
            if not candidates:
                continue
            b=max(candidates,key=lambda z:(value(z),z))
            prop=self.town["properties"][b]
            price=self.town["buildings"][b]["value"]
            if value(b)>450:
                old=prop["owner"]
                if self._pay_market(uid,old,price):
                    prop["owner"]=uid
                    self._event("property_purchase",uid,old,{"property":b,"price":price,"pool":self.town["buildings"][b]["pool"]},
                                [("liquidity_before",funds),("property_offer_and_preference",{"price":price,"preference":preference})])

    def _after_social_hour(self):
        # Restore the original contracts and the time-qualified individual
        # transition at the same tick boundary, not a second physiology pass.
        self._contracts_and_succession()
        game_links.advance_links(self)

    def validate_input(self, action):
        # The parent social adapter rejected these original mechanisms.
        # Keep the original validator, identities and append-only input book.
        if isinstance(action, dict):
            kind = action.get("kind", action.get("type"))
            if kind == "promise" or (isinstance(kind, str) and kind.startswith("extension.")):
                return GameWorld.validate_input(self, action)
        return super().validate_input(action)

    @classmethod
    def from_snapshot(cls, snapshot, *, migrate_legacy=False):
        if snapshot.get("version") == cls.LEGACY_VERSION:
            if not migrate_legacy:
                raise ValueError("Town snapshot v1: reopen with migrate_legacy=True")
            # Preserve the old contact lists and every running commitment.
            snapshot = {**snapshot, "version": cls.VERSION}
        return super().from_snapshot(snapshot)

    def _before_social_hour(self):
        self._reindex()
        self.town["busy_participants"] = []

    def step(self, actions=None):
        # The old core applies validated player inputs, arrivals, messages,
        # physiology and conservation in its established phase order.
        super().step(actions)
        self._reindex()
        self._settle_debts()
        self._rent()
        self._subscriptions()
        self._restock()
        self._maintenance_tick()
        self._property_market()
        for r in self.town["recent"].values():
            for k in list(r):
                r[k]=max(0,r[k]-18)
        self.assert_invariants()
        return self

    def assert_invariants(self):
        super().assert_invariants()
        if "town" not in self.environment:
            return True
        for b,p in self.town["properties"].items():
            if p["owner"] not in self.accounts or len(set(p["residents"]))!=len(p["residents"]):
                raise AssertionError("Invalid property title or occupancy")
            if any(u not in p["residents"] for u in p["tenants"]):
                raise AssertionError("A tenant has no registered occupancy")
            if any(self.persons[u]["home"]!=b for u in p["residents"]):
                raise AssertionError("Dwelling and resident disagree")
        for uid,p in self.persons.items():
            if p["home"] not in self.town["buildings"]:
                raise AssertionError("Dwelling not on map")
        for j in self.social["journeys"].values():
            if "path" not in j:
                continue
            if any(abs(a[0]-b[0])+abs(a[1]-b[1])!=1 for a,b in zip(j["path"],j["path"][1:])):
                raise AssertionError("Noncontiguous trajectory")
            if j["due"]<=j["depart"]:
                raise AssertionError("Instantaneous journey")
        for o in self.objects.values():
            if "town_type" in o and o["owner"] not in self.accounts:
                raise AssertionError("Object has no owner")
        return True

    def town_summary(self):
        summary={"tick":self.tick,"population":len(self.persons),
                 "alive":sum(p["alive"] for p in self.persons.values()),
                 "buildings":dict(Counter(b["kind"] for b in self.town["buildings"].values())),
                 "professions":dict(Counter(self.profile(u)["profession"] for u in self.persons)),
                 "tenants":sum(len(p["tenants"]) for p in self.town["properties"].values()),
                 "shelter_residents":sum(p["home"]=="shelter-0" for p in self.persons.values() if p["alive"]),
                 "without_roof":sum(p["home"]=="park-0" for p in self.persons.values() if p["alive"]),
                 "property_owners":len({p["owner"] for p in self.town["properties"].values()}),
                 "assets":dict(Counter(o["town_type"] for o in self.objects.values() if o.get("active") and "town_type" in o)),
                 "trade_counts":deepcopy(self.town["trade_counts"]),
                 "routes":self.town["route_count"],"conservation":self.conservation_report(),
                 "event_counts":dict(Counter(e["type"] for e in self.events)),
                 "friendships":sum(self._friend(u,v) for u in self.persons for v in self.persons[u]["relations"] if u<v and self.persons[u]["alive"] and self.persons[v]["alive"]),
                 "romantic_pairs":sum(bool(r.get("romance")) for u,p in self.persons.items() for v,r in p["relations"].items() if u<v),
                 "appointments":dict(Counter(m["status"] for m in self.town["appointments"])),
                 "input_count":len(self.book),"status":"TOWN_PROTOTYPE"}
        return summary


def create_town(seed="town-a",population=166,parameters=None):
    return TownWorld(seed,population,parameters)


def simulate_town(output,seed="town-a",population=166,days=30,actions=None,parameters=None):
    if type(days) is not int or days<0:
        raise ValueError("days must be a nonnegative integer")
    path=Path(output)
    path.mkdir(parents=True,exist_ok=True)
    w=create_town(seed,population,parameters)
    (path/"initial.json").write_bytes(canonical_bytes(w.snapshot()))
    w.schedule_inputs(actions or [])
    with (path/"trajectoires.jsonl").open("w",encoding="utf-8") as track:
        for i in range(days*24):
            if i%2==0:
                track.write(canonical_bytes({"tick":w.tick,"positions":w.positions()}).decode()+"\n")
            w.step()
        track.write(canonical_bytes({"tick":w.tick,"positions":w.positions()}).decode()+"\n")
    (path/"final.json").write_bytes(canonical_bytes(w.snapshot()))
    (path/"livre.json").write_bytes(canonical_bytes(w.book))
    with (path/"evenements.jsonl").open("w",encoding="utf-8") as f:
        for event in w.events:
            f.write(canonical_bytes(event).decode()+"\n")
    (path/"ville.json").write_bytes(canonical_bytes(w.town["buildings"]))
    (path/"carte.txt").write_text(ascii_map(w.town["buildings"],list(w.positions().values())),encoding="utf-8")
    summary=w.town_summary()
    (path/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    return summary
