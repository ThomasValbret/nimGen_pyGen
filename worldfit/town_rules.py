"""Versioned, synthetic game conventions for the procedural town.

An object type declares components and affordances. It does not own a special
decision formula. Numeric values are design parameters, not French statistics.
All random roots are addressed by semantic ID, not by iteration order.
"""
from __future__ import annotations

import hashlib
import json

S = 1000
LOT = 8
WALK_CELLS_PER_HOUR = 96
CELL_METRES = 25
TOPICS = ("food", "music", "screen", "games", "art", "outdoors", "technology",
          "appearance", "collecting", "social", "tools", "controlled")

# price is in integer game tokens; mass in grams; durability in 0..1000.
# Affordances are references to shared operations, never embedded code.
CATALOG = {
    "apple": {"price": 5, "mass_g": 160, "durability": 200, "topic": "food",
              "energy_kj": 300, "affordances": ["eat", "store", "give"], "wear": 0},
    "bread": {"price": 12, "mass_g": 400, "durability": 200, "topic": "food",
              "energy_kj": 1600, "affordances": ["eat", "store", "give"], "wear": 0},
    "smartphone": {"price": 700, "mass_g": 180, "durability": 950, "topic": "technology",
                   "affordances": ["message", "browse_media", "store", "give"], "wear": 1},
    "television": {"price": 1200, "mass_g": 8500, "durability": 950, "topic": "screen",
                   "affordances": ["watch", "store", "give"], "wear": 1},
    "board_game": {"price": 95, "mass_g": 900, "durability": 850, "topic": "games",
                   "affordances": ["play", "store", "give"], "wear": 2},
    "book": {"price": 35, "mass_g": 350, "durability": 800, "topic": "art",
             "affordances": ["read", "store", "give"], "wear": 1},
    "ornament": {"price": 70, "mass_g": 450, "durability": 1000, "topic": "collecting",
                 "affordances": ["display", "store", "give"], "wear": 0},
    "painting": {"price": 280, "mass_g": 1600, "durability": 900, "topic": "art",
                 "affordances": ["display", "store", "give"], "wear": 0},
    "jacket": {"price": 150, "mass_g": 600, "durability": 850, "topic": "appearance",
               "affordances": ["wear", "store", "give"], "wear": 2},
    "repair_kit": {"price": 85, "mass_g": 1100, "durability": 800, "topic": "tools",
                   "affordances": ["repair", "store", "give"], "wear": 25},
    "pistol": {"price": 1600, "mass_g": 900, "durability": 900, "topic": "controlled",
               "affordances": ["store", "display"], "wear": 0, "controlled": True},
}
# All roles and institutions are fictional. Medicine uses existing game care.
SECTORS = {
    "public_school": ("teacher", 32, 7, 16, 5, 550),
    "private_school": ("teacher", 42, 8, 17, 5, 600),
    "clinic": ("doctor", 78, 8, 16, 7, 780),
    "bank": ("bank_clerk", 36, 9, 17, 5, 500),
    "bar": ("bartender", 22, 14, 23, 6, 250),
    "cinema": ("projectionist", 24, 13, 22, 6, 280),
    "leisure": ("host", 24, 12, 21, 6, 250),
    "grocer": ("shopkeeper", 20, 7, 16, 6, 200),
    "retail": ("shopkeeper", 22, 10, 19, 6, 250),
    "workshop": ("repairer", 32, 7, 15, 5, 430),
    "office": ("office_worker", 40, 8, 17, 5, 430),
    "factory": ("operator", 25, 6, 14, 6, 150),
    "depot": ("logistician", 25, 5, 13, 6, 250),
}
LEISURE = {
    "bar": {"topic": "social", "price": 18, "hours": (14, 23), "min_age": 18, "capacity": 16},
    "cinema": {"topic": "screen", "price": 22, "hours": (13, 22), "min_age": 6, "capacity": 28},
    "leisure": {"topic": "games", "price": 8, "hours": (12, 21), "min_age": 6, "capacity": 20},
    "park": {"topic": "outdoors", "price": 0, "hours": (7, 21), "min_age": 0, "capacity": 50},
}
PARAMETERS = {
    "status": "UNMEASURED_GAME_CONVENTIONS",
    "rent_period_hours": 7 * 24, "rent_grace_periods": 2,
    "subscription_period_hours": 7 * 24, "subscription_price": 35,
    "bank_loan_limit": 8000, "bank_repayment_period_hours": 7 * 24,
    "market_restock_period_hours": 24, "warehouse_delay_hours": 4,
    "food_target_kj": 14000, "water_target_ml": 6000,
    "care_threshold": 750, "clinic_price": 45,
    "max_free_activity_hours": 2, "sleep_fatigue": 720,
    "social_contact_gain": 85, "social_attraction_gain": 35,
    "object_resale_fraction": 650, "max_carry_g": 12000,
    "maintenance_decay": 2, "pipe_failure_below": 220,
    "maintenance_cost": 45, "private_school_daily_fee": 30,
    "municipal_school_daily_fee": 22,
    "initial_firm_reserve": 16000, "initial_outside_reserve": 600000,
    "initial_bank_reserve": 400000, "initial_treasury": 600000,
}


def draw(seed, *address, lo=0, hi=999):
    if lo > hi:
        raise ValueError("Invalid draw bounds")
    data = json.dumps([str(seed), *address], ensure_ascii=False,
                      sort_keys=True, separators=(",", ":")).encode()
    return lo + int.from_bytes(hashlib.sha256(data).digest(), "big") % (hi - lo + 1)


def layout(buildings):
    """Place parcels on an orthogonal street network. Doors lie on road cells."""
    result = {}
    cols = 10
    for i, b in enumerate(buildings):
        x, y = (i % cols) * LOT, (i // cols) * LOT
        w, h = b["width"], b["height"]
        if not (1 <= w < LOT and 1 <= h < LOT):
            raise ValueError("Footprint outside parcel")
        result[b["id"]] = {**b, "x": x + 1, "y": y + 1,
                           "door": [x + 1, y], "lot": [x, y]}
    return result


def route(a, b):
    """A reproducible contiguous route on roads; endpoints are building doors."""
    x, y = a
    tx, ty = b
    points = [[x, y]]
    def walk_to(nx, ny):
        nonlocal x, y
        while x != nx:
            x += 1 if nx > x else -1
            points.append([x, y])
        while y != ny:
            y += 1 if ny > y else -1
            points.append([x, y])
    if y == ty:
        walk_to(tx, ty)
    else:
        walk_to(x - x % LOT, y)
        walk_to(x, ty)
        walk_to(tx, ty)
    return points


def travel_hours(points):
    return max(1, (len(points) - 1 + WALK_CELLS_PER_HOUR - 1) // WALK_CELLS_PER_HOUR)


def point_at(points, depart, due, tick):
    return points[min(len(points) - 1, max(0, tick - depart) * (len(points) - 1) // max(1, due - depart))]


def utility(preference, need, quality, status, owned, cost, funds):
    """Shared marginal desire, not a behaviour assigned to a named person/item.

    Negative preference is real aversion. Cost is normalized against liquid
    funds, so a good's accessibility and desire are separate facts.
    """
    benefit = preference + need + quality // 5 + status // 5 - owned * 260
    burden = cost * 400 // max(1, funds) + (300 if cost > funds else 0)
    return {"desire": benefit, "purchase": benefit - burden,
            "affordable": funds >= cost, "burden": burden}


def generate(seed, population=166):
    """Produce the t0 root specification, not future events or player inputs.

    Generated family structure, education and resources affect job allocation
    and housing. All subsequent contacts/transactions must be executed.
    """
    if type(population) is not int or population < 6:
        raise ValueError("Town requires at least six residents")
    persons, buildings, households = [], [], {}
    i = 0
    while i < population:
        hid = f"home-{len(households):03d}"
        means = draw(seed, hid, "family_means")
        remaining = population - i
        n = min(remaining, draw(seed, hid, "size", lo=1, hi=5))
        adults = 1 if n == 1 else 2
        ids = [f"person-{j:04d}" for j in range(i, i + n)]
        parents, kids = ids[:adults], ids[adults:]
        width = 3 + means // 250
        height = 3 + means // 330
        buildings.append({"id": hid, "kind": "home", "width": width, "height": height,
                          "capacity": max(n, width), "quality": 300 + means * 7 // 10,
                          "pool": means > 900, "rent": 95 + width * height * 8,
                          "value": 5000 + width * height * 1100})
        households[hid] = {"members": ids, "parents": parents, "means": means}
        for j, uid in enumerate(ids):
            adult = j < adults
            age = draw(seed, uid, "age", lo=28, hi=68) if adult else draw(seed, uid, "child_age", lo=4, hi=17)
            education = min(S, (means + draw(seed, uid, "education")) // 2 + (150 if adult else 0))
            personal = draw(seed, uid, "personal_means", lo=0, hi=1300)
            money = max(0, means * means // 60 + personal - 500) if adult else draw(seed, uid, "pocket", lo=0, hi=45)
            interests = [draw(seed, uid, "interest", topic) for topic in TOPICS]
            values = {k: draw(seed, uid, "disposition", k, lo=150, hi=900) for k in (
                "affiliation", "honesty", "directness", "privacy", "curiosity", "commitment",
                "parental_care", "romantic_openness", "home_comfort", "independence")}
            persons.append({"id": uid, "name": f"Habitant {i+j+1:03d}", "age": age, "home": hid,
                            "spouse": (parents[1-j] if adults == 2 and adult else None),
                            "children": kids if adult else [], "parents": [] if adult else parents,
                            "money": money, "interests": interests, "values": values,
                            "education": education, "profession": "unemployed" if adult else "student",
                            "work": {"active": False, "place": hid, "start": 8, "end": 16, "weekdays": [0,1,2,3,4]},
                            "hourly_wage": 0})
        i += n
    # Finite housing alternatives, not generated by a decision to leave.
    for j in range(max(4, len(households) // 8)):
        bid = f"vacant-{j:03d}"
        luxury = draw(seed, bid, "quality")
        width, height = 3 + luxury // 250, 3 + luxury // 330
        buildings.append({"id": bid, "kind": "home", "width": width, "height": height,
                          "capacity": width, "quality": 350 + luxury * 6 // 10, "pool": luxury >= 850,
                          "rent": 100 + width * height * 8, "value": 5000 + width * height * 1100})
    sectors = [("public_school", 1), ("private_school", 1), ("clinic", 1), ("bank", 1),
               ("bar", 2), ("cinema", 1), ("leisure", 1), ("grocer", 3), ("retail", 3),
               ("workshop", 2), ("office", 2), ("factory", 1), ("depot", 1), ("park", 1), ("shelter", 1)]
    for kind, count in sectors:
        for j in range(count):
            bid = f"{kind}-{j}"
            buildings.append({"id": bid, "kind": kind, "width": 5 + draw(seed, bid, "width", lo=0, hi=2),
                              "height": 5 + draw(seed, bid, "height", lo=0, hi=2),
                              "capacity": LEISURE.get(kind, {}).get("capacity", 32),
                              "quality": draw(seed, bid, "quality", lo=450, hi=900), "pool": False})
    places = layout(buildings)
    adults = [p for p in persons if p["age"] >= 18]
    firms = {}
    vacancies = []
    # Seats follow local demand. A small population can lack specialized staff;
    # no doctor is created after illness merely to satisfy the narrative.
    sizes = {"clinic": 3, "public_school": max(2, population // 35),
             "private_school": 2, "bank": 2, "bar": 3, "cinema": 3,
             "leisure": 2, "grocer": 4, "retail": 3, "workshop": 4,
             "office": 9, "factory": 15, "depot": 4}
    for bid, b in places.items():
        kind = b["kind"]
        if kind not in SECTORS:
            continue
        role, base, start, end, days, threshold = SECTORS[kind]
        firms[bid] = {"account": "firm:" + bid, "kind": kind, "employees": [],
                      "markup": draw(seed, bid, "markup", lo=850, hi=1450),
                      "arrears": 0, "daily_sales": 0}
        for j in range(sizes[kind]):
            st, en = start, end
            if kind == "clinic":
                st, en = ((0,8), (8,16), (16,24))[j % 3]
            elif j % 3 == 2:
                st, en = min(15, start + 2), min(24, end + 2)
            offset = draw(seed, bid, j, "week_offset", lo=0, hi=6)
            week = sorted((offset + k) % 7 for k in range(days))
            vacancies.append({"id": f"{bid}/seat-{j}", "place": bid, "role": role,
                              "base_wage": base, "min_education": threshold,
                              "start": st, "end": en, "weekdays": week, "employee": None})
    # Scarce professional positions filled before generalist roles, by prior
    # education and fit. A specialized position may remain vacant.
    free = {p["id"]: p for p in adults}
    for slot in sorted(vacancies, key=lambda x: (-x["min_education"], x["id"])):
        if not free:
            break
        candidates = [p for p in free.values() if p["education"] >= slot["min_education"]]
        if not candidates:
            continue
        p = max(candidates, key=lambda q: (q["education"] + draw(seed, q["id"], slot["role"], lo=0, hi=180), q["id"]))
        assign_job(p, slot, firms)
        del free[p["id"]]
    for p in persons:
        if p["age"] < 18:
            # Wealth influences eligibility; both school types have real fees.
            family = households[p["home"]]["means"]
            school = "private_school-0" if family > 720 else "public_school-0"
            p["work"] = {"active": True, "place": school, "start": 8, "end": 15, "weekdays": [0,1,2,3,4]}
    # Land tenure is a t0 fact. Poorer residents tend to rent; wealthy
    # households may hold multiple dwellings. No duplicate title.
    ranked = sorted(adults, key=lambda p: (-p["money"], p["id"]))
    ownership = {}
    for bid, b in places.items():
        if b["kind"] != "home":
            continue
        h = households.get(bid)
        residents = h["members"] if h else []
        if h and h["means"] >= 570:
            owner = h["parents"][0]
        else:
            top = ranked[:max(1, len(ranked)//8)]
            owner = top[draw(seed, bid, "landlord", lo=0, hi=len(top)-1)]["id"]
        ownership[bid] = {"owner": owner, "tenants": residents if owner not in residents else [],
                          "residents": residents, "arrears": 0, "missed_periods": 0,
                          "pipe": draw(seed, bid, "pipe", lo=180, hi=1000),
                          "paint": draw(seed, bid, "paint", lo=250, hi=1000)}
    return {"persons": persons, "buildings": places, "households": households,
            "firms": firms, "vacancies": vacancies, "properties": ownership,
            "status": "SYNTHETIC_PROCEDURAL_T0", "initial_inputs": []}


def assign_job(person, slot, firms):
    if slot["employee"] is not None:
        raise ValueError("Seat already occupied")
    slot["employee"] = person["id"]
    person["profession"] = slot["role"]
    person["hourly_wage"] = slot["base_wage"] * (600 + person["education"]) // S
    person["work"] = {"active": True, "place": slot["place"], "start": slot["start"],
                      "end": slot["end"], "weekdays": list(slot["weekdays"])}
    firms[slot["place"]]["employees"].append(person["id"])


def ascii_map(places, positions):
    """Render same geometry used by the movement kernel, not a decorative map."""
    width = max(v["x"] + v["width"] for v in places.values()) + 1
    height = max(v["y"] + v["height"] for v in places.values()) + 1
    grid = [["+" if x % LOT == y % LOT == 0 else
             "." if x % LOT == 0 or y % LOT == 0 else " "
             for x in range(width)] for y in range(height)]
    symbols = {"home":"H", "clinic":"M", "bank":"B", "bar":"b", "cinema":"C",
               "public_school":"E", "private_school":"e", "grocer":"G", "retail":"V",
               "office":"O", "factory":"U", "workshop":"A", "depot":"D",
               "park":"P", "leisure":"J", "shelter":"S"}
    for b in places.values():
        for y in range(b["y"], b["y"] + b["height"]):
            for x in range(b["x"], b["x"] + b["width"]):
                grid[y][x] = symbols.get(b["kind"], "#")
        x, y = b["door"]
        grid[y][x] = "d"
    for x, y in positions:
        if 0 <= y < height and 0 <= x < width:
            grid[y][x] = "@" if grid[y][x] != "@" else "*"
    return "\n".join("".join(row) for row in grid)
