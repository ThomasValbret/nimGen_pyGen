import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path


parser = argparse.ArgumentParser(description="Apply the verification overlay to a working copy of the historical P05-J packet")
parser.add_argument("bundle", type=Path)
parser.add_argument("registry_replay", type=Path)
args = parser.parse_args()
BUNDLE = args.bundle
EVIDENCE = Path("evidence/verification_2026-12-19")
BASE = "45e3160ad9150a6cc13e38a496fcdda0c208414d"
BRANCH = "audit/lh-run-P05-J-integration-v1-verification-2026-12-19"
FOLDER = "audit/evidence/" + BRANCH.split("/")[-1]
RECEIPT_FOLDER = "audit/orchestrator-receipts/P05-J-integration-v1-verification-2026-12-19"


def load(path):
    return json.loads((BUNDLE / path).read_text())


def save(path, value):
    (BUNDLE / path).write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


def lines(path):
    return [json.loads(row) for row in (BUNDLE / path).read_text().splitlines()]


def append_rows(path, rows):
    with (BUNDLE / path).open("a") as out:
        for row in rows:
            out.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")


def artifact(path):
    path = Path(path)
    blob = (BUNDLE / path).read_bytes()
    return {"path": path.as_posix(), "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}


def update_handoff(consumer, port_refs, new_requirements):
    path = Path("handoffs") / f"{consumer}.json"
    relay = load(path)
    relay["files"].extend([str(EVIDENCE / "linked_port_graph.json"), str(EVIDENCE / "c_measurement_crosswalk.json")])
    relay["requirements"].extend(new_requirements)
    relay["open_port_ids"] = port_refs
    if consumer in ("P08", "P09"):
        relay["files"].append(str(EVIDENCE / "resolution_boundary_raw.json"))
    save(path, relay)


c_measurement = EVIDENCE / "p05c_openesm_qualification.json"
graph_path = EVIDENCE / "linked_port_graph.json"
checkpoint_path = EVIDENCE / "resolution_boundary_raw.json"
comparison_path = EVIDENCE / "replay_comparison.json"
c_receipt = load(c_measurement)
graph, boundary, comparison = load(graph_path), load(checkpoint_path), load(comparison_path)
assert comparison["replay_pass"] and comparison["native_pass"]
assert all(row["pass"] for row in boundary["checks"])

# Compare the byte reproduction of the historical registry before appending provenance and open ports.
regenerated = args.registry_replay
paths = ("function_registry.jsonl", "function_crosswalk.csv", "authority_matrix.jsonl",
         "uid_reconciliation.jsonl", "open_ports.jsonl", "input_manifest.json", "g2_delta_index.json",
         "registry_receipt.json", "bound_ports.json", "decisions_upstream.jsonl", "lot_index.json")
registry_proof = [artifact(path) | {"byte_identical_before_additive_update":
                 (BUNDLE / path).read_bytes() == (regenerated / path).read_bytes()} for path in paths]
assert all(row["byte_identical_before_additive_update"] for row in registry_proof)
assert Counter(row["role"] for row in lines("authority_matrix.jsonl")) == {
    "PROPOSAL": 28, "READ_ONLY_PROJECTION": 8
}
with (BUNDLE / "function_crosswalk.csv").open(newline="") as stream:
    assert sum(1 for _ in csv.DictReader(stream)) == 1378
assert len(lines("function_registry.jsonl")) == 1222
save(EVIDENCE / "registry_regeneration.json", {"historical_commit": BASE, "identical": len(paths), "artifacts": registry_proof})

measures = [
    {"uid": "p02:62bda8e283b2d2d3", "schema": "individu.attachement[objet]",
     "ports": ["previous", "target", "rate", "dt"], "observable": "six ordinal state-attachment items",
     "qualification": "COMPONENT_MEASUREMENT_ONLY", "missing": "addressed object and operational temporal mapping"},
    {"uid": "p02:f492ae99a1b9da89", "schema": "individu.sentiment_securite",
     "ports": ["previous", "target", "rate", "dt"], "observable": "feel_loved and rely_on",
     "qualification": "CANDIDATE_PROXY_ONLY", "missing": "construct and intervention validation for G2 felt safety"},
    {"uid": "p02:d6486ca45c6970d0", "schema": "individu.plasticite_attachement[objet]",
     "ports": ["occurrence_rate"], "observable": "repeated state items with questionnaire time",
     "qualification": "INPUT_ONLY", "missing": "indexed target, causal perturbation and out-of-sample validation"},
    {"uid": "p02:a94ad1735174b7c8", "schema": "individu.confiance[personne,domaine]",
     "ports": ["semantic_source_bundle"], "observable": None, "qualification": "OPEN",
     "missing": "addressed partners and domains, delivery provenance and observed outcomes"},
]
assert {m["uid"] for m in measures} <= {row["uid"] for row in lines("uid_reconciliation.jsonl")}
save(EVIDENCE / "c_measurement_crosswalk.json", {"dataset": c_receipt["dataset"], "source": str(c_measurement),
    "rows": measures, "function_uid_added": False, "port_closed": False})
manifest = load("input_manifest.json")
manifest["report"]["attachment_bytes_matched"] = True
manifest["report"]["attachment_name"] = "Texte collé.txt"
manifest["followup"] = {"historical_P05_J": BASE, "file_and_tree_checks": artifact(EVIDENCE / "input_verification.json"),
    "independent_registry_regeneration": artifact(EVIDENCE / "registry_regeneration.json"),
    "p05_c_empirical_intake": {"qualification": artifact(c_measurement), "crosswalk": artifact(EVIDENCE / "c_measurement_crosswalk.json"),
        "files": c_receipt["files"], "access": "Notion P05-C; acquired by the file-content connector; participant data kept private"}}
save("input_manifest.json", manifest)
lots = load("lot_index.json")
lots.append({"source": "C-openESM", "lot": "P05-C", "kind": "NOTION_EMPIRICAL_INPUT", "path": str(c_measurement),
             "version": "2.0.0", "doi": "10.5281/zenodo.22953122", "function_or_model_qualified": False})
save("lot_index.json", lots)

open_specs = [
    ("P05-J-OPEN-C-ATTACH", "C", "p02:62bda8e283b2d2d3", "target / rate / previous",
     "Objet ou personne adressé, correspondance d'échelle, fenêtre de réponse et validation humaine externe.",
     "Comparer les observables ordinaux par objet et contexte, avec temps de réponse et séparation par personne et période. Tester les variantes à paramètres des autres lots gelés.", ["P07", "P09"]),
    ("P05-J-OPEN-C-SAFETY", "C", "p02:f492ae99a1b9da89", "target / rate",
     "Correspondance du sentiment de sécurité G2 aux deux items de sécurité d'attachement, par contexte.",
     "Comparer les scores candidats à une mesure indépendante de sécurité situationnelle et à une perturbation d'accès, sans substituer une échelle à l'autre.", ["P07", "P09"]),
    ("P05-J-OPEN-C-PLASTICITY", "C", "p02:d6486ca45c6970d0", "taux d'adaptation indexé par objet",
     "Objet adressé, perturbation horodatée et loi de taux avec unité inverse du temps.",
     "Comparer le pas irrégulier à l'alternative constante sur des personnes et épisodes tenus à part, avec des cibles adressées et une loi de mesure préenregistrée.", ["P09"]),
    ("P05-J-OPEN-C-TRUST", "C", "p02:a94ad1735174b7c8", "semantic_source_bundle / feedback observé",
     "Partenaire, domaine, provenance de réception, retour observable horodaté et validation causale.",
     "Comparer vrai retour adressé, retour tardif et copie de même origine en gardant la valeur initiale, l'action et l'exposition constantes.", ["P07", "P09"]),
    ("P05-J-OPEN-I-FOLLOW-ON", "I/B", "p02:4480fbe28c4f44fd", "prior_skill_for_follow_on_view / enrolled_place",
     "Nouvelle occurrence d'inscription engageable et fenêtre de validité explicite de la compétence.",
     "Enchaîner une seconde pratique après mise à jour, refuser une lecture de compétence périmée puis reprendre avec une nouvelle version.", ["P06", "P09"]),
    ("P05-J-OPEN-CIVIL-RETURN", "B/C/D/Xp/G", "p02:37c2eff01b3b7698", "received_decision_for_option_view / action_proposal",
     "Politique de choix post-notification, consentement et nouvelle occurrence d'action imputée.",
     "Après avis tardif autorisé, exercer la nouvelle option, comparer un refus et un rejeu du même avis, puis vérifier une seule occurrence D.", ["P07", "P09"]),
    ("P05-J-OPEN-CARE-RETURN", "A/D/H/E", "p02:99158f290e8f7625", "body_after_effect / declared_assistance_need",
     "Loi d'évaluation du besoin après effet et durée de la nouvelle garde.",
     "Avec même accès et agenda, comparer besoin réévalué après effet, effet nul et soin annulé sur une nouvelle fenêtre, avec témoin de traitement non couvert.", ["P09"]),
    ("P05-J-OPEN-CHECKPOINT", "F/H/A/I/G", "p02:0e51afcfd1890036", "lossless checkpoint / pending obligations",
     "Persistance de l'empreinte attendue au point de reprise autoritatif, reprises après panne et protocole multi-autorités du moteur.",
     "Injecter interruption avant et après le transfert réel d'un lot d'engagements. Rejeter omission, permutation inadmissible et échéance altérée. Comparer les journaux après redémarrage en Python et Nim.", ["P08", "P09"]),
]
appended = [{"id": uid_open, "lot": lot, "uid": uid, "port": port, "missing": missing,
             "discriminator": test, "consumer": consumers,
             "evidence": str(c_measurement if lot == "C" else checkpoint_path if uid_open.endswith("CHECKPOINT") else graph_path)}
            for uid_open, lot, uid, port, missing, test, consumers in open_specs]
append_rows("open_ports.jsonl", appended)
registry = load("registry_receipt.json")
registry["open_rows"] = len(lines("open_ports.jsonl"))
registry["open_rows_added"] = [row["id"] for row in appended]
registry["historical_registration_replay"] = artifact(EVIDENCE / "registry_regeneration.json")
save("registry_receipt.json", registry)

new_decisions = [
    {"id": "P05-J-D06", "status": "D", "decision_mode": "LOGICAL_DELEGATION",
     "decision": "Réserver les SCC d'exécution aux ports réellement liés, en distinguant vue d'éligibilité et inscription, avis reçu et signalement, option affichée et proposition d'acte.",
     "necessity_or_evidence_limit": "La fusion d'adaptateurs crée deux retours absents des occurrences enregistrées. La récurrence de trajet reste une lecture d'état antérieur.",
     "scope": "Graphe du profil P05-J.reference.v1", "proof": artifact(graph_path)},
    {"id": "P05-J-D07", "status": "D", "decision_mode": "LOGICAL_DELEGATION",
     "decision": "Admettre openESM comme entrée de mesure ordinale qualifiée et conserver ses manquants et horaires réels.",
     "necessity_or_evidence_limit": "La table n'observe ni objet ou domaine adressé, ni retour de confiance, ni loi d'intervention.",
     "scope": "Qualification documentaire openESM 0054 v2.0.0 sans modèle humain", "proof": artifact(c_measurement)},
    {"id": "P05-J-D08", "status": "D", "decision_mode": "LOGICAL_DELEGATION",
     "decision": "Valider l'état source complet au chargement du checkpoint sans perte, y compris les occurrences, délais et clés ancrées.",
     "necessity_or_evidence_limit": "Une ancre peut manquer alors que les ensembles restants sont disjoints. Le témoin négatif du chargeur historique l'établit.",
     "scope": "Reprise exacte dans le registre d'essai P05-J, avec empreinte source fournie", "proof": artifact(checkpoint_path)},
]
append_rows("decision_register.jsonl", new_decisions)
g2 = load("g2_delta_index.json")
g2["verification_2026_12_19"] = {"new_G2_deltas": [], "empirical_intake": str(c_measurement),
    "state": "KEEP_G2_PARENT_AND_EXISTING_X_PASSIONS_REVIEW"}
save("g2_delta_index.json", g2)
for consumer, requirements in {
    "P06": ["Le témoin produit une vue d'éligibilité ultérieure. Exiger une nouvelle inscription avant un nouveau cycle de pratique."],
    "P07": ["Présenter séparément option, acte engagé et avis reçu. La table d'auto-observation C ne donne aucune autorité de confiance ni visibilité de production."],
    "P08": ["Utiliser le graphe port à port pour l'ordonnancement. Vérifier l'empreinte du snapshot autoritatif à la reprise sans perte et retenir le contre-exemple de l'ancre omise."],
    "P09": ["Préenregistrer une nouvelle occurrence pour éprouver les retours de soin, apprentissage et procédure non observés dans les traces actuelles."],
}.items():
    update_handoff(consumer, [row["id"] for row in appended if consumer in row["consumer"]], requirements)
handoff = load("handoff.json")
handoff["package"] = FOLDER
handoff["logical_target"] = "audit/P05/integration/v1/"
handoff["publication_receipt"] = RECEIPT_FOLDER + "/publication_receipt.json"
save("handoff.json", handoff)

composition = load("composition_receipt.json")
composition["graph"]["adapter_level_feedback_scc"] = composition["graph"].pop("feedback_scc")
composition["graph"]["typed_port_scc"] = graph["typed_port_scc"]
composition["graph"]["typed_same_time_scc"] = graph["typed_same_time_scc"]
composition["graph"]["port_graph"] = artifact(graph_path)
composition["limits"].remove("P05-C new empirical intake not independently located")
composition["limits"].append("P05-C obtained an observational input only; directed trust and causal human model remain open")
composition["registry"] = registry
composition["verification_2026_12_19"] = {
    "published_parent_replay": artifact(comparison_path), "openesm": artifact(c_measurement),
    "additional_checkpoint_controls": {"passed": boundary["count"], "result": artifact(checkpoint_path)},
    "parent": BASE
}
save("composition_receipt.json", composition)
gate = load("gate_receipt.json")
gate["experimental_receipt"] = artifact("composition_receipt.json")
gate["empirical"] = {"P05_C_openESM": "EMPIRICAL_MEASUREMENT_INPUT_ONLY", "receipt": str(c_measurement),
                     "inherited_empirical_model_evidence_retained": True}
gate["report_input"]["attachment_verified"] = True
gate["publication_receipt"] = RECEIPT_FOLDER + "/publication_receipt.json"
gate["scoped_decisions"].extend(row["id"] for row in new_decisions)
gate["verification_2026_12_19"] = composition["verification_2026_12_19"]
save("gate_receipt.json", gate)
