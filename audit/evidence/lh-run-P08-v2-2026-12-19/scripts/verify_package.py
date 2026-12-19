"""Check P08 v2 from an independent checkout and emit a machine-readable receipt."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from native_python import run
from store import state_hash

root=Path(sys.argv[1]).resolve()

def read(n):
    return json.loads((root/n).read_bytes())

def sha(path):
    return sha256(path.read_bytes()).hexdigest()

manifest=read("manifest.json")
listed=manifest["files"]
assert len({r["path"] for r in listed})==len(listed)
actual={str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}-{"manifest.json"}
assert actual=={r["path"] for r in listed}
for row in listed:
    path=root/row["path"]
    assert path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root)
    assert path.stat().st_size==row["bytes"] and sha(path)==row["sha256"]
raw=read("evidence/raw/checks.json")
assert all(r["pass"] for r in raw)
gate=read("gate_receipt.json")
assert len(raw)==gate["scoped_controls"]["passed"]
report=read("input_lock.json")["report"]
assert sha(root/"analysis_pass1.md")==report["sha256"]
assert sha(next(root.glob("LH_P08*analysis_pass1*v1*.md")))==report["sha256"]
observed=state_hash(run(read("evidence/raw/native_packet.json")))
data=read("evidence/raw/native_runs.json")
matches=[r for r in data["runs"] if r["target"].startswith("boundary-") and r["expected"]==observed]
assert matches and all(r["normalized_hash"]==observed for r in matches)
candidate=read("evidence/raw/p07_inquiry.json")
assert candidate["past_receipt"]["tick"]+48==candidate["intent"]["time"]
assert candidate["answer"]["tick"]<candidate["receipt"]["tick"]
assert candidate["continuous_hash"]==candidate["restored_hash"]
print(json.dumps({"instructions_version":"0.0.6","verified_files":len(listed),"with_manifest":len(actual)+1,
                  "manifest_sha256":sha(root/"manifest.json"),"same_report_sha256":report["sha256"],
                  "passing_controls":len(raw),"rerun_normalized_patch_hash":observed,
                  "matching_saved_native_and_python_results":len(matches),
                  "p07_inquiry_fixture_validated":True,"production_scientific_status":"PARTIAL"},indent=2))
