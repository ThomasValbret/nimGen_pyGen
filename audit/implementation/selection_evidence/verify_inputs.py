"""Verify SEL-01's scoped inputs against the published Git revisions."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def git(*args):
    return subprocess.check_output(["git", *args])


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def digest(data):
    return sha256(data).hexdigest()


def verify_record(data, record):
    require((len(data), digest(data)) == (record["bytes"], record["sha256"]), record["path"])
    return data


def jsonl(data):
    return [json.loads(line) for line in data.splitlines()]


def verify_manifest(commit, manifest):
    rows = blob(commit, manifest).decode().splitlines()
    for row in rows:
        expected, path = row.split("  ", 1)
        require(digest(blob(commit, path)) == expected, f"{commit}: {path}")
    return len(rows)


def engine_evidence(contracts):
    result = {}
    base = contracts["integration_base"]
    for task, commit in contracts["engine_heads"].items():
        folder = f"audit/implementation/{task}"
        git("merge-base", "--is-ancestor", commit, base)
        receipt_path = f"{folder}/publication-verification.json"
        receipt = json.loads(blob(commit, receipt_path))
        require(receipt["branch"] == f"audit/lh-impl-{task}-v1", receipt_path)
        require(receipt["checkout_no_alternates"], receipt_path)
        payload = receipt.get("verified_payload") or receipt["verified_commit"]
        git("merge-base", "--is-ancestor", payload, commit)
        entries = verify_manifest(commit, f"{folder}/manifest.sha256")
        result[task] = {"head": commit, "payload": payload, "sha256_entries": entries,
                        "receipt": receipt_path, "upstream_tests_passed": receipt["tests_passed"]}
    return result


def verify():
    contracts = json.loads(Path(__file__).with_name("contracts.json").read_bytes())
    g5 = contracts["g5"]
    root = Path(g5["path"])
    package_dir = g5["publication_path"]
    git("merge-base", "--is-ancestor", g5["publication"], contracts["integration_base"])
    git("merge-base", "--is-ancestor", g5["sealed"], g5["publication"])

    manifest_bytes = (root / "manifest.json").read_bytes()
    require(manifest_bytes == blob(g5["sealed"], root / "manifest.json"), "G5 sealed manifest")
    manifest = {row["path"]: row for row in json.loads(manifest_bytes)["files"]}
    selected_files = ("input_lock.json", "implementation_dag.json", "catalogue_selected.version.jsonl",
                      "ports.jsonl", "decisions.jsonl", "protected_individual_baseline.jsonl",
                      "alias_candidates.jsonl", "aliases.jsonl", "rejections.jsonl",
                      "functions_selected.jsonl")
    data = {name: verify_record((root / name).read_bytes(), manifest[name]) for name in selected_files}
    publication = json.loads(blob(g5["publication"], f"{package_dir}/manifest.json"))["files"]
    for row in publication:
        verify_record(blob(g5["publication"], f"{package_dir}/{row['path']}"), row)
    receipt = json.loads(blob(g5["publication"], f"{package_dir}/verification_receipt.json"))
    require(receipt["payload_commit"] == g5["sealed"] and receipt["payload_checkout_no_alternates"],
            "G5 publication does not verify sealed payload")

    dag = json.loads(data["implementation_dag.json"])
    task = next(task for task in dag["tasks"] if task["id"] == contracts["task"])
    require(task["git"] == contracts["branch"] and not task["requires"] and not task["uids"],
            "SEL-01 DAG scope")
    require(all(Path(path).is_file() for path in task["files"]), "Missing DAG deliverable")
    parents = {row["path"]: verify_record(blob(row["commit"], row["path"]), row)
               for row in task["evidence"] if isinstance(row, dict)}
    gate = json.loads(parents["audit/P02/v2/gate_receipt.json"])
    diff = json.loads(parents["audit/P02/v2/selection_diff.json"])
    require(gate["counts"]["protected_individual"] == 158, "G2 protected baseline")
    require(not diff["accepted_aliases"] and not diff["final_rejected"], "G2 selection already changed")
    crosswalk = list(csv.DictReader(io.StringIO(parents["audit/P02/v2/crosswalk.csv"].decode())))

    lock = json.loads(data["input_lock.json"])
    locked = {(row["commit"], row["path"]): row for row in lock["files"]}
    selected_upstream = {
        "g2": ["semantic_review_pairs.jsonl", "item_contracts/commun.jsonl", "item_contracts/individu.jsonl"],
        "p10": ["decision_records/openings.json"],
        "p05j": ["bound_ports.json", "open_ports.jsonl"],
        "p09": ["evidence/raw/market.json", "evidence/raw/learning.json"],
    }
    upstream = {}
    for family, paths in selected_upstream.items():
        commit, prefix = lock["pins"][family]
        for name in paths:
            record = locked[commit, prefix + name]
            upstream[family, name] = verify_record(blob(commit, record["path"]), record)
    opening = next(row for row in json.loads(upstream["p10", "decision_records/openings.json"])
                   if row["id"] == task["id"])
    require(opening["classes"] == "BLOCKS_SELECTION" and not opening["uids"], "G4 selection scope")
    source_receipts = {}
    p10_commit, p10_folder = lock["pins"]["p10_receipts"]
    for family, commit, receipt_path, payload_key in (
        ("P10", p10_commit, p10_folder + "verification_receipt.json", "payload"),
        ("P05-J", lock["pins"]["p05j"][0],
         "audit/orchestrator-receipts/P05-J-integration-v1-verification-2026-12-19/"
         "independent_verification.json", "commit"),
        ("P09", lock["pins"]["p09"][0],
         "audit/orchestrator-receipts/P09-v1-2026-12-20/verification_receipt.json", "payload"),
    ):
        evidence = json.loads(blob(commit, receipt_path))
        git("merge-base", "--is-ancestor", evidence[payload_key], commit)
        source_receipts[family] = {"head": commit, "receipt": receipt_path, "payload": evidence[payload_key]}
    require(source_receipts["P10"]["payload"] == lock["pins"]["p10"][0], "P10 receipt and G5 lock")

    catalogue_rows = jsonl(data["catalogue_selected.version.jsonl"])
    catalogue = {row["uid"]: row for row in catalogue_rows}
    protected = {row["uid"] for row in jsonl(data["protected_individual_baseline.jsonl"])}
    require(len(catalogue_rows) == len(catalogue) == 3632, "G5 catalogue has duplicate or missing UIDs")
    require(len(protected) == 158 and protected <= catalogue.keys(), "G5 protected UIDs")
    require(not data["aliases.jsonl"] and not data["rejections.jsonl"], "G5 final dispositions changed")
    item_contracts = {row["uid"]: row for name in selected_upstream["g2"] if name.startswith("item_contracts/")
                      for row in jsonl(upstream["g2", name])}
    ports = {row["id"]: row for row in jsonl(data["ports.jsonl"])}
    decisions = {row["record_id"]: row for row in jsonl(data["decisions.jsonl"])}
    alias_records = {(row["from"], row["to"]): row for row in jsonl(data["alias_candidates.jsonl"])}
    p02_pairs = {(row["from"], row["to"]): row for row in
                 jsonl(upstream["g2", "semantic_review_pairs.jsonl"])}
    required_axes = {"semantics", "units", "authority", "domain", "time", "effects"}

    comparisons = []
    for pair in contracts["pairs"]:
        uids = pair["uids"]
        require(len(set(uids)) == 2 and required_axes == pair["criteria"].keys(), uids)
        items = []
        for uid in uids:
            item = catalogue[uid]
            source_id = item["source_identity"]
            require(source_id == item_contracts[uid]["source_id"], uid)
            require(any(row["candidate_uid"] == uid and row["source_id"] == source_id
                        for row in crosswalk), uid)
            items.append({"uid": uid, "label": item["label"], "authority": item["scope"]["authority"],
                          "source_identity": source_id, "selection": item["selection"]["code"]})
        for record_id in pair["decision_ids"]:
            require(decisions[record_id]["g5_application"] == "APPLY_INHERITED_SCOPE", record_id)
        documentary = alias_records.get(tuple(uids)) or alias_records.get(tuple(reversed(uids)))
        if documentary:
            key = documentary["from"], documentary["to"]
            require(documentary == p02_pairs[key], "G2/G5 documentary comparison")
        comparisons.append({"items": items, "ports": [ports[key] for key in pair["port_ids"]],
                            "decisions": pair["decision_ids"], "documentary_pair": documentary})

    downstream = contracts["downstream_reference"]
    downstream_commit, downstream_path = downstream["head"], downstream["path"]
    downstream_receipt = json.loads(blob(downstream_commit, f"{downstream_path}/publication-verification.json"))
    require(downstream_receipt["task"] == downstream["task"] and downstream_receipt["checkout_no_alternates"],
            "EXP-09A independent publication receipt")
    require(downstream_receipt["integration_base"] == contracts["engine_heads"]["P11-ENGINE-02"],
            "EXP-09A reference base")
    downstream_checks = sum(verify_manifest(downstream_commit, f"{downstream_path}/{name}")
                            for name in ("manifest.sha256", "publication-manifest.sha256"))
    return {"task": contracts["task"], "g5": g5, "g5_catalogue_uids": len(catalogue),
            "protected_uids": len(protected), "manifest_sha256": digest(manifest_bytes),
            "g5_files": [manifest[name] for name in selected_files], "dag_entry": task,
            "source_receipts": source_receipts, "engine_receipts": engine_evidence(contracts),
            "downstream_reference": downstream | {"sha256_entries": downstream_checks,
                                                 "acceptance": downstream_receipt["acceptance"]},
            "locked_upstream": [locked[lock["pins"][family][0], lock["pins"][family][1] + name]
                                for family, name in upstream], "comparisons": comparisons}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, ensure_ascii=False, sort_keys=True))
