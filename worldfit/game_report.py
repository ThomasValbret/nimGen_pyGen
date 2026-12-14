"""Readable reports generated from the executed individual-game campaign."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from collections import Counter

from .game_campaign import ROOT, write_json


def _cell(value):
    if isinstance(value, (dict, list, tuple)):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_game_report(output=None):
    output = Path(output or ROOT / "results/game")
    campaign = json.loads((output / "campaign.json").read_text(encoding="utf-8"))
    verification_file = output / "verification.json"
    verification = json.loads(verification_file.read_text()) if verification_file.exists() else {}
    links = json.loads((output / "individual_links.json").read_text())
    if isinstance(links, dict):
        links = links.get("items", links.get("links", []))
    witnesses = {}
    for experiment in campaign["counterfactuals"]:
        for item, people in experiment["changed_items"].items():
            witnesses.setdefault(item, []).append({"experiment": experiment["experiment"],
                "seed": experiment["seed"], "person_count": len(people)})
    write_json(output / "item_change_witnesses.json", witnesses)
    fields = ["id", "domain", "authority", "layer", "binding_kind", "runtime_paths",
              "consumers", "player_actions", "status", "approximation", "change_witnesses"]
    with (output / "individual_links.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for link in links:
            row = {key: link.get(key, "") for key in fields}
            row["change_witnesses"] = witnesses.get(link["id"], [])
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value
                             for key, value in row.items()})
    lines = [
        "# Couche individuelle : simulation approximative de jeu exécutée",
        "",
        "Date de livraison : 13 décembre 2026.",
        "",
        "## Résultat",
        "",
        "Le modèle individuel est relié à une boucle de simulation : corps, besoins, moyens matériels, "
        "activités, apprentissage, relations, croyances et conséquences différées partagent un même état. "
        "Les nombres des scénarios et les coefficients nouveaux sont des conventions de prototype "
        "révisables. Ils ne constituent pas une estimation de la psychologie ou de la société réelles.",
        "",
        f"- Statut de la campagne exécutée : **{campaign['status']}** ; "
        f"{campaign['checks_passed']}/{campaign['checks_total']} contrôles de campagne.",
        f"- Tests indépendants du simulateur : **{verification.get('tests_run', 'voir test_execution.txt')}**.",
        f"- Registre initial conservé : **{campaign['exposed_item_count']} variables nommées exposées**.",
        f"- Campagne : **{len(campaign['seeds'])} graines**, **{campaign['population_per_run']} personnes par monde**, "
        f"**{campaign['baseline_hours_per_seed']} heures** par trajectoire de référence.",
        f"- Comparaisons d'interventions : **{campaign['counterfactual_count']}**.",
        f"- Variables dont la valeur diffère à horizon après une intervention : **{len(witnesses)}**. "
        "Ce nombre ne certifie pas, à lui seul, que chacune médiatise une conséquence distincte.",
        f"- Parmi celles-ci, **{len(campaign.get('items_changed_by_person_actions', []))}** ont un témoin issu "
        "d'une action de personne ; les interventions sur les ports collectifs sont comptées séparément.",
        "",
        "## Cadrage retenu pour cette exécution",
        "",
        "La demande précise qu'il s'agit d'une simulation approximative pour un jeu. L'absence de loi "
        "scientifique ne ferme donc pas le mécanisme : une forme simple, des unités cohérentes, des "
        "paramètres explicites et des expériences contrefactuelles permettent de l'exécuter. Les "
        "coefficients historiques de l'atelier empirique restent séparés de ces choix de jeu.",
        "",
        "Les états sont calculés en entiers ; les projections du registre utilisent aussi des fractions "
        "exactes encodées comme chaînes. Les tirages sont adressés par graine et identités stables. "
        "Une lecture des projections n'avance pas le monde. Le livre contient les entrées exogènes ; "
        "les événements du monde possèdent leur propre trace.",
        "",
        "## Relations et formes communes",
        "",
        "| Forme | Rôle dans le jeu | Raison du choix |",
        "|---|---|---|",
        "| Bilan de stocks | Eau, nourriture, énergie, médicaments et comptes | Rend les entrées, sorties et transferts vérifiables. |",
        "| Capacité limitée | Effort et actions dépendant de l'état corporel | Une ressource ou une capacité manquante peut empêcher une activité. |",
        "| Hystérésis | Déclenchement et résolution des besoins | Évite les bascules à chaque franchissement infinitésimal. |",
        "| Relaxation bornée | Affects, préférences, croyances et relations | Introduit une mémoire et une vitesse de changement, sans divergence numérique. |",
        "| Apprentissage saturant | Compétence, pratique, oubli | La progression dépend du contexte et ralentit près de la borne. |",
        "| Somme multicritère | Arbitrage entre actions perçues faisables | Les poids persistants et les conséquences contextuelles permettent des choix opposés par la même règle. |",
        "| Réservation et file | Contention, transport et circulation | Deux demandeurs ne consomment pas la même unité de stock. |",
        "| Exposition et sensibilité | Transmission fictive | L'état du milieu et celui du receveur participent au résultat. |",
        "",
        "Les formes sont partagées. Les 158 noms ne correspondent pas à 158 réseaux de neurones, ni "
        "à un entraînement par habitant. Les domaines indexés gardent leurs partenaires, objets, "
        "organes, agents infectieux, propositions ou activités. Le fichier CSV joint précise les "
        "liaisons, consommateurs déclarés et points d'entrée pour chaque item.",
        "",
        "## Expériences contrefactuelles réellement exécutées",
        "",
        "Chaque comparaison utilise une graine identique et change la politique d'entrée indiquée. "
        "La comparaison exclut le livre, les empreintes et les seuls parents de provenance. "
        "Les valeurs ci-dessous décrivent cette implémentation et ces contextes.",
        "",
        "| Expérience | Graine | État mécanique divergent | Choix effectifs divergents | Variables modifiées |",
        "|---|---|---|---|---:|",
    ]
    for row in campaign["counterfactuals"]:
        lines.append("| " + " | ".join(_cell(v) for v in [row["experiment"], row["seed"],
            row["mechanical_divergence"], row["actual_choice_divergence"], row["changed_item_count"]]) + " |")
    lines += ["", "Les détails de chaque couple sont dans `counterfactuals/<expérience>/<graine>/comparison.json`. "
              "Les deux traces d'effets sont livrées à côté. Une absence d'effet dans un contexte reste "
              "une absence de témoin ; elle n'est pas assimilée à une réfutation universelle.",
              "", "## Trajectoires de référence", "",
              "| Graine | Habitants vivants à la fin | Fatigue moyenne | Nombre d'événements |",
              "|---|---:|---:|---:|"]
    for run in campaign["baseline_runs"]:
        summary = run["summary"]
        event_counts = summary.get("event_counts", {})
        event_count = sum(event_counts.values()) if isinstance(event_counts, dict) else event_counts
        lines.append("| " + " | ".join(_cell(v) for v in [run["seed"], summary.get("alive"),
            summary.get("mean_fatigue"), event_count]) + " |")
    lines += ["", "Pour chaque graine : `initial.json`, `final.json`, `livre.json`, `evenements.jsonl`, "
              "`trajectoire.jsonl` et projections initiales/finales des 158 variables sont livrés.",
              "", "## Vérification et portée", "",
              "| Contrôle de campagne | Résultat |", "|---|---|"]
    lines += [f"| {_cell(check['name'])} | {'PASS' if check['passed'] else 'FAIL'} |"
              for check in campaign["checks"]]
    lines += [
        "", "Les tests négatifs et les résultats détaillés sont dans `test_execution.txt`. "
        "Le reçu `verification.json` est distinct des anciens résultats de l'atelier d'ajustement. "
        "Les empreintes des fichiers qui définissent cette exécution sont conservées dans `campaign.json`.",
        "", "### Ce qui reste explicitement hors preuve", "",
        "- Le modèle n'initialise pas la population réelle de 2030. Les habitants sont synthétiques.",
        "- Les cinq autres couches, le raffinement/réagrégation et la commutation fin/grossier ne sont pas implémentés par ce raccord individuel.",
        "- Une variable exposée n'est pas automatiquement une variable dont l'incidence et toute la chaîne aval sont prouvées. Le registre conserve cette distinction.",
        "- Les tests locaux ne prouvent pas l'arité effective de toutes les émissions possibles, sur tout le domaine.",
        "- Le nombre d'actions simulées ne mesure pas l'intérêt par minute de jeu actif. Aucun seuil de plaisir ou d'engagement n'est présenté comme mesuré.",
        "- Aucun passage à huit milliards d'habitants détaillés ni à deux siècles de simulation n'est certifié ici.",
        "", "### Variables sans témoin de changement dans cette campagne", "",
    ]
    lines += ["- `" + item + "`" for item in campaign["items_without_change_witness_in_this_campaign"]]
    if not campaign["items_without_change_witness_in_this_campaign"]:
        lines.append("Tous les items ont varié ; cela ne lève pas les distinctions de statut ci-dessus.")
    lines += [
        "", "## Rejouer et modifier", "",
        "Depuis le dossier extrait, avec Python 3.11 ou ultérieur :", "",
        "```bash", "python -m worldfit simulate --seed village-a --population 40 --steps 168 --output results/game/manual",
        "python audit_individu.py --output results/game", "python -m worldfit links --output results/game/individual_links.json", "```",
        "", "Le simulateur de jeu et son automate utilisent la bibliothèque standard. L'ajustement "
        "numérique historique requiert les versions de NumPy et SciPy définies dans le projet.",
        "", "Les paramètres de prototype sont dans `data/game/default_parameters.json` et "
        "`data/game/schema_game.json` ; les scénarios dans `data/game/scenarios.json`. "
        "Les interventions se passent sous forme d'une liste JSON avec `--actions @fichier.json`. "
        "L'horloge est en heures simulées. Les identifiants des personnes sont dans l'état initial.",
        "", "## Provenance", "",
        "- Registre individuel conservé : `data/catalogue/registre_individu_arbitre.json`.",
        "- Cadre et arbitrages : [35a](https://app.notion.com/p/43470f92670b8171997bd8055b3c7460) "
        "et [35h](https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020).",
        "- Résultats de l'exécution : fichiers du présent dossier, avec paramètres et graines explicites.",
    ]
    (output / "rapport_simulation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output / "rapport_simulation.md"


if __name__ == "__main__":
    print(render_game_report())
