"""Evaluate the frozen P08 recipe and keep raw outputs of any failed dimension."""
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import subprocess
import sys
import traceback

import bench
import exercise

ROOT = Path(__file__).resolve().parent


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def command(argv, cwd, out, timeout=100):
    proc = subprocess.run(argv, cwd=cwd, capture_output=True, timeout=timeout)
    out.write_bytes(proc.stdout)
    out.with_suffix(".stderr").write_bytes(proc.stderr)
    return proc.returncode


def info(argv):
    exe = shutil.which(argv[0])
    if not exe:
        return None
    proc = subprocess.run(argv, capture_output=True, timeout=8)
    return {"tool": exe, "exit": proc.returncode,
            "version": (proc.stdout + proc.stderr).decode(errors="replace").strip()}


def attempt(name, out, work, failures):
    try:
        return work()
    except Exception as exc:
        (out / f"{name}-exception.log").write_text(traceback.format_exc())
        failures.append({"subsystem": name, "error": str(exc)})
        return {"error": str(exc)}


def run():
    out = ROOT / "evidence"
    out.mkdir(exist_ok=False)
    scratch = ROOT.parent / "scratch"
    scratch.mkdir(exist_ok=False)
    parents = ROOT.parent / "inputs"
    base, cohort, p05j = [parents / key for key in ("base", "p03b", "p05j")]
    platform_info = {"python": sys.version, "architecture": platform.machine(), "platform": platform.platform(),
                     "cpu_description": next((line.split(":", 1)[1].strip()
                          for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")), None),
                     "sqlite": sqlite3.sqlite_version, "logical_cpus": os.cpu_count(),
                     "compiler": {key: info([key, "--version"]) for key in ("gcc", "clang", "nim")},
                     "cwd_filesystem": info(["stat", "-f", "-c", "%T", str(ROOT)]),
                     "preregistration_sha256": sha(ROOT / "preregistration.json")}
    for name in ("cpu.max", "memory.max"):
        cgroup = Path("/sys/fs/cgroup") / name
        platform_info[name] = cgroup.read_text().strip() if cgroup.is_file() else None
    exercise.save(out / "environment.json", platform_info)
    failures = []

    def base_tests():
        result = command([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
                         base, out / "base-tests.stdout")
        if result:
            raise ValueError(f"BASE tests exited {result}")
        return {"exit_code": result}

    def integration():
        target = scratch / "p05j-replay"
        result = command([sys.executable, "-B", "scripts/run.py", str(target)],
                         p05j, out / "p05j-tests.stdout")
        expected = p05j / "evidence/raw"
        comparisons = {p.name: {"actual": sha(p), "expected": sha(expected / p.name)}
                       for p in sorted(target.iterdir()) if p.is_file()}
        for name, row in comparisons.items():
            row["equal"] = row["actual"] == row["expected"]
        produced = json.loads((target / "run_receipt.json").read_bytes())
        exercise.save(out / "p05j_replay.json", {"exit_code": result, "comparisons": comparisons, "run": produced})
        if result or len(comparisons) != 7 or not all(row["equal"] for row in comparisons.values()):
            raise ValueError("P05-J inherited replay drift")
        return {"comparison_files": len(comparisons), "checks": produced["passed"], "scenarios": produced["scenario_count"]}

    def native():
        ret = command([sys.executable, "-B", "b2_3/verify_nim.py"], cohort, out / "p03b-nim.json", timeout=140)
        encoded = json.loads((out / "p03b-nim.json").read_bytes())
        parent = json.loads((cohort / "b2_2/rng_receipt.json").read_bytes())
        passed, blocked, failed = [], [], []
        for config in encoded.get("runs", []):
            if config["status"] == "PASS":
                if config["sha256"] != parent["expected_sha256"]:
                    failed.append(config | {"reason": "upstream receipt hash mismatch"})
                else:
                    passed.append(config)
            elif config["status"] == "BLOCKED":
                blocked.append(config)
            else:
                failed.append(config)
        exercise.save(out / "p03b_native_scope.json", {"verifier_exit_code": ret,
                      "native_status": encoded["status"], "parent_word_hash": parent["expected_sha256"],
                      "passed_configurations": passed, "blocked_configurations": blocked,
                      "failed_configurations": failed, "general_D3": "OPEN"})
        if failed or not passed:
            raise ValueError("no passing native matrices or a native comparison failed")
        return {"passed_configurations": len(passed), "blocked_configurations": len(blocked),
                "cases_per_passing_configuration": passed[0]["cases"]}

    summary = {
        "instructions_version": "0.0.6",
        "base": attempt("base", out, base_tests, failures),
        "p05j": attempt("p05j", out, integration, failures),
        "persistence": attempt("persistence", out,
                    lambda: {"checks": exercise.run(base, p05j, out, scratch / "persistence")}, failures),
        "benchmark": attempt("benchmark", out,
                    lambda: bench.run(json.loads((ROOT / "preregistration.json").read_bytes()), out, scratch), failures),
        "nim": attempt("nim", out, native, failures),
        "failures": failures
    }
    exercise.save(out / "campaign_receipt.json", summary)
    print(json.dumps(summary, ensure_ascii=False))
    return not failures


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
