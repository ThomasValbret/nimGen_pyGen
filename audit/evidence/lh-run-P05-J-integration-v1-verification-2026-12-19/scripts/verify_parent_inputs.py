"""Verify the frozen historical inputs and isolate new Git deliveries."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote


REPORT = "LH_P05-J_composition-inter-lots_analysis_pass1_v1_2026-12-18.md"


def verify(repo, deliveries, bundle):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    report = (bundle / REPORT).read_bytes()
    assert report == (bundle / "analysis_pass1.md").read_bytes()
    report_hash = hashlib.sha256(report).hexdigest()
    assert (bundle / "analysis_pass1.sha256").read_text().count(report_hash) == 2

    pattern = r"https://github\.com/ThomasValbret/nimGen_pyGen/(tree|blob)/([0-9a-f]{40})/([^\s)#]+)"
    links = set(re.findall(pattern, report.decode("utf-8")))
    report_refs = []
    for kind, sha, path in sorted(links):
        decoded = unquote(path).rstrip("/")
        object_type = git("cat-file", "-t", f"{sha}:{decoded}").decode().strip()
        assert object_type == kind
        report_refs.append({"commit": sha, "path": decoded, "kind": kind,
                            "object": git("rev-parse", f"{sha}:{decoded}").decode().strip()})

    manifest = json.loads((bundle / "input_manifest.json").read_text())
    for item in manifest["opened_files"]:
        ref = f'{item["commit"]}:{item["path"]}'
        payload = git("show", ref)
        assert len(payload) == item["bytes"] and hashlib.sha256(payload).hexdigest() == item["sha256"], ref
        assert git("rev-parse", ref).decode().strip() == item["git_blob_oid"], ref
    for line in (bundle / "data/input_refs.tsv").read_text().splitlines():
        _, sha, folder, tree = line.split("\t")
        assert git("rev-parse", f"{sha}:{folder}").decode().strip() == tree

    older = json.loads((bundle / "evidence/discover_before.json").read_text())["heads"]
    latest = json.loads(deliveries.read_text())["heads"]
    new = []
    for branch in sorted(set(latest) - set(older)):
        sha = latest[branch]
        paths = git("diff-tree", "--no-commit-id", "--name-only", "-r", sha).decode().splitlines()
        lot = re.search(r"lh-run-(P[0-9]{2}(?:-J)?)-", branch)
        new.append({"branch": branch, "commit": sha,
                    "tip_subject": git("show", "-s", "--format=%s", sha).decode().strip(),
                    "paths_at_tip": paths, "lot": lot[1] if lot else None,
                    "disposition": "P05-J inherited evidence" if lot and lot[1] == "P05-J"
                    else "downstream reference; no execution or replacement of P05 data"})
    updated = [{"branch": branch, "old": older[branch], "new": latest[branch]}
               for branch in sorted(older.keys() & latest.keys()) if latest[branch] != older[branch]]
    return {"report_sha256": report_hash, "report_bytes": len(report), "report_refs": report_refs,
            "report_ref_commits": len({row["commit"] for row in report_refs}),
            "input_files_verified": len(manifest["opened_files"]),
            "pinned_trees_verified": len(manifest["sources"]),
            "remote_heads_before": len(older), "remote_heads_now": len(latest),
            "new_heads": new, "updated_heads": updated, "deleted_heads": sorted(set(older) - set(latest)),
            "main": latest["main"], "main_matches_first_pass": latest["main"] == older["main"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("discover", type=Path)
    args = parser.parse_args()
    bundle = Path(__file__).resolve().parents[1]
    print(json.dumps(verify(args.repo, args.discover, bundle), indent=2, sort_keys=True))
