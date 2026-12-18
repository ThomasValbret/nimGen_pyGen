"""Reconcile user-supplied bytes and selected upstream artifacts by immutable Git object."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import zipfile


PINS = {
    "BASE": "9307df90f0258ccb39aae0e8c9f38f76b7b0dd29",
    "G2": "94fd654febe73f0c54c094fbd17e37aec80f8662",
    "G2_recovery": "5a8e38a785671aabd915be4a15ca24a38d850f3c",
    "G1R": "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "P04v1": "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "P04v2": "9fb1c032d4410293086d6b88a503efb9ea2cad97",
    "P04_archives": "a22de0eb6690e049ff467db19ffaed181b50a38c",
    "P04x_receipt": "d3c89f733f34b146bc9c8cc07e311892833206f0",
    "P04x_validation": "432b6629727075314d3c171910e23dd19ebcdd40",
    "P04x_provenance": "0a90a12ec2083bba9d99c5d3d6756f91e465c884",
    "P05D": "08c25f94904aa917fff7cb84f9eb9cfd420159fb",
    "P05D_recovery": "581bd2ed2cb22ae321a51f27fda6fc123234a65b",
    "P05E": "01f0bf3d47806aa5b16a3dccc0cd31b43c23d60d",
    "P05F_production": "8ad791e28dfc2532237c088ec631b90ae9491958",
    "P05F_extension": "73ccb5fc7dcf0bcd81e74f23236ea7777592c187",
    "P05F_export": "12e94f4b0f5c1b61b9776127833e5fa8cf472388",
    "launcher": "5da4f35eb87cd9b96a2a8b29f97def93e92b687c",
    "orchestrator_requested": "ba70ba3ffc697fbdaaebcec69f54d598b99a8665",
    "orchestrator_used": "7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab",
}

P04_ARCHIVES = "audit/P04/v2/publication_2026-12-18/archives/"
P04X = "audit/P04x/"
P05D = "audit/P05/P05-D/v1/"
P05E = "audit/P05/P05-E/v1/"
P05F_EXPORT = "audit/evidence/lh-run-P05-F-v1-2026-12-18-export19/"

ARCHIVES = {
    "G2": ("P04x_validation", P04X + "reconstruction_G1R_2026-12-15/sources/inputs/G2_v2_nimGen_pyGen_94fd654.zip"),
    "P04inputs": ("P04_archives", P04_ARCHIVES + "LH_P04_inputs_2026-12-16.zip"),
    "P04local": ("P04_archives", P04_ARCHIVES + "LH_P04_pass2_2026-12-16.zip"),
    "P04x": ("P04x_validation", P04X + "archives/Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip"),
    "D": ("P05D_recovery", P05D + "original/Lost_Humanity_P05-D_v1.zip"),
}

PATHS = {
    "BASE": ("worldfit/", "data/catalogue/", "data/game/", "data/SOURCES.md",
             "data/evidence_bindings.json", "recipes/empirical/", "tests/", "results/",
             "pyproject.toml", "docs/causalite_sociale.md"),
    "G2": ("audit/P02/v2/",),
    "G2_recovery": ("audit/P02/v2/recovery/2026-12-18/gate_receipt.json",
                    "audit/P02/v2/recovery/2026-12-18/publication_receipt.json"),
    "G1R": ("audit/P03_reconciliation/v1/",),
    "P04v1": tuple("audit/P04/" + name for name in (
        "representation_profiles.json", "representation_routes.jsonl", "historical_family_routes.jsonl",
        "boundary_routes.jsonl", "routing_receipt.json", "reported_results_receipt.json")),
    "P04v2": ("audit/P04/v2/",),
    "P04_archives": ("audit/P04/v2/publication_2026-12-18/", "audit/P04/v2/completion_2026-12-17/"),
    "P04x_receipt": (P04X + "README.md", P04X + "delivery_receipt.json"),
    "P04x_validation": (P04X + "validation_2026-12-18/",),
    "P04x_provenance": (P04X + "provenance_2026-12-18/",),
    "P05D": (P05D + "gate_receipt.json", P05D + "handoff.json"),
    "P05D_recovery": (P05D + "dependencies_and_handoffs.json", P05D + "recovery/2026-12-18/"),
    "P05E": tuple(P05E + name for name in ("gate_receipt.json", "dependencies_and_handoffs.json",
                                          "evidence/local_payload_sha256.json")),
    "P05F_production": ("audit/P05/P05-F/v1/dependencies_and_handoffs.json",),
    "P05F_extension": ("audit/P05/P05-F/v1/extension_2026-12-18/handoff.json",),
    "P05F_export": (P05F_EXPORT + "dependencies_and_handoffs.json",
                    P05F_EXPORT + "completion_2026-12-18/gate_receipt.json"),
    "launcher": ("audit/launcher/v2/README.md", "audit/launcher/v2/programme.md",
                 "audit/launcher/v2/launch_catalog.json"),
    "orchestrator_requested": ("audit/orchestrator/",),
    "orchestrator_used": ("audit/orchestrator/",),
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def record_git(repo, sha, path):
    key = f"{sha}:{path}"
    return {"commit": sha, "path": path, "git_blob": git(repo, "rev-parse", key).decode().strip(),
            "sha256": digest(git(repo, "show", key))}


def verified_attachments(root, index):
    m = read(Path(index["manifestInput"]["path"]))
    expected = {row["attachment_name"]: row for row in m["attachments"]}
    received = set()
    rows = []
    for key, attachment in index.items():
        path = Path(attachment["path"])
        name = re.sub(r" \(\d+\)(?=\.[^.]+$)", "", path.name)
        raw = path.read_bytes()
        sha = digest(raw)
        entry = expected.get(name)
        if entry and (sha != entry["sha256"] or len(raw) != entry["size_bytes"]):
            raise ValueError(f"mismatch: {path.name}")
        if sha in received:
            copy_status = "BYTE_IDENTICAL_DUPLICATE"
        elif entry:
            copy_status = "MATCH_PREPARATION_MANIFEST"
        elif key == "manifestInput":
            copy_status = "SUPPLIED_MANIFEST_EXTERNAL_HASH"
        else:
            raise ValueError(f"unexpected attachment {path.name}")
        received.add(sha)
        relative = name if key.startswith("analysis") else f"evidence/inputs/{name}"
        destination = root / relative
        if destination.exists():
            if destination.read_bytes() != raw:
                raise ValueError(f"existing destination differs: {relative}")
        else:
            shutil.copyfile(path, destination)
        rows.append({"kind": key, "received_name": path.name, "file": relative, "sha256": sha,
                     "bytes": len(raw), "comparison": copy_status})
    missing = [{"name": name, "manifest_sha256": item["sha256"],
                "status": "NO_EXACT_TRANSFER_WRAPPER"}
               for name, item in expected.items() if not any(row["sha256"] == item["sha256"] for row in rows)]
    return m, rows, missing


def verify_archives(repo, manifest):
    results = {}
    for family, (source, path) in ARCHIVES.items():
        sha = PINS[source]
        raw = git(repo, "show", f"{sha}:{path}")
        historical = manifest["archives"][family]
        if digest(raw) != historical["sha256"]:
            raise ValueError(f"archive hash mismatch: {path}")
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            if archive.testzip() is not None or len(archive.namelist()) != historical["entries"]:
                raise ValueError(f"archive CRC or inventory mismatch: {path}")
            members = [x for x in manifest["member_sources"] if x.get("archive") == historical["file"]]
            for member in members:
                if digest(archive.read(member["member"])) != member["sha256"]:
                    raise ValueError(f"archive member mismatch: {member['member']}")
        results[family] = record_git(repo, sha, path) | {
            "entries": historical["entries"], "selected_members_match": len(members), "crc": "PASS"
        }
    results["E"] = {"status": "ARCHIVE_NOT_RETRIEVED",
                    "claimed_sha256": manifest["archives"]["E"]["sha256"],
                    "scoped_material": "exact supplied P05-D/E annex and immutable P05-E handoff"}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--attachment-index", required=True, type=Path)
    parser.add_argument("--discovery", required=True, type=Path)
    args = parser.parse_args()
    root, repo = args.root, args.repo
    manifest, received, missing = verified_attachments(root, read(args.attachment_index))
    archive_checks = verify_archives(repo, manifest)
    comparison = {}
    for filename, declared in manifest["G2_git_blob_checks"].items():
        checked = record_git(repo, PINS["G2"], "audit/P02/v2/" + filename)
        if checked["git_blob"] != declared["git_expected"] or checked["sha256"] != declared["sha256"]:
            raise ValueError(f"G2 mismatch: {filename}")
        comparison[filename] = checked
    upstream = {}
    for key, patterns in PATHS.items():
        sha = PINS[key]
        entries = [line.decode().split("\t", 1) for line in
                   git(repo, "ls-tree", "-rz", sha, "--", *patterns).split(b"\0") if line]
        for pattern in patterns:
            if not any(path == pattern or pattern.endswith("/") and path.startswith(pattern)
                       for _, path in entries):
                raise ValueError(f"{key} missing {pattern}")
        upstream[key] = {"commit": sha, "files": [
            {"path": path, "git_blob": meta.split()[2]} for meta, path in entries
        ]}
    p04_source = record_git(repo, PINS["P04v2"], "audit/P04/v2/analysis_pass1.md")
    p04_attachment, = [x for x in received if x["kind"] == "p04"]
    if p04_source["sha256"] != p04_attachment["sha256"]:
        raise ValueError("P04 source differs")
    g2 = read(root / "evidence/inputs/LH_P05-H_G2_items_ports_v2.json")
    full_rows = [json.loads(line) for line in git(repo, "show",
                 f"{PINS['G2']}:audit/P02/v2/candidate_items.jsonl").splitlines()]
    full_registry = {row["uid"]: row for row in full_rows}
    for row in g2["source_records"]:
        if full_registry.get(row["uid"]) != row:
            raise ValueError(f"G2 selected record differs: {row['uid']}")
    discovery = read(args.discovery)
    differences = {}
    for a, b, path in (
        ("G2", "G2_recovery", "audit/P02/v2/"),
        ("P04v2", "P04_archives", "audit/P04/v2/"),
        ("P04x_receipt", "P04x_validation", "audit/P04x/"),
        ("P05D", "P05D_recovery", P05D),
        ("orchestrator_requested", "orchestrator_used", "audit/orchestrator/"),
    ):
        differences[f"{a}/{b}"] = git(repo, "diff", "--name-status", PINS[a], PINS[b],
                                      "--", path).decode().splitlines()
    report, = [x for x in received if x["kind"] == "analysis3"]
    if digest((root / "analysis_pass1.md").read_bytes()) != report["sha256"]:
        raise ValueError("report compat copy mismatch")
    save(root / "analysis_pass1_provenance.json", {
        "subject": "Environnement, géographie, énergie, transport et infrastructures",
        "lot": "P05-H", "version": "v1", "report_date": "2026-12-17",
        "producer": "Recherche approfondie P05-H selon le manifeste de transfert et la remise utilisateur",
        "source": "Texte collé.txt (import utilisateur documenté); deux pièces jointes concordantes",
        "sha256": report["sha256"], "bytes": report["bytes"],
        "received_names": [x["received_name"] for x in received if x["kind"].startswith("analysis")],
        "copies": ["analysis_pass1.md", report["file"]],
        "import_report": "INCOMPATIBLE_FIRST_LINE; COPIED_BYTE_FOR_BYTE",
        "native_export_independently_authenticated": False,
    })
    save(root / "source_manifest.json", {
        "repository": "ThomasValbret/nimGen_pyGen", "instructions_version": "0.0.6",
        "git_sources": upstream, "exact_archives": archive_checks, "g2_blob_comparison": comparison,
        "g2_exact_scoped_records": len(g2["source_records"]), "p04_exact_original": p04_source,
        "received": received, "expected_wrappers_absent": missing,
        "scope": "Contrôle des éléments réellement consommés; les reçus de passe 1 restent historiques",
        "references": {
            "programme": "https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3",
            "guide": "https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1",
            "calibration": "https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020",
            "weather": "https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily",
        },
    })
    save(root / "evidence/upstream/discovery_review.json", {
        "discovery_sources": {k: v for k, v in discovery["sources"].items()
                              if k in {"BASE", "G2", "G1R", "P04", "P04v2", "P04x", "D", "E"}},
        "inspected_diffs": differences, "P05H_remote": "ABSENT_FROM_PRE_EXECUTION_HEADS",
    })
    files = [root / row["file"] for row in received] + [
        root / filename for filename in ("analysis_pass1.md", "fixtures/campaign.json",
                                          "data/daily_summaries.csv", "data/NOAA_GHCND_readme.txt",
                                          "data/NOAA_stations.txt")]
    save(root / "input_lock.json", {
        "job": "P05-H", "instructions_version": "0.0.6", "git_pins": PINS,
        "locked_files": [{"path": str(path.relative_to(root)), "sha256": digest(path.read_bytes())}
                         for path in sorted(set(files))],
        "execution_recipes": {p.name: digest(p.read_bytes()) for p in sorted((root / "recipes").glob("*.json"))},
        "source_manifest_sha256": digest((root / "source_manifest.json").read_bytes()),
    })


if __name__ == "__main__":
    main()
