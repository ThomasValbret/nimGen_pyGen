#!/usr/bin/env python3
"""Verify P00 recovery files and, when supplied, the original proof ZIP."""

import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile


P00 = Path(__file__).resolve().parents[1]
REPO = P00.parents[1]
RECEIPT = json.loads((P00 / "baseline_receipt.json").read_bytes())
SOURCE = json.loads((P00 / "source_manifest.json").read_bytes())
LOCK = json.loads((P00 / "input_lock.json").read_bytes())


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", str(REPO), *args])


def tracked_bytes(revision, path):
    return git("show", f"{revision}:{path}")


def zip_files(archive):
    members = [member.filename for member in archive.infolist() if not member.is_dir()]
    for path in members:
        normalized = PurePosixPath(path)
        require(
            path == normalized.as_posix() and not normalized.is_absolute()
            and ".." not in normalized.parts and "\\" not in path,
            f"Chemin ZIP invalide : {path}",
        )
    require(len(members) == len(set(members)), "Doublon dans le ZIP")
    require(archive.testzip() is None, "Erreur de CRC")
    return set(members)


def checksum_rows(raw):
    rows = {}
    for line in raw.decode("utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        name = name.removeprefix("*")
        require(name not in rows, f"Empreinte en double : {name}")
        rows[name] = digest
    return rows


def verify_members(archive, files, manifest, rows, prefix=""):
    expected = {prefix + name for name in rows}
    require(files == expected | {manifest}, f"Couverture du manifeste : {manifest}")
    for name, digest in rows.items():
        with archive.open(prefix + name) as member:
            require(hashlib.file_digest(member, "sha256").hexdigest() == digest, name)
    return len(rows)


def verify_packaged_zip(data):
    manifest = "atelier_relations/PACKAGE_SHA256SUMS.txt"
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = zip_files(archive)
        manifest_data = archive.read(manifest)
        rows = checksum_rows(manifest_data)
        verified = verify_members(archive, files, manifest, rows, "atelier_relations/")
    return {"crc": "PASS", "manifest": manifest, "manifest_sha256": sha(manifest_data),
            "entries_verified": verified}


def verify_p00_zip(path):
    expected = RECEIPT["proof_bundle"]
    require(path.stat().st_size == expected["bytes"], "Taille du ZIP P00")
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == expected["sha256"],
                "SHA-256 du ZIP P00")
    with zipfile.ZipFile(path) as archive:
        files = zip_files(archive)
        manifest = "SHA256SUMS.txt"
        manifest_data = archive.read(manifest)
        require(sha(manifest_data) == expected["manifest_sha256"], "SHA-256 de SHA256SUMS.txt")
        rows = checksum_rows(manifest_data)
        require(len(rows) == expected["entries_excluding_manifest"], "Nombre de pièces P00")
        verified = verify_members(archive, files, manifest, rows)
        for case in RECEIPT["individual"]["cases"]:
            require(rows.get(case["proof_file"]) == case["sha256"], case["proof_file"])
        for item in SOURCE["local_source_files"]:
            name = "originals/" + item["name"]
            if name in rows:
                require(rows[name] == item["sha256"], name)
                require(archive.getinfo(name).file_size == item["bytes"], name)
    return {"crc": "PASS", "manifest_sha256": sha(manifest_data), "entries_verified": verified,
            "individual_comparisons_verified": len(RECEIPT["individual"]["cases"])}


def verify_git_snapshot():
    baseline = SOURCE["baseline"]
    commit = baseline["commit"]
    snapshot = json.loads((P00 / baseline["tree_snapshot"]).read_bytes())
    require(not snapshot["truncated"], "Inventaire Git tronqué")
    require(git("rev-parse", commit + "^{tree}").decode().strip() == snapshot["sha"]
            == baseline["tree"], "Arbre BASE")
    actual = {}
    for entry in git("ls-tree", "-r", "-t", "-z", "-l", commit).split(b"\0"):
        if entry:
            metadata, name = entry.decode().split("\t", 1)
            mode, kind, oid, size = metadata.split()
            actual[name] = (mode, kind, oid, None if size == "-" else int(size))
    expected = {row["path"]: (row["mode"], row["type"], row["sha"], row.get("size"))
                for row in snapshot["tree"]}
    require(actual == expected, "Écart dans l’inventaire BASE")
    return sum(row[1] == "blob" for row in actual.values())


def verify_execution_archive():
    baseline = SOURCE["baseline"]
    path = "artifacts/releases/atelier_relations_social_2026-12-14.zip"
    data = tracked_bytes(baseline["commit"], path)
    verification = verify_packaged_zip(data)
    roots = {"audit_individu.py", "audit_social.py", "make_game_delivery.py",
             "pyproject.toml", "verify_delivery.py"}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        rows = checksum_rows(archive.read("atelier_relations/PACKAGE_SHA256SUMS.txt"))
        external = tracked_bytes(baseline["commit"], path.removesuffix(".zip") + ".sha256")
        require(checksum_rows(external) == rows, "Manifeste externe du prototype")
        inputs = [name for name in rows if name in roots or name.split("/", 1)[0]
                  in {"data", "examples", "recipes", "tests", "worldfit"}]
        for name in inputs:
            require(archive.read("atelier_relations/" + name)
                    == tracked_bytes(baseline["commit"], name), name)
    require(len(inputs) == baseline["execution_inputs_matched"], "Nombre d’entrées d’exécution")
    return dict(verification, inputs_equal_to_baseline=len(inputs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof-zip", type=Path)
    args = parser.parse_args()
    historical = LOCK["refs"]["G0"]["commit"]
    for row in LOCK["historical_p00_files"]:
        data = (REPO / row["path"]).read_bytes()
        require(data == tracked_bytes(historical, row["path"]) and sha(data) == row["sha256"],
                row["path"])

    original_status = {}
    evidence_archives = {}
    source_specs = {item["name"]: item for item in SOURCE["local_source_files"]}
    require(len(LOCK["original_sources"]) == len(source_specs), "Inventaire des sources")
    for item in LOCK["original_sources"]:
        name = item["name"]
        expected = source_specs[name]
        original_status[name] = item["status"]
        if item["status"] == "RESTORED":
            data = (REPO / item["path"]).read_bytes()
        elif item["status"] == "KEEP_GIT":
            data = tracked_bytes(item["commit"], item["path"])
        else:
            require(item["status"] == "MISSING", name)
            continue
        require(len(data) == expected["bytes"] and sha(data) == expected["sha256"], name)
        if name == "atelier_relations_2026-12-13.zip":
            evidence_archives[name] = verify_packaged_zip(data)

    p02 = LOCK["supporting_evidence"]["P02_COMPLEMENT"]
    data = tracked_bytes(p02["commit"], p02["path"])
    require(sha(data) == p02["sha256"], p02["path"])
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = zip_files(archive)
        manifest = "archive_manifest_sha256.json"
        raw = archive.read(manifest)
        rows = json.loads(raw)
        evidence_archives["P02_COMPLEMENT"] = {
            "crc": "PASS", "manifest": manifest, "manifest_sha256": sha(raw),
            "entries_verified": verify_members(archive, files, manifest, rows),
        }
    evidence_archives["atelier_relations_social_2026-12-14.zip"] = verify_execution_archive()

    regeneration = LOCK["supporting_evidence"]["REGENERATION_RECEIPT"]
    data = tracked_bytes(regeneration["commit"], regeneration["path"])
    require(sha(data) == RECEIPT["current_regeneration"]["receipt_sha256"],
            regeneration["path"])
    print(json.dumps({
        "git_snapshot_verified_blobs": verify_git_snapshot(),
        "p00_files_equal_to_historical_git": len(LOCK["historical_p00_files"]),
        "original_sources": original_status,
        "crc_and_manifests": evidence_archives,
        "regeneration_receipt_matches_p00": True,
        "p00_proof_archive": verify_p00_zip(args.proof_zip) if args.proof_zip else "NOT_READ",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
