"""Measure additive P08 v2 cases with pinned parent code and evidence."""
from collections import Counter
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import random
from shutil import which
import sqlite3
from statistics import median
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PARENTS = ROOT.parent / "inputs"
PARENT = PARENTS / "parent"
sys.path.insert(0, str(PARENT / "scripts"))

from bench2 import quantile, summarise
from campaign_v2 import native_run
from contention import run as contention


def load(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


def profile(row):
    return row["state_hash"], row["query_hash"], row["rows"], row["suffix_rows"], row["counts"]


def measure(plan, raw_cases, scratch, out, check):
    runs = []
    inference = []
    all_pairs = []
    shapes = [plan["base"]] + [plan["base"] | over for over in plan["sensitivity"]]
    for index, shape in enumerate(shapes):
        repetitions = plan["reference_repetitions_per_seed" if index == 0
                           else "sensitivity_repetitions_per_seed"]
        pair_ratios = []
        shape_runs = []
        for ordinal, seed in enumerate(plan["seed_order"]):
            ratios = []
            for block in range(repetitions):
                order = plan["variants"][::(-1 if (index + ordinal + block) % 2 else 1)]
                pair = {}
                for variant in order:
                    db = scratch / f"{shape['name']}-{variant}-{seed}-{block}.sqlite"
                    args = {"shape": shape, "seed": seed, "variant": variant}
                    child = subprocess.run([sys.executable, "-B", str(PARENT / "scripts/bench2.py"),
                                            json.dumps(args), str(raw_cases), str(db)],
                                           check=True, capture_output=True, timeout=100)
                    row = json.loads(child.stdout) | {"block": block, "pair_order": order}
                    shape_runs.append(row)
                    pair[variant] = row
                    db.unlink()
                first, second = (pair[key] for key in plan["variants"])
                check(f"pair/{shape['name']}/{seed}/{block}", profile(first), profile(second))
                values = {
                    "delta_cpu": sum(second["vectors"]["delta_cpu_ns"]) / sum(first["vectors"]["delta_cpu_ns"]),
                    "total_cpu": second["duration"]["cpu_ns"] / first["duration"]["cpu_ns"],
                    "wall": second["duration"]["wall_ns"] / first["duration"]["wall_ns"],
                }
                ratios.append(values)
                all_pairs.append({"shape": shape["name"], "seed": seed, "block": block} | values)
            pair_ratios.append({key: median(r[key] for r in ratios) for key in ratios[0]})
        for metric in pair_ratios[0]:
            values = [row[metric] for row in pair_ratios]
            rng = random.Random(1908 + index)
            draws = [median(rng.choices(values, k=len(values))) for _ in range(4000)]
            inference.append({"shape": shape["name"], "metric": metric,
                              "numerator": "business", "denominator": "diff",
                              "n_seed_blocks": len(values), "runs_per_seed": repetitions,
                              "median": median(values), "min": min(values), "max": max(values),
                              "bootstrap_95": [quantile(draws, 0.025), quantile(draws, 0.975)]})
        runs.extend(shape_runs)
        print(shape["name"], len(shape_runs), flush=True)
    save(out / "storage_raw.json", runs)
    save(out / "paired_inference.json", {"within_seed_pairs": all_pairs, "summary": inference})
    limits = {"storage": {"commit_p95_min": 100, "commit_p99_min": 10000}}
    summaries = [summarise([row for row in runs if row["shape"] == shape and row["variant"] == variant],
                           limits) | {"edges": shape["detail"] * shape["degree"]}
                 for shape in shapes for variant in plan["variants"]]
    with (out / "benchmark_P08.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in summaries for k in row)))
        writer.writeheader()
        writer.writerows(summaries)
    return len(runs), len(all_pairs)


def main():
    out = ROOT / "evidence"
    out.mkdir()
    scratch = ROOT.parent / "scratch"
    scratch.mkdir()
    plan = load(ROOT / "preregistration.json")
    cases = PARENT / "evidence/raw/p05j_commands.json"
    executable = {}
    for tool in ("gcc", "clang", "nim"):
        executable[tool] = (subprocess.check_output([tool, "--version"], text=True).splitlines()[0]
                            if which(tool) else None)
    save(out / "environment.json", {"machine": platform.machine(), "platform": platform.platform(),
         "python": platform.python_version(), "sqlite": sqlite3.sqlite_version, "tools": executable,
         "cpu_affinity": sorted(os.sched_getaffinity(0)), "cpu_max": Path("/sys/fs/cgroup/cpu.max").read_text().strip(),
         "memory_max": Path("/sys/fs/cgroup/memory.max").read_text().strip(),
         "filesystem": subprocess.check_output(["stat", "-f", "-c", "%T", str(ROOT)], text=True).strip(),
         "protocol_sha256": sha256((ROOT / "preregistration.json").read_bytes()).hexdigest(),
         "source_commands_sha256": sha256(cases.read_bytes()).hexdigest()})
    checks = []

    def check(name, actual, expected):
        checks.append({"test": name, "actual": actual, "expected": expected, "pass": actual == expected})

    runs, pairs = measure(plan, cases, scratch, out, check)
    results = contention(PARENTS / "p05j", scratch, check)
    save(out / "contention.json", results)
    print("market", dict(Counter(x["winner"] for x in results["local_trials"])), flush=True)
    native_plan = {"shapes": [{"name": "published-native", "detail": 20, "anchors": 4,
                              "cohorts": 4, "degree": 2, "circuit_lanes": 3, "epochs": 3}],
                   "seeds": [17], "native": plan["native"]}
    native = native_run(native_plan, {"p05j": PARENTS / "p05j"}, load(cases), scratch, out, check)
    save(out / "checks.json", checks)
    save(out / "campaign_receipt.json", {"runs": runs, "pairs": pairs, "local_market_trials": 14,
         "native": native, "checks_passed": sum(row["pass"] for row in checks), "checks_total": len(checks)})
    if not all(row["pass"] for row in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
