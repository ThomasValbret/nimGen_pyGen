"""Reconcile P07 candidates using exact upstream IDs and path-scoped sources."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


EXPECTED = {"act_primitive_candidate": 232, "action_candidate": 13, "event_class": 240}
G2 = "94fd654febe73f0c54c094fbd17e37aec80f8662"
BOUNDARY = "9fb1c032d4410293086d6b88a503efb9ea2cad97"
BASE = "9307df90f0258ccb39aae0e8c9f38f76b7b0dd29"
OPTIONS = {
    "extension.protection": ("SCENARIO_ONLY", "Équipement et droit d’usage à établir avant exposition."),
    "extension.consent": ("PERSON_OPTION_REFERENCE", "Permission personnelle, révocable, indexée par partenaire et acte."),
    "extension.norm": ("AUTHOR_ONLY", "Intervention contrôlée sur une disposition."),
    "extension.project": ("PERSON_OPTION_REFERENCE", "Proposition d’objectif, avec activité et moyens à lier."),
    "extension.reserve_time": ("PERSON_OPTION_REFERENCE", "Engagement de calendrier, résolution de contention à lier."),
    "extension.restrict": ("AUTHOR_ONLY", "Le raccorder à une juridiction et à une procédure exigerait un acte différent."),
    "extension.channel": ("SCENARIO_ONLY", "Équipement et droits d’exploitation à lier."),
    "extension.inform": ("PERSON_OPTION_REFERENCE", "Message adressé, canal et réception datés."),
    "extension.identity": ("PERSON_OPTION_REFERENCE", "Demande civile, enregistrement et reconnaissance à éprouver."),
    "extension.conception": ("PERSON_OPTION_REFERENCE", "Capacités et accord mutuel à vérifier à exécution."),
    "extension.support": ("AUTHOR_ONLY", "Intervention sur un état d’attachement."),
    "extension.environment": ("AUTHOR_ONLY", "Intervention de scénario sur une valeur d’environnement."),
    "extension.teach": ("PERSON_OPTION_REFERENCE", "Instruction adressée sous conditions de savoir, délai et contact."),
}


def read(root, name):
    return json.loads((root / name).read_text())


def rows(root, name):
    return [json.loads(line) for line in (root / name).read_text().splitlines() if line]


def write(root, name, value):
    (root / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def write_rows(root, name, records):
    (root / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records))


def main(inputs, destination):
    p02, p03, p04, p05, p06, p08 = (inputs / name for name in ("p02", "p03", "p04", "p05", "p06", "p08"))
    catalogue = rows(p02, "candidate_items.jsonl")
    items = {item["uid"]: item for item in catalogue}
    assert len(items) == len(catalogue) == 3632
    counts = Counter(item["kind"] for item in catalogue)
    assert all(counts[kind] == count for kind, count in EXPECTED.items())
    mechanisms = {row["uid"]: row for row in rows(p02, "mechanism_contracts_candidates.jsonl")}
    time = {row["uid"]: row for row in rows(p03, "mechanism_scheduler_matrix.jsonl")}
    boundaries = read(p04, "boundary_ports.json")["mechanisms"]
    by_uid = {}
    kind_port = {"actions": "act_primitive_candidate", "events": "event_class"}
    for boundary in boundaries:
        for port, kind in kind_port.items():
            for record in boundary["ports"][port]:
                uid = record["uid"]
                if uid in items and items[uid]["kind"] == kind:
                    assert uid not in by_uid
                    by_uid[uid] = boundary
    options = {row["kind"]: row for row in read(inputs / "base", "data/game/individual_links.json")["extension_action_registry"]}
    assert options.keys() == OPTIONS.keys()
    registers = {"actions": [], "events": []}
    for item in catalogue:
        kind, uid, label = item["kind"], item["uid"], item["label"]
        if kind not in EXPECTED:
            continue
        row = {
            "g2": item,
            "source": {"commit": G2, "path": "audit/P02/v2/candidate_items.jsonl"},
            "binding_status": "DOCUMENTARY_ONLY",
            "instance_owner": None,
            "admissible_causal_witness": None,
            "exposed_in_p07": False,
        }
        if kind == "action_candidate":
            status, reason = OPTIONS[label]
            assert item["source_id"] == f"git:game_extension_action:{label}"
            row.update(
                reference={"commit": BASE, "path": "data/game/individual_links.json#extension_action_registry",
                           "entry": options[label], "resolver": "worldfit/game_links.py"},
                qualification=status, reason=reason,
            )
        else:
            binding = by_uid[uid]
            source_kind = "actions" if kind == "act_primitive_candidate" else "events"
            assert item["source_id"].startswith(f"35a:{binding['id']}:{source_kind}:")
            mech = mechanisms[binding["uid"]]
            row.update(
                boundary_commit=BOUNDARY,
                mechanism_uid=binding["uid"],
                mechanism=binding["id"],
                owner_candidate=binding["source_owner"],
                authority_status=binding["authority_instance"],
                preconditions=mech["preconditions"],
                source_delay=binding["source_delay"],
                source_trigger=binding["source_trigger"],
                source_return=binding["source_return"],
                event_uids=[p["uid"] for p in binding["ports"]["events"]] if source_kind == "actions" else [],
                cost="OPEN_INSTANCE",
                scheduler_status=time[binding["uid"]]["profile_status"],
                qualification=("ACTOR_INTENT_CANDIDATE" if source_kind == "actions"
                               else "EVENT_CLASS_CANDIDATE"),
                audience="OPEN_INSTANCE",
            )
        registers["events" if kind == "event_class" else "actions"].append(row)
    assert len(registers["actions"]) == 245 and len(registers["events"]) == 240
    write_rows(destination, "action_registry_candidates.jsonl", registers["actions"])
    write_rows(destination, "event_class_candidates.jsonl", registers["events"])

    relay = read(p05, "handoffs/P07.json")
    bound = {row["node"]: row for row in read(p05, "bound_ports.json")}
    anchors = {uid for node in relay["adapters"] for uid in bound[node]["uid_anchors"]}
    acts = rows(p06, "policy_acts.jsonl")
    actors = rows(p06, "research_actor_contracts.jsonl")
    p06_decisions = rows(p06, "decision_register.jsonl")
    p06_anchors = {uid for act in acts for uid in act["contexts"]} | {uid for actor in actors for uid in actor["existing_uids"]}
    all_anchors = anchors | p06_anchors
    assert all_anchors <= items.keys()
    assert len(acts) == 6 and len(actors) == 7
    authority = rows(p05, "authority_matrix.jsonl")
    open_ports = rows(p05, "open_ports.jsonl")
    decisions = [x for x in p06_decisions if str(x.get("id", x.get("decision_id"))).startswith("P06-D")]
    assert len(decisions) == 4
    write(destination / "results", "upstream_bindings.json", {
        "g2_counts": {kind: counts[kind] for kind in EXPECTED},
        "mechanism_links": len(by_uid),
        "directly_exposed_g2_candidates": 0,
        "P05-J": {
            "relay": relay, "composition": read(p05, "composition_receipt.json"),
            "adapters": [bound[node] for node in relay["adapters"]],
            "authority": [row for row in authority if row["uid"] in all_anchors],
            "uid_reconciliation": [row for row in rows(p05, "uid_reconciliation.jsonl") if row["uid"] in all_anchors],
            "open_ports": [row for row in open_ports if row["uid"] in all_anchors],
        },
        "P06": {"acts": acts, "actors": actors, "decision_keep": decisions, "relay": read(p06, "handoff.json")},
        "P08": {"migration": read(p08, "migration_spec.json"), "relay": read(p08, "handoff.json"),
                "persistence": "persistence_contract.md"},
    })


def instruments(parent, destination):
    # The verbatim Notion block is also preserved separately with its extraction metadata in input_lock.
    exact = (destination / "evidence/35h-instruments-i1-i10.md").read_text()
    matches = list(re.finditer(r"(?m)^<b>(I(?:10|[1-9]))\.", exact))
    assert [match[1] for match in matches] == [f"I{i}" for i in range(1, 11)]
    spec = read(parent, "instruments_spec.json")
    spec["status"] = "QUALIFICATION_DELTA"
    spec["source_verbatim"] = "evidence/35h-instruments-i1-i10.md"
    for index, (row, match) in enumerate(zip(spec["instruments"], matches)):
        assert row["id"] == match[1]
        end = matches[index + 1].start() if index < len(matches) - 1 else len(exact)
        row["verbatim_35h_section_9"] = exact[match.start():end].rstrip("\n")
        row["protocol_role"] = "OPERATIONALIZATION_EXISTING_P07_AND_35H_SECTION_12_6"
        row["delta_evidence"] = {
            "I1": "results/p08_resume.json; results/differential.json",
            "I2": "results/checks.json; results/policies.json",
            "I3": "results/policies.json: nombre de décisions/commandes synthétiques, temps actif humain absent",
            "I4": "Cibles humaines ouvertes",
            "I5": "Dénominateur d’engagement humain absent",
            "I6": "results/policies.json: alternatives, effet et ablation du reçu; réversibilité ouverte",
            "I7": "results/policies.json: comparaison appariée avec inaction",
            "I8": "results/policies.json: politiques simple, déléguée et détaillée; regret synthétique",
            "I9": "results/policies.json: deux contextes adverses, sans estimation de fréquence",
            "I10": "results/p08_resume.json; R2 ouvert",
        }[row["id"]]
    write(destination, "instruments_spec.json", spec)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("parent", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    main(args.inputs, args.destination)
    instruments(args.parent, args.destination)
