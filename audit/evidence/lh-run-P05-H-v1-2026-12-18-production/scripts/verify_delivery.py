"""Verify the sealed P05-H package and its scoped execution receipts."""
import hashlib
import json
from pathlib import Path
import re
import sys


def parse(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root):
    manifest = parse(root / "manifest.json")["files"]
    paths = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
    require({row["path"] for row in manifest} == paths - {"manifest.json"}, "manifest coverage")
    for row in manifest:
        f = root / row["path"]
        require(f.resolve().is_relative_to(root) and not f.is_symlink() and f.stat().st_size == row["bytes"]
                and sha(f) == row["sha256"], row["path"])
    lock = parse(root / "input_lock.json")
    for file in lock["locked_files"]:
        require(sha(root / file["path"]) == file["sha256"], file["path"])
    require(sha(root / "source_manifest.json") == lock["source_manifest_sha256"], "source manifest")
    for recipe, digest in lock["execution_recipes"].items():
        require(sha(root / "recipes" / recipe) == digest, recipe)
    origin = parse(root / "analysis_pass1_provenance.json")
    for copy in origin["copies"]:
        require(sha(root / copy) == origin["sha256"], copy)
    scopes = parse(root / "scope.json")["items"]
    scope = {row["uid"] for row in scopes}
    require(len(scopes) == len(scope) == 232, "G2 UID coverage")
    registry = [json.loads(line) for line in (root / "function_registry.jsonl").read_text().splitlines()]
    require(len(registry) == len(scope) and {row["schema_or_mechanism_uid"] for row in registry} == scope,
            "function registry coverage")
    ports = [json.loads(line) for line in (root / "port_bindings.jsonl").read_text().splitlines()]
    require(len(ports) == 160 and all(row["schema_uid"] in scope and row["mechanism_uid"] in scope
                                      and row["instance_authority_key"] is None for row in ports),
            "G2 candidate ports")
    require((root / "g2_delta.jsonl").stat().st_size == 0, "unexpected G2 delta")
    dirs = ["campaign", "replay", "nim", "baseline"]
    for item in dirs:
        receipt = parse(root / f"evidence/orchestrator/{item}/gate_receipt.json")
        require(receipt["exit_code"] == 0 and receipt["execution"] == "PASS", item)
        locked = parse(root / f"evidence/orchestrator/{item}/input_lock.json")
        recipe = "campaign_v3" if item in ("campaign", "replay") else item
        require(locked["approval"] == sha(root / f"recipes/{recipe}.json"), f"approval {item}")
    log = (root / "evidence/orchestrator/baseline/run.log").read_text()
    require(re.search(r"Ran 135 tests.*\n\nOK\b", log) is not None, "worldfit baseline")
    nim = (root / "evidence/orchestrator/nim/run.log").read_text().strip().splitlines()[-1]
    require(json.loads(nim) == parse(root / "results/numeric_witness.json"), "Nim parity")
    gate = parse(root / "gate_receipt.json")
    for result in gate["replay"]["matched_files"]:
        require(sha(root / f"results/{result['name']}") == result["sha256"], result["name"])
    require(len(gate["replay"]["matched_files"]) == 8 and gate["scientific"] == "PARTIAL", "gate")
    return {"verified_payload_files": len(manifest), "scope_uids": len(scope), "candidate_ports": len(ports),
            "test_evidence": dirs}


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1]).resolve()), indent=2))
