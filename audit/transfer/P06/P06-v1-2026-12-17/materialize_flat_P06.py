#!/usr/bin/env python3
"""Materialize only the manifest-listed P06 attachments, no business execution."""
import argparse, hashlib, json, shutil
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("source", type=Path)
p.add_argument("destination", type=Path)
a=p.parse_args()
src=a.source.resolve(); dst=a.destination.resolve()
assert dst.name == "P06-v1-2026-12-17", "Preserve transfer directory name"
assert not dst.exists(), "Use a fresh destination"
manifest=src/"LH_P06_input_manifest_v1.json"
m=json.loads(manifest.read_bytes())
def h(path): return hashlib.sha256(path.read_bytes()).hexdigest()
lock=src/m["lock"]
assert h(lock)==m["lock_sha256"]
for row in m["attachments"]:
    n=row["attachment_name"]
    assert Path(n).name==n and not (src/n).is_symlink()
    f=src/n
    assert f.stat().st_size==row["size_bytes"] and h(f)==row["sha256"], n
dst.mkdir(parents=True)
for n in [manifest.name,m["lock"],*[x["attachment_name"] for x in m["attachments"]]]:
    shutil.copyfile(src/n,dst/n)
print(json.dumps({"preparation":"PREPARED","status":"INPUTS_UNVERIFIED","files":len(m["attachments"]),"manifest_sha256":h(dst/manifest.name)},indent=2))
