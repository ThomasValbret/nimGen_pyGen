"""Contrôle d’intégrité de P05-E v1, sans exécuter les scripts historiques."""

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {"manifest.json", "publication_receipt.json"}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(relative_path):
    path = ROOT / relative_path
    require(path.resolve().is_relative_to(ROOT) and not path.is_symlink(), relative_path)
    return path.read_bytes()


def verify_delivery():
    manifest = json.loads(read("manifest.json"))
    rows = manifest["files"]
    paths = {row["path"] for row in rows}
    actual = {
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*")
        if path.is_file() or path.is_symlink()
    }
    require(len(paths) == len(rows) and paths == actual - EXCLUDED, "Inventaire Git")
    for row in rows:
        data = read(row["path"])
        require(len(data) == row["bytes"] and digest(data) == row["sha256"], row["path"])
    return len(rows)


def verify_original_archive():
    lock = json.loads(read("input_lock.json"))
    index = json.loads(read("recovery/logs/integrity.json"))
    rows = index["archive_members"]
    original = lock["original_zip"]
    relative = original["published_path"]
    expected, filename = read(relative + ".sha256").decode().split()
    require(filename == Path(relative).name and expected == original["sha256"], filename)
    archive_bytes = read(relative)
    require(digest(archive_bytes) == expected and len(archive_bytes) == original["bytes"], relative)
    with ZipFile(ROOT / relative) as archive:
        members = archive.namelist()
        indexed = {row["member"] for row in rows}
        require(len(members) == len(set(members)) == len(indexed) == len(rows), "Noms du ZIP")
        require(indexed == set(members), "Inventaire du ZIP")
        require(archive.testzip() is None, "CRC du ZIP")
        sums = [line.split(maxsplit=1) for line in archive.read("manifest.sha256").decode().splitlines()]
        require(len(sums) == len(indexed) - 1, "Taille du manifeste interne")
        require({name for _, name in sums} == indexed - {"manifest.sha256"}, "Couverture interne")
        for expected_hash, name in sums:
            require(digest(archive.read(name)) == expected_hash, name)
        for row in rows:
            member = archive.read(row["member"])
            require(len(member) == row["bytes"] and digest(member) == row["sha256"], row["member"])
            require(read(row["published_path"]) == member, row["published_path"])
        pass1 = lock["pass1"]
        report = archive.read("analysis_pass1.md")
        require(digest(report) == pass1["sha256"], "Empreinte de la passe 1")
        require(read(pass1["published_path"]) == read(pass1["named_path"]) == report, "Copies de la passe 1")
    return len(rows), len(sums)


if __name__ == "__main__":
    entries = verify_delivery()
    members, checksums = verify_original_archive()
    print(f"{entries} fichiers Git, {members} membres ZIP et {checksums} empreintes internes vérifiés.")
