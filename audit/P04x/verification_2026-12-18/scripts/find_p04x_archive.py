"""Recherche bornée d'un ZIP original P04x par SHA-256."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

TARGET = "f19d2e61a53ef0e8231a3effba56d8026e06420b63da0ae9123b0a1be3519f71"
FILENAME = "Lost_Humanity_P04x_2026-12-15.zip"
WORKSPACE = Path("/workspace")
prefixes = (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")
counts = dict(git_blobs_scanned=0, git_zips_hashed=0, workspace_files_scanned=0,
              workspace_zips_hashed=0, nested_zips_hashed=0)
matches = []
errors = []
references = []
seen = set()


def inspect_zip(data, label, count_key, descend):
    digest = hashlib.sha256(data).hexdigest()
    counts[count_key] += 1
    if digest == TARGET:
        matches.append({"source": label, "sha256": digest})
    if label.endswith(FILENAME):
        references.append({"source": label, "sha256": digest})
    if not descend or digest in seen:
        return
    seen.add(digest)
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for info in archive.infolist():
                if not info.is_dir() and info.filename.casefold().endswith(".zip"):
                    inspect_zip(archive.read(info), f"{label}!/{info.filename}", "nested_zips_hashed", True)
    except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
        errors.append({"source": label, "error": str(exc)})


lines = subprocess.check_output(["git", "rev-list", "--all", "--objects"]).decode().splitlines()
paths = dict((parts[0], parts[1] if len(parts) == 2 else "")
             for line in lines if (parts := line.split(" ", 1)))
with tempfile.TemporaryFile(dir=WORKSPACE / "work") as ids:
    ids.write(("".join(f"{oid}\n" for oid in paths)).encode())
    ids.seek(0)
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=ids, stdout=subprocess.PIPE) as git:
        for _ in paths:
            oid, kind, size = git.stdout.readline().decode().split()
            size = int(size)
            data = git.stdout.read(size)
            if len(data) != size or git.stdout.read(1) != b"\n":
                raise ValueError(f"Lecture Git incomplète {oid}")
            if kind == "blob":
                counts["git_blobs_scanned"] += 1
                path = paths[oid]
                if data.startswith(prefixes) or path.casefold().endswith(".zip"):
                    inspect_zip(data, f"git:{oid}:{path}", "git_zips_hashed", data.startswith(prefixes))
                elif data.startswith(b"version https://git-lfs.github.com/spec/v1\n") and TARGET.encode() in data:
                    references.append({"source": f"git:{oid}:{path}", "type": "Git LFS pointer"})
        if git.wait():
            raise ValueError("Échec du parcours des blobs Git")

local_roots = ("attachments", "library-files", "shared", "scratch")
for directory in local_roots:
    for path in (WORKSPACE / directory).rglob("*"):
        relative = path.relative_to(WORKSPACE)
        if path.is_symlink() or not path.is_file() or any(
            key in relative.parts for key in (".git", "lh-runtime")
        ):
            continue
        counts["workspace_files_scanned"] += 1
        with path.open("rb") as source:
            header = source.read(4)
            if header.startswith(prefixes) or path.name.casefold().endswith(".zip"):
                inspect_zip(header + source.read(), str(relative), "workspace_zips_hashed", header.startswith(prefixes))

print(json.dumps({
    "target": {"filename": FILENAME, "sha256": TARGET},
    "local_roots": list(local_roots),
    "counts": counts, "exact_matches": matches, "named_candidates_or_pointers": references,
    "read_errors": errors,
}, indent=2))
