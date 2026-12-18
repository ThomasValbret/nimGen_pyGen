"""Produce the checked scientific receipts, scoped decisions and downstream contracts."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-18"
DEST = "audit/evidence/lh-run-P05-J-integration-v1-2026-12-18"


def read(path):
    return json.loads((ROOT / path).read_bytes())


def save(path, data):
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def p(path):
    return {"path": path, "sha256": digest(path)}


rule_data = [
    ("D01", "Autorité unique par clé, version et intervalle",
     "Une proposition issue d’un mécanisme distinct ne crée pas une autorité de commit. Un commit sur une lecture ou une autorité périmée est refusé. Un rejeu exact de la même occurrence est sans effet supplémentaire.",
     "G1R P01-A03, P03R-D04, G2 M40", "Refus individuel des producteurs directs, contention et version périmée sur les 28 schémas.",
     "Le classement des propriétaires de production et les politiques de priorité restent ouverts."),
    ("D02", "Projections, présence et échéance",
     "Une lecture de service ou d’accessibilité consomme un snapshot versionné. Une arrivée exige l’état de progression de l’obligation du porteur. Présence physique et résidence sont deux lectures distinctes.",
     "P04-V2-D01, P05-H-D03, P05-X-v1-D04, P05-E-D02", "Même vue instantanée à la réouverture, deux temps restants, et présence maintenue distincte de la résidence dans le circuit A/D/H/E.",
     "La règle fixe la frontière de lecture, sans choisir le modèle de transport ni la loi de résidence."),
    ("D03", "Observation et action accomplie",
     "Une copie de réception de même provenance est sans effet supplémentaire. Un retour à la même adresse dans le même groupe de dépendance n’est pas une preuve indépendante. Un apprentissage du profil exige un reçu de pratique accomplie. Notification et effet normatif gardent leurs dates.",
     "P05C-D02, P05B-D02/D04, P05-G-D02, P05-I-C1-D01", "Pré-réception refusée, conflit d’origine, annulation de pratique, annonce et effet séparés.",
     "Cette règle ne fixe ni une loi psychologique, ni la date normative de toutes les juridictions."),
    ("D04", "Obligation et transfert atomique",
     "Le transfert d’autorité couvre toutes les clés requises à une frontière de commit. Les obligations conservent leurs identités, unités et échéances. Une partition du profil reconstitue exactement les clés disjointes.",
     "P03R-D05, témoin P04 à deux clés", "Refus d’un transfert partiel ou périmé, retour exact de partition, comparaison appariée détail/partition pendant le trajet.",
     "Preuve R1 du profil. Les distributions conjointes et les budgets d’intervention restent ouverts pour R2."),
    ("D05", "Bilans par dimension et établissement de paramètres",
     "Chaque contrepartie se comptabilise avec ses unités et versions déclarées. Une observation, un coefficient d’exercice et une estimation empirique restent dans les profils qui les documentent.",
     "G1R numérique, P05-F-D01/D03, P05-A-D01/D06", "Les tests de paiement, de consommation, de garde, d’unité et de débordement reproduisent la séparation.",
     "Les valeurs chiffrées du banc sont des hypothèses d’exercice et ne deviennent aucun paramètre de monde."),
]
replay=read("evidence/comparison.json")
run=read("evidence/raw/run_receipt.json")
graph=read("evidence/raw/dependency_graph.json")
registry=read("registry_receipt.json")
assert run["passed"]==run["total"] and replay["replay_pass"] and replay["native_pass"]
assert not graph["same_physical_time_scc"]
original=(ROOT/"analysis_pass1.md").read_bytes()
named=(ROOT/"LH_P05-J_composition-inter-lots_analysis_pass1_v1_2026-12-18.md").read_bytes()
assert original==named
original_sum=hashlib.sha256(original).hexdigest()
assert all(line.startswith(original_sum+"  ") for line in (ROOT/"analysis_pass1.sha256").read_text().splitlines())
rules = []
for number,title,rule,parents,witness,limits in rule_data:
    rules.append({"id":"P05-J-"+number,"date":DATE,"status":"D",
                  "mode":"LOGICAL_DELEGATION_SCOPED","requirement":title,
                  "decision":rule,"scope":"frontières contractuelles démontrées du profil P05-J v1",
                  "parents":parents,"necessity":witness,"limits":limits,
                  "excluded_in_scope":"transition directe contredisant la garde ou la conservation du profil",
                  "evidence":[p("evidence/raw/checks_raw.json"),p("gate_parent_extract.json")],
                  "simulation":"Coherence des enregistrements versionnés, motifs de refus et chronologie vérifiables.",
                  "game":"Les conséquences et refus peuvent être observés dans les scénarios. Évaluation humaine ouverte.",
                  "migration":"Ajouter comme overlay. Garder les sorties, décisions et sources parent épinglées.",
                  "revision":"Contre-exemple dans le même domaine ou nouvelle preuve et nouveau contrat explicites."})
open_decisions = [
    ("A01","Autorités et permissions production G/F/H/D/E","authority_matrix.jsonl","P08/P09"),
    ("A02","Effets A/E, lois cliniques ou données de populations et entrées d’adaptation", "open_ports.jsonl","P09"),
    ("A03","Profils de choix et compétence, transfert B/C/I et acquisitions empiriques C non localisées","open_ports.jsonl","P06/P07/P09"),
    ("A04","R2 par intervention, D3 complet et SCC physiques hors banc","evidence/raw/dependency_graph.json","P08/P09"),
    ("A05","Jouabilité humaine et valeur des arbitrages vécus","composition_report.md","P07/P09"),
]
for suffix,decision,file,consumer in open_decisions:
    rules.append({"id":"P05-J-"+suffix,"date":DATE,"status":"A","decision":decision,
                  "consumer":consumer,"discriminator_path":file})
with (ROOT/"decision_register.jsonl").open("w") as stream:
    for row in rules:
        stream.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+"\n")
    for line in (ROOT/"decisions_upstream.jsonl").read_text().splitlines():
        stream.write(json.dumps({"disposition":"KEEP_PARENT_WITH_SCOPE",**json.loads(line)},ensure_ascii=False,sort_keys=True)+"\n")

save("composition_receipt.json", {"job":"P05-J","version":"v1","execution":run,"registry":registry,
     "graph":{"adapters":len(graph["nodes"]),"observed_edges":len(graph["edges"]),
              "feedback_scc":graph["all_dependencies_scc"],"same_time_scc":graph["same_physical_time_scc"]},
     "checks":p("evidence/raw/checks_raw.json"),"traces":p("evidence/raw/traces_raw.json"),
     "reference_runtime":{"python":"3.12.14","nim":"2.2.6","comparison":p("evidence/comparison.json"),
                          "bytewise_replay_files":len(replay["replay_files"]),"native_integer_fields":len(replay["python_nim"])},
     "simulation":"R0/D1 sur les fichiers comparés, R1 sur le partitionnement exact et les observables testés. Permutations ciblées.",
     "game":"Actions et résultats de banc, intervention appariée, neutralité de la lecture.",
     "limits":["no production scheduler certification", "no external causal or gameplay validation",
               "no R2 or D3 generalization", "P05-C new empirical intake not independently located"]})
save("gate_receipt.json", {"job":"P05-J","version":"v1","technical":"PASS_SCOPED","scientific":"PARTIAL",
     "report_input":{"sha256":original_sum,"copies_byte_identical":True,"provenance":"texte intégral fourni dans le chat"},
     "admitted":"bounded reference composition and logical invariants",
     "experimental_receipt":p("composition_receipt.json"),
     "scoped_decisions":[row["id"] for row in rules if row["status"]=="D"],
     "production_instance_binding":"OPEN",
     "replication":{"D1":"PASS_SCOPED","D2":"ORDER_PERMUTATIONS_SCOPED","D3":"OPEN_GENERAL_10_NATIVE_VECTORS_PASS",
                    "R0":"PASS_SCOPED","R1":"EXACT_FIXTURE_PARTITION_PASS","R2":"OPEN"},
     "empirical":"scoped inherited evidence only, recent separate P05-C intake unlocated",
     "human_playability":"OPEN","G2_parent_unchanged":True,
     "publication_receipt":"audit/orchestrator-receipts/P05-J-integration-v1-2026-12-18/publication_receipt.json"})
save("handoff.json",{"job":"P05-J","version":"v1","package":DEST,
     "target":["P06","P07","P08","P09"],"gate":"gate_receipt.json",
     "provenance":"input_manifest.json","index":"lot_index.json","open":"open_ports.jsonl",
     "contracts":"bound_ports.json","relay_paths":[f"handoffs/{lot}.json" for lot in ["P06","P07","P08","P09"]]})
