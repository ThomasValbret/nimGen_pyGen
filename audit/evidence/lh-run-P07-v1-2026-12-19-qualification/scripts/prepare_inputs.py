"""Extract and verify the exact Git inputs used by the P07 qualification."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import tarfile


def prepare(lock_path, repo, target):
    lock = json.loads(lock_path.read_text())
    target.mkdir(parents=True, exist_ok=False)
    for name, origin in lock["git_inputs"].items():
        revision = origin["commit"]
        if origin["git_path"]:
            revision += ":" + origin["git_path"]
        data = subprocess.run(["git", "-C", str(repo), "archive", revision], check=True,
                              stdout=subprocess.PIPE).stdout
        folder = target / name
        folder.mkdir()
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
            archive.extractall(folder, filter="data")
        for entry in origin["files"]:
            actual = (folder / entry["path"]).read_bytes()
            if len(actual) != entry["bytes"] or sha256(actual).hexdigest() != entry["sha256"]:
                raise ValueError(f"{name}/{entry['path']}: octets différents du verrou")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    prepare(Path(__file__).resolve().parents[1] / "input_lock.json", args.repo, args.target)
