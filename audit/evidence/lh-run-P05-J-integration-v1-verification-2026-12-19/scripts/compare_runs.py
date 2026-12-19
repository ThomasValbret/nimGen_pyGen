"""Audit byte replay and Python/Nim parity on the declared scoped vectors."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("native_log", type=Path)
    o = parser.parse_args()
    first = {p.name: p.read_bytes() for p in o.first.iterdir() if p.is_file()}
    second = {p.name: p.read_bytes() for p in o.second.iterdir() if p.is_file()}
    if not first or first.keys() != second.keys():
        raise ValueError("Mismatch in replay inventory")
    replay = {name: {"sha256": hashlib.sha256(value).hexdigest(),
                     "byte_identical": value == second[name]} for name, value in sorted(first.items())}
    native = json.loads(o.native_log.read_text().splitlines()[-1])
    python = json.loads(first["native_vectors.json"])
    if python.keys() != native.keys():
        raise ValueError("Mismatch in native output fields")
    parity = {key: {"python": value, "nim": native[key], "pass": value == native[key]}
              for key, value in sorted(python.items())}
    report = {"replay_files": replay, "python_nim": parity,
              "replay_pass": all(row["byte_identical"] for row in replay.values()),
              "native_pass": all(row["pass"] for row in parity.values()),
              "scope": "exact integer vector witnesses, no complete D3 or R2"}
    print(json.dumps(report,indent=2,sort_keys=True))
    if not (report["replay_pass"] and report["native_pass"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
