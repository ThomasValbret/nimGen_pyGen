"""Small deterministic I/O helpers shared by the G5 tooling."""
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_bytes())


def json_text(value, indent=2):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=indent, allow_nan=False)


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def read_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_json(path, value):
    path.write_text(json_text(value) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json_text(row, indent=None) + "\n")


def write_csv(path, rows, columns):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def indexed(rows, key):
    result = {}
    for row in rows:
        identity = row[key]
        require(identity not in result, f"Identifiant dupliqué {key} {identity}")
        result[identity] = row
    return result


class GitInputs:
    def __init__(self, repo):
        self.repo = repo
        self.files = {}
        self.paths = {}

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args])

    def contents(self, commit, path):
        key = (commit, path)
        if key not in self.files:
            self.files[key] = self.git("show", f"{commit}:{path}")
        return self.files[key]

    def json(self, commit, path):
        return json.loads(self.contents(commit, path))

    def jsonl(self, commit, path):
        return [json.loads(row) for row in self.contents(commit, path).splitlines() if row.strip()]

    def csv(self, commit, path):
        return list(csv.DictReader(io.StringIO(self.contents(commit, path).decode("utf-8-sig"), newline="")))

    def tree(self, commit, path):
        key = (commit, path)
        if key not in self.paths:
            self.paths[key] = self.git("ls-tree", "-r", "--name-only", commit, "--", path).decode().splitlines()
        return self.paths[key]

    def verify_files(self, rows, commit=None, prefix=""):
        for row in rows:
            data = self.contents(commit or row["commit"], prefix + row["path"])
            require(len(data) == row["bytes"] and sha256(data) == row["sha256"],
                    f"Entrée altérée {row['path']}")

    def lock_rows(self):
        return [{"commit": commit, "path": path, "bytes": len(data), "sha256": sha256(data)}
                for (commit, path), data in sorted(self.files.items())]
