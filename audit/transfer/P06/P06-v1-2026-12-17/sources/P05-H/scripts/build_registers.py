"""Generate the P05-H registers from the exact selected G2, P04x and execution records."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re


OWNED = {"M04", "M05", "M06", "M23", "M24", "M25", "M39"}
SHARED = {"M02", "M03", "M21", "M28", "M29", "M36"}

# UID source: the selected G2 v2 records. Values name implemented references and their limits.
PROBES = {
    "p02:d4320d7a55dbe196": ("domain.Transport.admit, domain.Transport.advance", "tick, unité du bien, J",
                          "R0/R1 trajet engagé; route et capacité figées, lot atomique"),
    "p02:d4320e7a55dbe349": ("domain.Transport.toggle, domain.service_projection", "état de canal",
                          "R0/R1 ouverture et disponibilité; changement déclenché explicitement"),
    "p02:d4320b7a55dbde30": ("domain.Asset.request, domain.Asset.advance", "ticks, pièces, usure de fixture",
                          "R0/R1 remplacement et délai; contrat d'inspection réel ouvert"),
    "p02:d42b887a55d693e9": ("domain.ecology, calibration.ecology_fit", "kg de biomasse, tick de fixture",
                          "Bilan et croissance limitante synthétiques"),
    "p02:d42b897a55d6959c": ("calibration.carbon_forcing, calibration.thermal_fit", "anomalie, années",
                          "Démonstrateur agrégé carbone/chaleur; météo de station indépendante"),
    "p02:d42b8a7a55d6974f": ("domain.Site.start, domain.Site.advance, domain.dwelling_views", "kg, L, J, h, ticks",
                          "R0/R1 garde de ressources, délai et projection de service"),
    "p02:d42e927a55d8dabe": ("domain.resistive_branch, domain.branch_flux, domain.ac_lossless_two_bus",
                          "A, W, V, p.u. selon le sous-problème", "R0/R1 flux linéaires et référence AC à deux nœuds"),
    "p02:04c6d733d7a55cc0": ("domain.Transport.advance", "unité du bien", "Perte réglée une fois au terme"),
    "p02:06aec4ffdfcef73c": ("domain.Transport.capacity", "unité du bien par fenêtre de fixture",
                          "M05 projette le reliquat de réservation; M04 lit"),
    "p02:36796868f4cb39b9": ("domain.dwelling_views", "ensemble d'identifiants", "intersection stock achevé et service éligible"),
    "p02:c9df54f5ee5e670a": ("domain.dwelling_views", "ensemble d'identifiants", "différence habitable et occupé; raccord M21 ouvert"),
    "p02:528efd70d711da71": ("domain.Transport.admit", "ticks", "Durée de route par somme de délais, attente déclarée"),
    "p02:704d9f8e736c9398": ("domain.Asset.advance", "usure et fonction dans la fixture", "Témoin local; autorité M05/M06/M25/M39 ouverte"),
    "p02:87725d458f48137f": ("domain.ecology, calibration.ecology_fit", "kg", "Bilan, croissance comparée hors simulation"),
    "p02:9b8eac6b08665fb5": ("domain.Transport.toggle", "booléen de scénario", "Sous-domaine ouvert/fermé; cause et date réelles ouvertes"),
    "p02:b8464681456286f4": ("domain.Transport.trips", "unité du bien", "Quantité dérivée des mêmes biens en garde de transit"),
    "p02:bd811fc69da23a98": ("calibration.carbon_forcing", "masse normalisée de fixture", "Compartiments agrégés et puits explicite"),
    "p02:ce152a1818221222": ("calibration.thermal_fit", "anomalie de température de couche", "Réservoir profond agrégé; raster et projection non fournis"),
    "p02:32dab224975d58cc": ("domain.resistive_branch", "W", "Puissance dissipée non négative sur branche résistive"),
    "p02:b9afaa095b82e209": ("domain.resistive_branch", "A", "Courant signé sur branche résistive"),
    "p02:ea638890aa9fcbb1": ("domain.Asset.advance, calibration.maintenance_fit", "usure et âge de fixture",
                          "Incrément et remplacement; comparaison de Survie distincte"),
}

EXTERNAL = {
    "p02:1cec65d9d4198051": "P05-F, M25 soumet la proposition; P05-H ne possède pas le grand livre",
    "p02:2e1b1e844e430ff5": "P05-F/P05-G, M25 émet l'achèvement physique; propriété et garde restent liées au contrat",
    "p02:a49d46a6139c016c": "P05-D/P05-E, attribution et occupation sont consommées auprès de leur autorité",
    "p02:35bde1d65db3ea7a": "M24/M39, clé et résolveur de température par cellule à définir",
}

SPECIAL_GAPS = {
    "p02:418d0257231d82cc": "G2 définit une vue bâtiment-type-âge; établir les faits du parc et l'adaptateur de projection",
    "p02:c55e270726c0ddbc": "Vue G2 en lecture M28; trouver la source physique avant toute écriture",
    "p02:d51686138d7fae0e": "Aspect protégé KEEP; contrat atomique M04/M21 par clé et intervalle ouvert",
    "p02:1b9cf62c958846ab": "Contrat de garde et de sortie M04/M21 par intervalle ouvert",
    "p02:b46b2aa1b56468e5": "Graphe reçu en lecture; autorité et instanciation de la topologie ouvertes",
    "p02:80ba850ef32dfbb1": "Température de surface de cellule; NOAA TMAX/TMIN d'air ne qualifie pas ce champ",
    "p02:9d96a7dc10247fa4": "Vue de température absolue au lieu du personnage; géoréférencement, protection et conversion K ouverts",
    "p02:52b4c9006e4fdbde": "Record d'exposition, durée/protections et échantillonnage spatial à conserver",
    "p02:7cbd437a14c3df9b": "Mesure signée nodale avec service et contraintes; fixture à deux nœuds insuffisante",
    "p02:d4bc22474766c87a": "Référence de pression et conditions aux frontières du réseau réel à binder",
    "p02:e3245c7587d304b9": "Potentiel signé et jauge par composante; solveur exact par instance ouvert",
    "p02:cfe6a83e50184055": "Vue multi-champs; deux couches thermiques ne suffisent pas",
}


def read(path):
    return json.loads(path.read_bytes())


def read_attachment(root, name):
    return read(root / "evidence/inputs" / f"LH_P05-H_{name}_v2.json")


def save(root, path, doc):
    (root / path).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def jsonl(root, name, rows):
    (root / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def save_csv(root, name, fields, rows):
    with (root / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def scopes(root, p, mech, deps, representations, temporal, scheduler):
    contracts = {c["uid"]: c for c in p["item_contracts"]}
    sources = {c["uid"]: c for c in p["source_records"]}
    rep = {r["uid"]: r for r in representations["representation_records"]}
    m_contracts = {r["id"]: r for r in mech["port_spec"]["contracts"]}
    m_uids = {r["source_id"].rsplit(":", 1)[-1]: r["uid"] for r in mech["core_and_shared"]}
    incoming = Counter(e["to_uid"] for e in deps["inside_edges"])
    outgoing = Counter(e["from_uid"] for e in deps["inside_edges"])
    boundary = Counter(uid for e in deps["boundary_edges"] for uid in (e["to_uid"], e["from_uid"]))
    gaps = defaultdict(set)
    for row in deps["gaps_rows"]:
        gaps[row["uid"]].add(row["issue"])
    assert set(m_uids) == OWNED | SHARED
    assert set(PROBES) <= set(sources)
    docs = []
    port_rows = []
    for row in p["scope"]:
        uid, prep = row["uid"], row["scope_preparation"]
        source, contract = sources[uid], contracts[uid]
        m_roles = row["roles"]
        if not m_roles and uid in m_uids.values():
            codes = [k for k, v in m_uids.items() if v == uid]
        else:
            codes = sorted({entry["mechanism"] for entry in m_roles})
        owned = prep == "OWNED_CANDIDATE" and uid not in EXTERNAL
        status = ("OWNED" if owned else "SHARED_PORT" if uid in EXTERNAL or prep.startswith("SHARED_PORT")
                  else "CONTEXT" if prep == "CONTEXT_READ" else "OPEN")
        worker = "P05-H" if owned else EXTERNAL.get(uid, "à la frontière; voir le contrat source")
        reference = PROBES.get(uid)
        requirement = SPECIAL_GAPS.get(uid, EXTERNAL.get(uid))
        if not requirement:
            requirement = ("Raccord d'instance, validité temporelle, erreurs et profil numérique G1R à qualifier"
                           if reference else "Identifier rôle exact, producteur, domaine et preuve discriminante")
        details = {
            "uid": uid, "label": row["label"], "layer": row["layer"], "kind": row["kind"],
            "type": contract.get("semantic_type", source.get("type")),
            "authority": contract.get("authority_candidate", row["authority_source"]),
            "scope": status, "preparation": prep, "source_status": row["source_status"],
            "owner_lot_candidate": worker, "instance_authority": None,
            "in_pass1": row["in_pass1"], "source_id": source["source_id"],
            "domain": contract.get("domain"), "mechanisms": codes,
            "roles": m_roles, "contract_owner": contract.get("owner_candidate"),
            "horizon": contract.get("horizon"),
            "temporal_overlay": temporal.get(uid, []),
            "scheduler_status": scheduler.get(uid, {}).get("consumer_gate"),
            "representation": rep.get(uid, {}).get("projection_lift_status"),
            "dependency_counts": {"incoming": incoming[uid], "outgoing": outgoing[uid],
                                  "boundary": boundary[uid]},
            "source_gaps": sorted(gaps[uid]), "requirement": requirement,
            "evidence_status": "R0_R1_REFERENCE_ONLY" if reference else "OPEN_OR_INPUT_ONLY",
        }
        docs.append(details)
        for role in m_roles:
            code = role["mechanism"]
            if code not in m_contracts:
                raise ValueError(f"unknown source contract {code}")
            source_contract = m_contracts[code]
            field = {"R": "read_schema_ids", "P": "projection_schema_ids",
                     "W_PROPOSAL": "write_schema_ids"}.get(role["role"])
            local_witness = reference
            if row["label"] != role["source_schema_id"] or not field:
                raise ValueError(f"unexpected exact G2 role: {role}")
            if row["label"] not in source_contract[field]:
                # A review field is provenance only; it cannot grant an effective binding.
                allowed = source_contract.get("review_write_ids", []) + source_contract.get("review_projection_ids", [])
                if row["label"] not in allowed:
                    raise ValueError(f"role not present in the G2 contract: {role}")
                local_witness = None
            port_rows.append({
                "mechanism": code, "mechanism_uid": m_uids[code], "schema_uid": uid,
                "source_schema_id": row["label"], "role": role["role"],
                "source_contract": f"94fd654febe73f0c54c094fbd17e37aec80f8662:audit/P02/v2/M40_port_spec.json#{code}",
                "source_role_field": field,
                "contract_time": source_contract["time"], "contract_owner": source_contract["owner"],
                "instance_authority_key": None, "numeric_profile_uid": None, "error_budget": None,
                "sufficient_statistics": None, "typed_inputs": None, "causal_witness": None,
                "status": "G2_CANDIDATE_PORT_KEEP_INSTANCE_OPEN",
                "fixture_reference": local_witness[0] if local_witness else None,
            })
    count = Counter(row["scope"] for row in docs)
    save(root, "scope.json", {
        "lot": "P05-H", "instructions_version": "0.0.6",
        "scope_items": len(docs), "scope_counts": count, "owned_mechanisms": sorted(OWNED),
        "shared_mechanisms": sorted(SHARED), "boundary_context_uid_count": len(deps["boundary_context_uid_records"]),
        "outside_selection": "hors campagne; sélection et UID G2 inchangés",
        "structural_edges": {"internal": sum(incoming.values()), "boundary": len(deps["boundary_edges"])},
        "scc_source": "evidence/inputs/LH_P05-H_G2_dependances_v2.json#scc_plan",
        "scc_scope": "structure G2 préservée; seules les boucles physiques décrites par les fixtures sont résolues",
        "production_authority": "OPEN",
        "items": docs,
    })
    fields = ("uid", "label", "layer", "kind", "type", "authority", "scope", "preparation", "source_status",
              "owner_lot_candidate", "instance_authority", "domain", "mechanisms", "roles", "contract_owner",
              "horizon", "representation", "scheduler_status", "evidence_status", "requirement")
    save_csv(root, "scope_items.csv", fields, [
        row | {"mechanisms": "|".join(row["mechanisms"]),
               "roles": ";".join(f"{r['mechanism']}/{r['role']}" for r in row["roles"])}
        for row in docs
    ])
    jsonl(root, "port_bindings.jsonl", port_rows)
    functions = []
    for row in docs:
        reference = PROBES.get(row["uid"])
        functions.append({
            "schema_or_mechanism_uid": row["uid"], "scope": row["scope"], "label": row["label"],
            "source_domain": row["domain"], "source_authority": row["authority"],
            "candidate_role": row["roles"], "candidate_function": reference[0] if reference else None,
            "reference_units": reference[1] if reference else None,
            "reference_domain": reference[2] if reference else None,
            "reference_status": row["evidence_status"], "production_status": "OPEN",
            "next_required": row["requirement"], "function_provenance": "scripts/" if reference else None,
            "parameter_source": "parameter_registry.jsonl" if reference else None,
            "raw_evidence": "results/" if reference else None,
        })
    jsonl(root, "function_registry.jsonl", functions)
    save_csv(root, "keep_or_delta.csv", ("subject", "action", "reason"), [
        {"subject": "G2 v2", "action": "KEEP", "reason": "3 632 UID, rôles, 234 mécanismes, arêtes et SCC conservés"},
        {"subject": "G1R", "action": "KEEP", "reason": "autorité, temporalité, conservation, observation passive et propositions"},
        {"subject": "BASE", "action": "KEEP", "reason": "158 fiches et 26 kernels; 135 tests rejoués sur la référence"},
        {"subject": "P04 / P04x", "action": "KEEP", "reason": "R0/R1 historiques et provenance; R2/D3 ouverts"},
        *[{"subject": row["uid"], "action": "KEEP_G2",
           "reason": row["requirement"] if row["uid"] in SPECIAL_GAPS else "Entrée G2 conservée"}
          for row in docs],
    ])
    (root / "g2_delta.jsonl").write_text("", encoding="utf-8")
    return {"scope": count, "port_occurrences": len(port_rows), "reference_rows": len(PROBES)}


def model_registers(root):
    cal = read(root / "results/calibration.json")
    params, receipts, exported = [], [], {}
    for family, unit in (("ecology", "tick^-1"), ("maintenance", "voir le paramètre")):
        fit = cal[family]
        selected = fit["selected"]
        record = fit["candidates"][selected]
        exported[family] = {"family": selected, "parameters": record["parameters"], "applicability": "fixture"}
        for parameter, value in record["parameters"].items():
            params.append({"model": family, "parameter": parameter, "value": value,
                           "unit": unit if family == "ecology" else ("ticks" if "ticks" in parameter else "1"),
                           "source": "synthetic_design_targets", "adoption": "FIXTURE_ONLY"})
        receipts.append({"model": family, "evidence": "SYNTHETIC", "selected": selected,
                         "results": record["metrics"], "alternative_results": {
                             k: v["metrics"] for k, v in fit["candidates"].items()},
                         "source": "fixtures/campaign.json", "raw": "results/calibration.json",
                         "production": "OPEN"})
    for model, record in cal["thermal"]["models"].items():
        exported[model] = {"parameters": record, "applicability": "dimensionless fixture / annual step"}
        for i, value in enumerate(record["surface_coefficients"]):
            params.append({"model": model, "parameter": ["inverse_surface_capacity", "feedback_over_capacity"][i],
                           "value": value, "unit": "normalized per year", "source": "synthetic_teacher",
                           "adoption": "FIXTURE_ONLY"})
        if model == "two_layer":
            params.append({"model": model, "parameter": "shared_exchange", "value": record["shared_exchange"],
                           "unit": "normalized flux per temperature anomaly", "source": "synthetic_teacher; deep capacity fixed",
                           "adoption": "FIXTURE_ONLY"})
    receipts.append({"model": "thermal", "evidence": "SYNTHETIC",
                     "results": cal["thermal"]["surface_rmse"], "raw": "results/thermal_traces.csv",
                     "source": "fixtures/campaign.json", "production": "OPEN"})
    for station, record in cal["weather"]["comparisons"].items():
        selected = record["selected"]
        model = record["candidates"][selected]
        exported[station] = {"family": selected, "coef_celsius": model["parameters"],
                             "applicability": "historical station seasonal midrange"}
        for i, value in enumerate(model["parameters"]):
            params.append({"model": station, "parameter": ["mean", "sin1", "cos1", "sin2", "cos2"][i]
                           if selected in ("harmonic_1", "harmonic_2") else f"month_{i + 1}",
                           "value": value, "unit": "°C", "source": "NOAA train partition",
                           "adoption": "EMPIRICAL_DESCRIPTIVE_STATION_ONLY"})
        receipts.append({"model": station, "selected": selected, "evidence": "EMPIRICAL_DESCRIPTIVE",
                         "results": model["metrics"], "spatial_transfer": record["spatial_transfer"],
                         "n": record["counts"], "source": "data/daily_summaries.csv",
                         "raw": "results/weather_predictions.csv", "production": "OPEN"})
    for mechanism, evidence in (
        ("M04/M05", "transport_trace.json"), ("M06", "maintenance_trace.json"),
        ("M39", "network_trace.json"), ("M25", "campaign_receipt.json"),
    ):
        receipts.append({"model": mechanism, "evidence": "SYNTHETIC_INTERVENTION",
                         "raw": f"results/{evidence}", "production": "OPEN"})
    save(root, "models/export_v1.json", {"models": exported, "version": "v1",
                                        "runtime_integration": "OPEN"})
    jsonl(root, "parameter_registry.jsonl", params)
    jsonl(root, "model_receipts.jsonl", receipts)
    return {"parameter_rows": len(params), "model_receipts": len(receipts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    args = parser.parse_args()
    from lock_inputs import git, PINS
    base = "audit/P03_reconciliation/v1/"
    p = read_attachment(args.root, "G2_items_ports")
    deps = read_attachment(args.root, "G2_dependances")
    uids = {row["uid"] for row in p["scope"]}
    temporal = defaultdict(list)
    for line in git(args.repo, "show", f"{PINS['G1R']}:{base}temporal_overlay.jsonl").splitlines():
        row = json.loads(line)
        if row["to_uid"] in uids:
            temporal[row["to_uid"]].append(row)
    scheduler = {}
    for line in git(args.repo, "show", f"{PINS['G1R']}:{base}mechanism_scheduler_matrix.jsonl").splitlines():
        row = json.loads(line)
        if row["uid"] in uids:
            scheduler[row["uid"]] = row
    summary = scopes(args.root, p, read_attachment(args.root, "G2_mechanismes"), deps,
                     read_attachment(args.root, "P04x_ports"), temporal, scheduler)
    summary.update(model_registers(args.root))
    save(args.root, "evidence/register_summary.json", summary)


if __name__ == "__main__":
    main()
