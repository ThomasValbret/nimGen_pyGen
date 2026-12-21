"""Verify the two published parent deliveries and the sealed ENGINE-03 task."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path("audit/implementation/P11-ENGINE-03/shared-profile")
EXP = Path("audit/implementation/shared_agenda")
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
BASE = "56495500d10a96e55eb1a3aec86676d25e330a04"
EXP_HEAD = "03e1f9fe9c87514b40c72d53ed116f46448f1dc1"
PREVIOUS = "8d4b28b21b475d1ff185bed5c3c0f7cfbc184a4a"
MERGE = "3d42b2e28ef7f8407ee1efc8f8e954974c481dda"


def git(*args):
    return subprocess.check_output(["git", *map(str, args)])


def blob(ref, path):
    return git("show", f"{ref}:{path}")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError(label)


def published_delivery(ref, directory, branch):
    pub = json.loads(blob(ref, directory / "publication-verification.json"))
    payload = git("rev-parse", ref + "^").decode().strip()
    require(pub["verified_payload"] == payload and pub["branch"] == branch and
            pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT", branch)
    require(pub["tree"] == git("rev-parse", payload + "^{tree}").decode().strip(), branch)
    require(git("rev-parse", payload + "^").decode().strip() == BASE, branch)
    entries = {}
    for name in ("manifest.sha256", "publication-manifest.sha256"):
        manifest = blob(ref, directory / name)
        rows = manifest.decode().splitlines()
        for line in rows:
            sha, filename = line.split(maxsplit=1)
            require(digest(blob(ref, filename)) == sha, filename)
        entries[name] = {"entries": len(rows), "sha256": digest(manifest)}
    git("merge-base", "--is-ancestor", ref, "HEAD")
    return {"head": ref, "payload": payload, "branch": branch, "manifests": entries}


def main():
    refs = {branch: sha for sha, branch in map(str.split, (HERE / "remote-refs-before.tsv").read_text().splitlines())}
    exp_branch = "audit/lh-impl-P11-EXP-09A-v1"
    branch = "audit/lh-impl-P11-ENGINE-03-v1"
    require(refs["refs/heads/" + exp_branch] == EXP_HEAD and refs["refs/heads/" + branch] == PREVIOUS,
            "remote input refs")
    require(refs["refs/heads/audit/lh-impl-P11-ENGINE-02-v1"] == BASE, "ENGINE-02 head")
    require(git("show", "-s", "--format=%P", MERGE).decode().split() == [PREVIOUS, EXP_HEAD], "integration parents")
    git("merge-base", "--is-ancestor", MERGE, "HEAD")
    exp = published_delivery(EXP_HEAD, EXP, exp_branch)
    previous = published_delivery(PREVIOUS, HERE.parent, branch)
    git("diff", "--exit-code", EXP_HEAD, "--", EXP)
    git("diff", "--exit-code", PREVIOUS, "--", HERE.parent, ":(exclude)" + str(HERE))
    receipt_raw = blob(EXP_HEAD, EXP / "acceptance_receipt.json")
    acceptance = json.loads(receipt_raw)
    require(acceptance["status"] == "PARTIAL_ACCEPTED_REFERENCE_PROFILE"
            and acceptance["reference_execution"] == "PASSED"
            and acceptance["production_activation"] == "BLOCKED", "EXP-09A scope")
    require(acceptance["results"]["raw_sha256"] == digest(blob(EXP_HEAD, EXP / "witnesses.jsonl")), "EXP-09A witnesses")
    dag = json.loads((G5 / "implementation_dag.json").read_bytes())
    task = next(item for item in dag["tasks"] if item["id"] == "P11-ENGINE-03")
    require(task["requires"] == ["P11-ENGINE-02", "EXP-09A"] and task["git"] == branch, "ENGINE-03 DAG")
    for directory in (HERE.parent, EXP):
        raw = subprocess.check_output([sys.executable, "-B", str(directory / "verify_inputs.py")])
        require(raw == (directory / "inputs-verified.json").read_bytes(), str(directory))
    inputs = json.loads((HERE.parent / "inputs-verified.json").read_bytes())
    require(inputs["task"] == task and inputs["protected_records"] == 158, "sealed task and historical records")
    print(json.dumps({
        "merge": MERGE, "integration_base": BASE, "task": task,
        "prior_ENGINE_03": previous,
        "EXP_09A": exp | {"receipt_sha256": digest(receipt_raw), "acceptance": acceptance},
        "g5": inputs["g5"], "protected_records": inputs["protected_records"],
        "historical_input_verifications": "BYTE_IDENTICAL",
    }, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
