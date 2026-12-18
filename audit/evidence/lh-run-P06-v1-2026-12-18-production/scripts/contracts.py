"""Generate proposal schemas from known G2 labels; no new UID or runtime ports."""
import csv
import json
from pathlib import Path
import sys

from reconcile import write_jsonl, dump


def main(root):
    with (root / "tech_crosswalk.csv").open(newline="", encoding="utf-8") as file:
        by_label = {row["label"]: row["uid"] for row in csv.DictReader(file)}
    def ids(*labels):
        return [by_label[label] for label in labels]

    actors = [
        ("chercheur et équipe", ["research.specialisation", "research.competence", "research.savoir_tacite",
         "research.carriere", "research.poste", "research.vacance"], "titulaire / organisation selon dossier",
         ["participation réservée", "coéquipiers autorisés", "temps de travail disponible"],
         "Participation attestée ou absence locale; départ et formation préservent les écrits."),
        ("direction de laboratoire", ["research.installation", "research.qualite_equipe", "research.production"],
         "gestionnaire de l’installation", ["capacité de service", "mandat", "budget consommable"],
         "Propose un projet ou son abandon avec bilan de temps, de crédits et de preuves."),
        ("relecteur ou équipe de réplication", ["research.theorie_hypothese", "research.refutation",
         "research.fraude_erreur", "research.decouverte"], "producteur de preuve identifié",
         ["provenance", "identité de protocole et de jeu de données", "indépendance déclarée"],
         "Propose une corroboration, une réfutation ou un résultat contesté horodaté."),
        ("institution d’enseignement", ["education.budget_par_faculte", "education.etablissements_filieres",
         "education.formation_enseignants", "education.execution_fidelite"], "gestionnaire mandaté",
         ["acte effectif", "capacité de places", "participation effective"],
         "Offres et réalisations distinctes, avec latence avant apprentissage."),
        ("financeur public ou privé", ["research.financement_public", "research.financement_entreprise",
         "research.dotations", "research.philanthropie", "research.cooperation_financement"], "porteur des crédits",
         ["mandat ou consentement", "solde", "objet et date d’effet"],
         "Réserver, réallouer, suspendre; préserver les obligations déjà engagées."),
        ("détenteur ou receveur de savoir", ["research.statut_divulgation", "research.brevet", "research.reseaux",
         "research.priorite_decouverte"], "détenteur de l’archive ou autorité des droits",
         ["provenance", "version", "droit ou accès résolu"],
         "Propose partage ou accès restreint. Le transfert de connaissance préserve la source."),
        ("opérateur et adoptant local", ["research.adoption", "research.effets_capacite", "research.obsolescence"],
         "propriétaire du service et adoptant dans leurs périmètres respectifs",
         ["capacité reproductible", "infrastructure", "droit", "maintenance"],
         "Accepte, reporte ou désactive un usage. La perte d’un service préserve les traces."), 
    ]
    write_jsonl(root / "research_actor_contracts.jsonl", [
        dict(role=role, existing_uids=ids(*labels), candidate_owner=owner,
             guards=guards, proposal=effect, status="R_CONTRACT_ONLY",
             authoritative_runtime_binding="OPEN", read_version_required=True)
        for role, labels, owner, guards, effect in actors
    ])
    choices = [
        ("former largement", ["education.bourses_quotas", "education.gratuite_frais", "education.parcours"],
         "places, dépenses, participation et compétences par domaine avec latence"),
        ("prioriser une filière", ["education.selectivite", "education.priorites_recherche", "education.budget_par_faculte"],
         "capacité spécialisée et coût d’éviction sur les autres filières"),
        ("réallouer le budget de biologie", ["education.budget_par_faculte", "research.financement_public"],
         "allocation datée, appropriation, solde et continuité sous contrainte"),
        ("suspendre ou reprendre", ["research.financement_public", "research.installation"],
         "ressources à venir et durée active; état de recherche repris à seuil inchangé"),
        ("reconnaître un droit d’accès", ["research.statut_divulgation", "research.brevet", "research.adoption"],
         "accès effectif, diffusion, possibilité de réplication et usage local"),
        ("organiser la transmission", ["research.savoir_tacite", "research.vacance", "education.formation_enseignants"],
         "présence du tuteur, exécution de la pratique, durée et continuité des compétences"),
    ]
    write_jsonl(root / "policy_acts.jsonl", [
        dict(act=act, contexts=ids(*labels), evidence="conditions du §9 et observations de référence locales",
             required=["auteur incarné", "mandat en cours", "juridiction et cible", "date d’effet",
                       "échéance", "crédits ou capacité réellement disponibles", "version attendue"],
             resolution="P05-G pour l’autorité; proposition à transmettre à P07", observation=effect,
             invalid="rejet sans engager de ressources", binding="OPEN_INSTANCE", status="R")
        for act, labels, effect in choices
    ])
    empirical = [
        ("intensité de recherche", "événements / année active", "dossiers longitudinaux censurés avec exposition et changements de financement",
         "Bloom et al., 10.3386/w23782; Howell, 10.1257/aer.20150808", "financement et productivité hétérogènes selon le programme"),
        ("latence de corroboration", "années après résultat initial", "délais et tentatives indépendantes, y compris dossiers négatifs/abandonnés",
         "Open Science Collaboration, 10.1126/science.aac4716", "domaine de la psychologie expérimentale et critères multiples"),
        ("adoption locale", "adopteurs admissibles / population à risque", "séries de prix, accès, droits et infrastructures au niveau local",
         "Jaffe et al., 10.2307/2118401; preuve documentaire sur la localisation de flux de connaissance",
         "citations de brevets et adoption opérationnelle sont des observables distincts"),
        ("disponibilité de maintenance", "durée en service / durée exigible", "journaux de panne et service, stocks, entrées/sorties à l’échelle de l’installation",
         "Argote et al., 10.1287/mnsc.36.2.140", "perte d’apprentissage organisationnel, sans taux de panne transférable"),
    ]
    dump(root / "data/empirical_gaps.json", [dict(output=output, unit=unit, required_data=data,
         reference=ref, limit=limit, estimate_status="OPEN") for output, unit, data, ref, limit in empirical])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
