"""Verify the locked G5 and EXP-06 sources and compare the fixture to P05-C."""

from collections import Counter
import json
from pathlib import Path
import sys
from types import ModuleType

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "P11-ENGINE-00"))
from verify_inputs import G5, RECEIPTS, ROOT, blob, digest, document, git, json_lines, publication, require

from worldfit.relational_feedback import OPENESM_SCALES


def p05c_oracle(source, rows):
    module = ModuleType("exp06_pinned_p05c")
    sys.modules[module.__name__] = module
    exec(compile(source, "P05-C/functions_delta.py", "exec"), module.__dict__)
    results = {}
    for case in ("addressed", "late", "same_origin_copy"):
        fixture = next(row for row in rows if row["case"] == case)
        for tick_text, projection in fixture["projections"].items():
            tick = int(tick_text)
            seen = ()
            rejected = independent = 0
            for row in fixture["journal"]:
                address = row["address"]
                observation = module.Observation(row["origin_uid"], address["receiver_uid"],
                                                 row["proposition_uid"], address["domain_uid"],
                                                 row["reported_value"], row["received_at"], "")
                try:
                    seen, admitted_as_independent = module.accept(seen, observation, tick)
                except ValueError as exc:
                    require(str(exc) == "invalid or premature receipt" and tick < observation.received,
                            "unexpected P05-C rejection")
                    rejected += 1
                else:
                    independent += admitted_as_independent
            require([(item.origin, item.received) for item in seen] ==
                    [(item["origin_uid"], item["received_at"]) for item in projection["first_receipts"]],
                    f"P05-C receipt mismatch: {case}/{tick}")
            require(independent == 0, "an unqualified report counted as independent")
            results[f"{case}/{tick}"] = {"visible_origins": len(seen), "premature_attempts": rejected,
                                        "independent_reports": independent}
    return results


def main():
    contracts = json.loads((HERE / "contracts.json").read_bytes())
    seal, base = contracts["sealed_g5"], contracts["integration_base"]
    g5 = publication(contracts["g5_publication_head"], "P11-v1-2026-12-21")
    require(g5["commit"] == seal, "wrong G5 seal")
    git("merge-base", "--is-ancestor", contracts["g5_publication_head"], base)
    git("merge-base", "--is-ancestor", base, "HEAD")
    require(not git("diff", "--name-only", seal, "--", G5), "G5 package modified")
    engine = "audit/implementation/P11-ENGINE-00"
    require(not git("diff", "--name-only", base, "--", engine, "worldfit/world_boundary.py",
                    "worldfit/_p08_store.py", "tests/test_world_boundary.py"), "ENGINE-00 changed")
    engine_receipt = document(base, f"{engine}/receipt.json")
    engine_replay = document(base, f"{engine}/publication-verification.json")
    require(engine_receipt["status"] == "ACCEPTED_REFERENCE_PROFILE" and
            engine_replay["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT",
            "ENGINE-00 prerequisite receipt")
    git("merge-base", "--is-ancestor", engine_replay["verified_commit"], base)

    dag = document(seal, f"{G5}/implementation_dag.json")
    task = next(item for item in dag["tasks"] if item["id"] == contracts["task"])
    bindings = contracts["bindings"]
    require(task["requires"] == [engine_receipt["task"]] and task["git"] == contracts["branch"]
            and task["uids"] == [row["uid"] for row in bindings], "sealed task mismatch")
    require(all((ROOT / path).is_file() for path in task["files"]), "missing DAG deliverable")
    hard_consumers = [edge["to"] for edge in dag["hard_precedence"] if edge["from"] == task["id"]]

    selected = {row["uid"]: row for row in json_lines("catalogue_selected.version.jsonl")}
    protected = {row["uid"] for row in json_lines("protected_individual_baseline.jsonl")}
    require(len(protected) == 158 and protected <= selected.keys() and set(task["uids"]) <= protected,
            "protected records mismatch")
    ports = {uid: Counter() for uid in task["uids"]}
    for row in json_lines("ports.jsonl"):
        uid = row.get("definition", {}).get("uid")
        if uid in ports:
            ports[uid][row["instance_binding"]] += 1
    for binding in bindings:
        row = selected[binding["uid"]]
        require((row["label"], row["selection"]["code"], row["ports"]["binding"]) ==
                (binding["label"], binding["g5_selection"], binding["production_binding"]),
                f"binding mismatch: {binding['uid']}")
        require(set(ports[binding["uid"]]) <= {"OPEN"}, "unexpected port binding")
    require(selected["p02:d6486ca45c6970d0"]["representation"]["profile"] == "view", "plasticity is a view")
    decision_ids = {"P01-D02", "P05C-D01", "P05C-D02", "P05C-D03", "P05C-D04", "G4-D05"}
    decisions = [{"id": row["local_id"], "record_id": row["record_id"], "disposition": row["disposition"]}
                 for row in json_lines("decisions.jsonl") if row["local_id"] in decision_ids]
    require({row["id"] for row in decisions} == decision_ids, "missing G5 decision")
    require(any(row["record_id"] == "P10/v1:G4-D05" and row["disposition"] == "RATIFIED_SCOPED"
                for row in decisions), "missing scoped G4 ratification")

    preflight_name = "P05-C-P07-EXP-06-v1-2026-12-21"
    preflight = publication(contracts["preflight_head"], preflight_name)
    preflight_replay = document(preflight["head"], f"{RECEIPTS}/{preflight_name}/verification_receipt.json")
    require(preflight_replay["publication_commit"] == preflight["commit"] and
            preflight_replay["status"] == "VERIFIED_INDEPENDENT_GITHUB_CHECKOUT", "preflight receipt mismatch")
    preflight_lock = document(preflight["commit"], f'{preflight["path"]}/input_lock.json')
    gate = document(preflight["commit"], f'{preflight["path"]}/gate_receipt.json')
    require(gate["scientific_execution"] == "NOT_RUN", "review new scientific evidence before admission")
    checked_proofs = {}
    for proof in task["evidence"]:
        if isinstance(proof, dict):
            data = blob(proof["commit"], proof["path"])
            require((len(data), digest(data)) == (proof["bytes"], proof["sha256"]), proof["path"])
            checked_proofs[Path(proof["path"]).name] = data
    declared_ports = [row for row in map(json.loads, checked_proofs["open_ports.jsonl"].splitlines())
                      if row.get("id", "").startswith("P05-J-OPEN-C-")]
    require(len(declared_ports) == len(bindings) and
            {row["uid"] for row in declared_ports} == set(task["uids"]), "P05-J addressed ports mismatch")
    g5_lock = document(seal, f"{G5}/input_lock.json")
    qualification_ref = next(row for row in task["evidence"]
                             if isinstance(row, dict) and row["path"].endswith("p05c_openesm_qualification.json"))
    require(any(all(row[key] == qualification_ref[key] for key in ("commit", "path", "sha256", "bytes"))
                for row in g5_lock["files"]), "openESM qualification is not the G5 pin")
    qualification = json.loads(checked_proofs["p05c_openesm_qualification.json"])
    measurement = qualification["measurement"]
    scales = {item: measurement[group]["scale"][1] for group in ("attachment", "regulation")
              for item in measurement[group]["items"]}
    require(qualification["result"] == "EMPIRICAL_MEASUREMENT_INPUT_ONLY" and scales == OPENESM_SCALES,
            "openESM scale scope mismatch")

    p07_head, _ = g5_lock["pins"]["p07"]
    p07 = publication(p07_head, "P07-v2-reprise-codex-2026-12-20")
    p07_replay = document(p07_head, f"{RECEIPTS}/P07-v2-reprise-codex-2026-12-20/verification_receipt.json")
    require(p07_replay["payload_commit"] == p07["commit"] and p07_replay["human_participants"] == 0,
            "P07 source receipt mismatch")
    p07_actions_head, p07_actions_path = g5_lock["pins"]["p07_actions"]
    p07_actions = document(p07_actions_head, p07_actions_path + "publication_status.json")
    require(p07_actions["status"] == "PARTIAL_PUBLICATION", "P07 consolidation source status changed")
    p07_actions_gate = document(p07_actions_head, p07_actions_path + "gate_receipt.json")
    require(p07_actions_gate["human"] == "NOT_EXECUTED", "P07 consolidation human status changed")
    p05c = next(row for row in preflight_lock["sources"] if row["path"].endswith("/functions_delta.py"))
    p05c_bytes = blob(p05c["commit"], p05c["path"])
    require((len(p05c_bytes), digest(p05c_bytes)) == (p05c["bytes"], p05c["sha256"]), "P05-C fixture code mismatch")
    registry = next(row for row in preflight_lock["sources"] if row["path"].endswith("/function_registry.jsonl"))
    registry_bytes = blob(registry["commit"], registry["path"])
    require((len(registry_bytes), digest(registry_bytes)) == (registry["bytes"], registry["sha256"]),
            "P05-C registry mismatch")
    p05c_receipt = document(registry["commit"], "audit/P05-C/v1/recovery/2026-12-18-integrity/publication_receipt.json")
    require(p05c_receipt["status"] == "PUBLISHED_VERIFIED_RECOVERY_CONTROL" and
            p05c_receipt["scientific_status"] == "PARTIAL", "P05-C original receipt mismatch")
    candidates = {row["uid"]: row for row in map(json.loads, registry_bytes.splitlines())
                  if row["uid"] in task["uids"]}
    for binding in bindings:
        candidate = candidates[binding["uid"]]
        require(candidate["authority"] == binding["authority"] and candidate["validation"] == "OPEN",
                f"P05-C authority mismatch: {binding['uid']}")
    rows = list(map(json.loads, (HERE / "witnesses.jsonl").read_text().splitlines()))
    print(json.dumps({
        "task": task["id"], "g5_publication": g5, "hard_consumers": hard_consumers,
        "protected_uids": len(protected), "g5_ports_by_uid": ports, "verified_decisions": decisions,
        "integration_base": base, "engine_receipt": engine_receipt["status"], "engine_replay": engine_replay,
        "preflight_publication": preflight, "preflight_blockers": gate["blocking_premises"],
        "p05j_addressed_ports": declared_ports,
        "preregistration_sha256": gate["preregistered_structural_rejection_criteria"]["sha256"],
        "openesm": {"source": qualification_ref, "result": qualification["result"], "scales": scales,
                    "participants": qualification["participants"], "grid_rows": qualification["grid_rows"],
                    "rows_with_any_questionnaire_item": qualification["rows_with_any_questionnaire_item"],
                    "missing_for_directed_trust": measurement["missing_for_directed_trust"],
                    "missing_for_relation_law": measurement["missing_for_relation_law"]},
        "p07_publication": p07, "p07_human_participants": p07_replay["human_participants"],
        "p07_consolidation": {"head": p07_actions_head, "status": p07_actions["status"],
                              "human": p07_actions_gate["human"]},
        "p05c_reference": p05c, "p05c_oracle_over_shared_scope": p05c_oracle(p05c_bytes, rows),
        "p05c_candidate_registry": registry, "p05c_original_publication": p05c_receipt["status"],
        "p05c_candidates": [{key: row.get(key) for key in ("uid", "authority", "kernel", "validation")}
                            for row in candidates.values()],
    }, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
