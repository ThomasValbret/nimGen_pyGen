"""Verify the sealed inputs and exercise the delivered G adapter and P08 Store."""

import json
from hashlib import sha256
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory

from worldfit._p08_store import Store, canonical
from worldfit.civil_sequence import PORT_UID, decode_cases, encode_cases


ROOT = Path(__file__).resolve().parents[3]
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
SEALED = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
PUBLICATION = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
ENGINE = "247f159925ceb5580f72d96f09c116f49b7ad8a7"
ENGINE_RECEIPTS = Path("audit/implementation/P11-ENGINE-00")
PUBLICATION_RECEIPTS = Path("audit/orchestrator-receipts/P11-v1-2026-12-21")
G_SOURCE = "data/reference/g.py"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def verify_file(raw, entry):
    require(len(raw) == entry["bytes"] and digest(raw) == entry["sha256"],
            f"source mismatch: {entry['path']}")
    return raw


def rows(raw):
    return (json.loads(line) for line in raw.splitlines() if line)


def read_inputs():
    manifest_path = G5 / "manifest.json"
    manifest = (ROOT / manifest_path).read_bytes()
    require(manifest == git("show", f"{SEALED}:{manifest_path}"), "G5 manifest changed")
    receipt_path = PUBLICATION_RECEIPTS / "publication_receipt.json"
    published = json.loads(git("show", f"{PUBLICATION}:{receipt_path}"))
    require(published["commit"] == SEALED and published["path"] == str(G5),
            "unexpected G5 publication receipt")
    # Each consumed G5 file must agree with both published inventories.
    by_path = {row["path"]: row for row in json.loads(manifest)["files"]}
    pub = {row["path"]: row for row in published["files"]}
    checks = {}

    def sealed(name):
        raw = (ROOT / G5 / name).read_bytes()
        checks[name] = digest(verify_file(verify_file(raw, by_path[name]), pub[name]))
        return raw

    lock = json.loads(sealed("input_lock.json"))
    dag = json.loads(sealed("implementation_dag.json"))
    task = next(item for item in dag["tasks"] if item["id"] == "META-01")
    require(task["uids"] == [PORT_UID] and task["requires"] == ["P11-ENGINE-00"],
            "META-01 DAG contract changed")
    require(all((ROOT / path).is_file() for path in task["files"]), "missing DAG deliverable")
    consumers = [edge["to"] for edge in dag["hard_precedence"] if edge["from"] == task["id"]]
    require(consumers == ["EXP-03"], "unexpected META-01 consumers")
    item = next(row for row in rows(sealed("catalogue_selected.version.jsonl"))
                if row["uid"] == PORT_UID)
    overlay = item["domain"]["g5_overlay"]
    require(overlay["qualification"] == "ORDERED_CASE_SEQUENCE_WITHOUT_PHYSICAL_UNIT"
            and item["domain"]["shape"] == "sequence", "missing typed overlay")
    require(item["ports"]["binding"] == "OPEN_PRODUCTION_INSTANCE"
            and item["scope"]["production_owner"] is None, "unexpected G5 authority")
    ports = [row for row in rows(sealed("ports.jsonl"))
             if row["definition"].get("uid") == PORT_UID
             or PORT_UID in row["definition"].get("uid_anchors", [])]
    port_ids = {row["id"] for row in ports}
    require(port_ids >= {"p02:d4358f7a55def453:writes:1", "p02:d42b8b7a55d69902:writes:2",
                         "p05j:fixture:Xp.report", "p05j:fixture:G.process"}, "missing G5 ports")
    decisions = {row["record_id"]: row for row in rows(sealed("decisions.jsonl"))}
    decision_refs = item["decisions_applied_in_scope"]
    require("P10/v1:G4-D05" in decision_refs and all(
        decisions[ref]["g5_application"] == "APPLY_INHERITED_SCOPE" for ref in decision_refs
    ), "missing scoped G5 decisions")
    protected = {row["uid"] for row in rows(sealed("protected_individual_baseline.jsonl"))}
    require(len(protected) == 158, "protected records changed")

    upstream = {}
    prior_evidence = [entry for entry in task["evidence"] if isinstance(entry, dict)]
    for entry in [*prior_evidence, overlay["source"]]:
        path = entry["path"]
        pinned = next(row for row in lock["files"]
                      if (row["commit"], row["path"]) == (entry["commit"], path))
        raw = verify_file(git("show", f"{entry['commit']}:{path}"), pinned)
        if "sha256" in entry:
            verify_file(raw, entry)
        upstream[Path(path).name] = raw
    source_item = next(row for row in rows(upstream["commun.jsonl"]) if row["uid"] == PORT_UID)
    require(source_item["original_domain"] == item["domain"]["source_domain"]
            and source_item["dimension_candidate"] == "area"
            and source_item["shape_candidate"] == "sequence", "unexpected G2 classification")
    delta = json.loads(upstream["g2_delta_index.json"])
    require(any(row["uid"] == PORT_UID for row in delta["overlay"])
            and delta["upstream_modified"] is False, "unexpected P05-J delta")
    require(any(line.startswith("META-01,") for line in
                upstream["unresolved_experiments.csv"].decode().splitlines()),
            "missing G4 runtime premise")

    commit, prefix = lock["pins"]["p05j"]
    manifest_g = json.loads(git("show", f"{commit}:{prefix}manifest.json"))
    entry = next(row for row in manifest_g["files"] if row["path"] == G_SOURCE)
    producer = verify_file(git("show", f"{commit}:{prefix}{G_SOURCE}"), entry)
    require(digest(producer) == "805f7e7d70fdae12dbd8d22ae09ea6153065abdfb0c790fbe50fd70d1f0c1883",
            "unexpected G adapter revision")
    git("merge-base", "--is-ancestor", ENGINE, "HEAD")
    git("merge-base", "--is-ancestor", PUBLICATION, ENGINE)
    for path in [ENGINE_RECEIPTS / name for name in
                 ("receipt.json", "publication-verification.json")] + [Path("worldfit/_p08_store.py")]:
        require((ROOT / path).read_bytes() == git("show", f"{ENGINE}:{path}"), f"changed {path}")
    engine_receipt = json.loads((ROOT / ENGINE_RECEIPTS / "receipt.json").read_bytes())
    independent = json.loads((ROOT / ENGINE_RECEIPTS / "publication-verification.json").read_bytes())
    require(engine_receipt["status"] == "ACCEPTED_REFERENCE_PROFILE"
            and independent["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT",
            "ENGINE-00 reference is not verified")
    return producer, {
        "sealed_commit": SEALED,
        "publication_commit": PUBLICATION,
        "sealed_manifest_sha256": digest(manifest),
        "sealed_files": checks,
        "upstream_sha256": {name: digest(raw) for name, raw in upstream.items()},
        "engine_00": ENGINE,
        "producer": {"commit": commit, "path": prefix + G_SOURCE, "sha256": digest(producer)},
        "protected_records": len(protected),
        "historical_candidate": source_item["dimension_candidate"],
        "port_ids": sorted(port_ids),
        "scoped_decisions": decision_refs,
        "dag_consumers": consumers,
    }


def rejected(action):
    try:
        action()
    except ValueError as error:
        return str(error)
    raise ValueError("the negative control unexpectedly succeeded")


def exercise(folder, producer):
    source = folder / "g.py"
    source.write_bytes(producer)
    case_service = runpy.run_path(str(source))["case_service"]
    cases = [
        {"id": "z-dépôt", "arrival": 2, "remaining": 1, "origin": ["fait:ζ", 9007199254740993]},
        {"id": "a-recours", "arrival": 2, "remaining": 1, "attributes": {"contested": True}},
    ]
    initial = json.loads(encode_cases([]))
    admitted = json.loads(encode_cases(cases))
    db = folder / "fixture.sqlite"
    store = Store(db, create=True, initial=initial)
    try:
        writes = [store.append("fixture:admission", initial, admitted, 2, {})]
        before_read = store.head()
        read = decode_cases(canonical(store.restore()))
        require(read == cases and store.head() == before_read, "passive read changed state")
        # Service priority belongs to G. Equal arrivals exercise its existing tie-break.
        produced = case_service(read, 1, 2)
        require(produced["completed"] == ["a-recours"] and read == cases,
                "unexpected G reference service")
        expected = [cases[0], {**cases[1], "remaining": 0}]
        require(produced["queue"] == expected, "G changed order or fields")
        wire = encode_cases(produced["queue"])
        serviced = json.loads(wire)
        writes.append(store.append("fixture:service", admitted, serviced, 2, {}))
    finally:
        store.close()

    store = Store(db)
    try:
        store.verify_archive()
        head = store.head()
        observed = canonical(store.restore())
        require(head[0] == 2 and observed == wire and decode_cases(observed) == expected
                and encode_cases(decode_cases(observed)) == observed, "roundtrip changed the sequence")
        failures = {
            "physical_unit_on_sequence": rejected(lambda: decode_cases(wire[:-1] + b',"unit":"area"}')),
            "duplicate_case": rejected(lambda: encode_cases([cases[0], cases[0]])),
            "stale_write": rejected(lambda: store.append("fixture:stale", admitted, initial, 2, {})),
        }
        after_failures = store.head()
        require(after_failures == head and canonical(store.restore()) == observed,
                "negative control changed durable state")
    finally:
        store.close()

    return {
        "submitted_cases": cases,
        "passive_read_head": before_read,
        "passive_read": read,
        "producer_result": produced,
        "write_results": writes,
        "serialized_utf8": wire.decode("utf-8"),
        "serialized_sha256": digest(wire),
        "reopened_cases": decode_cases(observed),
        "reopened_head": head,
        "negative_controls": failures,
        "head_after_negative_controls": after_failures,
    }


def main():
    producer, inputs = read_inputs()
    with TemporaryDirectory(dir=ROOT) as folder:
        results = exercise(Path(folder), producer)
    print(json.dumps({"inputs": inputs, "results": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
