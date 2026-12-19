"""Small discriminants that isolate one changed contract at a time."""
from copy import deepcopy
from dataclasses import asdict, replace
from fractions import Fraction
from itertools import product

from profile import Seat, Skill, allowed, capacity, crossing, encode_skill, evidence, fingerprint, practice, resume, right, use


def exercise():
    import c
    import h
    import market_fixture as market
    from i_complement import read_permission, validation_state

    rows = []
    scenes = []

    def check(name, actual, expected):
        rows.append({"test": name, "actual": actual, "expected": expected, "pass": actual == expected})

    def rejects(name, evaluation):
        try:
            evaluation()
        except ValueError as exc:
            rows.append({"test": name, "actual": str(exc), "expected": "ValueError", "pass": True})
        else:
            check(name, "accepted", "ValueError")

    groups = [["power"], ["partner", "bench"]]
    for power, partner, bench in product((False, True), repeat=3):
        caps = {name for name, enabled in zip(("power", "partner", "bench"), (power, partner, bench)) if enabled}
        check(f"closure/{sorted(caps)}", allowed(groups, caps), power and (partner or bench))
    check("tree loses second group", "power" in {"power"}, True)
    check("graph retains second group", allowed(groups, {"power"}), False)
    check("free would admit empty", allowed([], set()), True)

    for budget, equipment, staffing in product((0, 1), repeat=3):
        check(f"training capacity/{budget}/{equipment}/{staffing}",
              list(capacity(["ana", "bo"], budget, equipment, staffing)), ["ana"] if budget * equipment * staffing else [])
    initial = Skill(Fraction(1, 4), 0, 9, 0)
    seat = Seat("a1", "ana", 2, 4, 0)
    seen = set()
    for label, now, done, equipped, permitted, why in [
        ("cancelled", 2, False, True, True, "practice_unavailable"),
        ("too_early", 1, True, True, True, "practice_unavailable"),
        ("no_instrument", 2, True, False, True, "practice_unavailable"),
        ("no_right", 2, True, True, False, "practice_unavailable"),
        ("expired_seat", 4, True, True, True, "practice_unavailable"),
    ]:
        old, refused = practice(seat, initial, now, done, equipped, permitted, seen)
        check("practice/" + label, [encode_skill(old), refused, list(seen)], [encode_skill(initial), why, []])
    current, first = practice(seat, initial, 2, True, True, right("ana", "practice", "N", "seat", 2), seen)
    check("first completion", [str(current.score), first], ["1/2", "completed"])
    check("duplicate practice", practice(seat, current, 2, True, True, True, seen)[1], "already_consumed")
    view = {"eligible_follow_on": current.score >= Fraction(1, 2), "skill_version": current.version}
    check("view is not reservation", practice(None, current, 3, True, True, True, seen)[1], "new_enrollment_required")
    stale = Seat("a2", "ana", 3, 5, 0)
    check("stale follow-on", practice(stale, current, 3, True, True, True, seen)[1], "stale_skill")
    fresh = replace(stale, skill_version=current.version)
    next_skill, second = practice(fresh, current, 3, True, True, True, seen)
    check("new reservation performs cycle", [str(next_skill.score), second], ["2/3", "completed"])
    check("expired skill", practice(Seat("a3", "ana", 40, 42, 2), next_skill, 40, True, True, True, seen)[1], "stale_skill")
    scenes.append({"scene": "apprenticeship", "view": view, "eligible_action": "demander une deuxième place",
                   "refusal": "sans nouvelle inscription", "consequence": encode_skill(next_skill)})

    check("mandate before expiry", right("ana", "practice", "N", "seat", 2, expiry=3), True)
    check("expired mandate", right("ana", "practice", "N", "seat", 3, expiry=3), False)
    check("revoked mandate", right("ana", "practice", "N", "seat", 2, revoked=2), False)
    check("claimed is not recognized", right("ana", "practice", "N", "seat", 2, recognized=False), False)
    snap = {"version": 2, "permission": None, "source_owner": "P05-G"}
    check("unknown stays unknown", read_permission(snap, 2), None)
    rejects("stale rights", lambda: read_permission(snap, 1))
    rejects("wrong rights owner", lambda: read_permission(snap | {"source_owner": "P06"}, 2))

    item = c.Receipt("origin", "peer", "method", "engineering", True, 2, 3)
    rejects("notice cannot be read early", lambda: c.evidence_accept((), item, 2))
    received, accepted = c.evidence_accept((), item, 3)
    check("notice becomes addressable", accepted, True)
    check("duplicate receipt", c.evidence_accept(received, item, 3)[1], False)
    a = evidence("1", 1, "lab-a", "shared", "positive")
    duplicate = evidence("2", 2, "lab-b", "shared", "positive")
    independent = evidence("3", 3, "lab-c", "different", "positive")
    negative = evidence("4", 4, "lab-d", "new", "negative")
    check("shared provenance", validation_state([a, duplicate])["status"], "CANDIDATE")
    check("corroboration", validation_state([a, duplicate, independent])["status"], "SUPPORTED_UNDER_FIXTURE_POLICY")
    check("contradiction", validation_state([a, independent, negative])["status"], "CONTESTED")

    for skill, instrument, permitted, operational, maintained, demand in product((False, True), repeat=6):
        result = use(["method"], skill, instrument, permitted, operational, maintained, demand)
        check(f"use/{skill}{instrument}{permitted}{operational}{maintained}{demand}", result["adopted"],
              skill and instrument and permitted and operational and maintained and demand)
    check("archive only", use(["method"], False, True, True, True, True, True)["reason"], "competence")
    check("no demand", use(["method"], True, True, True, True, True, False)["reason"], "no_current_demand")

    # Exact same margins, distinct joint assignment. The passive compact view is exact on its own domain.
    joint_a = {"ana": {"qualification": True, "mandate": True}, "bo": {"qualification": False, "mandate": False}}
    joint_b = {"ana": {"qualification": True, "mandate": False}, "bo": {"qualification": False, "mandate": True}}
    def view(roster):
        return {k: sum(p[k] for p in roster.values()) for k in ("qualification", "mandate")}
    def joint(roster):
        return sorted(person for person, rights in roster.items() if all(rights.values()))
    check("cohort passive margins", view(joint_a), view(joint_b))
    check("cohort intervention rejects equal margins", [joint(joint_a), joint(joint_b)], [["ana"], []])
    anchored = {"margins": view(joint_a), "eligible": joint(joint_a)}
    check("anchored projection agrees on declared eligibility", anchored["eligible"], joint(joint_a))

    source = {"remaining": "3/2", "elapsed": "0", "event_time": None}
    part = crossing(source, Fraction(1, 2), 1)
    pause = crossing(part, 2, 0)
    check("pause retains threshold residual", [part["remaining"], pause["remaining"]], ["1", "1"])
    final = crossing(pause, 1, 1)
    check("resume retains elapsed time and normalizes terminal residual", final,
          {"remaining": "0", "elapsed": "7/2", "event_time": "7/2"})
    for n in (1, 2, 3, 5, 8, 13):
        state = source
        for _ in range(2 * n):
            if state["event_time"] is None:
                state = crossing(state, Fraction(1, n), 1)
        check(f"anchored rate partition/{n}", state, crossing(source, 2, 1))

    order = {"id": "delivery", "buyer": "b", "seller": "s", "currency": "X",
             "good": "food", "qty": 2, "price": 3, "authorized": True}
    rival = order | {"id": "other", "buyer": "c"}
    book = market.open_book()
    priority = ["delivery", "other"]
    proposal = market.propose(book, [order, rival], priority)
    check("reservation under permutation", market.propose(book, [rival, order], priority), proposal)
    check("shared slot reserved once", list(proposal["selected"]), ["delivery"])
    check("without tie policy no winner", market.propose(book, [order, rival])["status"], "nonunique")
    book = market.commit_batch(book, "reserve", 0, [order, rival], proposal, priority)
    transport = h.Transport(0, {"route": h.Link("warehouse", "atelier", 3, 3, 2, 0)},
                            {"delivery": ("warehouse", 2)}, {}, 10)
    transport, dispatch = transport.admit("delivery", ("route",), right("agent", "dispatch", "N", "delivery", 0))
    check("dispatch", dispatch, "committed")
    book = market.step(book, "dispatch", book["version"], 0, "delivery", "dispatch", True)
    moving = transport.advance()
    stopped = moving.toggle("route", False).advance().advance()
    check("interruption freezes trip progress", stopped.trips["delivery"].remaining, moving.trips["delivery"].remaining)
    check("interruption preserves mass", stopped.mass(), moving.mass())
    check("unarrived movement still transit", book["orders"]["delivery"]["state"], "transit")
    snap = {"keys": {"funds": {"owner": "P05-F", "epoch": 1}, "trip": {"owner": "P05-H", "epoch": 1}},
            "funds": book, "trip": asdict(stopped), "pending": {"id": "delivery", "remaining": 2}}
    digest = fingerprint(snap)
    recovered = resume(snap, digest)
    check("complete serialized checkpoint", fingerprint(recovered), digest)
    for label in ("key", "pending", "remaining"):
        bad = deepcopy(snap)
        if label == "key":
            bad["keys"].pop("trip")
        elif label == "pending":
            bad.pop("pending")
        else:
            bad["trip"]["trips"]["delivery"]["remaining"] = 1
        rejects("tampered checkpoint/" + label, lambda bad=bad: resume(bad, digest))
    wrong_owner = deepcopy(snap)
    wrong_owner["keys"]["funds"]["owner"] = "P05-H"
    rejects("foreign authority with matching digest", lambda: resume(wrong_owner, fingerprint(wrong_owner)))
    mixed = deepcopy(snap)
    mixed["keys"]["funds"]["epoch"] = 2
    rejects("mixed transfer with matching digest", lambda: resume(mixed, fingerprint(mixed)))
    restored = h.Transport(recovered["trip"]["tick"],
                          {key: h.Link(**item) for key, item in recovered["trip"]["links"].items()},
                          {},
                          {key: h.Transit(**(item | {"route": tuple(item["route"])}))
                           for key, item in recovered["trip"]["trips"].items()},
                          recovered["trip"]["energy"], recovered["trip"]["lost"])
    arrival = restored.toggle("route", True).advance().advance()
    direct = transport.advance().advance().advance()
    check("interruption shifts effective arrival", [direct.tick, arrival.tick], [3, 5])
    check("arrival custody attestation", list(arrival.custody["delivery"]), ["atelier", 2])
    book = market.step(recovered["funds"], "arrive", book["version"], arrival.tick, "delivery", "deliver", True)
    check("settlement once", [book["money"]["s|X"], book["stock"]["b|food"]], [6, 2])
    rejects("duplicate settlement", lambda: market.step(book, "arrive", book["version"], arrival.tick,
                                                       "delivery", "deliver", True))
    scenes.append({"scene": "atelier", "action": "maintenir la réservation et attendre la réouverture",
                   "observable": {"arrival": arrival.tick, "delivered": 2, "paid": 6},
                   "closed_link_read_is_not_arrival": True})
    return rows, scenes
