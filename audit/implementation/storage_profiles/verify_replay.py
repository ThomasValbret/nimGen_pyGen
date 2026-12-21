"""Contrôle des résultats déterministes de deux exécutions indépendantes."""
import argparse
import hashlib
import json
from pathlib import Path


def deterministic(report):
    runs = []
    for row in report["runs"]:
        commands = [{k: v for k, v in command.items() if k not in {"sqlite_commit_ns", "local_ack_ns"}}
                    for command in row["commands"]]
        checkpoints = {key: row[key]["checkpoints"] for key in ("layout", "compacted_layout")}
        runs.append({key: row[key] for key in ("profile", "workload", "pair", "state")}
                    | {"commands": commands, **checkpoints})
    cuts = [{k: v for k, v in row.items() if k not in {"image", "cold_samples"}} for row in report["cuts"]]
    return {"runs": runs, "cuts": cuts, "negative_controls": report["negative_controls"],
            "pairs_per_workload": report["pairs_per_workload"], "profiles": report["profiles"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("published", type=Path)
    parser.add_argument("replay", type=Path)
    args = parser.parse_args()
    published, replay = (deterministic(json.loads(path.read_bytes())) for path in (args.published, args.replay))
    if published != replay:
        sections = [key for key, value in published.items() if value != replay[key]]
        raise SystemExit("Divergence des résultats de rejeu: " + ", ".join(sections))
    digest = hashlib.sha256(json.dumps(replay, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    print(json.dumps({"runs": len(replay["runs"]), "cuts": len(replay["cuts"]),
                      "negative_controls": sum(map(len, replay["negative_controls"].values())),
                      "semantic_sha256": digest, "status": "MATCH"}, sort_keys=True))


if __name__ == "__main__":
    main()
