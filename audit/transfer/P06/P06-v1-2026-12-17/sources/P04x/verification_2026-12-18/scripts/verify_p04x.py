"""Contrôle d’intégrité documentaire P04x depuis un clone Git authentifié."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


P04X = "audit/P04x"
RECONSTRUCTION = f"{P04X}/reconstruction_G1R_2026-12-15"
PUBLICATION = f"{P04X}/publication_2026-12-17"
ARCHIVE = f"{P04X}/archives/Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip"
P04_INPUTS = "audit/P04/v2/publication_2026-12-18/archives/LH_P04_inputs_2026-12-16.zip"
P02 = "audit/P02/v2"
P03 = "audit/P03_reconciliation/v1"
REPORT = "sources/P04x_research_original_report.md"


def git(*args):
    return subprocess.check_output(["git", *args])


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def document(commit, path):
    return json.loads(blob(commit, path))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError(f"Contrôle en échec pour {label}")


def zip_members(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        require(len({info.filename for info in entries}) == len(entries), "entrées ZIP uniques")
        bad_member = archive.testzip()
        require(bad_member is None, f"CRC {bad_member}")
        return {info.filename: archive.read(info) for info in entries if not info.is_dir()}, len(entries)


def rows_by_path(rows):
    paths = {row["path"]: row for row in rows}
    require(len(paths) == len(rows), "chemins de manifeste uniques")
    return paths


def verify_members(members, rows):
    for path, row in rows_by_path(rows).items():
        data = members[path]
        require(sha256(data) == row["sha256"], path)
        size = row.get("bytes", row.get("size", len(data)))
        require(len(data) == size, path)
        git_sha = row.get("git_blob_sha", row.get("git_blob_sha1"))
        if git_sha:
            header = f"blob {len(data)}\0".encode()
            require(hashlib.sha1(header + data).hexdigest() == git_sha, path)
    return len(rows)


def verify_receipt(commit, receipt_path, manifest_path):
    receipt = document(commit, receipt_path)
    payload = receipt["commit"]
    git("merge-base", "--is-ancestor", payload, commit)
    manifest = blob(payload, manifest_path)
    require(manifest == blob(commit, manifest_path), manifest_path)
    require(sha256(manifest) == receipt["manifest_sha256"], manifest_path)
    rows = json.loads(manifest)["files"]
    count = receipt.get("manifest_files_verified", receipt.get("verified"))
    require(count == len(rows), receipt_path)
    if "files" in receipt:
        receipt_rows = rows_by_path(receipt["files"])
        recorded_manifest = receipt_rows.pop(manifest_path.removeprefix(f"{P04X}/"))
        require(recorded_manifest["sha256"] == sha256(manifest) and
                recorded_manifest["bytes"] == len(manifest), manifest_path)
        require(set(receipt_rows) == set(rows_by_path(rows)), receipt_path)
        for row in rows:
            data = receipt_rows[row["path"]]
            require(data["sha256"] == row["sha256"] and data["bytes"] == row["bytes"], row["path"])
    for row in rows:
        path = f"{P04X}/{row['path']}"
        require(blob(payload, path) == blob(commit, path), path)
    with tempfile.TemporaryDirectory(dir=Path.cwd().parent) as temp:
        destination = Path(temp) / "evidence"
        core.checkout(payload, P04X, destination)
        core.verify(destination, rows)
    return {"path": receipt_path, "payload_commit": payload, "sha256": sha256(blob(commit, receipt_path)), "verified_files": count}


def verify_p03(commit):
    manifest = document(commit, f"{P03}/manifest.json")
    parts = manifest["manifest_parts"]
    part_rows = []
    for part in parts:
        data = blob(commit, f"{P03}/{part['path']}")
        verify_members({part["path"]: data}, [part])
        part_rows.extend(json.loads(data)["files"])
    require(rows_by_path(part_rows) == rows_by_path(manifest["files"]), "parties du manifeste G1R")
    with tempfile.TemporaryDirectory(dir=Path.cwd().parent) as temp:
        destination = Path(temp) / "G1R"
        core.checkout(commit, P03, destination)
        count = core.verify(destination, manifest["files"])
    require(count == manifest["payloads"], "nombre de pièces G1R")
    return {"commit": commit, "manifest_parts_verified": len(parts), "payloads_verified": count}


def verify_p02(commit, members):
    prefix = f"nimGen_pyGen-{commit}/"
    require(all(path.startswith(prefix) for path in members), "racine ZIP G2")
    names = {path.removeprefix(prefix) for path in members}
    git_names = set(git("ls-tree", "-r", "--name-only", commit).decode().splitlines())
    require(names == git_names, "inventaire ZIP et Git G2")
    for path in sorted(names):
        require(members[prefix + path] == blob(commit, path), path)
    for path in ("source_manifest.json", "review_manifest.json"):
        manifest = document(commit, f"{P02}/{path}")
        require(all(f"{P02}/{name}" in names for name in manifest["output_files"]), path)
    return len(names)


def verify(lock):
    commit = lock["refs"]["P04x_latest"]["commit"]
    p02 = lock["refs"]["P02_v2"]["commit"]
    p03 = lock["refs"]["P03_R"]["commit"]
    p04 = lock["refs"]["P04_v2_archive_crosscheck"]["commit"]
    old_commit = lock["refs"]["P04x_delivery"]["commit"]
    delivery = document(old_commit, f"{P04X}/delivery_receipt.json")
    for name in ("README.md", "delivery_receipt.json"):
        require(blob(old_commit, f"{P04X}/{name}") == blob(commit, f"{P04X}/{name}"), name)
    archive = blob(commit, ARCHIVE)
    members, entry_count = zip_members(archive)
    expected = delivery["archive"]
    require((sha256(archive), len(archive), entry_count) ==
            (expected["sha256"], expected["bytes"], expected["files"]), ARCHIVE)
    history = members["run_manifest.json"]
    index = json.loads(history)["files"]
    require(set(index) | {"run_manifest.json"} == set(members), "couverture du manifeste historique")
    count = verify_members(members, [dict(info, path=path) for path, info in index.items()])
    for path, data in members.items():
        require(blob(commit, f"{RECONSTRUCTION}/{path}") == data, path)
    for report_path in ("analysis_pass1.md", lock["report_named"]):
        require(blob(commit, f"{P04X}/{report_path}") == members[REPORT], report_path)
    require(sha256(members[REPORT]) == delivery["original"]["report_sha256"], REPORT)
    require(sha256(members[REPORT]) == json.loads(history)["original_report_sha256"], "rapport dans le manifeste historique")

    original_receipt = document(commit, f"{PUBLICATION}/publication_receipt.json")
    require(original_receipt["historical_manifest_sha256"] == sha256(history), "manifeste historique et reçu")
    require(original_receipt["historical_manifest_members_verified"] == count, "nombre de pièces historiques")
    previous = [
        verify_receipt(commit, f"{P04X}/publication_receipt.json", f"{P04X}/manifest.json"),
        verify_receipt(commit, f"{PUBLICATION}/publication_receipt.json", f"{PUBLICATION}/manifest.json"),
    ]

    nested_log = document(commit, f"{PUBLICATION}/logs/archive_verification.json")
    nested = []
    for row in nested_log["nested_inputs_verified"]:
        path = row["path"]
        data = members[path]
        payload, entries = zip_members(data)
        require(sha256(data) == row["sha256"] and entries == row["entries"], path)
        result = {"path": path, "sha256": sha256(data), "zip_entries": entries, "crc": "PASS"}
        if "manifest" in row:
            name = row["manifest"]
            manifest = payload[name]
            require(sha256(manifest) == row["manifest_sha256"], name)
            raw = json.loads(manifest)
            rows = raw["files"] if "files" in raw else [
                {"path": member, "sha256": digest} for member, digest in raw.items()
            ]
            verified = verify_members(payload, rows)
            require(verified == row["manifest_members"], path)
            outside = sorted(set(payload) - {name} - set(rows_by_path(rows)))
            require(outside == sorted(row["members_outside_inner_manifest"]), path)
            result.update(manifest_entries_verified=verified, outside_inner_manifest=outside)
        else:
            require(row["git_commit"] == p02, "version G2")
            matches = verify_p02(p02, payload)
            require(matches == row["exact_git_blobs"], "nombre de pièces G2")
            result["git_files_verified"] = matches
        nested.append(result)

    p04_raw = blob(p04, P04_INPUTS)
    p04_index = document(p04, "audit/P04/v2/publication_2026-12-18/coverage_recheck.json")
    expected = next(row for row in p04_index["archives"] if row["path"] == P04_INPUTS)
    require(sha256(p04_raw) == expected["sha256"], P04_INPUTS)
    p04_members, p04_entries = zip_members(p04_raw)
    input_manifest = json.loads(p04_members["LH_P04_inputs/input_manifest.json"])
    input_rows = [dict(row, path=f"LH_P04_inputs/{row['path']}") for row in input_manifest["files"]]
    require(verify_members(p04_members, input_rows) == expected["manifest_entries_matched"], P04_INPUTS)
    require(p04_members["LH_P04_inputs/reports/P04x Recherche contradictoire.md"] == members[REPORT], "copie P04 du rapport")

    return {
        "instructions_version": "0.0.6",
        "status": "PASS",
        "archive": {"path": ARCHIVE, "sha256": sha256(archive), "bytes": len(archive),
                    "zip_entries": entry_count, "crc": "PASS", "git_members_byte_identical": len(members)},
        "historical_manifest": {"sha256": sha256(history), "verified_files": count},
        "report": {"sha256": sha256(members[REPORT]), "bytes": len(members[REPORT]),
                   "byte_identical_in_two_git_aliases_and_both_archives": True},
        "publication_receipts_verified": previous,
        "nested_inputs": nested,
        "G1R": verify_p03(p03),
        "P04_inputs": {"path": P04_INPUTS, "sha256": sha256(p04_raw), "crc": "PASS",
                       "zip_entries": p04_entries, "manifest_files_verified": len(input_rows)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_lock", type=Path)
    parser.add_argument("--orchestrator", type=Path, required=True, help="Dossier audit/orchestrator du commit indiqué dans input_lock.json")
    args = parser.parse_args()
    sys.path.insert(0, str(args.orchestrator.resolve()))
    import core

    lock = json.loads(args.input_lock.read_bytes())
    control_commit = git("-C", str(args.orchestrator), "rev-parse", "HEAD").decode().strip()
    require(control_commit == lock["refs"]["orchestrator_control"]["commit"], "commit de l’orchestrateur")
    print(json.dumps(verify(lock), ensure_ascii=False, indent=2))
