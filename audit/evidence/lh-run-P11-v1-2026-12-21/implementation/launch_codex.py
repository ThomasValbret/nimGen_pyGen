#!/usr/bin/env python3
"""Start the explicitly requested implementation lot in its own checkout."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath


URL = "https://github.com/ThomasValbret/nimGen_pyGen.git"
PACKAGE = Path(__file__).resolve().parents[1]
TASK_ID = "P11-ENGINE-00"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def git(workdir, *args):
    return subprocess.check_output(["git", "-C", str(workdir), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, required=True, help="Reçu externe publié de P11")
    parser.add_argument("--workspace", type=Path, required=True, help="Répertoire neuf contenant un checkout indépendant")
    parser.add_argument("--prepare-only", action="store_true", help="Préparer le checkout et le prompt")
    args = parser.parse_args()
    require(not args.workspace.exists(), "Le répertoire de lancement existe déjà")
    receipt = read(args.receipt)
    dag = read(PACKAGE / "implementation_dag.json")
    task = next(task for task in dag["tasks"] if task["id"] == TASK_ID)
    pin, path = receipt["commit"], receipt["path"]
    require(re.fullmatch(r"[a-f0-9]{40}", pin) and re.fullmatch(r"audit/evidence/lh-run-P11-v1-[0-9-]+", path),
            "Reçu de publication P11 invalide")
    require(re.fullmatch(r"[a-f0-9]{40}", dag["base"]) and task["git"] == "audit/lh-impl-P11-ENGINE-00-v1",
            "Destination du lot invalide")
    codex = shutil.which("codex")
    require(args.prepare_only or codex, "Client CLI Codex indisponible")
    workspace = args.workspace.resolve()
    workspace.mkdir(parents=True)
    evidence = workspace / "g5"
    engine = workspace / "engine"
    evidence.mkdir()
    engine.mkdir()
    git(evidence, "init", "--quiet")
    git(evidence, "fetch", "--quiet", "--depth=1", URL, pin)
    git(evidence, "checkout", "--quiet", "--detach", pin)
    sealed = evidence / path
    for row in receipt["files"]:
        location = PurePosixPath(row["path"])
        require(not location.is_absolute() and ".." not in location.parts, "Chemin de reçu invalide")
        data = (sealed / location).read_bytes()
        require(len(data) == row["bytes"] and sha(data) == row["sha256"], f"Empreinte P11 {location}")
    require((sealed / "implementation_dag.json").read_bytes() == (PACKAGE / "implementation_dag.json").read_bytes(),
            "Le DAG local diffère de la version scellée")
    git(engine, "init", "--quiet")
    git(engine, "remote", "add", "origin", URL)
    git(engine, "fetch", "--quiet", "--depth=1", "origin", dag["base"])
    git(engine, "switch", "--quiet", "-c", task["git"], dag["base"])
    prompt = (sealed / "implementation/P11-ENGINE-00.md").read_text(encoding="utf-8")
    prompt += f"\n\nPaquet scellé local {sealed}\n\nCommit G5 {pin}\n\nCheckout de travail {engine}\n"
    (workspace / "prompt.md").write_text(prompt, encoding="utf-8")
    if args.prepare_only:
        print(str(workspace / "prompt.md"))
    else:
        subprocess.run([codex, "exec", "-C", str(engine), "-"], input=prompt, text=True, check=True)


if __name__ == "__main__":
    main()
