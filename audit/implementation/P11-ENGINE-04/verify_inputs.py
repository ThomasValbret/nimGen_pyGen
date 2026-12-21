"""Recheck G5, the bounded source evidence and the exact predecessor releases."""

import json
from pathlib import Path

from audit.implementation.world_services.verify_inputs import (
    G5, G5_COMMIT, G5_RECEIPT, IMPLEMENTATION, RELEASE, blob, check, git, read, require, rows, sha,
)

TASK = "P11-ENGINE-04"
HERE = IMPLEMENTATION / TASK
BASE = "549ba254d275304431868a4dfdb1e0de7c15f8cb"
RECEIPTS = {
    "P11-ENGINE-00": ("P11-ENGINE-00", "receipt.json"),
    "P11-ENGINE-01": ("P11-ENGINE-01", "receipt.json"),
    "P11-ENGINE-02": ("P11-ENGINE-02", "replay_receipt.json"),
    "EXP-04": ("mobility_presence", "acceptance_receipt.json"),
    "EXP-09A": ("shared_agenda", "acceptance_receipt.json"),
    "IMP-02": ("world_services", "acceptance_receipt.json"),
    "EXP-03": ("civil_return", "acceptance_receipt.json"),
    "META-01": ("civil_sequence", "acceptance_receipt.json"),
    "META-02": ("civil_jurisdiction", "acceptance_receipt.json"),
}


def verify_predecessors(tasks, ancestors):
    refs = {ref: commit for commit, ref in
            (line.split() for line in read(HERE / "remote-refs-before.tsv").decode().splitlines())}
    require("refs/heads/" + tasks[TASK]["git"] not in refs, "ENGINE-04 branch already existed")
    require(refs["refs/heads/main"] == json.loads(read(G5 / "implementation_dag.json"))["base"],
            "G5 main component")
    require(refs["refs/heads/audit/lh-run-P11-v1-2026-12-21"] == G5_RECEIPT, "published G5 reference")
    require(ancestors == RECEIPTS.keys(), "predecessor closure")
    bases = set(git("rev-parse", BASE + "^1", BASE + "^2").decode().split())
    require(bases == {refs["refs/heads/" + tasks[uid]["git"]] for uid in tasks[TASK]["requires"]},
            "merge of the two published prerequisites")
    result = {}
    for uid in sorted(ancestors):
        task = tasks[uid]
        head = refs["refs/heads/" + task["git"]]
        git("merge-base", "--is-ancestor", head, BASE)
        directory, filename = RECEIPTS[uid]
        folder = IMPLEMENTATION / directory
        git("diff", "--exit-code", head, BASE, "--", str(folder))
        receipt = blob(head, folder / filename)
        publication = blob(head, folder / "publication-verification.json")
        pub = json.loads(publication)
        payload = pub.get("verified_payload", pub.get("verified_commit"))
        require(pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT" and pub["branch"] == task["git"]
                and payload == git("rev-parse", head + "^").decode().strip(), uid)
        if "tree" in pub:
            require(pub["tree"] == git("rev-parse", payload + "^{tree}").decode().strip(), uid)
        manifests = git("ls-tree", "-r", "--name-only", head, str(folder)).decode().splitlines()
        counts = {}
        for name in manifests:
            path = Path(name)
            if path.parent != folder or not path.name.endswith("manifest.sha256"):
                continue
            entries = blob(head, path).decode().splitlines()
            for line in entries:
                digest, file = line.split(maxsplit=1)
                require(sha(blob(head, Path(file))) == digest, file)
            counts[path.name] = len(entries)
        require("manifest.sha256" in counts, uid)
        result[uid] = {"head": head, "payload": payload, "status": json.loads(receipt)["status"],
                       "manifest_entries": counts, "receipt": str(folder / filename),
                       "receipt_sha256": sha(receipt), "publication_sha256": sha(publication)}
    for uid, files in {
        "IMP-02": ("worldfit/world_services.py", "worldfit/shared_agenda.py", "tests/test_g5_world_services.py"),
        "EXP-03": ("worldfit/civil_return.py", "worldfit/civil_sequence.py", "tests/test_g5_civil_return.py"),
        "P11-ENGINE-02": ("worldfit/world_circuits.py",),
        "EXP-04": ("worldfit/mobility_presence.py",),
    }.items():
        for file in files:
            require(read(Path(file)) == blob(result[uid]["head"], Path(file)), file)
    return result


def main():
    git("merge-base", "--is-ancestor", G5_RECEIPT, BASE)
    git("merge-base", "--is-ancestor", G5_COMMIT, G5_RECEIPT)
    git("merge-base", "--is-ancestor", BASE, "HEAD")
    git("diff", "--exit-code", G5_COMMIT, "--", str(G5))
    git("diff", "--exit-code", G5_RECEIPT, "--", str(RELEASE))
    publication = json.loads(read(RELEASE / "publication_receipt.json"))
    verification = json.loads(read(RELEASE / "verification_receipt.json"))
    require(publication["commit"] == G5_COMMIT and publication["path"] == str(G5)
            and verification["status"] == "VERIFIED_REMOTE_PUBLICATION_AND_INDEPENDENT_COMPILATION"
            and verification["payload_commit"] == G5_COMMIT, "G5 publication")
    sealed = json.loads(read(G5 / "manifest.json"))["files"]
    for folder, entries in ((G5, sealed), (G5, publication["files"]),
                            (RELEASE, json.loads(read(RELEASE / "manifest.json"))["files"])):
        for entry in entries:
            check(read(folder / entry["path"]), entry)

    lock = json.loads(read(G5 / "input_lock.json"))
    source_data = {}
    for entry in lock["files"]:
        data = blob(entry["commit"], Path(entry["path"]))
        check(data, entry)
        for pin, path in (("p09", "evidence/raw/civil.json"), ("p09", "evidence/raw/population.json"),
                          ("p09", "counterexamples.jsonl"), ("p04", "representation_profiles.json")):
            commit, prefix = lock["pins"][pin]
            if entry["commit"] == commit and entry["path"] == prefix + path:
                source_data[path] = data
    p05j, prefix = lock["pins"]["p05j"]
    for name in ("g", "h", "e"):
        original = blob(p05j, Path(prefix + f"data/reference/{name}.py"))
        require(read(Path(f"worldfit/_p05j_{name}.py")) == original, name)

    dag = json.loads(read(G5 / "implementation_dag.json"))
    tasks = {item["id"]: item for item in dag["tasks"]}
    task = tasks[TASK]
    pending, ancestors = list(task["requires"]), set()
    while pending:
        uid = pending.pop()
        if uid not in ancestors:
            ancestors.add(uid)
            pending.extend(tasks[uid]["requires"])
    selected = {row["uid"]: row for row in rows(G5 / "catalogue_selected.version.jsonl")}
    protected = {row["uid"]: row["baseline"] for row in rows(G5 / "protected_individual_baseline.jsonl")}
    require(len(protected) == 158, "protected record count")
    for uid, entry in protected.items():
        row = selected[uid]
        require(row["selection"]["authority_contract_preserved"]
                and row["scope"]["authority"] == entry["selected_authority"]
                and row["definition"]["historical_output_semantics"] == entry["output_semantics"], uid)
    definitions = {uid: selected[uid] for uid in task["uids"]}
    port_rows = [row for row in rows(G5 / "ports.jsonl") if row["definition"].get("uid") in definitions]
    require(all(row["instance_binding"] == "OPEN" and row["production_commit"] is None for row in port_rows),
            "G5 port scope")
    decision_ids = {key for row in definitions.values() for key in row["decisions_applied_in_scope"]}
    decisions = {row["record_id"]: row for row in rows(G5 / "decisions.jsonl")
                 if row["record_id"] in decision_ids or row.get("alias") == "P09-v1-D01"}
    require(decision_ids <= decisions.keys(), "decision links")

    civil = json.loads(source_data["evidence/raw/civil.json"])
    pop = json.loads(source_data["evidence/raw/population.json"])
    p04 = json.loads(source_data["representation_profiles.json"])
    cases = [json.loads(row) for row in source_data["counterexamples.jsonl"].splitlines()]
    result = {
        "task": task, "consumers": [edge["to"] for edge in dag["hard_precedence"] if edge["from"] == TASK],
        "integration_base": BASE, "predecessors": verify_predecessors(tasks, ancestors),
        "sealed_commit": G5_COMMIT, "publication_receipt_commit": G5_RECEIPT,
        "sealed_files_verified": len(sealed), "publication_files_verified": len(publication["files"]),
        "locked_inputs_verified": len(lock["files"]), "protected_records_verified": len(protected),
        "source_sha256": {name: sha(data) for name, data in source_data.items()},
        "catalogue": {uid: {"label": row["definition"]["label"], "selection": row["selection"]["code"],
                           "functions": row["functions"], "blockages": row["blockages"]}
                      for uid, row in definitions.items()},
        "ports": port_rows, "decisions": decisions,
        "P04_profiles": [r for r in p04["profiles"] if r["profile"] in {"anchor", "ledger", "graph", "view"}],
        "G3_civil_population_contrasts": [r for r in cases if r.get("section") in {"civil", "population"}],
        "G3_civil_follow_on": civil["follow_on"],
        "G3_population_identity": {phase: pop[phase]["people"]["r1"]
                                   for phase in ("initial", "transit", "landed", "settled")},
        "G3_population_residuals": pop["residence"],
    }
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
