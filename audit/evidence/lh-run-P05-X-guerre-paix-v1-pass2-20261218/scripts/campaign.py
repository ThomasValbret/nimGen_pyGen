"""Ajustement séparé des sorties, composition, contre-factuels et traces."""
import json
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from models import pilot


def read(name):
    return json.loads((ROOT / name).read_bytes())


def compact(value):
    return {"exact": str(value), "decimal": float(value)}


def prediction(name, row, shape, coefficient):
    if name == "restoration":
        return pilot.restoration(row["stock"], row["ceiling"], row["effort"], shape, coefficient)
    return pilot.confidence(row["previous"], row["verification"], row["breach"], shape, coefficient)


def score(name, rows, shape, coefficient):
    errors = [
        (prediction(name, row, shape, coefficient) - Fraction(row["target"])) ** 2 for row in rows
    ]
    return sum(errors, Fraction()) / len(rows)


def fit(name, groups, protocol):
    train, validation = groups["calibration"], groups["validation"]
    labels = [r["context"] for r in train + validation]
    if len(set(labels)) != len(labels):
        raise ValueError("Recouvrement entre contextes")
    grid = protocol["coefficient_grid"]
    coefficients = [Fraction(i, 4) for i in range(grid["min_quarters"], grid["max_quarters"] + 1)]
    candidates = []
    for shape in protocol["forms"]:
        profile = [(score(name, train, shape, coeff), coeff) for coeff in coefficients]
        mse, coefficient = min(profile)
        candidates.append((mse, shape, coefficient, profile))
    mse, shape, coefficient, profile = min(candidates, key=lambda result: result[0])
    holdout = score(name, validation, shape, coefficient)
    single_losses = [score(name, train[:1], shape, coeff) for coeff in coefficients]
    threshold = protocol["responses"][name]["validation_rmse_ceiling"]
    if float(holdout) ** 0.5 > threshold:
        raise ValueError(f"Seuil hors calibration dépassé: {name}")
    return {
        "selected_form": shape,
        "coefficient": compact(coefficient),
        "calibration_mse": compact(mse),
        "holdout_mse": compact(holdout),
        "holdout_rmse": float(holdout) ** 0.5,
        "holdout_threshold": threshold,
        "calibration_minimizers": sum(loss == mse for loss, _ in profile),
        "first_profile_minimizers": single_losses.count(min(single_losses)),
        "zero_coefficient_holdout_mse": compact(score(name, validation, shape, Fraction())),
        "candidates": [
            {
                "form": form,
                "best_calibration_mse": compact(loss),
                "coefficient": compact(coeff),
                "post_selection_holdout_mse": compact(score(name, validation, form, coeff)),
                "profile": [{"p": str(p), "mse": str(e)} for e, p in losses],
            }
            for loss, form, coeff, losses in candidates
        ],
        "predictions": {
            group: [
                {**row, "prediction": compact(prediction(name, row, shape, coefficient))}
                for row in rows
            ]
            for group, rows in groups.items()
        },
    }


def compose(fits):
    fixture = read("fixtures/composition.json")
    restoration = fits["restoration"]
    inputs = fixture["restoration_inputs"]
    gain = pilot.restoration(
        **inputs, shape=restoration["selected_form"], coefficient=Fraction(restoration["coefficient"]["exact"])
    )
    if Fraction(gain).denominator != 1:
        raise ValueError("Fixture de capacité entière incompatible")
    before = inputs["stock"]
    after = before + int(gain)
    counts = pilot.operational_fleet(fixture["assets"])
    places = counts["navette"] * fixture["places_per_operational_unit"]
    edges, origins, destination = (fixture[key] for key in ("edges", "origins", "destination"))
    observed = {}
    for case, stock, support, capacity, links in [
        ("reference", before, fixture["support_capacity"], places, edges),
        ("repair", after, fixture["support_capacity"], places, edges),
        ("dependency_unavailable", after, 0, places, edges),
        ("no_fleet", after, fixture["support_capacity"], 0, edges),
        ("link_closed", after, fixture["support_capacity"], places, [edges[0]]),
    ]:
        observed[case] = pilot.observe_service((stock, support), capacity, links, origins, destination)
    agreement = fits["confidence"]
    coefficient = Fraction(agreement["coefficient"]["exact"])
    form = agreement["selected_form"]
    diplomacy = {
        "verification_absent": compact(pilot.confidence(4, 0, False, form, coefficient)),
        "verification_observed": compact(pilot.confidence(4, 4, False, form, coefficient)),
        "breach_observed": compact(pilot.confidence(4, 4, True, form, coefficient)),
        "stronger_prior": compact(pilot.confidence(6, 4, False, form, coefficient)),
    }
    game = [
        {"action": action, "tokens": tokens, "consent": consent, **{
            "result": pilot.incident_choice(action, tokens, consent)
        }}
        for action in ("proposer_mediation", "maintenir_dialogue", "clore_incident")
        for tokens in (0, fixture["game_tokens"])
        for consent in (False, True)
    ]
    return {"stock_before": before, "restored": int(gain), "stock_after": after, "fleet_counts": counts,
            "service": observed, "diplomacy": diplomacy, "game": game}


def results():
    protocol = read("recipes/protocol.json")
    fixtures = read("fixtures/calibration.json")
    fits = {name: fit(name, rows, protocol) for name, rows in fixtures.items()}
    return {"evidence": "synthetic", "fits": fits, "composition": compose(fits)}


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x", encoding="utf-8") as file:
        json.dump(results(), file, ensure_ascii=False, sort_keys=True, indent=2)
        file.write("\n")
