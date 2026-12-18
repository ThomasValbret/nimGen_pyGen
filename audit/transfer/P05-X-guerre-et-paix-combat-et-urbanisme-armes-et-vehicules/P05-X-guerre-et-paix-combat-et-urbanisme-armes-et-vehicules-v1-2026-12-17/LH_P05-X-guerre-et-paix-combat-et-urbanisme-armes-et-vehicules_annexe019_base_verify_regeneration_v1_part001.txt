"""Check byte-identical regeneration after relocating every source input."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    sources = ["compile_catalogue.py", "kernels_reference.py", "semantic_choices.json",
               "fixtures_spec.json", "external_schema_index.json", "kernel_contracts.json"]
    hashes = []
    with tempfile.TemporaryDirectory(prefix="catalogue-regeneration-") as temp:
        for label in ("first_location", "another_location"):
            base = Path(temp) / label
            base.mkdir()
            for name in sources:
                shutil.copyfile(here / name, base / name)
            shutil.copyfile(args.registry, base / args.registry.name)
            result = subprocess.run([sys.executable, "-B", str(base / "compile_catalogue.py"),
                                     "--registry", str(base / args.registry.name),
                                     "--out", str(base / "output")], capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
            hashes.append({p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in sorted((base / "output").glob("*.json"))})
    report = {"status": "PASS" if hashes[0] == hashes[1] else "FAIL",
              "scope": "Two complete regenerations from relocated identical source bundles; all generated JSON bytes compared.",
              "artifact_count": len(hashes[0]), "artifact_sha256": hashes[0],
              "not_a_world_simulation_determinism_proof": True}
    if args.report:
        args.report.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True,
                                         indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "artifact_count": report["artifact_count"]}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
