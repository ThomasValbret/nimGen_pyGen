#!/usr/bin/env python3
"""Verify the P02 recovery and optionally restore the exact historical complement."""

import argparse
import base64
import hashlib
import io
import json
import subprocess
import zipfile
import zlib
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[6]
DELIVERY = Path(__file__).resolve().parents[1]
P02 = "94fd654febe73f0c54c094fbd17e37aec80f8662"
P00 = "29e4256a43a9b78732efafb7d8b8f53d6d5627bd"
P01 = "0588e041a21edd2d6e39085c030ea6800ec1dd18"
P03R = "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa"
P04X = "0a90a12ec2083bba9d99c5d3d6756f91e465c884"
P04X_PREFIX = "audit/P04x/reconstruction_G1R_2026-12-15/"
G1R_PREFIX = "audit/P03_reconciliation/v1/"
V2 = "audit/P02/v2/"
SNAPSHOT = "G2_v2_nimGen_pyGen_94fd654.zip"
COMPLEMENT = "Lost_Humanity_P02_complement_historique_2026-12-15.zip"
ARCHIVE_HASHES = {
    SNAPSHOT: "89a923a97fb6a51ef62c071b4a46555bb935918a4ad85628f069825953941f91",
    COMPLEMENT: "170321cf0e9fffeda22ad3184d883de3aaad1405e69fc7cb7584709eae668a33",
}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def git_file(commit, path):
    return git("cat-file", "blob", f"{commit}:{path}")


def git_tree(commit, prefix=""):
    entries = git("ls-tree", "-r", "-z", commit, "--", prefix or ".")
    files = {}
    for entry in entries.decode().split("\0")[:-1]:
        info, path = entry.split("\t", 1)
        _, kind, oid = info.split()
        require(kind == "blob", f"Objet inattendu dans {commit}:{path}")
        files[path] = oid
    require(files, f"Arbre vide dans {commit}:{prefix}")
    return files


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprints(data):
    git_header = f"blob {len(data)}\0".encode()
    return {
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob_sha": hashlib.sha1(git_header + data).hexdigest(),
    }


def file_rows(commit, prefix):
    tree = git_tree(commit, prefix)
    rows = []
    for path, oid in sorted(tree.items()):
        row = fingerprints(git_file(commit, path))
        require(row["git_blob_sha"] == oid, path)
        rows.append({"path": path, **row})
    return rows


def open_archive(name):
    path = P04X_PREFIX + "sources/inputs/" + name
    data = git_file(P04X, path)
    row = fingerprints(data)
    require(row["sha256"] == ARCHIVE_HASHES[name], name)
    manifest = json.loads(git_file(P04X, P04X_PREFIX + "run_manifest.json"))
    expected = manifest["files"]["sources/inputs/" + name]
    require(all(row[key] == expected[key] for key in ("bytes", "sha256")), name)
    return data, {"filename": name, "source_commit": P04X, "source_path": path, **row}


def zip_members(archive):
    require(archive.testzip() is None, "Erreur de CRC")
    all_names = [info.filename for info in archive.infolist()]
    require(len(all_names) == len(set(all_names)), "Membres ZIP en double")
    members = [info for info in archive.infolist() if not info.is_dir()]
    for info in members:
        path = PurePosixPath(info.filename)
        require(
            not path.is_absolute()
            and path.as_posix() == info.filename
            and ".." not in path.parts
            and (info.external_attr >> 16 & 0o170000) != 0o120000,
            info.filename,
        )
    return {info.filename: info for info in members}


def verify_snapshot():
    data, receipt = open_archive(SNAPSHOT)
    tree = git_tree(P02)
    manifest_digests = {}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = zip_members(archive)
        prefix = f"nimGen_pyGen-{P02}/"
        require(archive.comment.decode() == P02, SNAPSHOT)
        require({prefix + path for path in tree} == set(members), "Arbre du ZIP G2")
        for path, oid in tree.items():
            contents = archive.read(members[prefix + path])
            row = fingerprints(contents)
            require(row["git_blob_sha"] == oid, path)
            if path.startswith(V2) and "manifest.json" in path:
                manifest_digests[path] = row["sha256"]
        return {
            **receipt,
            "crc": "PASS",
            "zip_entries": len(archive.infolist()),
            "git_files_matched": len(tree),
            "snapshot_commit": P02,
            "snapshot_tree": git("rev-parse", P02 + "^{tree}").decode().strip(),
            "manifests_in_snapshot": manifest_digests,
        }


def preserve(path, contents, restore):
    require(not path.is_symlink() and path.resolve().is_relative_to(DELIVERY), str(path))
    if not path.exists() and restore:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as file:
            file.write(contents)
    require(path.is_file() and path.read_bytes() == contents, str(path))


def verify_complement(restore):
    data, receipt = open_archive(COMPLEMENT)
    files = {}
    archive_path = DELIVERY / "archives" / COMPLEMENT
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = zip_members(archive)
        manifest_name = "archive_manifest_sha256.json"
        manifest_data = archive.read(manifest_name)
        manifest = json.loads(manifest_data)
        require(set(members) == set(manifest) | {manifest_name}, "Manifeste du complément")
        for name, info in members.items():
            contents = archive.read(info)
            row = fingerprints(contents)
            if name != manifest_name:
                require(row["sha256"] == manifest[name], name)
            files[name] = {**row, "crc32": f"{info.CRC:08x}"}
        source = json.loads(archive.read("historical_outputs/source_manifest.json"))
        for name, digest in source["notion_files_sha256"].items():
            require(files["sources/" + name]["sha256"] == digest, name)
        for name, expected in source["git_blobs"].items():
            row = fingerprints(git_file(source["parent"], "data/catalogue/" + name))
            require(row["git_blob_sha"] == expected["git_blob_sha1"], name)
            require(row["sha256"] == expected["sha256"], name)
        nested_bytes = archive.read("sources/atelier_relations_2026-12-13.zip")
        with zipfile.ZipFile(io.BytesIO(nested_bytes)) as nested:
            nested_files = len(zip_members(nested))
        for name, info in members.items():
            preserve(DELIVERY / "original" / name, archive.read(info), restore)
    preserve(archive_path, data, restore)
    return {
        **receipt,
        "crc": "PASS",
        "nested_zip_crc": "PASS",
        "nested_zip_files": nested_files,
        "local_archive": str(archive_path.relative_to(DELIVERY)),
        "published_member_directory": "original/",
        "manifest_matches": len(manifest),
        "notion_files_matched": len(source["notion_files_sha256"]),
        "git_source_files_matched": len(source["git_blobs"]),
        "members": files,
    }


def verify_g2_manifests():
    checks = {}
    for name, commit_key in (
        ("source_manifest.json", "source_commit"),
        ("review_manifest.json", "input_commit"),
    ):
        manifest = json.loads(git_file(P02, V2 + name))
        commit = manifest[commit_key]
        for relative_path, expected in manifest["inputs"].items():
            path = "audit/P02/" + relative_path
            data = git_file(commit, path)
            require(fingerprints(data)["git_blob_sha"] == expected["git_blob_sha"], path)
            require(len(data.decode().encode("utf-16-le")) // 2 == expected["length_utf16"], path)
        for output in manifest["output_files"]:
            git_file(P02, V2 + output)
        checks[name] = {
            "input_commit": commit,
            "inputs_verified": len(manifest["inputs"]),
            "outputs_available": len(manifest["output_files"]),
        }
    packed = b"".join(
        git_file(P02, path).strip() for path in sorted(git_tree(P02, V2 + "source_transfer/"))
    )
    raw = zlib.decompress(base64.b64decode(packed, validate=True))
    fields = json.loads(git_file(P02, V2 + "historical_schema_fields.json"))
    require(fingerprints(raw)["sha256"] == fields["serialized_rows_sha256"], "source_transfer")
    require(
        json.loads(raw) == [[row[key] for key in fields["fields"]] for row in fields["rows"]],
        "historical_schema_fields.json",
    )
    checks["source_transfer"] = {"rows_verified": len(fields["rows"]), **fingerprints(raw)}
    original = git_file(P02, "data/catalogue/registre_individu_arbitre.json")
    protected = git_file(P02, "audit/P02/protected_individual_baseline.jsonl")
    protected_rows = [json.loads(line)["baseline"] for line in protected.splitlines()]
    prior = json.loads(git_file(P02, V2 + "publication_verification.json"))
    claimed = prior["verification"]["protected_individual"]
    require(
        fingerprints(original)["git_blob_sha"] == claimed["original_blob"]
        and fingerprints(protected)["git_blob_sha"] == claimed["protected_blob"]
        and len(protected_rows) == claimed["protected"]
        and protected_rows == json.loads(original)["individual_items"],
        "Blobs des fiches protégées",
    )
    checks["protected_individual"] = {
        "git_blobs_verified": 2,
        "records_matched_field_by_field": len(protected_rows),
    }
    return checks


def verify_g1r(rows):
    by_path = {row["path"].removeprefix(G1R_PREFIX): row for row in rows}

    def check(row):
        require(
            all(by_path[row["path"]][key] == row[key] for key in ("bytes", "git_blob_sha", "sha256")),
            row["path"],
        )

    index = json.loads(git_file(P03R, G1R_PREFIX + "manifest.json"))
    parts = []
    for part in index["manifest_parts"]:
        check(part)
        parts.extend(json.loads(git_file(P03R, G1R_PREFIX + part["path"]))["files"])
    require(parts == index["files"] and len(parts) == index["payloads"], "Index G1R")
    for item in parts:
        check(item)
    keep = json.loads(git_file(P03R, G1R_PREFIX + "G1R/KEEP.json"))
    for row in keep["source_files"]:
        require(
            fingerprints(git_file(row["commit"], row["path"]))["git_blob_sha"] == row["git_blob_sha"],
            row["path"],
        )
    return {
        "manifest_parts": len(index["manifest_parts"]),
        "payloads": len(parts),
        "keep_source_files": len(keep["source_files"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--restore", action="store_true", help="Restore missing originals only")
    args = parser.parse_args()
    refs = {
        "P00": (P00, "audit/P00/"),
        "P01": (P01, "audit/P01/"),
        "P03-R": (P03R, G1R_PREFIX),
        "P02_v2": (P02, V2),
    }
    inputs = {
        key: {"commit": commit, "path": prefix, "files": file_rows(commit, prefix)}
        for key, (commit, prefix) in refs.items()
    }
    p01 = json.loads(git_file(P01, "audit/P01/source_manifest.json"))
    for item in p01["p00_artifacts"]:
        require(
            fingerprints(git_file(P00, item["path"]))["git_blob_sha"] == item["git_blob_sha1"],
            item["path"],
        )
    result = {
        "instructions_version": "0.0.6",
        "inputs": inputs,
        "archives": [verify_snapshot(), verify_complement(args.restore)],
        "checks": {
            "P01_references_to_P00": len(p01["p00_artifacts"]),
            "G1R": verify_g1r(inputs["P03-R"]["files"]),
            "G2": verify_g2_manifests(),
        },
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
