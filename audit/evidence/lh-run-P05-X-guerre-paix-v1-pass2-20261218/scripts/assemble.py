"""Construit les registres P05-X à partir des preuves locales et des révisions verrouillées."""
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys

WORK = Path("/workspace/work")
CONTROL = WORK / "p05x-control"
REPO = WORK / "p05x-source"
RUN = WORK / "p05x-run"
JOB = "P05-X-guerre-et-paix-combat-et-urbanisme-armes-et-vehicules"
ROOT = Path(sys.argv[1])
BRANCH = "audit/lh-run-P05-X-guerre-paix-v1-pass2-20261218"
FOLDER = "audit/evidence/" + BRANCH.split("/")[-1]
G2, G1R, P04, P04V2 = (
    "94fd654febe73f0c54c094fbd17e37aec80f8662", "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "2e7a104349191e543ad5aaa5e89c81e4b0774319", "9fb1c032d4410293086d6b88a503efb9ea2cad97",
)
G = "audit/P02/v2/"
R = "audit/P03_reconciliation/v1/"
P = "audit/P04/"
BASE = "9307df90f0258ccb39aae0e8c9f38f76b7b0dd29"

def git(*args):
    return subprocess.check_output(["git", "-C", str(REPO), *args])

def read(path):
    return json.loads(path.read_bytes())

def blob(ref, path):
    return git("show", f"{ref}:{path}")

def json_blob(ref, path):
    return json.loads(blob(ref, path))

def jsonl_blob(ref, path):
    return [json.loads(line) for line in blob(ref, path).splitlines() if line]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def out(path, value):
    with (ROOT / path).open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2)
        file.write("\n")

def jsonl(path, rows):
    with (ROOT / path).open("x", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")

def table(path, rows):
    with (ROOT / path).open("x", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def existing(ref, path):
    data = blob(ref, path)
    return {"commit": ref, "path": path, "sha256": digest(data), "bytes": len(data),
            "git_blob_sha": git("rev-parse", f"{ref}:{path}").decode().strip()}

def copied(source, folder, name=None):
    target = ROOT / folder / (name or source.name)
    with target.open("xb") as file:
        file.write(source.read_bytes())

shutil.copytree(WORK / "p05x-import" / JOB / "v1", ROOT)
for name in ("recipes", "models", "scripts", "fixtures", "tests"):
    shutil.copytree(RUN / "work" / name, ROOT / name)
for name in ("inputs", "evidence", "logs", "results"):
    (ROOT / name).mkdir()
imported = read(ROOT / "import.json")
for path in Path("/workspace/attachments").glob("*/*guerre-et-paix*"):
    copied(path, "inputs")
for path in ("verify_sources.py", "assemble.py"):
    copied(CONTROL / path, "scripts")
for path in ("source_verification.json", "orchestrator_scope.patch"):
    copied(CONTROL / path, "evidence")
for path in ("import.stdout.json", "run.stdout.json", "worldfit.log", "orchestrator-nim.log"):
    copied(CONTROL / path, "logs")
copied(WORK / "p05x-discover.json", "logs", "discover.json")
for path in ("run.log", "gate_receipt.json"):
    copied(RUN / path, "logs", "orchestrator_" + path)
for path in ("results.json", "replay.json"):
    copied(RUN / path, "results")
copied(RUN / "input_lock.json", "evidence", "run_input_lock.json")
copied(CONTROL / "recipe.json", "recipes", "orchestrator_run.json")

# Sélection manuelle motivée par le rôle. Les détails et identités viennent de Git.
choices = {
    "ville.reseau_de_transport": ("SHARED_PORT", "P05-H", "topologie du trajet civil, lecture du graphe canonique"),
    "ville.etat_des_reseaux": ("SHARED_PORT", "P05-H", "intégrité des composants avant réparation; capacité dérivée à négocier"),
    "ville.vehicules_operationnels[type]": ("OWNED", "autorité du parc ouverte", "vue exacte de disponibilité; preuve de fixture, producteur d’instance ouvert"),
    "ville.temps_acces[cohorte,service]": ("OWNED", "autorité de projection ouverte", "vue des temps de trajet; le plus court chemin isolé ne produit pas la distribution de cohorte"),
    "ville.fiabilite_du_service[quartier,service]": ("OWNED", "autorité de projection ouverte", "vue de disponibilité selon fenêtre; le minimum instantané ne produit pas la distribution"),
    "ville.structure_du_parc_bati": ("CONTEXT", "P05-H / instance ouverte", "composition du parc nécessaire aux changements séculaires"),
    "ville.occupation_des_quartiers": ("SHARED_PORT", "P05-D/E", "poids/dénominateurs des cohortes résidentielles"),
    "ville.zonage_en_vigueur": ("CONTEXT", "P05-G / instance ouverte", "règles d’usage nécessaires à l’extension urbaine"),
    "ville.droits_de_construire[parcelle]": ("SHARED_PORT", "P05-G/F", "droit préexistant à consommer avant transformation du bâti"),
    "ville.regle_acces_aux_services": ("SHARED_PORT", "P05-G/H", "admissibilité institutionnelle du trajet et du service"),
    "ville.voyageurs_en_attente": ("OPEN", "P05-H / instance ouverte", "observations de file nécessaires à la comparaison congestion"),
    "ville.departs_programmes": ("CONTEXT", "P05-H", "capacité de flotte par créneau, non représentée dans le pilote"),
    "ville.charge_de_transport[cohorte]": ("OPEN", "P05-H / instance ouverte", "distribution des durées avec congestion et partition"),
    "ville.precarite_residentielle[cohorte]": ("SHARED_PORT", "P05-D/E", "conséquence civile à valider avec les cohortes résidentielles"),
    "village_ilot.duree_service_interrompu[service,fenetre]": ("OPEN", "instance ouverte", "observation de mémoire et reprise à une autre échelle"),
    "commun.capacite_de_service[service]": ("SHARED_PORT", "P05-H / instance ouverte", "unité réelle de capacité et détenteur à vérifier"),
    "commun.dossier_de_maintenance[actif]": ("SHARED_PORT", "P05-H/F", "historique du parc et entretien, lecture seulement"),
    "commun.maintenance_en_attente[gestionnaire]": ("SHARED_PORT", "P05-H/F", "file pour la dynamique de reconstruction"),
    "commun.engagements": ("SHARED_PORT", "P05-G", "engagements et échéances canoniques consommés par la négociation"),
    "commun.incidents[classe,fenetre]": ("OPEN", "instance ouverte", "vue de journal; l’incident de jeu n’a aucun effet canonique"),
    "polity_colonie.heritage_des_engagements": ("OPEN", "P05-G / instance ouverte", "mémoire institutionnelle; le score d’accord n’en implémente pas le contrat"),
    "polity_colonie.couverture_des_services[cohorte]": ("OPEN", "P05-E/H / instance ouverte", "agrégation inter-échelles avec dénominateurs et résidu"),
    "polity_colonie.vehicules_spatiaux": ("OUT_OF_SCOPE", "hors du pilote civil", "aucune extension du scénario civil au parc spatial"),
    "individu.mobilite_effective": ("KEEP", "registre individuel", "protection G1R; aucune seconde valeur pour un individu"),
}
items = {v["label"]: v for v in jsonl_blob(G2, G + "candidate_items.jsonl") if v["kind"] == "schema_variable"}
routes = {v["uid"]: v for v in jsonl_blob(P04, P + "representation_routes.jsonl")}
producer = {v["uid"]: v for v in jsonl_blob(G2, G + "historical_producer_routes.jsonl")}
contracts = {}
for layer in {items[label]["layer"] for label in choices}:
    contracts.update({v["uid"]: v for v in jsonl_blob(G2, G + f"item_contracts/{layer}.jsonl")})
scheduler = {v["core_family"]: v for v in jsonl_blob(G1R, R + "mechanism_scheduler_matrix.jsonl") if v["core_family"]}
boundary = {v["id"]: v for v in json_blob(P04V2, P + "v2/boundary_ports.json")["mechanisms"] if v["id"]}
m40 = json_blob(G2, G + "M40_port_spec.json")["contracts"]
sccs = json_blob(G2, G + "scc_plan.json")
edges = list(csv.DictReader(io.StringIO(blob(G2, G + "dependency_edges.csv").decode())))
bindings, scope_rows, dependency_rows = [], [], []
for label, (status, dependency, rationale) in choices.items():
    item = items[label]
    uid = item["uid"]
    contract = contracts[uid]
    route = routes[uid]
    direct = [
        {"mechanism": mechanism["id"], "source_schema_id": label, "role_field": field,
         "mechanism_uid": scheduler[mechanism["id"]]["uid"],
         "authority_instance": boundary[mechanism["id"]]["authority_instance"]}
        for mechanism in m40
        for field in ("read_schema_ids", "write_schema_ids", "projection_schema_ids")
        if label in mechanism.get(field, [])
    ]
    components = {
        key: len(next((c for c in sccs[key]["components"] if uid in c), []))
        for key in ("structural_candidate", "instantaneous_projection_candidate", "initialization")
    }
    incident_edges = [e for e in edges if uid in (e["from_uid"], e["to_uid"])]
    scope_rows.append({
        "uid": uid, "source_id": item["source_id"], "label": label, "scope_status": status,
        "layer": item["layer"], "type": contract["semantic_type"], "domain": contract["domain"],
        "dimension": contract["dimension_candidate"], "authority": contract["authority_candidate"],
        "candidate_owner": contract["owner_candidate"], "dependency_coordination": dependency,
        "temporal": contract["horizon"], "p04_profile": route["profile"], "p04_status": route["status"],
        "protected": route["protected"], "exact_m40_roles": "|".join(f"{r['mechanism']}:{r['role_field']}" for r in direct),
        "documentary_families": "|".join(contract["mechanism_families"]),
        "instantaneous_scc_members": components["instantaneous_projection_candidate"],
        "incident_dependency_edges": len(incident_edges), "scope_reason": rationale,
    })
    bindings.append({
        "uid": uid, "scope_status": status, "canonical_runtime_binding": None,
        "status": "KEEP_NO_WRITE" if status == "KEEP" else "OPEN_INSTANCE_NO_BINDING",
        "declared_schema_roles": direct,
        "producer_route": producer.get(uid, {}).get("route_semantics"),
        "p04": {"profile": route["profile"], "status": route["status"]},
        "temporal": contract["horizon"], "authority_instance": None,
        "reason": rationale,
    })
    dependency_rows.append({
        "uid": uid, "origin": f"{G2}:{G}dependency_edges.csv", "candidate_component_sizes": components,
        "edge_types": dict(Counter(e["type"] for e in incident_edges)),
        "incident_edges": incident_edges,
        "m40_roles": direct, "historical_producer": producer.get(uid), "p04_route": route,
    })
table("scope_items.csv", scope_rows)
jsonl("port_bindings.jsonl", bindings)
jsonl("evidence/dependency_details.jsonl", dependency_rows)
out("scope.json", {
    "job": JOB, "version": "v1", "instructions_version": "0.0.6",
    "status": "PARTIAL", "source": "§8; export original et annexes vérifiées",
    "selection_rule": "Rôle de stock, réseau, vue de service, capacité, engagement ou dépendance civile; autorité et dimension relues dans le contrat de chaque item.",
    "scope_counts": dict(Counter(row["scope_status"] for row in scope_rows)),
    "selection_count": len(scope_rows), "G2_candidates_preserved": 3632, "G1R_D02_protected": 158,
    "prototypes": ["réparation civile", "confiance et médiation", "parc civil", "accès et capacité d’un service", "incident de jeu symbolique"],
    "limits": ["raccords d’instance", "distributions de cohorte", "dynamique séculaire du bâti", "comparaison CTM", "réparation multi-réseaux en production", "effets causaux externes", "jouabilité humaine"],
    "preservation": "Les identités et décisions parentes restent aux révisions verrouillées. OWNED désigne une sortie à examiner, sans transfert d’autorité.",
})
results = read(RUN / "results.json")
functions = [
    ("restoration", "réparation d’un stock de capacité de service", "units / période fictive", "stock, plafond, effort", "une transition synthétique", "SYNTHETIC_FIT", ["ville.etat_des_reseaux"], "sortie scalaire pilote, relation actif-composant-intégrité G2 ouverte"),
    ("confidence", "mise à jour de la confiance dans un accord", "points fictifs 0–10", "état précédent, signal de vérification, rupture", "une occurrence de suivi fictive", "SYNTHETIC_FIT", ["commun.engagements", "polity_colonie.heritage_des_engagements"], "score local; ni écriture de droit ni hazard empirique"),
    ("operational_fleet", "comptage par catégorie des actifs disponibles", "actifs", "identité locale, catégorie, booléen disponible", "snapshot", "EXACT_FIXTURE", ["ville.vehicules_operationnels[type]"], "contexte de déclenchement et sources canoniques à lier"),
    ("service_capacity", "minimum de capacités commensurables en série", "unités par période fictive", "capacités locales et offre du parc normalisée", "snapshot suivant la réparation", "EXACT_FIXTURE", ["commun.capacite_de_service[service]", "ville.fiabilite_du_service[quartier,service]"], "domaine en série; la fiabilité est une distribution encore ouverte"),
    ("access_times", "plus court trajet civil fictif non orienté", "durée en unités fictives", "arêtes positives, origines, destination", "snapshot", "EXACT_FIXTURE", ["ville.reseau_de_transport", "ville.temps_acces[cohorte,service]"], "distance ponctuelle; file, permissions, cohortes et congestion à brancher"),
    ("incident_choice", "menu de médiation d’un incident fictionnel", "jetons de jeu et issue symbolique", "action, jetons, consentement fictif", "décision de joueur", "GAME_DESIGN_FIXTURE", ["commun.incidents[classe,fenetre]"], "état de jeu isolé, sans écriture sur la simulation"),
]
registry = []
for local, description, unit, inputs, time, gate, labels, limit in functions:
    fit = results["fits"].get(local)
    registry.append({
        "local_symbol": f"models.pilot.{local}", "description": description,
        "scope_uids_reviewed": [items[label]["uid"] for label in labels],
        "canonical_output_uid": None, "canonical_port": None, "authority_instance": None,
        "inputs_and_domain": inputs, "unit": unit, "temporal_contract": time,
        "form": fit["selected_form"] if fit else "règle discrète définie dans le code",
        "alternatives": [candidate["form"] for candidate in fit["candidates"]] if fit else [],
        "mode": gate, "evidence": "results/results.json", "test": "tests/test_pilot.py",
        "limits": limit,
    })
jsonl("function_registry.jsonl", registry)
parameters = []
for local, fit in results["fits"].items():
    parameters.append({"local_function": local, "parameter": "coefficient",
                       "value": fit["coefficient"], "domain": "0 à 4 par quarts",
                       "basis": fit["selected_form"], "kind": "SYNTHETIC_CALIBRATION_ONLY",
                       "parents": "figés par contextes", "fixture": "fixtures/calibration.json",
                       "export_to_engine": False})
parameters.extend([
    {"local_function": "restoration", "parameter": "shape constants", "value": {"saturation_scale": 4, "threshold_offset": 2}, "kind": "FIXTURE_CONVENTION"},
    {"local_function": "confidence", "parameter": "prior factors and bound", "value": {"regular": "1/2", "breach": "1/4", "bounds": [0, 10]}, "kind": "FIXTURE_CONVENTION"},
    {"local_function": "incident_choice", "parameter": "mediation token cost", "value": 1, "kind": "GAME_CONVENTION"},
    {"local_function": "service_capacity", "parameter": "civil fleet places per operational unit per period", "value": 4, "kind": "FIXTURE_CONVENTION"},
])
jsonl("parameter_registry.jsonl", parameters)
jsonl("model_receipts.jsonl", [{
    "local_symbol": row["local_symbol"], "gate": row["mode"], "status": "PASS_FIXTURE",
    "validation": "two context-disjoint synthetic partitions" if row["mode"] == "SYNTHETIC_FIT" else "contractual witness",
    "raw": "results/results.json", "raw_sha256": digest((ROOT / "results/results.json").read_bytes()),
    "external_empirical": "NOT_EVALUATED", "external_causal": "NOT_EVALUATED",
    "human_playability": "NOT_EVALUATED", "engine_integration": "OPEN"
} for row in registry])

prior = []
for line in jsonl_blob(G1R, R + "decision_register.jsonl"):
    if line["id"] in {"P01-D01", "P01-D02", "P03R-D01", "P03R-D02", "P03R-D03", "P03R-D04", "P03R-D05"}:
        prior.append({"id": line["id"], "status": "KEEP", "parent_status": line["status"],
                      "scope": line["subject"], "evidence": existing(G1R, R + "decision_register.jsonl")})
decisions = [
    ("P05-X-v1-D01", "D", "Le comptage des actifs disponibles est une vue d’un même instant; une identité peut contribuer au plus une fois.",
     "tests/test_pilot.py#test_fleet_projection_retains_zeros_and_refuses_duplicate_assets", "L’unicité est nécessaire à tout effectif; conserver la vue et refuser le doublon."),
    ("P05-X-v1-D02", "D", "Un résultat de jeu reste en lecture des états de simulation dans ce pilote. Aucun coût en jetons n’écrit un stock canonique.",
     "tests/test_pilot.py#test_replay_and_game_isolation", "Le mandat sépare le paramètre ludique et le stock de simulation."),
    ("P05-X-v1-D03", "D", "Une capacité disponible et un trajet accessible sont deux sorties distinctes. La capacité n’implique aucune connectivité.",
     "tests/test_pilot.py#test_service_composes_without_duplicate_production", "La fermeture d’une liaison donne une capacité positive et un quartier sans trajet."),
    ("P05-X-v1-A01", "A", "Transition de confiance, négociation et récidive en production.",
     "results/results.json", "Les coefficients synthétiques et la mémoire d’une occurrence ne déterminent aucun effet empirique."),
    ("P05-X-v1-A02", "A", "Propriétaires d’instance, schémas de frontière, R2/D3 et compatibilité monde complet.",
     "port_bindings.jsonl", "Les candidats et routes structurelles ne délèguent pas l’écriture."),
]
new_decisions = [{
    "id": identifier, "status": status, "decision_mode": "LOGICAL_DELEGATION" if status == "D" else "OPEN",
    "date": "2026-12-18", "scope": scope, "necessity_or_evidence_limit": reason,
    "proof": {"witness": proof, "path": proof.split("#")[0],
              "sha256": digest((ROOT / proof.split("#")[0]).read_bytes())},
    "limits": "portée locale; aucune ratification de loi externe, clé d’instance ou coefficients",
    "parent_versions": {"G2": G2, "G1R": G1R, "P04v2": P04V2},
    "migration": "aucune mutation de registre ou d’instance",
    "review_condition": "contre-exemple du contrat, ou nouveau contrat d’instance autoritatif",
} for identifier, status, scope, proof, reason in decisions]
jsonl("decision_register.jsonl", [*prior, *new_decisions])
table("keep_or_delta.csv", [
    {"reference": row["id"], "decision": "KEEP", "reason": row["scope"]} for row in prior
] + [
    {"reference": row["id"], "decision": "LOCAL_ONLY", "reason": row["scope"]} for row in new_decisions if row["status"] == "D"
] + [{"reference": "G2 v2", "decision": "KEEP", "reason": "Aucun changement des UID, contrats et preuves."}])
jsonl("g2_delta.jsonl", [])
gaps = [
    ("Réparation urbaine", "Séries par service avec interventions, interruptions, capacité et coûts observés", "Estimer les effets propres de l’effort et des dépendances sur périodes/villes réservées.", "OPEN_EMPIRICAL"),
    ("Accès et parc", "Demandes, créneaux, règles, capacités et temps de trajet par contexte civil", "Comparer graphe et modèle de flux sur un même débit observable puis vérifier la suffisance P04.", "OPEN_EMPIRICAL"),
    ("Accords et médiation", "Épisodes documentés, engagements, vérification, ruptures, sélection institutionnelle", "Identifier les mécanismes avant tout effet externe; comparer automate, négociation et durée.", "OPEN_CAUSAL"),
    ("Services et paix", "Données autorisées sur usages et trajectoires par contexte, identification de la confusion", "Aucun signe global arrêté; tester indépendance ou effet conditionnel.", "OPEN_CAUSAL"),
    ("Conséquences civiles", "Cohortes et observations de durée d’interruption avec dénominateurs et partitions", "Coordination avec P05-D/E/H pour l’aval et mécanisme de réparation.", "OPEN_EMPIRICAL"),
    ("Représentation et résolution", "R2/D3, résidu, autorité d’instance et budget par sortie", "Tester raffinement, équivalence et cadence après contrat P04/G1R.", "OPEN_INTEGRATION"),
    ("P04 et P04x historiques", "P04_proofs.zip original et paquet original P04x X01–X15", "Récupération historique conditionnelle; la reconstruction X01r–X15r est distincte.", "OPEN_ARCHIVAL"),
    ("Jeu", "Sessions consenties, choix en contexte, compréhension, agency", "Mesurer la lisibilité et la diversité qualitative des choix.", "OPEN_HUMAN"),
]
table("empirical_gaps.csv", [
    {"topic": a, "missing": b, "discriminator": c, "status": d} for a,b,c,d in gaps
])
sources = read(CONTROL / "source_verification.json")
selected_neighbors = [
    ("P05-F", "895f06f796bcb71010336f71b046364016ff9d23", "audit/P05/P05-F/v1/completion_2026-12-18/handoff.json"),
    ("P05-E", "01f0bf3d47806aa5b16a3dccc0cd31b43c23d60d", "audit/P05/P05-E/v1/dependencies_and_handoffs.json"),
    ("P05-G", "642da461572f7628398c925a966db5f451339efe", "audit/P05/P05-G/v1/gate_receipt.json"),
]
direct_sources = [
    ("G2", G2, G + "gate_receipt.json"),
    ("G1R", G1R, R + "handoff/P05.json"),
    ("P04", P04V2, P + "v2/handoff.json"),
    ("P04x", "863ec1b56637db68c6e3e6758bcc4c2c2b74df61", "audit/P04x/reconstruction_G1R_2026-12-15/interfaces/P05_interface.json"),
    *selected_neighbors,
]
head_checks = [
    ("P02 récupération", "5a8e38a785671aabd915be4a15ca24a38d850f3c", "publication du complément vérifiée; G2 v2 inchangé comme parent identitaire"),
    ("P04 compléments", "11a878030fc014c88da94111d4274db0ded78acf", "preuves de frontières et rejeu ciblés; base P04 v2 conservée"),
    ("P04 archives", "a22de0eb6690e049ff467db19ffaed181b50a38c", "archives d’entrées et de passe 2 récupérées; original P04_proofs.zip non établi"),
    ("P04x vérification", "863ec1b56637db68c6e3e6758bcc4c2c2b74df61", "publication et interface contrôlées; archive de reconstruction vérifiée, R2/D3 ouverts"),
    ("P05-F production", "8ad791e28dfc2532237c088ec631b90ae9491958", "périmètre et tests de ce lot"),
    ("P05-F extension", "73ccb5fc7dcf0bcd81e74f23236ea7777592c187", "inventaire cumulatif"),
    ("P05-F export19", "12e94f4b0f5c1b61b9776127833e5fa8cf472388", "rejeu indépendant; aucune autorité héritée"),
    ("P05-F complément", "895f06f796bcb71010336f71b046364016ff9d23", "reçu du handoff, statut PARTIAL"),
    ("transfert du lot", sources["transfer_commit"], "469 pièces vérifiées; aucun résultat antérieur de passe 2 sur la branche de transfert"),
]
out("source_manifest.json", {
    "instructions_version": "0.0.6",
    "original": imported,
    "historical_manifest": {"sha256": next(d for p, d in sources["exact_attached_matches"].items() if "_input_manifest_" in p),
                            "status_at_pass_1": sources["historical_research_status"]},
    "source_verification": {"path": "evidence/source_verification.json",
                            "sha256": digest((ROOT / "evidence/source_verification.json").read_bytes()),
                            "git_blobs": sources["source_git_blobs"], "transport_payloads": sources["transport_payloads"]},
    "current_notion_reads": [
        {"role": "programme §8", "url": "https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3", "read": True},
        {"role": "guide 0.0.6", "url": "https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1", "read": True},
        {"role": "méthode §12.14", "url": "https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020", "read": True},
    ],
    "heads_reviewed": [{"area": label, "commit": ref, "disposition": detail} for label, ref, detail in head_checks],
    "binding_context": [{"role": label, **existing(ref, path)} for label, ref, path in direct_sources],
    "data": {"mode": "fixtures créées pour le lot", "empirical_imports": [],
             "authorization": "mandat de passe 2 et dépôt GitHub privé désigné; aucune redistribution de donnée externe"},
})
out("input_lock.json", {
    "job": JOB, "version": "v1", "instructions_version": "0.0.6",
    "status": sources["status"],
    "historical_research_status": sources["historical_research_status"],
    "historical_transfer": sources["transfer_commit"], "original_sha256": imported["sha256"],
    "documentary_files": sources["exact_attached_matches"], "pins": sources["confirmed_pins"],
    "bootstrap": "5da4f35eb87cd9b96a2a8b29f97def93e92b687c",
    "orchestrator_reference": "ba70ba3ffc697fbdaaebcec69f54d598b99a8665",
    "orchestrator_used": "7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab",
    "orchestrator_local_scope_patch_sha256": digest((ROOT / "evidence/orchestrator_scope.patch").read_bytes()),
    "execution": read(RUN / "input_lock.json"),
})
out("dependencies_and_handoffs.json", {
    "status": "PARTIAL", "parents": sources["confirmed_pins"],
    "authority": "Aucun producteur d’instance assigné par cette livraison.",
    "coordination": [
        {"lot": "P05-G", "boundary": "droits, mandats et engagements", "direction": "lecture candidate", "status": "OPEN"},
        {"lot": "P05-F", "boundary": "ressources, entretien et coûts", "direction": "lecture candidate", "status": "OPEN"},
        {"lot": "P05-H", "boundary": "topologie, capacité, mobilité civile", "direction": "lecture candidate", "status": "OPEN"},
        {"lot": "P05-D/E", "boundary": "foyers, demande de services, logement, mobilité et déplacement", "direction": "lecture/proposition à typer", "status": "OPEN"},
        {"lot": "P05-J", "boundary": "tests et rapprochement des vues", "direction": "handoff", "status": "FIXTURE_DELIVERED"},
    ],
    "scc": {"production": "OPEN_INSTANCE", "source": f"{G2}:{G}scc_plan.json",
            "details": "evidence/dependency_details.jsonl",
            "local_order": ["stocks et parc au snapshot", "capacité disponible", "projection des temps d’accès"],
            "local_agreement": "mise à jour avec mémoire de l’occurrence précédente en branche indépendante",
            "time_policy": "Contrat int64 µs et phase/microstep à intégrer côté ordonnanceur G1R; la période fictive ne fixe aucune cadence réelle."},
    "p04_p04x": "Autorités, fenêtres, partitions, résidus et budgets restent à lier. Le pilote ne démontre ni rehaussement ni abaissement G1R/P04.",
})
def count_tests(path):
    import re
    log = (ROOT / path).read_text()
    count = int(re.search(r"Ran (\d+) tests?", log)[1])
    if not log.rstrip().endswith("OK"):
        raise ValueError(f"Suite incomplète: {path}")
    return count

worldfit_count = count_tests("logs/worldfit.log")
orchestrator_count = count_tests("logs/orchestrator-nim.log")
pilot_count = int((ROOT / "logs/orchestrator_run.log").read_text().split("Ran ")[-1].split()[0])
out("gate_receipt.json", {
    "job": JOB, "version": "v1", "status": "PARTIAL",
    "inputs": sources["status"], "original": "BYTE_EXACT",
    "synthetic": {"status": "PASS_FIXTURE", "tests": pilot_count,
                 "calibrated_outputs": len(results["fits"]), "replay": "BYTE_EXACT"},
    "non_regression": {"worldfit": {"commit": BASE, "passed": worldfit_count},
                       "orchestrator": {"git_base": "7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab",
                                        "passed": orchestrator_count}},
    "model_interventions": "PASS_FIXTURE_ONLY", "empirical": "OPEN", "external_causal": "OPEN",
    "playability": "12 enchaînements symboliques; humains OPEN", "engine_integration": "OPEN",
    "g2_delta": 0, "local_logical_decisions": 3,
    "publication": "RECEIPT_SIDECAR",
})
out("handoff.json", {
    "job": JOB, "version": "v1", "status": "PARTIAL",
    "publication_destination": FOLDER, "publication_branch": BRANCH,
    "publication_receipt": FOLDER + "/publication_receipt.json (commit additif après le paquet scellé)",
    "handoff": ["gate_receipt.json", "dependencies_and_handoffs.json", "scope_items.csv",
                "port_bindings.jsonl", "composition_report.md", "research_P05.md", "notion_update.md"],
    "protected": {"G2": G2, "G1R": G1R, "BASE": BASE},
    "editorial": "Écrire dans Notion uniquement sur indication d’une destination; la note est livrée dans GitHub.",
})
out("evidence/execution_authorization.json", {
    "explicit_user_scope": "Passe 2 autorisée; expérimentations et dépôt dans ThomasValbret/nimGen_pyGen.",
    "technical_review": "Dépôt privé avec droits push déclarés par le connecteur. Relecture des sept fichiers de recette et tests, bibliothèque standard, aucun réseau, aucun secret.",
    "recipe_sha256": read(RUN / "input_lock.json")["approval"],
    "approval_kind": "Contrôle technique d’empreinte par Codex dans le mandat explicite de production.",
    "scope": "Aucun paquet externe exécuté par cette recette.",
})
print(f"{len(scope_rows)} UID documentaires, {len(registry)} fonctions, {pilot_count} tests pilote, {worldfit_count} tests worldfit, {orchestrator_count} tests orchestrateur")
