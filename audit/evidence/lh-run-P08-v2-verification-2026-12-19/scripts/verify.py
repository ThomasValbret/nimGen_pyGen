"""Verify the sealed package and its deterministic comparisons from an independent checkout."""
from hashlib import sha256
import json
from pathlib import Path
import sys

root, published = (Path(arg).resolve() for arg in sys.argv[1:3])
old = published / "evidence/raw"
replay = root / "evidence/parent_replay"


def read(base, name):
    return json.loads((base / name).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def projection(path, excluded):
    rows = json.loads(path.read_bytes())
    for row in rows:
        for field in ("storage_before", "storage_after_compaction"):
            if field in row:
                del row[field]["physical_allocated_bytes"]
    return [{k: v for k, v in row.items() if k not in excluded} for row in rows]


def verify_inventory():
    rows = read(root, "manifest.json")["files"]
    paths = {r["path"] for r in rows}
    assert len(paths) == len(rows)
    assert paths == {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} - {"manifest.json"}
    for row in rows:
        path = root / row["path"]
        assert path.resolve().is_relative_to(root) and not path.is_symlink()
        assert path.stat().st_size == row["bytes"] and digest(path) == row["sha256"]
    return len(rows)


def verify_replay():
    exact = ["checks.json", "crash_trials.json", "p05j_commands.json",
             "p05j_original_traces.json", "p06.json", "p07_counterexample.json"]
    assert all((old / f).read_bytes() == (replay / f).read_bytes() for f in exact)
    compared = {}
    for family, remove in {
        "horizon_runs.json": {"cpu_per_365d", "cpu_s", "exec", "peak_rss_kib", "wall_s"},
        "storage_benchmark_raw.json": {"duration", "vectors", "rss_start_kib", "rss_peak_kib", "compaction_ns"},
        "p07_benchmark_raw.json": {"action_time", "commit_time", "view_time", "warm_reopen", "process_peak_rss_kib"},
    }.items():
        original, candidate = [projection(p / family, remove) for p in (old, replay)]
        assert original == candidate, family
        compared[family] = len(candidate)
    old_inquiry, new_inquiry = [read(p, "p07_inquiry.json") for p in (old, replay)]
    for item in (old_inquiry, new_inquiry):
        del item["benchmark"], item["timing_single_examples"]
    assert old_inquiry == new_inquiry
    assert new_inquiry["continuous_hash"] == new_inquiry["restored_hash"]
    assert new_inquiry["answer"]["tick"] < new_inquiry["receipt"]["tick"]
    assert new_inquiry["intent"]["time"] - new_inquiry["past_receipt"]["tick"] == 48
    p06_comparisons = [read(path, "p06v2.json") for path in (old, replay)]
    for data in p06_comparisons:
        for sample in data["samples"]:
            del sample["create_full_anchor_checkpoint_ns"], sample["reopen_and_owner_pending_hash_ns"]
    assert p06_comparisons[0] == p06_comparisons[1]
    native = read(root / "evidence/raw", "native_runs.json")
    assert len(native["builds"]) == 8 and all(b["exit"] == 0 for b in native["builds"])
    assert len(native["runs"]) == 19 and all(r["normalized_hash"] == r["expected"] for r in native["runs"])
    original_native = read(old, "native_runs.json")
    expectations = {r["target"]: r["normalized_hash"] for r in original_native["runs"]}
    for item in native["runs"]:
        reference = item["target"].replace("clang", "gcc")
        assert item["normalized_hash"] == expectations[reference]
    return exact, compared


files = verify_inventory()
receipt = read(root, "import.json")
for alias in receipt["copies"]:
    assert (root / alias).stat().st_size == receipt["bytes"]
    assert digest(root / alias) == receipt["sha256"]
assert digest(published / "analysis_pass1.md") == receipt["historical_v1"]["sha256"]
assert (root / "benchmark_P08.csv").read_bytes() == (root / "evidence/raw/benchmark_P08.csv").read_bytes()
raw = read(root / "evidence/raw", "campaign_receipt.json")
assert raw["checks_total"] == raw["checks_passed"] == 264
checks = read(root / "evidence/raw", "checks.json")
assert len(checks) == 264 and all(c["pass"] and c["actual"] == c["expected"] for c in checks)
assert raw["pairs"] == 96 and raw["runs"] == 192 and raw["local_market_trials"] == 14
assert read(root / "evidence/source_witnesses", "p05f_export19_replay.json")["cached_flag_ablation"] == 9
exact, projections = verify_replay()
print(json.dumps({"manifest_entries": files, "manifest_sha256": digest(root / "manifest.json"),
                  "report_sha256": receipt["sha256"], "parent_exact_files": exact,
                  "deterministic_projection_counts": projections, "additional_checks": len(checks),
                  "parent_checks": len(read(replay, "checks.json")), "native_runs": 19,
                  "scientific_status": "PARTIAL"}, indent=2))
