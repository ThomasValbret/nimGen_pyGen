"""Verify the exact recovered P04 payload without modifying it."""
import hashlib,json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]/"recovery"/"local_2026-12-16"
m=json.loads((root/"manifest.json").read_text())
for e in m["files"]:
    b=(root/e["path"]).read_bytes()
    assert len(b)==e["bytes"], e["path"]
    assert hashlib.sha256(b).hexdigest()==e["sha256"], e["path"]
    assert hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==e["git_blob_sha"],e["path"]
assert len(m["files"])==33
assert len([p for p in root.rglob("*") if p.is_file()])==34
print("PASS: 33 manifest entries; 34 files including manifest")
