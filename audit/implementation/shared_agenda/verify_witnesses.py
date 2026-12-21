"""Compare the reproducible witnesses while validating either winner of the SQLite race."""

from collections import Counter
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent


def read_trace(path):
    stable, races = [], []
    for line in path.read_bytes().splitlines(keepends=True):
        row = json.loads(line)
        if row["status"] == "race":
            races.append(row)
        else:
            stable.append(line)
    if len(races) != 1:
        raise ValueError(f"{path}: expected one actual race")
    return stable, races[0]


def race_invariants(row):
    before, after = row["before"], row["after"]
    attempts = dict(row["outcomes"])
    booked = after["bookings"]
    if not (set(attempts) == {"committed", "stale_version"} and len(row["outcomes"]) == 2
            and before["bookings"] == {} and len(booked) == 1
            and before["accounts"] == after["accounts"]
            and after["version"] == before["version"] + 1 and after["head"][0] == before["head"][0] + 1):
        raise ValueError("the race must record exactly one commit and conserve the accounts")
    receipt, loser = attempts["committed"], attempts["stale_version"]
    occurrence = receipt["occurrence_uid"]
    if not (receipt["version"] == after["version"] and booked[occurrence] == receipt["fact"]["reservation"]
            and {occurrence, loser["occurrence_uid"]} == {"film", "garde"}
            and loser["expected_version"] == before["version"]
            and loser["payload"] == {"offer": loser["occurrence_uid"]}
            and row["options"] == {"admissible": ["film", "garde"], "next": None, "refused": {}}):
        raise ValueError("journalled race outcome does not match the two proposals")
    return occurrence


def main():
    stable, race = read_trace(Path(sys.argv[1]))
    expected, expected_race = read_trace(HERE / "witnesses.jsonl")
    if stable != expected or race["before"] != expected_race["before"]:
        raise ValueError("deterministic EXP-09A witnesses differ")
    race_invariants(expected_race)
    selected = race_invariants(race)
    print(json.dumps({"deterministic_witnesses": len(stable), "races": 1, "race_winner": selected,
                      "statuses": dict(Counter(json.loads(line)["status"] for line in stable))},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
