"""Verify recovered P05-G v1 evidence against the historical ZIP, Git and replay."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
from zipfile import ZipFile


ROOT = "audit/P05/P05-G/v1"
P04X_RECOVERY = "863ec1b56637db68c6e3e6758bcc4c2c2b74df61"
P04_ARCHIVES = "a22de0eb6690e049ff467db19ffaed181b50a38c"


def digest(data):
    return sha256(data).hexdigest()


def jsonlines(data):
    return [json.loads(line) for line in data.splitlines() if line.strip()]


def read_json(path):
    return json.loads(path.read_bytes())


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def assert_equal(observed, expected, label):
    if observed != expected:
        raise ValueError(f"{label}: expected {expected!r}, observed {observed!r}")


def verify(args):
    lot = args.lot
    locked = read_json(lot / "input_lock.json")
    parents = locked["parents"]
    for name, commit in parents.items():
        assert_equal(git(args.repo, "rev-parse", commit + "^{commit}").decode().strip(), commit, name)

    zip_sha256 = digest(args.archive.read_bytes())
    assert_equal(zip_sha256, args.sha256, "P05-G ZIP SHA-256")
    with ZipFile(args.archive) as z:
        assert_equal(z.testzip(), None, "P05-G ZIP CRC")
        zip_paths = z.namelist()
        assert_equal(len(zip_paths), len(set(zip_paths)), "unique archive paths")
        actual_paths = {f"{ROOT}/{p.relative_to(lot)}" for p in lot.rglob("*") if p.is_file()}
        assert_equal(actual_paths, set(zip_paths), "complete recovered directory")
        for path in zip_paths:
            assert_equal(digest(z.read(path)), digest((lot / PurePosixPath(path).relative_to(ROOT)).read_bytes()), path)
    manifest = read_json(lot / "manifest.json")["files"]
    for path, row in manifest.items():
        data = (lot / path).read_bytes()
        assert_equal((len(data), digest(data)), (row["bytes"], row["sha256"]), path)

    provenance = read_json(lot / "analysis_pass1.provenance.json")
    named, = lot.glob("LH_P05-G_*_analysis_pass1_v1_*.md")
    analysis = (lot / "analysis_pass1.md").read_bytes()
    assert_equal(len(analysis), provenance["bytes"], "report length")
    assert_equal(digest(analysis), provenance["sha256"], "report SHA-256")
    assert_equal(digest(named.read_bytes()), provenance["sha256"], "named report")
    assert_equal(provenance["sha256"], locked["report_sha256"], "locked report")
    attachments = {}
    if args.attachments:
        attachments = json.loads(args.attachments.read_text())
        for relative, local_path in attachments.items():
            value = digest(Path(local_path).read_bytes())
            assert_equal(value, digest((lot / relative).read_bytes()), relative)
            attachments[relative] = value

    publication = read_json(lot / "publication_receipt.json")
    historical = publication["commit"]
    for path, blob in publication["exact_local_files"].items():
        assert_equal(git(args.repo, "rev-parse", f"{historical}:{ROOT}/{path}").decode().strip(), blob, path)
        assert_equal(digest(git(args.repo, "show", f"{historical}:{ROOT}/{path}")), digest((lot / path).read_bytes()), path)

    source_manifest = read_json(lot / "source_manifest.json")
    g2checks = source_manifest["local_blob_checks"]
    for row in g2checks:
        spec = f"{parents['G2']}:{row['path']}"
        assert_equal(git(args.repo, "rev-parse", spec).decode().strip(), row["expected_git_blob_sha"], spec)
        assert_equal(digest(git(args.repo, "show", spec)), row["sha256"], spec)
    read_receipt = read_json(lot / "inputs/remote_read_receipt.json")
    remote_blobs = 0
    for name in ("G1R", "P04v1", "P04v2", "P04x"):
        record = read_receipt[name]
        for path, blob in record["blobs"].items():
            spec = f"{record['commit']}:{record['prefix']}{path}"
            assert_equal(git(args.repo, "rev-parse", spec).decode().strip(), blob, spec)
            remote_blobs += 1

    p04x_zip = "audit/P04x/archives/Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip"
    p04x_g2_zip = "audit/P04x/reconstruction_G1R_2026-12-15/sources/inputs/G2_v2_nimGen_pyGen_94fd654.zip"
    archives = {}
    for key, path in (("p04x_archive_sha256", p04x_zip), ("g2_archive_sha256", p04x_g2_zip)):
        data = git(args.repo, "show", f"{P04X_RECOVERY}:{path}")
        assert_equal(digest(data), locked[key], key)
        with ZipFile(io.BytesIO(data)) as z:
            assert_equal(z.testzip(), None, key)
            archives[key] = {"commit": P04X_RECOVERY, "path": path, "sha256": digest(data), "crc_entries": len(z.namelist())}
    p04_delta = git(args.repo, "diff", "--name-status", parents["P04v2"], P04_ARCHIVES, "--", "audit/P04/v2").decode().splitlines()
    if not p04_delta or not all(line.startswith("A\taudit/P04/v2/publication_2026-12-18/") for line in p04_delta):
        raise ValueError("P04 v2 archival complement changed a pinned input")

    g2prefix = f"{parents['G2']}:audit/P02/v2/"
    g2_items = jsonlines(git(args.repo, "show", g2prefix + "candidate_items.jsonl"))
    uids = {r["uid"] for r in g2_items}
    scope = read_json(lot / "scope.json")
    with (lot / "scope_items.csv").open(newline="", encoding="utf-8") as file:
        scope_rows = list(csv.DictReader(file))
    functions = jsonlines((lot / "function_registry.jsonl").read_bytes())
    function_uids = {
        row["uid"] for row in scope_rows
        if row["qualification"] in {"OWNED", "SHARED_PORT", "KEEP", "OPEN"}
    }
    for name, rows, expected in (("scope", scope_rows, uids), ("functions", functions, function_uids)):
        assert_equal(len(rows), len(expected), name)
        assert_equal({row["uid"] for row in rows}, expected, name)
    assert_equal(dict(Counter(row["qualification"] for row in scope_rows)), scope["counts"], "qualifications")
    protected = [row for row in scope_rows if row["protected_D02"] == "True"]
    assert_equal(len(protected), 158, "protected D02")

    mechanisms = jsonlines((lot / "inputs/core_mechanisms.jsonl").read_bytes())
    contracts = {r["uid"]: r for r in jsonlines(git(args.repo, "show", g2prefix + "mechanism_contracts_candidates.jsonl"))}
    roles = read_receipt["remote_structure"]["roles"]
    versions = {
        "G1R": jsonlines(git(args.repo, "show", f"{parents['G1R']}:audit/P03_reconciliation/v1/mechanism_scheduler_matrix.jsonl")),
        "P04v1": jsonlines(git(args.repo, "show", f"{parents['P04']}:audit/P04/boundary_routes.jsonl")),
        "P04v2": json.loads(git(args.repo, "show", f"{parents['P04v2']}:audit/P04/v2/boundary_ports.json"))["mechanisms"],
    }
    by_uid = {name: {r["uid"]: r for r in rows} for name, rows in versions.items()}
    ports = {}
    for row in mechanisms:
        uid = row["uid"]
        assert_equal(row, contracts[uid], f"{row['id']} G2")
        ports[row["id"]] = {role: row[role] for role in roles}
        for name, index in by_uid.items():
            for role in roles:
                assert_equal([p["uid"] for p in index[uid]["ports"][role]], row[role], f"{name} {row['id']} {role}")
    count = sum(len(seq) for roles_by_mechanism in ports.values() for seq in roles_by_mechanism.values())
    assert_equal(count, read_receipt["remote_structure"]["total"], "port occurrences")

    last_replay = read_json(lot / "evidence/replay_receipt.json")["checked"]
    replay_hashes = {}
    for row in last_replay:
        value = digest((args.replay / row["path"]).read_bytes())
        assert_equal(value, row["sha256"], row["path"])
        replay_hashes[row["path"]] = value
    decisions = jsonlines((lot / "decision_register.jsonl").read_bytes())
    for decision in decisions:
        if decision["status"] == "D":
            proof = decision["proof"]
            assert_equal(replay_hashes[proof["path"]], proof["sha256"], decision["id"])
    assert_equal((lot / "g2_delta.jsonl").stat().st_size, 0, "empty historical G2 delta")

    return {
        "instructions_version": "0.0.6",
        "status": "PASS_RECOVERY_INTEGRITY",
        "scientific_status": "PARTIAL",
        "archive": {"sha256": zip_sha256, "members_verified": len(zip_paths), "historical_manifest_entries": len(manifest)},
        "report": {"sha256": digest(analysis), "bytes": len(analysis), "named_copy": named.name, "provenance": provenance},
        "separate_attachments": attachments,
        "historical_publication": {"commit": historical, "blobs_rechecked": len(publication["exact_local_files"])},
        "upstream": {"parents": parents, "g2_blobs_rechecked": len(g2checks), "other_pinned_blobs_rechecked": remote_blobs, "archives": archives, "P04_archive_commit": P04_ARCHIVES, "P04_archive_only_paths": p04_delta},
        "scope": {"items": len(uids), "qualifications": scope["counts"], "protected_D02": len(protected)},
        "composition": {"occurrences": count, "verified_sequences": ports, "runtime_authority": "OPEN"},
        "replay_match_sha256": replay_hashes,
        "decisions_retained": dict(Counter(d["status"] for d in decisions)),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "lot", "archive", "replay"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--attachments", type=Path)
    print(json.dumps(verify(parser.parse_args()), ensure_ascii=False, indent=2))
