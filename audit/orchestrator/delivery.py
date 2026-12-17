"""Exécution approuvée, dépôt isolé et relecture distante."""

import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from core import (
    BOOT,
    JOBS,
    URL,
    checkout,
    digest,
    git,
    inventory,
    read,
    require,
    safe,
    save,
    verify,
)
from transfer import verify_inputs


def run(recipe, approval, out):
    raw = recipe.read_bytes()
    require(digest(raw) == approval, "Commande non approuvée")
    r = json.loads(raw)
    script = safe(r["script"])
    require(
        r["job"] in JOBS
        and script.endswith((".py", ".nim"))
        and isinstance(r["args"], list)
        and all(isinstance(s, str) for s in r["args"])
        and 0 < r["timeout"] <= 3600,
        "Recette invalide",
    )
    out.mkdir(parents=True)
    root = out / "work"
    checkout(r["commit"], safe(r["directory"]) + "/", root)
    require((root / script).is_file() and not script.startswith("-"), "Script absent")
    for key, source in r.get("inputs", {}).items():
        require(re.fullmatch("[a-zA-Z0-9_-]+", key), key)
        checkout(
            source["commit"],
            safe(source["directory"]) + "/" if source["directory"] else "",
            out / "inputs" / key,
        )
    save(
        out / "input_lock.json",
        {"recipe": r, "approval": approval, "files": inventory(out)},
    )
    python = script.endswith(".py")
    cmd = (
        [sys.executable, "-B"]
        if python
        else ["nim", "c", "-r", "--nimcache:../cache", "--out:../simulation"]
    )
    cmd += ["./" + script, *r["args"]]
    env = {k: os.environ[k] for k in ("PATH", "LANG") if k in os.environ}
    env["HOME"] = str(out.resolve())
    version = (
        platform.python_version()
        if python
        else subprocess.check_output(["nim", "-v"]).decode()
    )
    with (out / "run.log").open("xb") as log:
        proc = subprocess.Popen(
            cmd,
            cwd=root,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            code = proc.wait(timeout=r["timeout"])
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, 9)
            proc.wait()
            code = 124
    result = {
        "argv": cmd,
        "runtime": version,
        "exit_code": code,
        "job": r["job"],
        "execution": "PASS" if code == 0 else "FAILED",
        "scientific_gate": "NOT_EVALUATED",
    }
    save(out / "gate_receipt.json", result)
    handoff(out, r["job"], result["execution"])
    require(code == 0, f"Échec {code}, voir run.log")
    return result


def handoff(root, job, status):
    rows = inventory(root)
    message = (
        f"# Lost Humanity — {job}\n\nContrôle technique : {status}. "
        "Aucune ratification scientifique.\n\n"
        "Accès : publication_receipt.json (commit et chemin), manifest.json (SHA-256).\n\n"
        + "\n".join("- " + r["path"] for r in rows)
        + "\n"
    )
    with (root / "notion_update.md").open("x") as f:
        f.write(message)
    save(
        root / "handoff.json",
        {
            "job": job,
            "technical": status,
            "files": [r["path"] for r in rows],
            "next": "Relecture indépendante. Aucune passe automatique.",
        },
    )
    return seal(root, job)


def seal(root, job):
    rows = inventory(root)
    for row in rows:
        row.update(provenance=job, status="collected")
    save(root / "manifest.json", {"files": rows})
    return len(rows)


def validate(root):
    if list(root.glob("LH_*_input_manifest_v*.json")):
        return verify_inputs(root)["attachments"]
    rows = read(root / "manifest.json")["files"]
    require(
        {r["path"] for r in rows}
        == {r["path"] for r in inventory(root, ("manifest.json",))},
        "Livraison incomplète ou fichier hors manifeste",
    )
    return verify(root, rows)


def verify_publication(sha, folder, expected):
    require(re.fullmatch("[a-f0-9]{40}", sha), "Commit invalide")
    safe(folder)
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)
        git("init", "-q", cwd=dest)
        git("fetch", "-q", "--depth=1", URL, sha, cwd=dest)
        git("checkout", "-q", "--detach", sha, cwd=dest)
        root = dest / folder
        require(root.resolve().is_relative_to(dest) and root.is_dir(), folder)
        require(inventory(root) == expected, "Écart distant")
        return {
            "commit": sha,
            "path": folder,
            "verified": validate(root),
            "files": expected,
            "url": URL[:-4] + "/tree/" + sha + "/" + folder,
        }


def publish(root, branch, approval):
    require(re.fullmatch(r"audit/lh-run-[a-zA-Z0-9_-]+", branch), "Branche interdite")
    validate(root)
    rows = inventory(root)
    require(bundle_hash(rows) == approval, "Contenu non approuvé")
    if list(root.glob("LH_*_input_manifest_v*.json")):
        (m,) = root.glob("LH_*_input_manifest_v*.json")
        job = read(m)["job"]
        require(
            job in JOBS and re.fullmatch("[a-zA-Z0-9_-]+", root.name),
            "Transfert invalide",
        )
        folder = f"audit/transfer/{job}/{root.name}"
    else:
        folder = "audit/evidence/" + branch.split("/")[-1]
    ref = "refs/heads/" + branch
    require(not git("ls-remote", "--heads", URL, ref), "Branche déjà utilisée")
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)
        git("init", "-q", cwd=dest)
        git("fetch", "-q", URL, BOOT, cwd=dest)
        git("checkout", "-q", "--detach", BOOT, cwd=dest)
        shutil.copytree(root, dest / folder, symlinks=True)
        require(inventory(dest / folder) == rows, "Contenu modifié")
        git("add", "-f", "--", folder, cwd=dest)
        git("commit", "-qm", branch, cwd=dest)
        sha = git("rev-parse", "HEAD", cwd=dest).decode().strip()
        git("push", "--force-with-lease=" + ref + ":", URL, "HEAD:" + ref, cwd=dest)
    require(git("ls-remote", URL, ref).decode().split()[0] == sha, "Référence distante")
    return dict(branch=branch, **verify_publication(sha, folder, rows))


def bundle_hash(rows):

    return digest(json.dumps(rows, sort_keys=True).encode())
