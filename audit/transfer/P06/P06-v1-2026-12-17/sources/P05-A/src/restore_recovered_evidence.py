"""Restore exact P05-A v1 evidence from checked XZ fragments; never overwrite differing files."""
import hashlib
import json
import lzma
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRANSPORT = ROOT / "recovery_transport"

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def verify(data, size, digest, blob=None):
    if len(data) != size or sha256(data) != digest:
        raise ValueError("Size or SHA-256 mismatch")
    if blob is not None and git_blob(data) != blob:
        raise ValueError("Git blob mismatch")

def main():
    m = json.loads((TRANSPORT / "manifest.json").read_text())
    if m["schema_version"] != 1 or m["codec"] != "xz":
        raise ValueError("Unsupported manifest")
    restored = []
    for item in m["files"]:
        chunks = []
        for part in item["parts"]:
            data = (TRANSPORT / part["name"]).read_bytes()
            verify(data, part["bytes"], part["sha256"], part["git_blob_sha"])
            chunks.append(data)
        packed = b"".join(chunks)
        verify(packed, item["compressed_bytes"], item["compressed_sha256"])
        data = lzma.decompress(packed)
        verify(data, item["bytes"], item["sha256"], item["git_blob_sha"])
        target = ROOT / item["destination"]
        if target.exists() and target.read_bytes() != data:
            raise FileExistsError(f"Refusing to overwrite {target}")
        restored.append((target, data))
    for target, data in restored:
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(data)
        print(f"PASS {target.relative_to(ROOT)} {sha256(data)}")

if __name__ == "__main__":
    main()
