"""Contrôle d'intégrité des originaux P05-D v1, sans exécuter les fixtures."""
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
from stat import S_IFMT, S_IFREG
from zipfile import ZipFile

LOT = Path(__file__).resolve().parents[3]
ARCHIVE = Path("original/Lost_Humanity_P05-D_v1.zip")
NAMED_REPORT = Path("LH_P05-D_foyers-travail-et-vie-quotidienne_analysis_pass1_v1_2026-12-16.md")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def load(path):
    return json.loads((LOT / path).read_bytes())


def verify_archive(receipt):
    expected = receipt["archive"]
    archive = LOT / ARCHIVE
    archive_bytes = archive.read_bytes()
    require(len(archive_bytes) == expected["bytes"], "Taille du ZIP")
    require(sha256(archive_bytes) == expected["sha256"], "SHA-256 du ZIP")
    with ZipFile(archive) as source:
        entries = source.infolist()
        names = {entry.filename for entry in entries}
        require(len(entries) == len(names) == expected["files"], "Inventaire du ZIP")
        require(source.testzip() is None, "CRC du ZIP")
        for entry in entries:
            path = PurePosixPath(entry.filename)
            require(
                path.as_posix() == entry.filename
                and not path.is_absolute()
                and not any(part in {"..", ".git"} for part in path.parts)
                and "\\" not in entry.filename
                and not entry.is_dir()
                and S_IFMT(entry.external_attr >> 16) in (0, S_IFREG),
                entry.filename,
            )
        files = {entry.filename: source.read(entry) for entry in entries}

    manifest = json.loads(files["manifest.json"])
    require(manifest["self_excluded"] is True, "Périmètre du manifeste")
    inventory = manifest["files"]
    require(set(inventory) == set(files) - {"manifest.json"}, "Couverture du manifeste")
    for name, row in inventory.items():
        data = files[name]
        require(len(data) == row["bytes"] and sha256(data) == row["sha256"], name)
    for name, data in files.items():
        require((LOT / name).read_bytes() == data, f"Copie de {name}")
    return files, len(inventory)


def verify_transfers(files, receipt):
    report_provenance = load("original/provenance.json")
    report = files["analysis_pass1.md"]
    require((LOT / NAMED_REPORT).read_bytes() == report, "Copie nommée de la passe 1")
    require(len(report) == report_provenance["bytes"], "Taille du rapport")
    require(sha256(report) == report_provenance["sha256"], "SHA-256 du rapport")
    require(git_blob(report) == report_provenance["git_blob_sha"], "Blob du rapport")
    parts = sorted((LOT / "original").glob("pass1.gz.part*"))
    chunks = [part.read_bytes() for part in parts]
    require(list(map(git_blob, chunks)) == report_provenance["gzip_fragments"], "Fragments passe 1")
    require(gzip.decompress(b"".join(chunks)) == report, "Rapport restauré")

    core_provenance = load("transfer/core_provenance.json")
    require(core_provenance["source_archive_sha256"] == receipt["archive"]["sha256"], "Archive du noyau transféré")
    blobs = core_provenance["expected_git_blobs"]
    core_parts = sorted((LOT / "transfer").glob("core.gz.part*"))
    core = json.loads(gzip.decompress(b"".join(part.read_bytes() for part in core_parts)))
    require(core["blobs"] == blobs and core["files"].keys() == blobs.keys(), "Inventaire du noyau transféré")
    for name, content in core["files"].items():
        require(content.encode("utf-8") == files[name] and git_blob(files[name]) == blobs[name], name)
    return report_provenance["sha256"], len(blobs)


def main():
    receipt = load("publication_receipt.json")
    files, manifest_count = verify_archive(receipt)
    report_sha256, core_count = verify_transfers(files, receipt)
    campaign_sha256 = sha256(files["raw/campaign.json"])
    require(campaign_sha256 == json.loads(files["raw/receipt.json"])["raw_sha256"], "SHA-256 de la campagne historique")
    require(files["g2_delta.jsonl"] == b"", "Delta G2 historique")
    print(json.dumps({
        "status": "PASS",
        "archive_sha256": receipt["archive"]["sha256"],
        "archive_members_crc_and_file_bytes_verified": len(files),
        "original_manifest_entries_verified": manifest_count,
        "transfer_core_members_verified": core_count,
        "analysis_pass1_sha256": report_sha256,
        "historical_campaign_sha256": campaign_sha256,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
