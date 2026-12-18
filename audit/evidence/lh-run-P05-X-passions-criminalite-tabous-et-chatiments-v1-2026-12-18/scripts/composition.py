"""Contrats exécutés dans une fixture fictive indépendante du moteur de production."""

import hashlib
import itertools
import math
import json
from collections import Counter


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def state_hash(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def addressed_draw(seed, occurrence, purpose):
    address = canonical([seed, occurrence, purpose])
    bits = hashlib.sha256(address.encode()).digest()[:8]
    return (int.from_bytes(bits, "big") >> 11) / 2**53


def interests(time_minutes, preferred_minutes, preference, satisfaction, alpha):
    minutes = min(time_minutes, preferred_minutes)
    revised = preference + alpha * (satisfaction - preference) if minutes else preference
    return {"practice_minutes": minutes, "free_minutes": time_minutes - minutes,
            "preference": revised, "satisfaction": satisfaction if minutes else None}


def permission(token, actor, purpose, tick):
    return bool(token and token["holder"] == actor and token["purpose"] == purpose
                and token["start"] <= tick < token["end"] and not token["revoked"])


def decide(physical, allowed, opportunity_value, competing_value):
    options = ["activity"] if physical and allowed else []
    selected = "activity" if options and opportunity_value > competing_value else "wait"
    return {"physical": physical, "allowed": allowed, "options": options, "selected": selected}


def norm_response(rule, expected, conviction, public_signal, coefficient):
    expectation = expected + coefficient * (public_signal - expected)
    practice_allowed = rule == "permitted"
    return {"expectation": expectation, "conviction": conviction, "practice_allowed": practice_allowed}


def pending_projection(events):
    executed = {row["case"] for row in events if row["kind"] == "execution"}
    return sorted(
        (row["case"], row["due"], row["end"])
        for row in events if row["kind"] == "decision" and row["case"] not in executed
    )


def timeline(proposals, seed, report_probability, until, restored=None, inspect=False):
    """Les faits, observations, qualification et dénouement restent des événements distincts."""
    start = restored["tick"] if restored else 0
    events = list(restored["events"]) if restored else []
    for tick in range(start, until):
        if inspect:
            player_view(events)
        for proposal in sorted(proposals, key=lambda row: (row["tick"], row["case"], row["kind"], row["producer"], row.get("witness", ""))):
            if proposal["tick"] != tick:
                continue
            case, kind = proposal["case"], proposal["kind"]
            authority = {"fact": "protection", "decision": "justice",
                         "appeal": "recourse", "repair": "support", "testimony": "witness"}[kind]
            if proposal["producer"] != authority:
                continue
            if any(row["case"] == case and row["kind"] == kind
                   and row.get("witness") == proposal.get("witness") for row in events):
                raise ValueError(f"Double émission autoritative pour {case}/{kind}")
            if kind != "fact" and not any(row["case"] == case and row["kind"] == "fact" for row in events):
                raise ValueError(f"Affaire sans événement de référence: {case}")
            if kind == "appeal" and not any(row["case"] == case and row["kind"] == "decision" for row in events):
                raise ValueError(f"Recours sans décision: {case}")
            events.append(proposal)
            if kind == "fact":
                draw = addressed_draw(seed, case, "observation")
                events.append({"kind": "signal_test", "draw": draw, "tick": tick, "case": case})
                if draw < report_probability:
                    events.append({"kind": "report", "tick": tick, "case": case})
        for case, due, end in pending_projection(events):
            if tick >= due:
                events.append({"kind": "execution", "tick": tick, "case": case, "end": end})
    return {"tick": until, "events": events}


def player_view(events):
    return [dict(row) for row in events if row["kind"] in {"report", "decision", "appeal", "execution"}]


def summaries(state):
    events = state["events"]
    count = Counter(row["kind"] for row in events)
    outstanding = pending_projection(events)
    restrict = [row for row in events if row["kind"] == "execution"
                and row["tick"] <= state["tick"] < row["end"]]
    return {"facts": count["fact"], "reports": count["report"], "appeals": count["appeal"],
            "executions": count["execution"], "pending": outstanding,
            "damages": sum(row["damage"] for row in events if row["kind"] == "fact"),
            "repair": sum(row["amount"] for row in events if row["kind"] == "repair"),
            "restricted": len(restrict)}


def cutoff_response(joint):
    return sum(row["trust"] and row["reachable"] for row in joint)


def experiment_rows(calibration):
    rows = []

    def compare(identifier, criterion, observed, condition):
        rows.append({"id": identifier, "result": "PASS" if condition else "FAIL",
                     "criterion": criterion, "observed": observed})

    def output_slope(output):
        models = calibration[output]
        return next(row["coefficients"] for row in models["models"] if row["family"] == models["retained"])

    gain, loss = output_slope("preference")
    match = interests(60, 30, 0.6, 0.9, gain)
    setback = interests(60, 30, 0.6, -0.5, loss)
    constrained = interests(0, 30, 0.6, 0.9, gain)
    compare("X-P01", "Profils réservés sous le seuil et un témoin de reprise",
            {"progression": match, "rmse_pass": calibration["preference"]["validation"]},
            calibration["preference"]["validation"] and match["preference"] > 0.6)
    compare("X-P02", "Préférence persistante après baisse de satisfaction", setback,
            setback["satisfaction"] < 0 < setback["preference"])
    compare("X-P03", "Suppression du créneau seule, minutes conservées et état préservé",
            [match, constrained], constrained["preference"] == 0.6
            and match["practice_minutes"] + match["free_minutes"] == 60
            and constrained["practice_minutes"] + constrained["free_minutes"] == 0)
    repetition, absence = output_slope("habitude")
    habits = {"motif": 0.55, "contexte_pratique": .75 + repetition * .25,
              "contexte_interrompu": .75 - absence * .75, "nouveau_contexte": 0.0}
    compare("X-P04", "Changement de contexte à motif constant", habits,
            calibration["habitude"]["validation"]
            and habits["contexte_pratique"] > habits["contexte_interrompu"] > habits["nouveau_contexte"])

    controls = [decide(True, True, 2, 1), decide(True, False, 2, 1),
                decide(False, True, 2, 1), decide(True, True, 0, 1), decide(True, True, 2, 3)]
    compare("X-C01", "Droit et faisabilité portent des effets distincts", controls,
            controls[0]["selected"] == "activity" and all(row["selected"] == "wait" for row in controls[1:])
            and controls[1]["physical"] and not controls[1]["allowed"])
    token = {"holder": "personnage", "purpose": "jeu", "start": 2, "end": 5, "revoked": False}
    checks = [permission(t, actor, purpose, tick) for t, actor, purpose, tick in (
        (token, "personnage", "jeu", 2), (token, "autre", "jeu", 2), (None, "personnage", "jeu", 2),
        (token, "personnage", "jeu", 5), (token, "personnage", "soin", 3),
        ({**token, "revoked": True}, "personnage", "jeu", 3))]
    compare("consentement", "Accord adressé, borné, révocable", checks, checks == [True, False, False, False, False, False])

    proposals = [
        {"case": "affaire-1", "tick": 0, "kind": "fact", "producer": "protection", "damage": 5},
        {"case": "affaire-1", "tick": 1, "kind": "decision", "producer": "justice", "due": 3, "end": 5},
        {"case": "affaire-1", "tick": 1, "kind": "decision", "producer": "protection", "due": 1, "end": 7},
        {"case": "affaire-1", "tick": 4, "kind": "appeal", "producer": "recourse", "classification": "révisée"},
        {"case": "affaire-1", "tick": 4, "kind": "repair", "producer": "support", "amount": 2},
    ]
    baseline = timeline(proposals, "fixture-0", 1.0, 6)
    silent = timeline(proposals, "fixture-0", 0.0, 6)
    reading = timeline(proposals, "fixture-0", 1.0, 6, inspect=True)
    mid = timeline(proposals, "fixture-0", 1.0, 2)
    resumed = timeline(proposals, "fixture-0", 1.0, 6, json.loads(canonical(mid)))
    deadline = timeline(proposals, "fixture-0", 1.0, 4)
    summaries_set = {name: summaries(state) for name, state in
                     {"baseline": baseline, "silent": silent, "mid": mid, "deadline": deadline}.items()}
    report = summaries_set["baseline"]
    compare("X-C02", "Lecture pure et projection filtrée", {"hash_baseline": state_hash(baseline),
            "hash_reading": state_hash(reading), "vue": player_view(baseline["events"])},
            baseline == reading and not any(row["kind"] == "fact" for row in player_view(baseline["events"])))
    compare("X-C03", "Recours émis sans mutation du fait", baseline["events"],
            report["appeals"] == 1 and baseline["events"][0] == mid["events"][0])
    compare("X-C04", "Réparation partielle et dommage historique indépendant", report,
            report["repair"] == 2 and report["damages"] == 5)
    compare("X-M01", "Signalement varie sous occurrence constante", summaries_set,
            report["facts"] == summaries_set["silent"]["facts"] == 1
            and report["reports"] == 1 and summaries_set["silent"]["reports"] == 0)
    conflicting = [
        {"case": "affaire-1", "tick": 2, "kind": "testimony", "producer": "witness",
         "witness": "A", "statement": "observé"},
        {"case": "affaire-1", "tick": 2, "kind": "testimony", "producer": "witness",
         "witness": "B", "statement": "contesté"},
    ]
    other = timeline([*proposals, *conflicting], "fixture-0", 1.0, 6)
    stored_testimonies = [row for row in other["events"] if row["kind"] == "testimony"]
    other_permuted = timeline([*reversed(conflicting), *reversed(proposals)], "fixture-0", 1.0, 6)
    compare("X-M02", "Témoignages contradictoires conservés et fait identique",
            {"testimonies": stored_testimonies, "fact_before": baseline["events"][0],
             "fact_after": other["events"][0]},
            len(stored_testimonies) == 2 and other["events"][0] == baseline["events"][0]
            and other_permuted == other)
    without_support = timeline([p for p in proposals if p["kind"] != "repair"], "fixture-0", 1.0, 6)
    with_support_only = timeline([p for p in proposals if p["kind"] in {"fact", "repair"}],
                                 "fixture-0", 1.0, 6)
    interventions = [summaries(s) for s in (without_support, with_support_only, baseline)]
    compare("X-S04", "Conséquences procédurales et matérielles séparées sous trois traitements",
            interventions, [row["repair"] for row in interventions] == [0, 2, 2]
            and [row["executions"] for row in interventions] == [1, 0, 1]
            and {row["damages"] for row in interventions} == {5})
    compare("X-S01", "Décision pendante avant échéance, puis une seule exécution", summaries_set,
            summaries_set["mid"]["pending"] == [("affaire-1", 3, 5)]
            and summaries_set["mid"]["executions"] == 0 and report["executions"] == 1)
    compare("X-S05", "Restriction bornée et fichier de reprise sans perte", summaries_set,
            summaries_set["deadline"]["restricted"] == 1 and report["restricted"] == 0 and baseline == resumed)
    permuted = {state_hash(timeline(order, "fixture-0", 1.0, 6)) for order in itertools.permutations(proposals)}
    try:
        timeline([*proposals, proposals[1]], "fixture-0", 1.0, 6)
        rejected = False
    except ValueError:
        rejected = True
    compare("X-A01", "Proposition concurrente non autoritative et doublon réel refusé dans le banc",
            {"permutations": math.factorial(len(proposals)), "hashes": sorted(permuted),
             "duplicate_rejected": rejected}, permuted == {state_hash(baseline)} and rejected)

    beta = output_slope("attente_descriptive")[0]
    norms = [norm_response("permitted", .4, .2, .8, beta),
             norm_response("permitted", .4, .2, .3, beta),
             norm_response("permitted", .4, .8, .8, beta),
             norm_response("forbidden", .4, .2, .8, beta)]
    compare("X-N01", "À pratique de référence constante, information différente par groupe", norms,
            calibration["attente_descriptive"]["validation"] and norms[0]["expectation"] > norms[1]["expectation"])
    compare("X-N02", "Adhésions différentes à observations identiques", norms,
            norms[0]["conviction"] != norms[2]["conviction"] and norms[0]["expectation"] == norms[2]["expectation"])
    affiliations = {"personnage": {"atelier", "foyer"}, "voisine": {"foyer"}}
    reference_signals = {"atelier": .8, "foyer": .3}
    simultaneous = {group: norm_response("permitted", .4, .2, reference_signals[group], beta)
                    for group in sorted(affiliations["personnage"])}
    compare("X-N03", "Deux affiliations concomitantes, vues adressées",
            {"affiliations": {name: sorted(groups) for name, groups in affiliations.items()},
             "expectations": simultaneous},
            simultaneous["atelier"]["expectation"] > simultaneous["foyer"]["expectation"]
            and len(affiliations["personnage"] & affiliations["voisine"]) == 1)
    compare("X-N06", "Changement de règle sans changement immédiat de conviction", norms,
            norms[0]["conviction"] == norms[3]["conviction"] and norms[0]["practice_allowed"]
            and not norms[3]["practice_allowed"])

    coupled = [{"trust": 1, "reachable": 1}, {"trust": 0, "reachable": 0}]
    split = [{"trust": 1, "reachable": 0}, {"trust": 0, "reachable": 1}]
    margins = [{key: sum(row[key] for row in joint) for key in ("trust", "reachable")}
               for joint in (coupled, split)]
    responses = [cutoff_response(joint) for joint in (coupled, split)]
    compare("X-R01", "Témoin réfutant suffisance des marges sous une intervention fixe",
            {"margins": margins, "responses": responses, "joint_profiles": [coupled, split]},
            margins[0] == margins[1] and responses == [1, 0])
    resumed_mid = json.loads(canonical(mid))
    compare("X-S06", "R1 local conserve identité, échéance et borne de restriction",
            {"pending": pending_projection(mid["events"]), "snapshot_sha256": state_hash(mid)},
            pending_projection(resumed_mid["events"]) == pending_projection(mid["events"])
            and pending_projection(mid["events"]) == [("affaire-1", 3, 5)])
    return rows
