"""Package the verified individual-game release with complete reproducible data.

Run only after audit_individu.py and verify_delivery.py have completed. This
script does not run a simulation or alter its evidence.
"""
from __future__ import annotations

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil
import zipfile


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results/game"
DELIVERY = ROOT.parent / "deliverables"
DATE = "2026-12-13"


def load(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    campaign, verification, links = load("campaign.json"), load("verification.json"), load("individual_links.json")
    if campaign["status"] != "PASS" or verification["status"] != "PASS":
        raise RuntimeError("A failed campaign cannot be packaged as a verified release")
    for path, expected in campaign["source_files"].items():
        if digest(ROOT / path) != expected:
            raise RuntimeError("Campaign source changed: " + path)
    DELIVERY.mkdir(parents=True, exist_ok=True)
    counts = dict(sorted(Counter(row["status"] for row in links).items()))
    simulated_ids = {row['id'] for row in links if row['status']=='EXECUTED_BINDING_INCIDENCE_NOT_INDIVIDUALLY_PROVEN'}
    changed_simulated_ids = simulated_ids & set(campaign['items_changed_by_player_interventions'])
    person_changed_simulated_ids = simulated_ids & set(campaign['items_changed_by_person_actions'])
    changed_instruments = sorted(set(campaign['items_changed_by_player_interventions']) - simulated_ids)
    fields = ["id", "source_domain", "game_domain", "unit", "layer", "authority", "binding_kind", "form",
              "runtime_paths", "consumers", "player_actions", "projection_expression", "parents_catalogue",
              "declared_parents_are_all_implemented", "temporal_stages", "status", "approximation", "change_witnesses"]
    witnesses = load("item_change_witnesses.json")
    table_path = DELIVERY / f"liaisons_individuelles_{DATE}.csv"
    with table_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for link in links:
            row = {key: link.get(key, "") for key in fields}
            row["change_witnesses"] = witnesses.get(link["id"], [])
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value
                             for key, value in row.items()})
    shutil.copyfile(table_path, RESULTS / "catalogue_lie_complet.csv")
    details = ["", "## Lecture des résultats de cette livraison", "",
        f"Le registre comprend {counts.get('EXECUTED_BINDING_INCIDENCE_NOT_INDIVIDUALLY_PROVEN',0)} liaisons exécutées, "
        f"{counts.get('IMMUTABLE_HISTORY_EXEMPT_FROM_MUTATION_TEST',0)} archives historiques et "
        f"{counts.get('AUDIT_ONLY',0)} instruments. Le CSV complet conserve, pour chaque item, le domaine de source "
        "et le domaine retenu pour le jeu ; les indices biologiques ne sont pas rebaptisés mesures réelles.", "",
        f"Le total brut des projections qui changent comprend **{len(changed_simulated_ids)} variables de simulation** "
        f"et **{len(changed_instruments)} instrument(s)**. Parmi les variables de simulation, "
        f"**{len(person_changed_simulated_ids)}** ont un témoin associé à une action de personne, "
        "les interventions collectives restant distinguées. Les compteurs ne sont donc pas comptés comme des mécanismes de jeu validés.", "",
        "### Ce qui a changé dans les expériences", "",
        "| Expérience | Contextes avec effet mécanique | Contextes avec effet dans la famille attendue | Contextes avec choix d'activité différents |",
        "|---|---:|---:|---:|"]
    for experiment in sorted({row["experiment"] for row in campaign["counterfactuals"]}):
        rows = [row for row in campaign["counterfactuals"] if row["experiment"] == experiment]
        details.append(f"| {experiment} | {sum(r['mechanical_divergence'] for r in rows)}/{len(rows)} | "
                       f"{sum(r['specific_effect_observed'] for r in rows)}/{len(rows)} | "
                       f"{sum(r['actual_choice_divergence'] for r in rows)}/{len(rows)} |")
    details += ["", "Une croyance ou une relation peut changer sans déplacer immédiatement l'action gagnante : "
                "ce résultat est conservé. Une modification du journal ou de la provenance seule ne compte pas comme un effet.", "",
                "### Deux résultats concrets sur la première graine", "",
                "Les indices ci-dessous appartiennent au prototype. Ils ne mesurent pas une population réelle.", "",
                "| Comparaison | Sans l'intervention considérée | Avec l'intervention |",
                "|---|---:|---:|"]
    primary = {row['experiment']: row for row in campaign['counterfactuals'] if row['seed']==campaign['seeds'][0]}
    for experiment,key,label in [
        ('water_channel','mean_integrity',"Réparer le canal — intégrité corporelle moyenne à 72 h, indice /1000"),
        ('water_channel','mean_trust',"Réparer le canal — confiance moyenne à 72 h, indice /1000"),
        ('care','infected',"Ordonner un soin — personnes au-dessus du seuil de maladie fictive à 48 h"),
        ('care','mean_integrity',"Ordonner un soin — intégrité corporelle moyenne à 48 h, indice /1000"),
    ]:
        row=primary[experiment]
        details.append(f"| {label} | {row['baseline_summary'][key]} | {row['intervention_summary'][key]} |")
    details += ["", "Dans le scénario d'infection, le personnage qui reçoit l'ordre de soigner est lui-même initialement "
                "infecté. Le changement d'activité modifie les contacts et les trajectoires. Le résultat collectif de cette "
                "branche se dégrade : le moteur ne garantit pas qu'un ordre de soin améliore la situation. "
                "L'ampleur numérique vient des paramètres fictifs de cette expérience ; elle reste à régler comme gameplay.", "",
                "### Corrections révélées par l'intégration", "",
                "- Les décisions utilisent les informations disponibles ; elles ne lisent pas directement les états cachés de personnes distantes.",
                "- Les promesses affectent la confiance après réception de leur résultat ; le deuil attend une observation ou un message.",
                "- Les noms d'affichage, identités civiles et identifiants permanents ont des rôles séparés.",
                "- Une commande de déplacement reçue pendant une activité reste en attente ; elle ne peut pas créer une seconde occupation simultanée.",
                "- Les masses de réserve sont dérivées des mêmes stocks corporels ; la plasticité d'attachement agit sur l'apprentissage relationnel.",
                "- Le contrôleur exige un effet sur la famille visée et vérifie que les sources ne changent pas pendant la campagne.", "",
                "### Portée des primitives", "",
                "Les actions de personne (activité, déplacement, information, prêt, promesse, calendrier, consentement, enseignement) "
                "sont distinguées des interventions de scénario et des ports collectifs. Modifier directement l'atmosphère, une norme "
                "ou l'efficacité d'un équipement dans un test n'est pas présenté comme un pouvoir gratuit d'un avatar.", "",
                "Le répertoire instancié reste volontairement petit : un agent infectieux fictif, une toxine fictive, quatre compétences "
                "et une monnaie locale. Les schémas sont indexés pour accueillir d'autres instances. La gestation possède une demande "
                "d'allocation de naissance à la frontière démographique ; la création du nouveau personnage n'est pas mise en œuvre ici.", ""]
    report_path = DELIVERY / f"simulation_individuelle_{DATE}.md"
    report = (RESULTS / "rapport_simulation.md").read_text(encoding="utf-8") + "\n".join(details)
    report_path.write_text(report, encoding="utf-8")
    (RESULTS / "rapport_livraison_jeu.md").write_text(report, encoding="utf-8")
    verification_copy = DELIVERY / f"verification_simulation_individuelle_{DATE}.json"
    delivery_verification = {**verification,
        "changed_simulation_items_excluding_instruments": sorted(changed_simulated_ids),
        "changed_simulation_items_by_person_actions": sorted(person_changed_simulated_ids),
        "changed_instrument_items": changed_instruments,
        "binding_counts": counts}
    verification_copy.write_text(json.dumps(delivery_verification,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
    included = [path for path in ROOT.rglob("*") if path.is_file()
                and "__pycache__" not in path.parts and not path.name.endswith((".pyc", ".zip"))
                and path.name != "PACKAGE_SHA256SUMS.txt"]
    sums = "".join(f"{digest(path)}  {path.relative_to(ROOT).as_posix()}\n" for path in sorted(included))
    (ROOT / "PACKAGE_SHA256SUMS.txt").write_text(sums, encoding="utf-8")
    included.append(ROOT / "PACKAGE_SHA256SUMS.txt")
    archive_path = DELIVERY / f"atelier_relations_jeu_{DATE}.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(included):
            archive.write(path, ROOT.name + "/" + path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(archive_path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("The resulting archive failed its integrity check")
    receipt = {"files": [{"path": str(path), "size_bytes": path.stat().st_size, "sha256": digest(path)}
                          for path in [archive_path, report_path, table_path, verification_copy]],
               "archive_member_count": len(included), "binding_counts": counts,
               "game_tests": verification["tests_run"], "campaign_checks": campaign["checks_total"],
               "changed_items": len(campaign["items_changed_by_player_interventions"]),
               "changed_simulation_items": len(changed_simulated_ids),
               "changed_simulation_items_by_person_actions": len(person_changed_simulated_ids),
               "changed_instruments": changed_instruments}
    (DELIVERY / "delivery_receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
