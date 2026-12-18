"""Ajustements hors simulation sur observations explicitement synthétiques."""
from fractions import Fraction


def calibrate(social, procedure):
    channels = (
        ("delai_reponse", "heure", 2 * social["message_hours"], social["message_hours"]),
        ("cout_garde", "unite_comptable", social["childcare_cost_per_hour"], 1),
        ("delai_notification", "quantum_P05_J",
         procedure["notification_due_tick"] - procedure["effective_tick"], 1),
    )
    observations, predictions, results = [], [], []
    for output, unit, y_unit, x_unit in channels:
        # Deux domaines fixes disjoints. Les sorties proviennent de conventions
        # exactes avec perturbation d'amplitude, indépendamment de SocialWorld.
        train = [(x * x_unit, x * y_unit) for x in (1, 2, 4, 5)]
        test = [(x * x_unit, x * y_unit) for x in (3, 6, 8)]
        intercept = Fraction(sum(y for _, y in train), len(train))
        slope = Fraction(sum(x*y for x, y in train), sum(x*x for x, _ in train))
        metrics = {}
        for split, cases in (("train", train), ("holdout", test)):
            for x, y in cases:
                observations.append({"output": output, "unit": unit, "split": split, "x": x, "y": y})
            for model, candidate in (("constante", lambda x: intercept),
                                      ("proportionnel", lambda x: slope*x)):
                errors = []
                for x, y in cases:
                    predicted = candidate(x)
                    residual = predicted-y
                    errors.append(abs(residual))
                    predictions.append({"output": output, "split": split, "model": model,
                                        "x": x, "prediction": str(predicted), "residual": str(residual)})
                metrics[split + "/" + model] = str(sum(errors)/len(errors))
        results.append({"output": output, "unit": unit, "data": "SYNTHETIC_KNOWN_FORM",
                        "validation": "disjoint perturbation holdout", "models": ["constante", "proportionnel"],
                        "slope": str(slope), "intercept_baseline": str(intercept),
                        "mae_exact": metrics, "empirical_status": "NOT_EXECUTED", "used_in_simulation": False})
    return {"results": results, "observations": observations, "predictions": predictions}
