"""Remise documentaire et import sans mutation."""

import io
import re
import unicodedata
import zipfile
from datetime import date
from pathlib import Path

from core import (
    BOOT,
    CAT,
    JOBS,
    SOURCES,
    V2,
    check_catalog,
    digest,
    fetch,
    git,
    pin,
    read,
    require,
    safe,
    save,
)


def slug(value):
    ascii_text = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    result = re.sub("[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    require(result, "Sujet vide")
    return result


def import_report(path, origin, out):
    data = path.read_bytes()
    require(readable(path.name, data) == ".md", "Export Markdown requis")
    lines = [
        line.strip().lstrip("# ").strip()
        for line in data.decode("utf-8-sig").splitlines()
    ]
    titles = [line for line in lines if line.startswith("Lost Humanity — ")]
    require(
        len(titles) == 1 and titles[0] == next(filter(bool, lines)),
        "Titre ambigu ou absent",
    )
    _brand, job, subject, stage, version, day = titles[0].split(" — ")
    require(
        job in JOBS
        and stage == "Analyse passe 1"
        and re.fullmatch("v[1-9][0-9]*", version)
        and date.fromisoformat(day).isoformat() == day,
        "Titre invalide",
    )
    require(
        origin["job"] == job
        and origin["version"] == version
        and origin["producer"].strip()
        and origin["source"].strip()
        and origin.get("subject", subject) == subject
        and origin.get("sha256", digest(data)) == digest(data),
        "Provenance incompatible",
    )
    name = f"LH_{job}_{slug(subject)}_analysis_pass1_{version}_{day}.md"
    require(len(name) <= 255, "Nom trop long")
    receipt = {
        "origin": origin,
        "title": titles[0],
        "downloaded": path.name,
        "canonical": name,
        "sha256": digest(data),
        "bytes": len(data),
    }
    dest = out / job / version
    alias = dest / "analysis_pass1.md"
    if dest.exists():
        previous = read(dest / "import.json")
        require(
            previous["canonical"] == name
            and previous["origin"] == origin
            and previous["sha256"] == digest(data)
            and alias.read_bytes() == data
            and (dest / name).read_bytes() == data,
            "Collision, conserver les deux runs séparément",
        )
        return previous
    dest.mkdir(parents=True)
    for target in (dest / name, alias):
        target.write_bytes(data)
    save(dest / "import.json", receipt)
    return receipt


def readable(name, data):
    require(
        data.strip() and b"\0" not in data and not zipfile.is_zipfile(io.BytesIO(data)),
        name,
    )
    data.decode("utf8")
    ext = Path(name).suffix.lower()
    require(ext in (".md", ".txt", ".csv", ".json", ".jsonl"), name)
    return ext


def parts(data, limit):
    require(limit >= 4, "Taille minimale 4 octets")
    while len(data) > limit:
        end = data.rfind(b"\n", 0, limit) + 1 or limit
        while data[end] & 192 == 128:
            end -= 1
        yield data[:end]
        data = data[end:]
    if data:
        yield data


def source_bytes(item, job):
    name = safe(item["path"])
    key = item["source"]
    if "file" in item:
        require(key.strip() and key not in SOURCES and key != "v2", "Origine locale distincte requise")
        path = Path(item["file"])
        data = path.read_bytes()
        require(digest(data) == item["sha256"], "Empreinte locale")
        if zipfile.is_zipfile(io.BytesIO(data)):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                require(len([i for i in archive.namelist() if i == name]) == 1, name)
                require(archive.getinfo(name).file_size <= 100_000_000, name)
                data = archive.read(name)  # CRC, aucune extraction sur disque
        else:
            require(path.name == name, name)
        return data, item["sha256"], item["producer"], name
    require(key in JOBS[job]["inputs"], key)
    source = SOURCES[key]
    sha = pin(key)
    require(sha, "Source sans livraison épinglée")
    fetch(sha)
    full = source["path"] + name
    return git("cat-file", "blob", sha + ":" + full), sha, source["producer"], full


def mandate(job, scope, version):
    j = JOBS[job]
    sections = re.split(r"(?m)^# (\d+(?: bis)?)\. ", (V2 / "programme.md").read_text())
    sections = dict(zip(sections[1::2], sections[2::2]))
    number = re.search(r"§(\d+(?: bis)?)", j["section"])
    selected = number[1] if number else "6"
    return (
        f"# {job} — {j['title']} — {version}\n\nPérimètre exclusif : {scope}\n\n"
        f"{j['note']}\n\nPasse 1 uniquement. Titre demandé : Lost Humanity — {job} — "
        f"{scope} — Analyse passe 1 — {version} — YYYY-MM-DD (date de production).\n"
        f"Nom recommandé LH_{job}_{slug(scope)}_analysis_pass1_{version}_YYYY-MM-DD.md\n"
        "Les annexes et leur lock priment sur les mentions historiques. "
        "Les liens privés sont des références, aucun accès requis.\n\n"
        + "".join(f"# {n}. {sections[n]}" for n in ("0", "1", "2", selected))
    )


def prepare(spec, out):
    check_catalog()
    job, version, scope = spec["job"], spec["version"], spec["scope"].strip()
    require(
        re.fullmatch("v[1-9][0-9]*", version)
        and job in JOBS
        and scope
        and "\n" not in scope
        and " — " not in scope
        and spec["inputs"]
        and re.fullmatch("[a-zA-Z0-9_-]+", out.name),
        "Lot incomplet",
    )
    prefix = "LH_" + job + "_"
    base = f"audit/transfer/{job}/{out.name}/"
    out.mkdir(parents=True)
    rows, lock, index = [], [], []
    limit = spec.get("limit", 2_000_000)

    def attach(label, data, key, producer, path, sha, coverage, ext):
        for i, chunk in enumerate(parts(data, limit), 1):
            suffix = (
                ".txt" if ext == ".jsonl" or len(data) > limit and ext != ".md" else ext
            )
            part = (
                f"_part{i:03}"
                if len(data) > limit or label.startswith("annexe")
                else ""
            )
            name = f"{prefix}{label}_{version}{part}{suffix}"
            (out / name).write_bytes(chunk)
            rows.append(
                {
                    "attachment_name": name,
                    "source": key,
                    "producer": producer,
                    "source_path": path,
                    "source_commit_or_version": sha,
                    "git_transfer_path": base + name,
                    "size_bytes": len(chunk),
                    "sha256": digest(chunk),
                    "coverage": coverage,
                    "directly_readable": True,
                    "delivery_status": "PREPARED",
                }
            )
            if label.startswith("annexe"):
                index.append(f"- {name} ← {key} / {path} ({coverage})")

    for i, item in enumerate(spec["inputs"], 1):
        data, sha, producer, path = source_bytes(item, job)
        ext = readable(path, data)
        label = f"annexe{i:03}_" + slug(Path(path).stem)[:70]
        lock.append(
            {
                "source": item["source"],
                "path": path,
                "revision": sha,
                "sha256": digest(data),
                "producer": producer,
                "label": label,
                "bytes": len(data),
            }
        )
        attach(
            label,
            data,
            item["source"],
            producer,
            path,
            sha,
            item.get("coverage", scope),
            ext,
        )
    missing = list(spec.get("missing", []))
    missing.extend(
        f"{k} : non inclus, {SOURCES[k]['producer']}"
        for k in JOBS[job]["inputs"]
        if k not in {r["source"] for r in lock}
    )
    text = mandate(job, scope, version) + "\n## Index ordonné\n" + "\n".join(index)
    for label, content in [
        ("research_input", text),
        ("missing_inputs", "# Limites du périmètre sélectionné\n" + "\n".join(missing)),
    ]:
        attach(
            label,
            content.encode(),
            "v2",
            "Codex",
            "audit/launcher/v2/programme.md",
            BOOT,
            scope,
            ".md",
        )
    lockname = prefix + "input_lock_" + version + ".json"
    save(
        out / lockname, {"bootstrap": BOOT, "inputs": lock, "job": job, "scope": scope}
    )
    save(
        out / (prefix + "input_manifest_" + version + ".json"),
        {
            "job": job,
            "version": version,
            "lock": lockname,
            "lock_sha256": digest((out / lockname).read_bytes()),
            "attachments": rows,
            "status": "PREPARED",
        },
    )
    return verify_inputs(out)


def verify_inputs(out, opened=None):
    (manifest,) = out.glob("LH_*_input_manifest_v*.json")
    m = read(manifest)
    rows = m["attachments"]
    names = {r["attachment_name"] for r in rows}
    require(rows and len(names) == len(rows), "Manifeste sans payload ou doublon")
    prefix = "LH_" + m["job"] + "_"
    require(
        m["job"] in JOBS
        and re.fullmatch("v[1-9][0-9]*", m["version"])
        and manifest.name == prefix + "input_manifest_" + m["version"] + ".json"
        and m["lock"] == prefix + "input_lock_" + m["version"] + ".json",
        "Nommage invalide",
    )
    for label in ("annexe", "research_input_", "missing_inputs_"):
        require(any(n.startswith(prefix + label) for n in names), label)
    require(
        names | {manifest.name, m["lock"]} == {p.name for p in out.iterdir()}
        and all(p.is_file() and not p.is_symlink() for p in out.iterdir()),
        "Contenu inattendu",
    )
    lock = out / safe(m["lock"])
    require(digest(lock.read_bytes()) == m["lock_sha256"], "Lock modifié")
    for r in rows:
        name = safe(r["attachment_name"])
        data = (out / name).read_bytes()
        require(
            set(CAT["research_transport"]["manifest_required"]) <= r.keys()
            and name.startswith(prefix)
            and r["git_transfer_path"] == f"audit/transfer/{m['job']}/{out.name}/{name}"
            and r["directly_readable"] is True
            and r["delivery_status"] == "PREPARED"
            and len(data) == r["size_bytes"]
            and digest(data) == r["sha256"],
            name,
        )
        readable(name, data)
    require(
        read(lock)["job"] == m["job"] and read(lock)["bootstrap"] == BOOT,
        "Lot incompatible",
    )
    inputs = read(lock)["inputs"]
    labels = {s["label"] for s in inputs}
    require(inputs and len(labels) == len(inputs), "Entrées absentes ou dupliquées")
    annexes = {n for n in names if n.startswith(prefix + "annexe")}
    for source in inputs:
        chunks = [r for r in rows if r["attachment_name"].startswith(
            prefix + source["label"] + "_" + m["version"] + "_part"
        )]
        require(chunks, "Annexe sans contenu")
        for r in chunks:
            name = r["attachment_name"]
            require(name in annexes and r["source"] == source["source"]
                    and r["producer"] == source["producer"]
                    and r["source_path"] == source["path"]
                    and r["source_commit_or_version"] == source["revision"],
                    "Annexe incompatible avec le verrou")
            annexes.remove(name)
        payload = b"".join((out / r["attachment_name"]).read_bytes() for r in chunks)
        require(
            len(payload) == source["bytes"] and digest(payload) == source["sha256"],
            source["path"],
        )
    require(not annexes, "Annexe hors verrou")
    if opened is not None:
        require(
            opened["session"].strip()
            and opened["manifest_sha256"] == digest(manifest.read_bytes())
            and opened["opened"] == {r["attachment_name"]: r["sha256"] for r in rows},
            "Ouverture incomplète",
        )
    return {
        "preparation": "PREPARED",
        "attachments": len(rows),
        "manifest_sha256": digest(manifest.read_bytes()),
        "status": "READY_FOR_RESEARCH" if opened else "INPUTS_UNVERIFIED",
    }
