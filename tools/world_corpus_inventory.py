"""Inventory every distinct tracked file version reachable from locally fetched heads.

Read-only Git operations. No checkout, fetch, normalization of concepts or copying
of source contents. This is a provenance index, NOT another semantic catalogue.
It does not claim that all remote refs or Notion pages have been discovered.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any


def git(repo: Path, *args: str) -> bytes:
    run = subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if run.returncode:
        raise ValueError(run.stderr.decode("utf-8", errors="replace").strip())
    return run.stdout


def inventory(repo: Path, *, history: bool = True) -> dict[str, Any]:
    repo = repo.resolve()
    shallow = git(repo, "rev-parse", "--is-shallow-repository").strip() == b"true"
    if shallow and history:
        raise ValueError("shallow repository: fetch full history or explicitly request --tips-only")
    lines = git(repo, "for-each-ref", "--format=%(refname)%00%(objectname)",
                "refs/heads", "refs/remotes").decode("utf-8").splitlines()
    refs = dict(line.split("\x00", 1) for line in lines
                if not line.split("\x00", 1)[0].endswith("/HEAD"))
    tips = sorted(set(refs.values()))
    if not tips:
        raise ValueError("no local or fetched remote branch heads found")
    commits: dict[str, dict[str, Any]] = {}
    if history:
        records = git(repo, "log", "--format=%H%x00%T%x00%P", *tips, "--").decode().splitlines()
    else:
        records = [git(repo, "show", "-s", "--format=%H%x00%T%x00%P", tip).decode().strip()
                   for tip in tips]
    for record in records:
        commit, tree, parents = record.split("\x00")
        commits[commit] = {"tree": tree, "parents": parents.split()}
    trees = sorted({entry["tree"] for entry in commits.values()})
    sources: dict[tuple[str, str], dict[str, Any]] = {}
    submodules: list[dict[str, str]] = []
    for tree in trees:
        entries = git(repo, "ls-tree", "-r", "-z", "-l", tree).split(b"\x00")
        for entry in filter(None, entries):
            meta, path_bytes = entry.split(b"\t", 1)
            mode, kind, oid, size = meta.decode().split()
            path = path_bytes.decode("utf-8", errors="surrogateescape")
            if kind == "commit":
                submodules.append({"tree": tree, "path": path, "commit": oid})
                continue
            key = path, oid
            if key not in sources:
                identity = hashlib.sha256(path_bytes + b"\x00" + oid.encode()).hexdigest()
                sources[key] = {"source_id": identity, "path": path, "blob_sha": oid,
                                "size": int(size), "modes": [], "trees": [],
                                "semantic_review": "NOT_REVIEWED"}
            row = sources[key]
            if mode not in row["modes"]:
                row["modes"].append(mode)
            row["trees"].append(tree)
    return {
        "format": "LH.corpus.git-inventory.v1", "refs": refs,
        "commits": dict(sorted(commits.items())),
        "sources": [sources[key] for key in sorted(sources)],
        "submodules_not_traversed": submodules,
        "coverage": {
            "scope": "locally available refs/heads and refs/remotes; tags and unreachable objects excluded",
            "history": "REACHABLE_FROM_FROZEN_HEADS" if history else "TIPS_ONLY",
            "shallow_repository": shallow, "reference_count": len(refs),
            "distinct_tips": len(tips), "commit_count": len(commits),
            "tree_count": len(trees), "distinct_file_versions": len(sources),
            "remote_completeness": "NOT_VERIFIED", "notion_coverage": "NOT_INCLUDED",
            "content_review": "NOT_PERFORMED", "lfs_payloads": "NOT_FETCHED",
            "warning": "A source index is not evidence that a mechanism exists or is integrated."
        }
    }


def write_inventory(result: dict[str, Any], out: Path) -> None:
    # A new directory prevents accidental replacement of earlier evidence.
    out.mkdir(parents=True, exist_ok=False)
    for name in ("coverage", "refs", "commits"):
        (out / (name + ".json")).write_text(json.dumps(result[name], indent=2, sort_keys=True)
                                           + "\n", encoding="utf-8")
    with (out / "sources.jsonl").open("w", encoding="utf-8") as handle:
        for row in result["sources"]:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    (out / "submodules.json").write_text(json.dumps(result["submodules_not_traversed"], indent=2)
                                         + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--tips-only", action="store_true", help="Explicitly omit superseded file versions")
    args = parser.parse_args(argv)
    try:
        result = inventory(args.repo, history=not args.tips_only)
        write_inventory(result, args.out)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Inventaire : {error}\n")
    print(json.dumps(result["coverage"], sort_keys=True))


if __name__ == "__main__":
    main()
