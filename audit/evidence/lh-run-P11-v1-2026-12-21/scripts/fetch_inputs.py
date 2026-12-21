#!/usr/bin/env python3
"""Fetch missing immutable Git inputs into a reader's separate clone."""
import argparse
import re
import subprocess
from pathlib import Path

from common import read_json, require


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    lock = read_json(args.lock)
    pins = {row["commit"] for row in lock["files"]}
    pins.update(commit for commit, _ in lock["pins"].values())
    pins.update(row["commit"] for row in lock["p05_lot_tree_pins"])
    require(all(re.fullmatch(r"[a-f0-9]{40}", pin) for pin in pins), "Entrée du verrou invalide")
    base = ["git", "-C", str(args.repo)]
    def available(pin):
        return subprocess.run(base + ["cat-file", "-e", pin + "^{commit}"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False).returncode == 0

    missing = [pin for pin in sorted(pins) if not available(pin)]
    if missing:
        subprocess.run(base + ["fetch", "--no-tags", "--no-write-fetch-head", "--depth=1", lock["repository"] + ".git",
                               *missing], check=True)
    require(all(available(pin) for pin in pins), "Des commits épinglés restent indisponibles")
    print(f"{len(pins)} commits épinglés disponibles")


if __name__ == "__main__":
    main()
