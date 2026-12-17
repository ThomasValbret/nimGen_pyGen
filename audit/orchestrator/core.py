"""Entrées immuables et contrôle des preuves."""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V2 = HERE.parent / "launcher/v2"
BOOT = "5da4f35eb87cd9b96a2a8b29f97def93e92b687c"
P04 = "9fb1c032d4410293086d6b88a503efb9ea2cad97"
URL = "https://github.com/ThomasValbret/nimGen_pyGen.git"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe(name):
    require(
        name
        and not Path(name).is_absolute()
        and "\\" not in name
        and all(p not in ("", ".", "..", ".git") for p in name.split("/")),
        name,
    )
    return name


def git(*args, cwd=ROOT, data=None):
    return subprocess.check_output(["git", *args], cwd=cwd, input=data)


CAT = read(V2 / "launch_catalog.json")
# Superposition locale, sans mutation du catalogue historique.
B = "6bb99dd662c003e080084f1197375a1c941e0c56"
B_FILES = ["README.md", "gate_receipt.json", "handoff.json",
           "notion_update.md", "publication_receipt.json"]
SOURCES = dict(CAT["sources"])
SOURCES["B"] = dict(
    SOURCES["B"], sha=B, path="audit/P05/P05-B/v1/", files=B_FILES,
    archive="Paquet local P05-B v1 remis à Quentin. Transférer les originaux requis "
            "et contrôler les empreintes de publication_receipt.json.",
    state="PARTIAL_TEXT_INDEX_ONLY, rapport et preuves brutes absents de Git",
)
JOBS = dict(CAT["jobs"])
JOBS["P05-B"] = dict(
    JOBS["P05-B"], recommended_route="recover",
    inputs=[*JOBS["P05-B"]["inputs"], "B"],
    note="Index v1 uniquement. Récupérer les originaux utiles sans rejouer la campagne.",
)


def pin(key):
    return P04 if key == "P04v2" else SOURCES[key]["sha"]


def fetch(sha):
    require(re.fullmatch("[a-f0-9]{40}", sha), "SHA complet requis")
    if subprocess.call(
        ["git", "cat-file", "-e", sha + "^{commit}"],
        cwd=ROOT,
        stderr=subprocess.DEVNULL,
    ):
        git("fetch", "--no-tags", URL, sha)
    require(git("rev-parse", sha + "^{commit}").decode().strip() == sha, sha)


def check_catalog():
    fetch(BOOT)
    for name in ("launch_catalog.json", "programme.md"):
        require(
            git("show", BOOT + ":audit/launcher/v2/" + name)
            == (V2 / name).read_bytes(),
            name,
        )


def tree(sha, prefix=""):
    fetch(sha)
    for row in git("ls-tree", "-rz", sha, "--", prefix or ".").split(b"\0"):
        if row:
            meta, name = row.decode().split("\t", 1)
            mode, kind, oid = meta.split()
            require(mode in ("100644", "100755") and kind == "blob", name)
            yield safe(name), oid


def checkout(sha, prefix, dest):
    entries = list(tree(sha, prefix))
    require(entries, f"Source absente {sha}/{prefix}")
    dest.mkdir(parents=True)
    for name, oid in entries:
        path = dest / Path(name).relative_to(prefix)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(git("cat-file", "blob", oid))


def inventory(root, exclude=()):
    rows = []
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), str(path))
        key = str(path.relative_to(root))
        if path.is_file() and key not in exclude:
            data = path.read_bytes()
            rows.append({"path": safe(key), "bytes": len(data), "sha256": digest(data)})
    require(rows, "Aucune preuve")
    return rows


def verify(root, rows):
    require(
        rows and len({r["path"] for r in rows}) == len(rows),
        "Manifeste vide ou doublon",
    )
    for row in rows:
        path = root / safe(row["path"])
        require(
            path.resolve().is_relative_to(root.resolve()) and not path.is_symlink(),
            str(path),
        )
        data = path.read_bytes()
        require(len(data) == row["bytes"] and digest(data) == row["sha256"], str(path))
        if "git_blob_sha" in row:
            blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
            require(blob == row["git_blob_sha"], str(path))
    return len(rows)


def check_b():
    source = SOURCES["B"]
    prefix = source["path"]
    base = pin("G2")
    fetch(B)
    fetch(base)
    # Fonctionne également dans un clone superficiel.
    diff = git("diff", "--name-status", base, B).decode().splitlines()
    require(sorted(diff) == sorted("A\t" + prefix + n for n in B_FILES),
            "Diff P05-B inattendu")
    files = {n: git("cat-file", "blob", B + ":" + prefix + n) for n in B_FILES}
    receipt = json.loads(files["publication_receipt.json"])
    gate = json.loads(files["gate_receipt.json"])
    require(receipt["base"] == base and sorted(receipt["remote_files"]) == sorted(files)
            and receipt["lot"] == gate["lot"] == "P05-B"
            and receipt["version"] == gate["version"] == "v1"
            and receipt["status"] == "PARTIAL_TEXT_INDEX_ONLY"
            and gate["status"] == "PARTIAL", "Reçus P05-B incompatibles")
    return {"index_sha256": {k: digest(v) for k, v in files.items()},
            "unverified_local_hashes": receipt["local_hashes"]}


def discover():
    check_catalog()
    heads = {
        ref.removeprefix("refs/heads/"): sha
        for sha, ref in (
            line.split()
            for line in git("ls-remote", "--heads", URL).decode().splitlines()
        )
    }
    known = {pin(k) for k in SOURCES} | {BOOT}
    changes = {}
    for branch, sha in heads.items():
        if sha in known:
            continue
        fetch(sha)
        changes[branch] = (
            git("ls-tree", "-d", "--name-only", sha, "audit/").decode().splitlines()
        )
    fetch(P04)
    fetch(SOURCES["P04v2"]["sha"])
    diff = (
        git("diff", "--name-status", SOURCES["P04v2"]["sha"], P04).decode().splitlines()
    )
    require(
        all(line.startswith("A\taudit/P04/v2/") for line in diff), "Diff P04 inattendu"
    )
    sources = {}
    for key, source in SOURCES.items():
        sha = pin(key)
        if not sha:
            continue
        prefix = source["path"]
        objects = {n[len(prefix) :]: oid for n, oid in tree(sha, prefix)}
        missing = [
            f
            for f in source["files"]
            if not any(n == f or f.endswith("/") and n.startswith(f) for n in objects)
        ]
        receipts = {}
        for name, oid in objects.items():
            if name in (
                "gate_receipt.json",
                "delivery_receipt.json",
                "publication_receipt.json",
                "baseline_receipt.json",
                "publication_manifest.json",
                "evidence/local_payload_sha256.json",
            ):
                data = git("cat-file", "blob", oid)
                receipts[name] = {
                    "sha256": digest(data),
                    "status": json.loads(data).get("status"),
                }
        sources[key] = {
            "sha": sha,
            "path": prefix,
            "files": len(objects),
            "missing": missing,
            "receipts": receipts,
        }
    return {
        "sources": sources,
        "heads": heads,
        "review_before_adoption": changes,
        "P04v2_additions": diff,
        "P05-B": check_b(),
    }


def plan(job, route=None):
    j = JOBS[job]
    route = route or ("keep" if job == "P04" else j["recommended_route"])
    result = []
    for number, action in enumerate(CAT["routes"][route], 1):
        inputs = {
            k: {
                "producer": SOURCES[k]["producer"],
                "sha": pin(k),
                "status": "restauration vérifiée, PARTIAL"
                if k == "P04v2"
                else SOURCES[k]["state"],
            }
            for k in j["inputs"]
        }
        producer, output, human = {
            "recovery": (
                "Codex",
                "preuves + contrôle",
                "Transférer seulement si inaccessible et nécessaire",
            ),
            "preparation": (
                "Codex",
                CAT["transfer_files"],
                "Aucune sauf source privée inaccessible",
            ),
            "analysis_research": (
                "Recherche approfondie",
                "analysis_pass1.md",
                "Ouvrir les pièces et lancer explicitement",
            ),
            "analysis_internal": (
                "Analyste",
                "analysis_pass1.md",
                "Autoriser la passe",
            ),
            "production": (
                "Codex",
                j["output"],
                "Autoriser après analyse, importer si sans pont",
            ),
            "notion_sync": (
                "Éditeur Notion",
                "note",
                "Reporter notion_update.md si accès absent",
            ),
        }[action]
        result.append(
            {
                "prompt": number,
                "action": action,
                "producer": producer,
                "output": output,
                "status": "conditionnel",
                "human": human,
                "sources": inputs,
                "scope": j["note"],
                "prerequisite": (
                    "vérifier les livraisons et conversations"
                    if number == 1
                    else CAT["routes"][route][number - 2]
                ),
                "location": SOURCES.get(j["output"], {}).get("archive", "")
                if action == "recovery"
                else "",
            }
        )
    return result


def recover(out):
    check_catalog()
    out.mkdir(parents=True)
    result = {}
    for key in ("P04v2", "A", "B"):
        root = out / key
        checkout(pin(key), SOURCES[key]["path"], root)
        if key == "B":
            index = check_b()
            rows = inventory(root)
            require({r["path"]: r["sha256"] for r in rows} == index["index_sha256"],
                    "Index incomplet")
        elif key == "A":
            commands = [
                ["src/restore_recovered_evidence.py"],
                ["src/verify_manifest.py", "--input", "manifest_local_execution.json"],
            ]
            with (out / "replay.txt").open("xb") as log:
                for args in commands:
                    subprocess.run(
                        [sys.executable, "-IB", *args],
                        cwd=root,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        timeout=30,
                        check=True,
                    )
            rows = read(root / "manifest_local_execution.json")["files"]
            require(verify(root, rows) == 50, "P05-A")
        else:
            require(
                digest((root / "analysis_pass1.md").read_bytes())
                == "274411bd342c632522c170233896892fd66cbb73a3bf50016239ecc6fef7e043",
                "P04",
            )
            local = root / "recovery/local_2026-12-16"
            rows = read(local / "manifest.json")["files"]
            require(verify(local, rows) == 33 and len(inventory(local)) == 34, "P04")
        result[key] = {
            "sha": pin(key),
            "verified": len(rows),
            "scope": "INDEX_ONLY" if key == "B" else "MANIFEST",
            "gate": digest((root / "gate_receipt.json").read_bytes()),
            "files": rows,
        }
    save(out / "recovery.json", result)
    return {k: v["verified"] for k, v in result.items()}
