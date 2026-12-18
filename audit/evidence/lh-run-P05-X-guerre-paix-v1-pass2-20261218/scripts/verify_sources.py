"""Contrôle du transfert préparatoire et des blobs sources, sans exécution des entrées."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, identifier):
    if not condition:
        raise ValueError(identifier)


repo, attachments, destination = map(Path, sys.argv[1:])
transfer = "cd8603def8aa5e156550fe8b86e0cd6630435d76"
attached = {p.name: p for p in attachments.glob("*/*guerre-et-paix*")}
manifest_path, = (p for n, p in attached.items() if n.endswith("_input_manifest_v1.json"))
manifest = json.loads(manifest_path.read_bytes())
lock_path = attached[manifest["lock"]]
lock = json.loads(lock_path.read_bytes())
require(digest(lock_path.read_bytes()) == manifest["lock_sha256"], lock_path.name)


def batch(refs):
    process = subprocess.check_output(
        ["git", "-C", str(repo), "cat-file", "--batch"],
        input="".join(ref + "\n" for ref in refs).encode(),
    )
    stream = io.BytesIO(process)
    for ref in refs:
        header = stream.readline().decode().strip().split()
        require(len(header) == 3 and header[1] == "blob", ref)
        data = stream.read(int(header[2]))
        require(stream.read(1) == b"\n", ref)
        yield header[0], data
    require(not stream.read(), "reste inattendu de git cat-file")


manifest_rows = manifest["attachments"]
transferred = {}
matched = {}
attachment_results = []
for item, (oid, data) in zip(
    manifest_rows, batch([f"{transfer}:{m['git_transfer_path']}" for m in manifest_rows]), strict=True
):
    name = item["attachment_name"]
    require(name not in transferred, name)
    require((oid, len(data), digest(data)) == (item.get("git_blob_sha", oid), item["size_bytes"], item["sha256"]), name)
    transferred[name] = data
    if name in attached:
        require(attached[name].read_bytes() == data, name)
        matched[name] = digest(data)
    attachment_results.append({"name": name, "blob": oid, "bytes": len(data), "sha256": digest(data)})
directory = Path(manifest_rows[0]["git_transfer_path"]).parent
for path in (manifest_path, lock_path):
    ((_, data),) = batch([f"{transfer}:{directory / path.name}"])
    require(data == path.read_bytes(), path.name)
    matched[path.name] = digest(data)
require(set(matched) == set(attached), "pièces jointes non rapprochées")

locked = lock["inputs"]
git_rows = [entry for entry in locked if len(entry["revision"]) == 40]
revisions = {row["revision"] for row in git_rows} | set(lock["pins"].values())
for revision in sorted(revisions):
    resolved = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "--verify", f"{revision}^{{commit}}"], text=True
    ).strip()
    require(resolved == revision, revision)
verified = []
for entry, (oid, source) in zip(
    git_rows, batch([f"{row['revision']}:{row['path']}" for row in git_rows]), strict=True
):
    name = entry["path"]
    require((oid, len(source), digest(source)) == (entry["git_blob_sha"], entry["bytes"], entry["sha256"]), name)
    require(b"".join(transferred[part] for part in entry["parts"]) == source, name)
    verified.append({"source": entry["source"], "revision": entry["revision"], "path": name,
                     "git_blob_sha": oid, "bytes": len(source), "sha256": entry["sha256"]})
nongit = []
for entry in locked:
    if entry in git_rows:
        continue
    data = b"".join(transferred[part] for part in entry["parts"])
    require((len(data), digest(data)) == (entry["bytes"], entry["sha256"]), entry["path"])
    nongit.append({"source": entry["source"], "revision": entry["revision"],
                   "path": entry["path"], "sha256": digest(data)})

archive_ref = "a7d5b12b72bb53c68e1a1887867cbc756284ca93"
archive_path = "audit/P04x/archives/Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip"
((archive_oid, archive),) = batch([f"{archive_ref}:{archive_path}"])
require(digest(archive) == lock["archive_checks"]["P04x"]["sha256"], archive_path)
with zipfile.ZipFile(io.BytesIO(archive)) as zf:
    require(zf.testzip() is None, archive_path)
    archive_members = len(zf.namelist())

receipt = {
    "status": "PASS_BYTE_VERIFICATION_IN_PASS_2",
    "transfer_commit": transfer,
    "transport_payloads": len(attachment_results),
    "transport_bytes": sum(row["bytes"] for row in attachment_results),
    "exact_attached_matches": matched,
    "source_git_blobs": len(verified),
    "sources_by_origin": dict(Counter(row["source"] for row in verified)),
    "locked_non_git_snapshots": nongit,
    "confirmed_pins": lock["pins"],
    "archive_P04x": {"commit": archive_ref, "path": archive_path, "blob": archive_oid,
                     "sha256": digest(archive), "members": archive_members, "crc": "PASS"},
    "historical_research_status": manifest["research_status"],
    "historical_research_attestation": False,
    "transport_inventory": attachment_results,
    "source_inventory": verified,
}
with destination.open("x", encoding="utf-8") as file:
    json.dump(receipt, file, ensure_ascii=False, indent=2)
    file.write("\n")
print({k: receipt[k] for k in ("status", "transport_payloads", "transport_bytes", "source_git_blobs")})
