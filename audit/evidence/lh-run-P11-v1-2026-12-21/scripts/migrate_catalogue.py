#!/usr/bin/env python3
"""Produce a versioned identity migration plan without mutating any live state."""
import argparse
from pathlib import Path

from common import GitInputs, indexed, read_json, read_jsonl, require, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(not args.out.exists(), f"Destination existe {args.out}")
    lock = read_json(args.package / "input_lock.json")
    pin, root = lock["pins"]["g2"]
    git = GitInputs(args.repo)
    old = indexed(git.jsonl(pin, root + "candidate_items.jsonl"), "uid")
    protected = indexed(git.jsonl(pin, "audit/P02/protected_individual_baseline.jsonl"), "uid")
    current = indexed(read_jsonl(args.package / "catalogue_selected.version.jsonl"), "uid")
    archive = indexed(read_jsonl(args.package / "protected_individual_baseline.jsonl"), "uid")
    require(set(old) == set(current) and protected == archive, "Identités ou fiches protégées incompatibles")
    require(not read_jsonl(args.package / "aliases.jsonl"), "Alias réclamant une migration dédiée")
    rows = []
    for uid, previous in old.items():
        incoming = current[uid]
        require(previous["source_id"] == incoming["source_identity"], f"Identité de source changée {uid}")
        if uid in protected:
            require(protected[uid]["baseline"]["selected_authority"] == incoming["scope"]["authority"], f"Autorité changée {uid}")
        rows.append({"uid": uid, "from": {"version": "G2.v2", "statut": previous["status"]},
                     "to": {"version": "P11.v1", "selection": incoming["selection"]["code"]},
                     "operation": "KEEP_IDENTITY_UPGRADE_DOCUMENTARY_VIEW"})
    write_json(args.out, {"schema": "LH.P11.documentary_migration.v1", "from_git": pin,
                          "to_version": "P11.v1", "rows": rows,
                          "deltas": read_jsonl(args.package / "deltas.jsonl"),
                          "rollback": "Repointer le consommateur documentaire sur son SHA et sa configuration antérieure.",
                          "world_state_migration": "SEPARATE_OWNER_PLAN_REQUIRED"})
    print(f"{len(rows)} UID préservés dans le plan de migration documentaire")


if __name__ == "__main__":
    main()
