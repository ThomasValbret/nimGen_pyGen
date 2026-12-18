"""Reconcile P06 from pinned Git objects and the P06 transfer; no repository writes."""
import csv
import hashlib
import io
import json
import lzma
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

TRANSFER = "fc1e901889164c54b04ed9b49a5ac5d4893b579f"
PREFIX = "audit/transfer/P06/P06-v1-2026-12-17"
G2 = "94fd654febe73f0c54c094fbd17e37aec80f8662"
G1R = "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa"
P04 = "a22de0eb6690e049ff467db19ffaed181b50a38c"
J = "45e3160ad9150a6cc13e38a496fcdda0c208414d"
G2_DIR = "audit/P02/v2"
J_DIR = "audit/evidence/lh-run-P05-J-integration-v1-2026-12-18"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def jsonl(data):
    return [json.loads(row) for row in data.splitlines() if row]


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in rows), encoding="utf-8")


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(repo, packet, output):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    direct = {}

    def read(commit, path, purpose):
        data = git("show", f"{commit}:{path}")
        direct[commit, path] = dict(commit=commit, path=path, git_blob_oid=blob(data),
                                    sha256=sha(data), bytes=len(data), purpose=purpose)
        return data

    def transfer_file(name):
        data = (packet / name).read_bytes()
        require(blob(data) == git("rev-parse", f"{TRANSFER}:{PREFIX}/{name}").decode().strip(), name)
        return data

    manifest = json.loads(transfer_file("LH_P06_input_manifest_v1.json"))
    old_lock = transfer_file("LH_P06_input_lock_v1.json")
    require(sha(old_lock) == manifest["lock_sha256"], "verrou de transfert")
    annexes = []
    for row in manifest["attachments"]:
        data = transfer_file(row["attachment_name"])
        require((len(data), blob(data), sha(data)) ==
                (row["size_bytes"], row.get("git_blob_oid", blob(data)), row["sha256"]), row["attachment_name"])
        data.decode("utf-8")
        annexes.append(dict(row, verified_in_pass2=True))
    require(len(annexes) == 54 and sum("annexe" in r["attachment_name"] for r in annexes) == 52, "52 annexes attendues")

    upstream = json.loads(transfer_file("source_inventory_verified_hashes.json"))
    trees = {}
    verified = []
    unavailable = []
    for row in upstream["files"]:
        commit, path = row["commit"], row["path"]
        if commit not in trees:
            trees[commit] = {}
            for entry in git("ls-tree", "-r", "-z", commit).split(b"\x00"):
                if entry:
                    metadata, name = entry.decode().split("\t", 1)
                    trees[commit][name] = metadata.split()[-1]
        local_path = packet / row["attachment_name"]
        if not local_path.is_file():
            unavailable.append(row)
            continue
        data = local_path.read_bytes()
        oid = trees[commit].get(path)
        if oid is None and row["verification"] == "RESTORED_XZ_EXACT_GIT_OID":
            transport_path = row["source_transport"]
            recovery = json.loads(read(commit, transport_path, "P05-A original XZ manifest"))
            prefix = transport_path.rsplit("/", 1)[0]
            target = next(item for item in recovery["files"] if path.endswith("/" + item["destination"]))
            chunks = []
            for part in target["parts"]:
                chunk = read(commit, f"{prefix}/{part['name']}", "P05-A original XZ fragment")
                require((len(chunk), sha(chunk), blob(chunk)) ==
                        (part["bytes"], part["sha256"], part["git_blob_sha"]), part["name"])
                chunks.append(chunk)
            packed = b"".join(chunks)
            require((len(packed), sha(packed)) == (target["compressed_bytes"], target["compressed_sha256"])
                    and lzma.decompress(packed) == data, path)
            oid = target["git_blob_sha"]
        require(blob(data) == row["git_blob_oid"] == oid, row["attachment_name"])
        require(len(data) == row["bytes"], path)
        digest = sha(data)
        require(not row["sha256"] or row["sha256"] == digest, path)
        verified.append(dict(row, pass2_sha256=digest))

    source = lambda name: read(G2, f"{G2_DIR}/{name}", "G2 source")
    items = jsonl(source("candidate_items.jsonl"))
    uids = {r["uid"]: r for r in items}
    require(len(items) == len(uids) == 3632, "cardinal G2")
    originals = {r["candidate_uid"]: r for r in csv.DictReader(io.StringIO(source("crosswalk.csv").decode()))}
    original_edges = list(csv.DictReader(io.StringIO(source("dependency_edges.csv").decode())))
    source("source_detail_additions.jsonl")
    corpus = transfer_file("LH_P06_annexe002_corpus_35i_v1.md").decode().splitlines()
    corpus_rows = {line.split("|")[1].strip(): line for line in corpus if line.startswith("| ARC-T-")}
    by_label = {line.split("|")[2].strip(): alias for alias, line in corpus_rows.items()}
    require(len(by_label) == len(corpus_rows), "libellé technologique ambigu")
    subjects = json.loads((output / "data/technology_review.json").read_bytes())
    require(set(subjects) == set(corpus_rows), "couverture du tableau 35i")
    crosswalk, technologies, effects = [], [], []
    tech_ids = {}
    for item in items:
        if not item["source_id"].startswith("35i:"):
            continue
        uid = item["uid"]
        require(originals[uid]["source_id"] == item["source_id"], uid)
        alias = by_label.get(item["label"], "") if item["status"] == "A_TECH_CANDIDATE" else ""
        if alias:
            require(alias in corpus_rows and uid not in tech_ids.values() and alias not in tech_ids, uid)
            require(item["label"] == corpus_rows[alias].split("|")[2].strip(), alias)
            tech_ids[alias] = uid
            review = subjects[alias]
            technologies.append(dict(uid=uid, alias=alias, label=item["label"], source_id=item["source_id"],
                                     kind=review["kind"], maturity_scope=review["maturity"],
                                     evidence=review["reference"], selection="R_PROTOTYPE" if review["fixture"] else "A_DOCUMENTARY",
                                     no_scripted_date=True, automatic_commit=False,
                                     simulation=review["simulation"], game=review["game"]))
            effects.append(dict(technology_uid=uid, status="PROPOSAL_ONLY", effect=review["simulation"],
                                affordance=review["game"], required=["validated evidence", "local reproducible capacity",
                                "authorized admission", "active use and maintenance"], destination_owner=review["consumer"],
                                runtime_binding="OPEN"))
        elif item["kind"] == "technology_or_arc_candidate":
            alias = item["label"]
        crosswalk.append(dict(source_id=item["source_id"], uid=uid, alias=alias, kind=item["kind"],
                              label=item["label"], g2_status=item["status"], identity="KEEP",
                              p06_scope="technology" if alias in tech_ids else
                              "ARC declaration" if alias else "prerequisite or actor context"))
    require(len(technologies) == 16 and len(tech_ids) == 16, f"Correspondances technologiques {tech_ids}")
    declarations = [row for row in crosswalk if row["p06_scope"] == "ARC declaration"]
    require(len(declarations) == 12, "12 occurrences ARC")
    edges = [dict(e, p06_status="OPEN_UNRESOLVED_PORT" if "_port" in e["type"] else "R_DOCUMENTARY_CANDIDATE",
                  enforce_runtime=False)
             for e in original_edges if e["to_uid"] in tech_ids.values() and
             (e["type"].startswith("technology_") and e["type"] != "technology_context_correspondence"
              or e["type"] in ("candidate_prerequisite_port", "candidate_accelerator_port"))]
    require(len(edges) == 41 and all(e["from_uid"] in uids and e["to_uid"] in uids for e in edges),
            "arcs technologiques source")
    for item in technologies:
        item["prerequisite_port_uids"] = [e["from_uid"] for e in edges if e["to_uid"] == item["uid"]
                                         and e["type"] == "candidate_prerequisite_port"]

    authority = json.loads(read(P04, "audit/P04/v2/boundary_ports.json", "P04 latest route profiles"))
    m40 = next(row for row in authority["mechanisms"] if row["id"] == "M40")
    source("M40_port_spec.json")
    require(m40["uid"] in uids, "P04 M40 UID")
    j_receipt = json.loads(read(J, f"{J_DIR}/composition_receipt.json", "P05-J inherited proof"))
    j_handoff = json.loads(read(J, f"{J_DIR}/handoffs/P06.json", "P05-J effective P06 handoff"))
    j_bound = json.loads(read(J, f"{J_DIR}/bound_ports.json", "P05-J verified scope"))
    j_registry = jsonl(read(J, f"{J_DIR}/function_registry.jsonl", "P05-J qualification"))
    j_map = jsonl(read(J, f"{J_DIR}/uid_reconciliation.jsonl", "P05-J UID identities"))
    j_open = jsonl(read(J, f"{J_DIR}/open_ports.jsonl", "P05-J open port boundaries"))
    require(len(j_registry) == j_receipt["registry"]["function_rows"] == 1222, "registre J")
    join = {r["uid"]: r for r in j_map}
    for item in technologies:
        uid = item["uid"]
        item["P05_J"] = dict(qualification=join.get(uid), open_rows=sum(r.get("uid") == uid for r in j_open))
    supported = [row for row in j_bound if row["node"] in j_handoff["adapters"]]
    require({r["node"] for r in supported} == set(j_handoff["adapters"]), "adaptateurs du relais J")
    for name in ("b.py", "g.py", "i.py", "i_complement.py", "market_fixture.py"):
        read(J, f"{J_DIR}/data/reference/{name}", "reference source for scoped reuse")
    for path in ("G1R/KEEP.json", "G1R/invariants.json", "handoff/P06.json", "decision_register.jsonl",
                 "contracts/execution_contract.json", "contracts/time_contract.json", "contracts/rng_contract.json",
                 "contracts/numeric_contract.json", "contracts/resolution_handoff.json"):
        read(G1R, f"audit/P03_reconciliation/v1/{path}", "G1R effective P06")
    for path in ("function_crosswalk.csv", "g2_delta_index.json", "gate_receipt.json", "lot_index.json"):
        read(J, f"{J_DIR}/{path}", "P05-J effective boundary")

    zip_path = "audit/P04/v2/publication_2026-12-18/archives/LH_P04_inputs_2026-12-16.zip"
    payload = read(P04, zip_path, "recompute archive discrepancy from published bytes")
    archive_manifest = json.loads(read(P04, "audit/P04/v2/publication_2026-12-18/manifest.json", "declared zip digest"))
    recorded = next(r for r in archive_manifest["files"] if r["path"] == zip_path)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        archive_check = dict(recalculated_sha256=sha(payload), manifest_sha256=recorded["sha256"],
                             git_blob_oid=blob(payload), bytes=len(payload), crc_bad_member=archive.testzip(),
                             members=len(archive.infolist()))
    require(archive_check["crc_bad_member"] is None and archive_check["members"] == 195
            and archive_check["recalculated_sha256"] == recorded["sha256"], "archive P04")

    write_csv(output / "tech_crosswalk.csv", crosswalk)
    write_csv(output / "prerequisites_edges.csv", edges)
    write_jsonl(output / "technology_candidates.jsonl", technologies)
    write_jsonl(output / "adoption_effects.jsonl", effects)
    write_jsonl(output / "g2_delta.jsonl", [])
    dump(output / "evidence/transfer_verification.json",
         dict(annexes=annexes, verified_source_files=verified, unavailable=unavailable,
              pass1_attestation_original=json.loads(old_lock)["opening_attestation"]))
    dump(output / "evidence/reconciliation.json",
         dict(technology_count=len(technologies), crosswalk_count=len(crosswalk),
              counts_by_kind=Counter(r["kind"] for r in crosswalk), edge_types=Counter(e["type"] for e in edges),
              uid_aliases=tech_ids, g2_candidates=len(items), arc_declarations=declarations,
              p04_m40=m40, p05j_handoff=j_handoff, bounded_keep=supported,
              p05j_technology_direct_joins=sum(r["P05_J"]["qualification"] is not None for r in technologies),
              archive_P04=archive_check))
    dump(output / "data/fixture_identities.json", tech_ids)
    dump(output / "input_lock.json", dict(job="P06", instructions_version="0.0.6",
         transfer_commit=TRANSFER, transfer_path=PREFIX, pass1_report=json.loads((output / "import.json").read_bytes()),
         upstream_original_files=len(upstream["files"]), pass2_verified_files=len(verified),
         missing_transfer_members=len(unavailable), checked_annexes=52, checked_manifest_attachments=len(annexes),
         originals_read=list(direct.values()), status="PASS_SCOPED_PASS2_INPUTS_VERIFIED"))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
