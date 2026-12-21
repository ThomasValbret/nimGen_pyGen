"""Joins and versioned dispositions for G2, the lot records and G4."""
import csv
import io
import json
import re
from collections import Counter, defaultdict

from common import indexed, json_text, require, sha256


SELECTION = {
    "INDISPENSABLE": "Retenu indispensable",
    "DEPENDENCY": "Retenu par dépendance",
    "OPTIONAL": "Optionnel",
    "DERIVED": "Dérivé",
    "CONTEXT": "Contextuel",
    "ALIAS": "Alias démontré",
    "DEFERRED": "Différé ou bloqué",
    "REJECTED": "Rejet motivé",
}
VERTICAL_LABELS = {
    "commun.membres[collectif]", "commun.ecritures_comptables", "commun.droits_reconnus",
    "commun.engagements", "commun.messages_en_transit", "commun.observations_disponibles[agent]",
    "commun.mandats", "individu.position", "individu.itineraire_engage", "foyer_equipage.registre_soins",
    "extension.registre_localisation_garde[objet]", "extension.activites_executees[personne]",
    "extension.calendrier_operations",
}
BOUNDED_VIEWS = {"commun.inventaire_physique[bien,lieu]", "ville.etat_des_reseaux"}
DOCUMENTARY_REFS = {
    "p02:11792aabcdd9def5", "p02:36a5b59446dacb53", "p02:a09d06268ba1295c",
    "p02:a09d07268ba12b0f", "p02:a09d08268ba12cc2",
}
G4_ENFORCED = {"APPLY_NORMATIVE", "APPLY_SCOPED", "RATIFIED_SCOPED"}
RECIPE_STATUS = "R_RECIPE_OR_OPERATOR"
CROSSWALK_COLUMNS = (
    "source_namespace", "source_id", "source_ref", "record_kind", "canonical_id",
    "related_g2_uids", "mapping_status", "disposition", "decision_status", "reason",
)


def reference_id(namespace, path, digest, line):
    return namespace + ":" + sha256(f"{path}\n{digest}\n{line}".encode())[:24]


def rows_by_uid(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["uid"]].append(row)
    return grouped


def read_corpus(source):
    items = indexed(source.get("g2", "candidate_items.jsonl", "jsonl"), "uid")
    g2, root = source.pins["g2"]
    contracts = indexed(
        [row for path in source.git.tree(g2, root + "item_contracts")
         for row in source.git.jsonl(g2, path)], "uid")
    protected = indexed(source.git.jsonl(g2, "audit/P02/protected_individual_baseline.jsonl"), "uid")
    base = indexed(source.git.jsonl(g2, "audit/P02/candidate_items.jsonl"), "uid")
    additions = indexed(source.get("g2", "source_detail_additions.jsonl", "jsonl"), "uid")
    require(set(base).isdisjoint(additions) and set(base) | set(additions) == set(items), "Deltas historiques 2 936 + 696")
    require(set(items) == set(contracts), "Contrats de catalogue manquants")
    routes = indexed(source.get("p04", "representation_routes.jsonl", "jsonl"), "uid")
    require(set(routes) == set(items), "Routage P04 divergent")
    historical = indexed(source.get("g2", "historical_schema_fields.json")["rows"], "uid")
    htable = source.get("g2_history", "original/sources/table_passage_693.csv", "csv")
    decl = source.get("g2_history", "original/sources/inventaire_interactions_sources.csv", "csv")
    mechanisms = indexed(source.get("g2", "mechanism_contracts_candidates.jsonl", "jsonl"), "uid")
    require(len(decl) == len({row["source_item_id"] for row in decl}) == 197
            and {row["source_item_id"] for row in decl} == {
                row["source_id"] for row in items.values() if row["kind"] == "interaction_declaration"
            }, "Déclarations historiques")
    cross = source.get("g2", "crosswalk.csv", "csv")
    ix_cross = indexed(cross, "source_id")
    require(set(items) - {row["candidate_uid"] for row in cross} == DOCUMENTARY_REFS, "Références hors passage")
    require(len(historical) == len(htable) == 693 and len({r["family"] for r in historical.values()}) == 116,
            "Schémas historiques et familles")
    for row in htable:
        uid = ix_cross[row["source_item_id"]]["candidate_uid"]
        require(historical[uid]["id"] == row["source_variable_id"], f"Schéma historique divergent {uid}")
    archives = {}
    for part in (1, 2):
        data = source.get("g2_history", f"original/sources/registre_individu_partie_{part}.json")
        for row in data["individual_items"]:
            require(row["id"] not in archives, "Fiche protégée dupliquée")
            archives[row["id"]] = {**data["individual_items_defaults"], **row}
    require({row["baseline"]["id"] for row in protected.values()} == set(archives), "Identités protégées")
    for uid, row in protected.items():
        previous = row["baseline"]
        archived = archives[previous["id"]]
        for field in ("selected_authority", "form", "decision", "selected_domain", "output_semantics"):
            require(previous[field] == archived[field], f"Fiche protégée altérée {uid} {field}")
        require(previous["selected_authority"] == items[uid]["authority"], f"Autorité protégée {uid}")

    matrix = indexed([x for x in source.get("p10", "validation_matrix.csv", "csv") if x["kind"] == "G2_UID"], "id")
    g3 = indexed(source.get("p09", "coverage_by_item.csv", "csv"), "uid")
    require(set(matrix) == set(items) == set(g3), "Couverture triangulaire G2, G3, G4")
    for uid, item in items.items():
        g4 = matrix[uid]
        expected = "KEEP_PROTECTED" if uid in protected else item["status"]
        require(expected == g4["catalogue"] and g4["source_id"] == item["source_id"]
                and g4["execution"] == g3[uid]["p09_status"]
                and g4["selection_final"] == "False", f"Qualification G4 {uid}")
    require(len(items) == 3632 and len(protected) == 158 and len(mechanisms) == 234
            and len(cross) == 4239 and len(base) == 2936 and len(additions) == 696, "Périmètre G2 v2")
    return {
        "items": items, "contracts": contracts, "protected": protected, "routes": routes,
        "historical": historical, "mechanisms": mechanisms, "cross": cross, "matrix": matrix,
        "gaps": rows_by_uid(source.get("g2", "gaps.csv", "csv")),
        "p04_families": source.get("p04", "historical_family_routes.jsonl", "jsonl"),
        "producer_routes": indexed(source.get("g2", "historical_producer_routes.jsonl", "jsonl"), "uid"),
        "preexisting": base, "additions": additions, "declarations": decl,
    }


def read_decisions(source):
    handoff = source.get("p10", "handoffs/P11.json")
    rows = source.get("p10", "decision_register.jsonl", "jsonl")
    lookup = indexed(rows, "record_id")
    arbitrations = indexed(source.get("p10", "arbitration_register.csv", "csv"), "record_id")
    require(set(lookup) == set(arbitrations), "Registres de décision G4 non bijectifs")
    for uid, row in lookup.items():
        other = arbitrations[uid]
        for key in ("local_id", "status", "decision_mode", "scope", "disposition", "subject"):
            require((row[key] or "") == other[key], f"Registre G4 divergent {key} {uid}")
    permitted = {uid for uid, row in lookup.items() if row["disposition"] in G4_ENFORCED}
    require(permitted == set(handoff["applicable"]), "Décisions effectives hors du relais G4")
    applicable = {}
    for uid in sorted(permitted):
        row = lookup[uid]
        entry = handoff["applicable"][uid]
        require(row["status"] == "D" and row["local_id"] == entry["local_id"] and row["scope"] == entry["scope"]
                and row["disposition"] == entry["disposition"]
                and row["decision_mode"] in {"AUTHOR_EXPLICIT", "LOGICAL_DELEGATION"},
                f"Décision applicable sans portée ou mode {uid}")
        applicable.setdefault(entry["local_id"], []).append(uid)
    output = [{**row, "g5_application": "APPLY_INHERITED_SCOPE" if row["record_id"] in permitted else "PRESERVE_SOURCE"}
              for row in rows]
    return output, applicable, arbitrations


def classify(uid, item, inputs, technology):
    protected = inputs["protected"]
    status = item["status"]
    if item["label"] in VERTICAL_LABELS:
        return "INDISPENSABLE", "R_PROFILE_V1", "VERTICAL_CONTRACT"
    if uid in protected:
        kind = {"vue": "DERIVED", "instrument": "CONTEXT"}.get(item["authority"], "DEPENDENCY")
        return kind, "D_INHERITED_AUTHORITY_ONLY", "KEEP_PROTECTED"
    if item["label"] in BOUNDED_VIEWS:
        return "DERIVED", "R_PROFILE_V1", "REFERENCE_PROJECTION"
    if inputs["matrix"][uid]["execution"] == "FIXTURE_PORT_ANCHOR_ONLY":
        return "DEPENDENCY", "R_PROFILE_V1", "REFERENCE_ANCHOR"
    if status == RECIPE_STATUS:
        return "DEPENDENCY", "R_PROFILE_V1", "REPRODUCIBILITY"
    if status in {"R_CONTEXT_NOT_FREE_STATE", "R_INSTRUMENT_NONCAUSAL"}:
        return "CONTEXT", "R_PROFILE_V1", "CONTEXT_INPUT" if status == "R_CONTEXT_NOT_FREE_STATE" else "AUDIT_INSTRUMENT"
    if status == "R_PLAYER_OPTION" or technology.get(uid, {}).get("selection") == "R_PROTOTYPE":
        return "OPTIONAL", "R_PROFILE_V1", "OPTION_CONDITIONAL"
    if uid in DOCUMENTARY_REFS:
        return "DEFERRED", "A_INSTRUCTED_V1", "UNRESOLVED_SOURCE_REFERENCE"
    reason = {
        "R_RETAIN_FUNCTIONAL_CANDIDATE": "FUNCTIONAL_ROLE_REQUIRES_DISCRIMINANT",
        "R_DEPENDENCY_RETAIN": "OWNER_AND_PORT_DEPENDENCY_OPEN",
        "R_DERIVED_NONSTOCK": "DERIVATION_REQUIRES_PRODUCER_AND_EQUIVALENCE",
        "R_CORE_CONTRACT_CANDIDATE": "MECHANISM_INSTANCE_CONTRACT_OPEN",
        "A_TECH_CANDIDATE": "TECHNOLOGY_ROLE_AND_PREREQUISITE_OPEN",
        "A_RETAIN_PENDING_TEST": "SOURCE_TEST_PENDING",
        "A_DEFER_BINDING_NOT_DELETE": "BINDING_OPEN",
    }[status]
    return "DEFERRED", "A_INSTRUCTED_V1", reason


RATIONALE = {
    "VERTICAL_CONTRACT": "Contrat nécessaire au parcours retenu dans le profil proposé. L'ancrage en banc conserve sa portée.",
    "KEEP_PROTECTED": "Conserver l'identité, l'autorité et la définition protégées par P01-D02.",
    "REFERENCE_PROJECTION": "Conserver la vue et son producteur de référence sous la portée éprouvée.",
    "REFERENCE_ANCHOR": "Conserver la dépendance de référence qui ancre l'observable du banc.",
    "REPRODUCIBILITY": "Conserver la recette ou l'opérateur comme dépendance de rejeu et d'audit.",
    "CONTEXT_INPUT": "Conserver la donnée ou le paramètre dans le profil déclaré et déterminer ses consommateurs lors du raccord.",
    "AUDIT_INSTRUMENT": "Garder l'instrumentation accessible sans pouvoir d'écriture sur l'état du monde.",
    "OPTION_CONDITIONAL": "Conserver l'option de prise ou le prototype. L'incidence dépend du port propriétaire et de l'intervention admissible.",
    "UNRESOLVED_SOURCE_REFERENCE": "Conserver l'UID de provenance et résoudre la déclaration visée à partir de la source citée.",
    "FUNCTIONAL_ROLE_REQUIRES_DISCRIMINANT": "Conserver le sens candidat. Instruire le test de rôle et d'incidence avant activation ou changement de catégorie.",
    "OWNER_AND_PORT_DEPENDENCY_OPEN": "Conserver la dépendance déclarée. Lier le producteur et l'instance avant de la rendre exécutable.",
    "DERIVATION_REQUIRES_PRODUCER_AND_EQUIVALENCE": "Conserver la vue candidate. Établir le producteur exact et le témoin SEL-01 avant dérivation finale.",
    "MECHANISM_INSTANCE_CONTRACT_OPEN": "Conserver le contrat M comme candidat. Préciser auteur des propositions, version lue, écritures et admissibilité d'instance.",
    "TECHNOLOGY_ROLE_AND_PREREQUISITE_OPEN": "Conserver les variantes et proposer EXP-05 pour chaque arc promu en prérequis dur.",
    "SOURCE_TEST_PENDING": "Conserver l'événement, acte ou objet et exécuter le test discriminant de son contrat.",
    "BINDING_OPEN": "Conserver le candidat et qualifier ses entrées, autorité et échéance.",
}


def invariant_refs(item, contract):
    base = ["I01", "I02", "I25"]
    kind = item["type"]
    authority = contract["authority_candidate"]
    if kind in {"view", "view_observable", "projection_operator", "instrument"} or authority in {"vue", "vue_candidate", "audit_only"}:
        base += ["I04", "I23"]
    elif kind in {"act", "act_primitive", "event", "event_or_process_record", "process", "mechanism"}:
        base += ["I05", "I08", "I19", "I20", "I22", "I24", "I26"]
    elif kind in {"stock_or_balance", "canonical_physical_stock", "flux_or_rate", "flow"}:
        base += ["I05", "I08", "I13"]
    else:
        base += ["I05", "I12"]
    if item["kind"].startswith("technology"):
        base += ["I27"]
    return sorted(set(base))


class Registry:
    def __init__(self, source):
        self.source = source
        self.inputs = read_corpus(source)
        self.items = self.inputs["items"]
        self.uids = set(self.items)
        self.decisions, self.applicable, self.arbitrations = read_decisions(source)
        self.technology = indexed(source.get("p06", "technology_candidates.jsonl", "jsonl"), "uid")
        self.functions = source.get("p05j", "function_registry.jsonl", "jsonl")
        self.function_ids = indexed(self.functions, "record_id")
        self.by_function = defaultdict(list)
        for entry in self.functions:
            for uid in entry["canonical_uids"]:
                require(uid in self.uids, f"Fonction orpheline {uid}")
                self.by_function[uid].append(entry["record_id"])
        self.fixture_ports = source.get("p05j", "bound_ports.json")
        self.authority = rows_by_uid(source.get("p05j", "authority_matrix.jsonl", "jsonl"))
        self.p07_primitive = source.get("p07_actions", "worldfit_primitives.jsonl", "jsonl")
        self.openings = source.get("p10", "unresolved_experiments.csv", "csv")
        self.by_opening = defaultdict(list)
        for row in self.openings:
            for uid in row["uids"].split("|"):
                if uid in self.uids:
                    self.by_opening[uid].append(row["id"])
        self.catalogue = self.build_catalogue()

    def build_catalogue(self):
        src = self.source
        incoming = defaultdict(list)
        outgoing = defaultdict(list)
        candidate_reads = {"compiled_port_read", "transition_read", "read", "candidate_read", "candidate_unresolved_read"}
        proposals = {"write_proposal", "candidate_write_proposal"}
        for row in src.get("g2", "dependency_edges.csv", "csv"):
            if row["type"] in candidate_reads:
                incoming[row["to_uid"]].append({"uid": row["from_uid"], "role": row["type"], "temporal": row["temporal"]})
            elif row["type"] in proposals:
                outgoing[row["from_uid"]].append({"uid": row["to_uid"], "role": row["type"], "temporal": row["temporal"]})

        records = []
        for uid, item in self.items.items():
            contract = self.inputs["contracts"][uid]
            route = self.inputs["routes"][uid]
            historical = self.inputs["protected"].get(uid, {}).get("baseline")
            g4 = self.inputs["matrix"][uid]
            disposition, status, reason = classify(uid, item, self.inputs, self.technology)
            refs = [src.ref("g2", "candidate_items.jsonl", key=uid),
                    src.ref("g2", item["semantic_ref"], key=uid),
                    src.ref("p04", "representation_routes.jsonl", key=uid),
                    src.ref("p10", "validation_matrix.csv", key=uid)]
            local_decisions = {"P01-A01", "P01-A02", "P01-A12", "G4-D05"}
            if historical:
                refs.append({"commit": src.pins["g2"][0], "path": "audit/P02/protected_individual_baseline.jsonl", "key": uid})
                local_decisions.add("P01-D02")
            if g4["execution"] == "FIXTURE_PORT_ANCHOR_ONLY":
                refs.append(src.ref("p09", "coverage_by_item.csv", key=uid))
            if uid in self.technology:
                refs.append(src.ref("p06", "technology_candidates.jsonl", key=uid))
                local_decisions |= {"P06-D01", "P06-D02"}
            if uid in {"p02:0e51afcfd1890036", "p02:fb958233a4dcb932", "p02:1cec65d9d4198051"}:
                local_decisions.add("G4-D01")
            if uid in {"p02:4480fbe28c4f44fd", "p02:37c2eff01b3b7698"}:
                local_decisions.add("G4-D02")
            if disposition == "DERIVED" or item["type"] in {"view", "view_observable", "instrument"}:
                local_decisions |= {"P01-A13", "P03R-D05"}
            owned_by = self.authority.get(uid, [])
            functions = self.by_function.get(uid, [])
            evidence_classes = sorted({self.function_ids[f]["evidence_class"] for f in functions})
            gaps = self.inputs["gaps"].get(uid, [])
            action_scopes = [r["verb"] for r in self.p07_primitive if uid in r["related_g2_anchors"]]
            producer = self.inputs["producer_routes"].get(uid)
            fixtures = [p["node"] for p in self.fixture_ports if uid in p["uid_anchors"]]
            discriminant = contract["discriminating_test"]
            require(discriminant and contract["justification"], f"Motivation ou test absent {uid}")
            justification = historical["decision"] if historical else contract["justification"]
            records.append({
                "uid": uid, "version": "P11.v1", "source_identity": item["source_id"],
                "kind": item["kind"], "type": contract["semantic_type"], "label": item["label"],
                "definition": {"label": item["label"], "historical_output_semantics": historical["output_semantics"] if historical else None,
                               "declared_contract": justification, "domain": contract["domain"]},
                "scope": {"layer": item["layer"], "carrier_candidate": contract["owner_candidate"], "scope": contract["scope"],
                          "authority": contract["authority_candidate"], "authority_original": contract["authority_original"],
                          "production_owner": None, "authority_evidence": [x["production_status"] for x in owned_by]},
                "domain": {"declared": contract["domain"], "source": contract["domain_evidence"], "shape": contract["shape_candidate"],
                           "dimension_candidate": contract["dimension_candidate"], "source_domain": contract["original_domain"],
                           "unit_candidates_p05j": sorted({x["unit_candidate"] for x in owned_by if x["unit_candidate"] is not None}),
                           "unit_admission": "ONLY_IN_VERSIONED_OWNER_CONTRACT"},
                "representation": {"profile": route["profile"], "status": route["status"], "R2": "OPEN_BY_INTERVENTION_CLASS"},
                "initialization": {"contract": contract["initialization"], "source_family": contract["source_family"]},
                "parameters": {"declared_registry": historical.get("parameter_registry") if historical else None,
                               "binding": "REFERENCE_ONLY_WHERE_DECLARED", "function_variant_ids": functions},
                "parents": contract["parents"],
                "ports": {"reads_candidate": incoming[uid], "writes_proposed": outgoing[uid],
                          "declared_mechanism_roles": contract["typed_mechanism_roles"],
                          "temporality": contract["horizon"], "preconditions": contract["preconditions"],
                          "binding": "OPEN_PRODUCTION_INSTANCE", "fixtures": fixtures},
                "functions": functions, "mechanisms": contract["mechanism_families"], "producer_route": producer,
                "sources": refs, "decisions_applied_in_scope": sorted({x for key in local_decisions for x in self.applicable.get(key, [])}),
                "selection": {"code": disposition, "label": SELECTION[disposition], "status": status,
                              "basis": reason, "in_v1_inventory": True, "source_status": item["status"],
                              "motivation": RATIONALE[reason], "source_motivation": justification,
                              "alternatives": contract["alternatives"], "authority_contract_preserved": historical is not None},
                "simulation": {"contribution": contract["justification"], "invariants": invariant_refs(item, contract)},
                "game": {"scope": "FIXTURE_ANCHOR" if action_scopes or fixtures else "CANDIDATE_INDIRECT_OR_OBSERVATIONAL",
                         "related_fixture_verbs": action_scopes, "observables": contract["effect_candidates"],
                         "test": discriminant, "human_significance": "NOT_TESTED",
                         "contribution": ("Rend observable une conséquence ou une contrainte du circuit de référence."
                                          if fixtures else "Conserver pour instruire conséquences, options, information ou coût au test indiqué.")},
                "validation": {"catalogue": "SOURCE_RECONCILED", "implementation": "PRODUCTION_NOT_CERTIFIED",
                               "execution": g4["execution"], "functional_evidence_classes": evidence_classes,
                               "scientific": g4["scientific"], "human": g4["human"], "tests": [discriminant],
                               "source_proofs": contract["proofs"]},
                "blockages": {"g2_open_issues": contract["open_issues"], "documented_gaps": gaps,
                              "g4_tracking": self.by_opening[uid], "discriminant": discriminant},
            })
        return indexed(records, "uid")

    def main_crosswalk(self):
        rows = []
        for x in self.inputs["cross"]:
            row = self.catalogue[x["candidate_uid"]]
            rows.append(self.cross_row("G2", x["source_id"], row["sources"][0], x["kind"], row["uid"],
                                       [], x["mapping_status"], row["selection"]))
        for uid in sorted(DOCUMENTARY_REFS):
            row = self.catalogue[uid]
            src = self.items[uid]
            rows.append(self.cross_row("G2", src["source_id"], {**row["sources"][0], "locator": src["ref"]},
                                       src["kind"], uid, [], "PROVENANCE_ROW_ADDED_REFERENCE_OPEN", row["selection"]))
        return rows

    @staticmethod
    def cross_row(namespace, key, ref, kind, canon, related, mapping, selection):
        return dict(zip(CROSSWALK_COLUMNS, (
            namespace, key, json_text(ref, indent=None), kind, canon, "|".join(sorted(set(related))),
            mapping, selection["code"], selection["status"], selection["motivation"],
        )))


def parse_material(blob, path):
    if path.endswith(".jsonl"):
        return [json.loads(line) for line in blob.splitlines() if line.strip()]
    if path.endswith(".json"):
        obj = json.loads(blob)
        return obj if isinstance(obj, list) else [obj]
    if path.endswith(".csv"):
        return list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"), newline="")))
    return [{"text": blob.decode("utf-8"), "encoding": "utf-8"}]


def material_register(registry):
    source = registry.source
    parameters, recipes, delta_rows = [], [], []
    for (path, digest), refs in sorted(source.lot_material().items()):
        sample = refs[0]
        blob = source.git.contents(sample["commit"], path)
        kind = ("parameters" if re.search(r"/(?:parameter_registry[^/]*|parameters?)\.", path)
                else "delta" if "/g2_delta." in path else "recipe")
        if kind == "delta":
            delta_rows.append({"references": refs, "sha256": digest, "records": parse_material(blob, path)})
            continue
        for line, row in enumerate(parse_material(blob, path), 1):
            ident = reference_id("p05:" + kind, path, digest, line)
            refs_for_row = [{**ref, "data_row": line} for ref in refs]
            related = []
            if isinstance(row, dict):
                related = [row[k] for k in ("uid", "item_uid", "target_uid", "canonical_uid")
                           if isinstance(row.get(k), str) and row[k] in registry.uids]
            classified = {"uid": ident, "version": "P11.v1", "kind": kind, "references": refs_for_row,
                          "g2_related_uids": sorted(set(related)), "source_record": row,
                          "selection": {"code": "DEPENDENCY", "status": "KEEP_SCOPE_OF_SOURCE",
                                        "motivation": "Conserver le jeu de paramètres ou la recette pour la preuve sourcée."},
                          "qualification": "SOURCE_PROFILE_ONLY", "production_binding": "OPEN"}
            (parameters if kind == "parameters" else recipes).append(classified)
    return parameters, recipes, delta_rows
