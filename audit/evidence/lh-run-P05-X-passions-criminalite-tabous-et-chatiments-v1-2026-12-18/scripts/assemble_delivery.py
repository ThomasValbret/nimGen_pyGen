"""Assembler des sorties déjà calculées et les registres de décisions du lot."""

import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from source_audit import G1R, G2, P04v1, P04_NEW, P04X_NEW, BASE, ORCH, TRANSFER, G1R_PATH

LOT = "P05-X-passions-criminalite-tabous-et-chatiments"
BRANCH = f"audit/lh-run-{LOT}-v1-2026-12-18"
DEST = BRANCH.replace("audit/", "audit/evidence/", 1)
RECEIPT = f"audit/orchestrator-receipts/{LOT}/v1/publication_receipt.json"
RECIPE = "df8db3e1f9dc32375a79c78d5e6f33f01c768cfe99da9851ddf40e291ba63438"


def writej(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jsonl(path, sequence):
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in sequence), encoding="utf-8")


def csvout(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources(stage, dest, report, dossier):
    origin = json.loads((stage / "reference/report_origin.json").read_bytes())
    original_hash = sha(report)
    canonical_name = (
        "LH_P05-X-passions-criminalites-tabous-et-chatiments_"
        "passions-criminalites-tabous-et-chatiments_analysis_pass1_v1_2026-12-18.md"
    )
    if origin["sha256"] != original_hash:
        raise ValueError("Écart de l'original")
    for name in (canonical_name, "analysis_pass1.md"):
        shutil.copyfile(report, dest / name)
        if sha(dest / name) != original_hash:
            raise ValueError(name)
    writej(dest / "evidence/report_import.json", {
        "mode": "exact_byte_copy_after_import_report_rejected",
        "catalog_error": "Titre invalide : identifiant long absent du catalogue, qui attend P05-X",
        "original": report.name, "canonical": canonical_name, "alias": "analysis_pass1.md",
        "sha256": original_hash, "bytes": report.stat().st_size, "origin": origin})
    dossier_path = dest / "evidence/inputs" / dossier.name
    dossier_path.parent.mkdir(exist_ok=True)
    shutil.copyfile(dossier, dossier_path)
    if sha(dossier_path) != sha(dossier):
        raise ValueError("Écart du dossier autonome")
    source = json.loads((dest / "source_manifest.json").read_bytes())
    source["attachments"] = [
        {"file": report.name, "bytes": report.stat().st_size, "sha256": original_hash,
         "producer": origin["producer"], "provenance": origin["source"], "archived_as": canonical_name},
        {"file": dossier.name, "bytes": dossier.stat().st_size, "sha256": sha(dossier),
         "producer": "Préparation documentaire autonome du parcours P05-X",
         "provenance": "Pièce jointe fournie au Prompt 3, file_0000000065b881f4a31e6c6876f6ce44",
         "archived_as": str(dossier_path.relative_to(dest)),
         "archival_scope": "Entrée exacte consultée, annexes Git de référence verrouillées par le manifeste"}]
    source["notion"] = [
        {"url": "https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3", "scope": "§1 et §8, programme actualisé"},
        {"url": "https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1", "scope": "Guide, instructions 0.0.6"},
        {"url": "https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020", "scope": "§12.14 et §15, sélection/ajustement local"}]
    writej(dest / "source_manifest.json", source)
    writej(dest / "input_lock.json", {
        "instructions_version": "0.0.6", "lot": LOT,
        "commits": sorted({row["commit"] for row in source["git"]} | {TRANSFER}),
        "attachment_sha256": {a["file"]: a["sha256"] for a in source["attachments"]},
        "source_manifest_sha256": sha(dest / "source_manifest.json"),
        "transfer_integrity_sha256": sha(dest / "transfer_integrity.json"),
        "recipe_sha256": RECIPE, "recipe_code_commit": "974df82d31fa7d16640e970668081c57af4d6b28",
        "recipe_bundle_sha256": sha(dest / "recipes/release-commits.bundle"),
        "runtime_lock": "evidence/orchestrator_input_lock.json", "orchestrator": ORCH,
        "guard": "Mandat explicite de passe 2, recette et dépendances relues, dépôt privé et droits de push confirmés; empreinte locale contrôlée contre les octets exécutés."})


def decisions(dest):
    keep_ids = ["P01-A02", "P01-A03", "P01-A04", "P01-A05", "P01-A06", "P01-A08",
                "P01-A09", "P01-A10", "P01-A11", "P01-A13", "P01-A14", "P01-A16",
                "P01-A17", "P01-D01", "P01-D02", "P03R-D01", "P03R-D02", "P03R-D04", "P03R-D05"]
    refs = [{"id": name, "status": "KEEP", "parent_commit": G1R,
             "path": f"{G1R_PATH}/decision_register.jsonl"} for name in keep_ids]
    refs.extend({"id": name, "status": "KEEP", "parent_commit": P04_NEW,
                 "path": "audit/P04/v2/decision_P04.md"} for name in ("P04-V2-D01", "P04-V2-D02"))
    logical = [
        ("P05-X-PASSIONS-D01", "Séparer préférence persistante, satisfaction vécue et habitude contextualisée.",
         ["P01-A02", "P01-A10"], "Une variable déduite des seules minutes tombe à zéro dès qu'un créneau manque.",
         "X-P02 et X-P03", "Lois d'actualisation et utilité d'un état identitaire autonome ouvertes."),
        ("P05-X-PASSIONS-D02", "Exiger un accord explicite, adressé et borné pour les contrôles d'activité relationnelle.",
         ["P01-A05", "P01-A08", "P01-A11"], "L'attachement, la confiance et le désir ne portent ni portée d'acte ni validité propre.",
         "consentement", "Portée limitée au contrat du lot, autorités de production ouvertes."),
        ("P05-X-PASSIONS-D03", "Une statistique administrative garde la provenance de l'observation et du signalement.",
         ["P01-A02", "P01-A04", "P01-A05"], "À occurrences fixes, modifier le canal de signalement modifie le compte déclaré.",
         "X-M01 et X-M02", "Aucun effet estimé sur une population humaine et aucun modèle général de signalement."),
    ]
    for name, decision, parents, necessity, test, limits in logical:
        refs.append({
            "id": name, "status": "D", "decision_mode": "LOGICAL_DELEGATION", "date": "2026-12-18",
            "instructions_version": "0.0.6", "requirement": "§8 du programme et parents G1R",
            "scope": "Contraintes constitutives des fonctions et interfaces du seul lot",
            "decision": decision, "parents": parents, "parent_commits": [G2, G1R],
            "necessity": necessity, "alternatives": ["fusion ou inférence indirecte des états", "représentation séparée et adressée"],
            "eliminated_scope": "Fusion structurelle réfutée dans la portée indiquée",
            "criteria": "Témoin apparié ou contre-exemple et cohérence avec les contrats parents",
            "evidence": [{"commit": G2, "path": "audit/P02/v2/candidate_items.jsonl"},
                         {"commit": G1R, "path": f"{G1R_PATH}/G1R/semantic_contracts.md"},
                         {"path": "results/composition.json", "control": test}],
            "limits": limits, "falsification": "Vérifier le contre-exemple référencé et l'équivalence sous conditions de bord.",
            "compatibility": "Aucun changement du stock, des UID, des ports historiques ou du code de base.",
            "revision_condition": "Contrat parent révisé ou preuve explicite d'équivalence à l'usage, sur le même domaine.",
            "simulation": "Préserver le graphe causal et les conditions d'observation.",
            "game": "Préserver les choix admissibles et l'information réellement accessible."})
    a = [
        ("autorites", "M18/M26, M10/M11 et M34/M38. Lier une autorité de commit à la clé, la juridiction et l'intervalle."),
        ("empirie", "Lois humaines, structures d'hétérogénéité, modèles à durée et mesure externe."),
        ("R2-D3", "Budgets de raffinement, équivalence interventionnelle et portabilité numérique native."),
        ("jouabilite", "Contrôler la lisibilité et l'intérêt de ces prises avec P07."),
    ]
    refs.extend({"status": "A", "topic": topic, "open": issue,
                 "evidence": [{"path": "empirical_gaps.csv"}, {"path": "composition_report.md"}]}
                for topic, issue in a)
    jsonl(dest / "decision_register.jsonl", refs)
    jsonl(dest / "g2_delta.jsonl", [
        {"uid": "p02:3f39616a4b90fca7", "status": "PROPOSED_METADATA_REVIEW", "parent_commit": G2,
         "path": "audit/P02/v2/item_contracts/commun.jsonl",
         "observed": {"domain": "Sequence ordonnee d'affaires", "dimension_candidate": "area"},
         "proposal": "Contrat de séquence typée et dimension physique inapplicable, confirmer le format G2/P04.",
         "fixture": "X-S01 et X-S06; l'autorité d'instance demeure ouverte."},
        {"uid": "p02:08a96af393fe8de0", "status": "PROPOSED_METADATA_REVIEW", "parent_commit": G2,
         "path": "audit/P02/v2/item_contracts/village_ilot.jsonl",
         "observed": {"domain": "Relation infraction-sanction-procedure",
                      "owner_candidate": "identified lot/asset/compartment, not container aggregate ; logical owner per key and valid interval"},
         "proposal": "Décrire une relation datée et conditionner l'autorité à une instance de juridiction ou un mandat vérifiable.",
         "fixture": "X-A01; vérifier droits et port de commit avec G1R/P05-G."}])
    csvout(dest / "keep_or_delta.csv", ["reference", "status", "scope", "proof"], [
        ("G1R et P04-V2-D01/D02", "KEEP", "Contrats ratifiés", f"{G1R}:{G1R_PATH}/decision_register.jsonl"),
        ("G2 v2, 158 protégées", "KEEP", "Aucune mutation hors lot", f"{G2}:audit/P02/v2/candidate_items.jsonl"),
        ("Correctif du vol", "KEEP", "Unités, quantités et urgence dans le prototype", f"{BASE}:results/theft/diagnostic_vol.md"),
        ("Chroniques sociales", "KEEP", "Périmètre Python historique", f"{BASE}:results/social/release/verification.json"),
        ("PATH Edwards", "KEEP", "Transitions observées et pondérées à l'entretien suivant", "results/path_control.json"),
        ("Préférence, habitude et attente", "EXPERIMENTAL_DELTA", "Ajustements synthétiques versionnés", "models/"),
        ("p02:3f39616a4b90fca7", "PROPOSED_METADATA_REVIEW", "Séquence et dimension", "g2_delta.jsonl"),
        ("p02:08a96af393fe8de0", "PROPOSED_METADATA_REVIEW", "Relation et autorité", "g2_delta.jsonl")])


def compiled(dest):
    fits = json.loads((dest / "results/calibration.json").read_bytes())
    functions, models, registry = [], [], []
    for output, fit in fits.items():
        local_path = f"models/{output}.json"
        retained = next(model for model in fit["models"] if model["family"] == fit["retained"])
        contract = fit["contract"]
        parents = [contract["prior"], contract["signal"]]
        context = {
            "preference": ("M38", "P05-X, raccord avec M34/P05-B/C"),
            "habitude": ("M38", "P05-B, consommation de frontière"),
            "attente_descriptive": ("M10 / M30", "M10 et M30, projet de vue adressée"),
        }[output]
        writej(dest / local_path, {
            "output": output, "output_uid": contract["uid"], "recipe": "recipes/preregistration.json",
            "status": "SYNTHETIC_CANDIDATE", "family": retained["family"],
            "fit": "Borné, sortie par sortie", "expression": "y = x + a*(s-x)",
            "parameters": dict(zip(("rise", "fall"), retained["coefficients"])),
            "parents": parents, "contract": contract, "rmse": retained["rmse"],
            "source": "fixtures/profiles.csv", "validation_on_held_out_profiles": fit["validation"],
            "production_binding": "OPEN"})
        binding = dict(output=output, output_uid=contract["uid"], context=context[1], upstream=context[0],
                       parents=parents, domain=contract["domain"], step=contract["step"],
                       evidence="results/calibration.json", model=local_path)
        functions.append(dict(binding, function="bounded_relaxation_local", status="R_SYNTHETIC",
                              source_family="Relaxation bornée, famille existante",
                              parent_implementation=f"{BASE}:worldfit/kernels.py",
                              runtime_production_authority="OPEN",
                              recipe="recipes/preregistration.json"))
        models.append(dict(binding, status="PASS_SYNTHETIC" if fit["validation"] else "FAIL_SYNTHETIC",
                           synthetic=True, empirical_validation="OPEN", causal_scope="fixture", human_gameplay="OPEN",
                           selected=retained["family"], candidates=[m["family"] for m in fit["models"]],
                           fit_profiles=fit["fit_profiles"], validation_profiles=fit["holdout_profiles"],
                           rmse=retained["rmse"], alternative_scores={m["family"]: m["rmse"] for m in fit["models"]},
                           anchor_identifiability="Rang un pour une règle à deux pentes; variations nécessaires"))
        for parameter, coefficient in zip(("rise", "fall"), retained["coefficients"]):
            registry.append({"output": output, "output_uid": contract["uid"], "name": parameter,
                             "value": coefficient, "range": [0.0, 1.0], "unit": "1 par fenêtre déclarée",
                             "step": contract["step"], "version": "v1", "evidence": local_path,
                             "status": "FIT_SYNTHETIC", "shared_value": retained["family"] == "relaxation symétrique"})
    for function, source, status in (
        ("vue temps et conservation de minutes", "tests/experiment_status.csv", "EXACT_FIXTURE"),
        ("vue d'incidents historiques d'après occurrences", f"{G2}:audit/P02/v2/item_contracts/commun.jsonl", "KEEP_DECLARATIVE"),
        ("validité d'un accord adressé", "results/composition.json", "EXACT_FIXTURE"),
        ("file, échéance et exécution de sanction", "results/composition.json", "EXACT_FIXTURE"),
        ("cibles conditionnelles PATH", "results/path_control.json", "KEEP_EMPIRICAL_OBSERVATION"),
    ):
        functions.append({"function": function, "source": source, "status": status, "fit_parameters": []})
    jsonl(dest / "function_registry.jsonl", functions)
    jsonl(dest / "parameter_registry.jsonl", registry)
    jsonl(dest / "model_receipts.jsonl", models)


def results(dest):
    checks = json.loads((dest / "results/composition.json").read_bytes())
    checkmap = {row["id"]: row for row in checks}
    open_rows = {
        "X-P05": ("Identité passionnelle indépendante", "Longitudinal avec préférence, attachement et projets observés."),
        "X-P06": ("Contrôle et conséquences de pratique", "Mesures de contrôle et altération par comportement; interfaces P05-A/B."),
        "X-C05": ("Individuel, multiniveau et hybride", "Observables communs, niveaux identifiés et validation hors quartier."),
        "X-C06": ("Trajectoires de désistance et réinsertion", "Suivis stratifiés et comparabilité externe des politiques."),
        "X-N04": ("Compensation ou priorité normative", "Préférences révélées sous arbitrages et règles documentées."),
        "X-N05": ("Réseau et mémoire de diffusion", "Séries et topologies indépendantes; aucune masse critique universelle."),
        "X-S02": ("Effet de procédure à résultat constant", "Observations séparées de procédure, résultat et légitimité perçue."),
        "X-S03": ("Effets hétérogènes des sanctions", "Identifications causales contextualisées et témoins externes."),
    }
    rows = []
    for identifier, check in sorted(checkmap.items()):
        status = "PARTIAL_SYNTHETIC_R1" if identifier == "X-S06" else check["result"] + "_FIXTURE"
        rows.append((identifier, status, check["criterion"], "results/composition.json",
                     "R2 ouvert" if identifier == "X-S06" else "Fixture locale, pas de généralisation humaine"))
    rows.extend((identifier, "OPEN", topic, "analysis_pass1.md", condition)
                for identifier, (topic, condition) in sorted(open_rows.items()))
    csvout(dest / "tests/experiment_status.csv", ["experiment", "status", "criterion", "evidence", "restriction_or_missing"], rows)
    csvout(dest / "empirical_gaps.csv", ["output_or_contract", "status", "evidence_available", "measurement_missing",
                                        "blocking_scope", "consumer"], [
        ("Préférence", "OPEN", "Profils synthétiques", "Suivi longitudinal répétant satisfaction et pratique, contextes séparés", "Modèles hiérarchiques et transportabilité", "P05-X / P05-C"),
        ("Habitude", "OPEN", "Profils synthétiques et cibles PATH distinctes", "Contexte, répétition, interruption, automaticité et durée observées", "Transfert empirique hors PATH", "P05-B / P05-X"),
        ("Attentes et tabous", "OPEN", "Décomposition et fixtures de groupe", "Pratiques, adhésion et attentes relevées séparément", "Dynamique de diffusion", "P05-X / M10 / M30"),
        ("Signalement et mesure", "OPEN", "X-M01/X-M02", "Occurrences de référence, couverture, signalement et traitement séparés", "Calibration d'observation externe", "M10 / M18 / P05-G"),
        ("Sanctions et désistance", "OPEN", "Procédure et échéances testées", "Périodes de risque, cohortes, comparateurs, procédures, mesures et validité externe", "Effet causal et généralisation", "P05-G / P05-X"),
        ("Victimisation", "OPEN", "Séparation dommage/réparation", "Trajectoires volontaires et autorisées, support et horizon", "Récupération et hétérogénéité", "P05-A / P05-C"),
        ("R2, D3 et P07", "OPEN", "Témoins de réfutation et non-régression", "Budgets, profils natifs, intégration et essais humains", "Production multiscalaire ou ludique", "P04 / P05-J / P07"),
    ])
    unittest = sum(map(int, re.findall(r"^Ran (\d+) tests?", (dest / "results/p05_unittest.log").read_text(), re.M)))
    regression = sum(map(int, re.findall(r"^Ran (\d+) tests?", (dest / "results/worldfit_unittest.log").read_text(), re.M)))
    writej(dest / "gate_receipt.json", {
        "instructions_version": "0.0.6", "lot": LOT, "status": "PARTIAL",
        "execution": "PASS", "synthetic_calibrations": 3,
        "composition": {"total": len(checks), "pass": sum(row["result"] == "PASS" for row in checks)},
        "unit_tests": unittest, "worldfit_scoped_tests": regression, "source_scope_uids": 53,
        "empirical": "Cibles PATH historiques relues et utilisées pour un contrôle descriptif. Validations empiriques nouvelles ouvertes.",
        "causal": "Appariements intra-modèle seulement", "game": "Options du banc vérifiées, jouabilité humaine ouverte",
        "open": ["R2", "D3 natif", "autorités d'instance", "intégration de production et multiscalaire",
                 "modèles empiriques hors PATH", "jouabilité humaine"],
        "initial_failure_retained": "evidence/failure_01/",
        "transfer": "80 pièces vérifiées en passe 2; session native de passe 1 INPUTS_UNVERIFIED"})


def main():
    stage, report, dossier, dest = map(Path, sys.argv[1:])
    for name in ("source_manifest.json", "scope.json", "scope_items.csv", "port_bindings.jsonl",
                 "temporal_overlay_scoped.jsonl", "adapter_worklist_scoped.jsonl",
                 "dependencies_scoped.csv", "crosswalk_scoped.jsonl", "transfer_integrity.json"):
        shutil.copyfile(stage / "source" / name, dest / name)
    for name in ("fixtures", "tests", "recipes", "scripts"):
        shutil.copytree(stage / "run-release/work" / name, dest / name, dirs_exist_ok=True)
    shutil.copytree(stage / "run-release/results", dest / "results", dirs_exist_ok=True)
    for name in ("source_audit.py", "assemble_delivery.py"):
        shutil.copyfile(stage / "reference" / name, dest / "scripts" / name)
    for name in ("discover.json", "plan.json", "import.log", "run_cli_release.log"):
        shutil.copyfile(stage / "evidence" / name, dest / "evidence" / name)
    shutil.copyfile(stage / "reference/run-recipe-release.json", dest / "recipes/run.json")
    shutil.copyfile(stage / "reference/release-commits.bundle", dest / "recipes/release-commits.bundle")
    shutil.copyfile(stage / "run-release/input_lock.json", dest / "evidence/orchestrator_input_lock.json")
    shutil.copyfile(stage / "run-release/gate_receipt.json", dest / "evidence/orchestrator_gate.json")
    shutil.copyfile(stage / "run-release/run.log", dest / "results/run.log")
    for subfolder, run, suffix in (("failure_01", "run", ""), ("recheck_02", "run-final", "_final")):
        evidence = dest / "evidence" / subfolder
        for name in ("input_lock.json", "gate_receipt.json", "run.log"):
            shutil.copyfile(stage / run / name, evidence / name)
        for name in ("calibration.json", "composition.json", "path_control.json", "worldfit_unittest.log", "p05_unittest.log", "environment.json"):
            shutil.copyfile(stage / run / "results" / name, evidence / name)
        shutil.copyfile(stage / "evidence" / f"run_cli{suffix}.log", evidence / "run_cli.log")
        shutil.copyfile(stage / "reference" / ("run-recipe-final.json" if suffix else "run-recipe.json"), evidence / "recipe.json")
    sources(stage, dest, report, dossier)
    decisions(dest)
    compiled(dest)
    results(dest)
    writej(dest / "dependencies_and_handoffs.json", {
        "lot": LOT, "G2": G2, "G1R": G1R,
        "boundaries": [
            {"consumer": "P05-B / M38", "scope": "Habitude et disposition", "handoff": "État préalable et fenêtre contextualisée, vérifier producteur et contrat d'échantillonnage."},
            {"consumer": "P05-C / M14 / M33", "scope": "Satisfaction, états relationnels et consentement", "handoff": "Aucun raccord depuis attachement vers accord. Garder les sorties affectives des parents."},
            {"consumer": "P05-D / M22 / M34", "scope": "Créneau et activité", "handoff": "Conserver le budget de temps, un seul livre d'activité."},
            {"consumer": "P05-G / M18 / M26 / M19", "scope": "Juridiction, protection et recours", "handoff": "Résoudre propositions M18/M26, calendrier, ressources, autorité d'instance et contreparties."},
            {"consumer": "P04 / P05-J", "scope": "Représentation et composition", "handoff": "Conserver le lien des affaires, échéances et joints utiles. Contre-exemple R2 disponible."},
            {"consumer": "P07", "scope": "Jouabilité avec joueur incarné", "handoff": "Paires choix/incidence et filtrage de visibilité à rejouer avec l'interface et des participants."}],
        "maps": ["dependencies_scoped.csv", "temporal_overlay_scoped.jsonl", "adapter_worklist_scoped.jsonl",
                 "scope.json", "port_bindings.jsonl"]})
    writej(dest / "handoff.json", {
        "lot": LOT, "version": "v1", "instructions_version": "0.0.6", "status": "PARTIAL",
        "historical_requested_path": f"audit/P05/{LOT}/v1/",
        "effective_publication": {"branch": BRANCH, "path": DEST, "receipt_path": RECEIPT},
        "analysis_pass1": "analysis_pass1.md", "notion_update": "notion_update.md",
        "gate": "gate_receipt.json", "dependencies": "dependencies_and_handoffs.json",
        "closures": ["Trois décisions locales ratifiées, G2/G1R/P04 conservés", "Non-régression ciblée Python"],
        "open": ["Modèles empiriques", "Producteurs d'instance", "Budgets et équivalence R2",
                 "D3 natif", "P07 et intégration de production"]})


if __name__ == "__main__":
    main()
