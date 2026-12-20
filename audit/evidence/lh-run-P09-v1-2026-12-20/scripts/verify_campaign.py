"""Verify the sealed campaign and compare normalized results of a fresh replay."""
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys

package = Path(sys.argv[1]).resolve()


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def normalize(value):
    volatile = {"view_ns","operation_ns","cpu_s","wall_s","cpu_per_365d","peak_rss_kib",
                "parent_cpu_ns","wall_ns","python_process_peak_kib","children_cpu_user_s_cumulative",
                "environment"}
    if isinstance(value, dict):
        return {key:normalize(v) for key,v in value.items() if key not in volatile}
    if isinstance(value, list):
        return [normalize(v) for v in value]
    return value


def sqlite_dump(path):
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    with sqlite3.connect(uri, uri=True) as db:
        assert db.execute("pragma integrity_check").fetchall() == [("ok",)]
        return sorted(db.iterdump())


def operands_match(row):
    if row["test"] == "care/1111/stock_conservation":
        return Fraction(row["actual"]) == row["expected"]
    return row["actual"] == row["expected"]


manifest = read(package/"manifest.json")["files"]
names = {r["path"] for r in manifest}
assert len(names) == len(manifest)
assert names == {p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()} - {"manifest.json"}
for row in manifest:
    path=package/row["path"]
    assert path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(package)
    assert path.stat().st_size==row["bytes"] and digest(path)==row["sha256"]
gate=read(package/"gate_receipt.json")
assert gate["G3"]=="PARTIAL"
assert digest(package/"preregistration.json")==gate["protocol_sha256"]
report=read(package/"analysis_pass1.provenance.json")
for alias in report.get("files",[]):
    assert digest(package/alias)==report["sha256"]
assert read(package/"evidence/raw/gate_receipt.json")["sections"]==gate["sections"]
reference = package / "evidence/raw"
assert all(digest(package / name) == digest(reference / name) for name in (
    "invariant_receipts.json", "coverage_by_item.csv", "coverage_by_layer.csv", "campaign_metrics.csv"
))
receipts = read(package/"invariant_receipts.json")
sections = {row["section"]: row for row in gate["sections"]}
assert set(receipts) == set(sections)
for name,rows in receipts.items():
    assert all(r["pass"] and operands_match(r) for r in rows), name
    assert len(rows) == sections[name]["passed"] == sections[name]["total"], name
databases = {path.name: sqlite_dump(path) for path in reference.glob("*.sqlite")}
assert set(databases) == {"market-business.sqlite", "market-snapshot.sqlite", "civil.sqlite"}
with (package/"coverage_by_item.csv").open(newline="",encoding="utf-8") as file:
    rows=list(csv.DictReader(file))
    assert len({r["uid"] for r in rows})==3632
    assert sum(r["g2_status"]=="R_PROTECTED_BASELINE" for r in rows)==158

addendum=package/"evidence/p07-v2-addendum"
recent=read(addendum/"p07_recent_receipt.json")
assert recent["agenda_checks"] == read(addendum/"agenda.json")["passed"] == 38
assert recent["agenda_sha256"] == digest(addendum/"agenda.json")
refusals=recent["same_published_vacancy_refusals"]
assert len(refusals) == 2 and refusals[0]["actors"] == refusals[1]["actors"][::-1]
assert all(row["before"] == row["after"] and row["tick"] == 0 for row in refusals)
assert recent["single_candidate"]["admitted"]
verified={"manifest_entries":len(manifest),"manifest_sha256":digest(package/"manifest.json"),
          "protocol_sha256":gate["protocol_sha256"],"report":report.get("status"),
          "report_sha256":report.get("sha256"),"G3":gate["G3"],"sections":gate["sections"],
          "checks":sum(row["passed"] for row in gate["sections"])}
if len(sys.argv)>2:
    rerun=Path(sys.argv[2]).resolve()
    assert digest(package/"input_lock.json") == digest(rerun.parents[1]/"input_lock.json")
    names=sorted(p.name for p in reference.glob("*.json"))
    for name in names:
        assert normalize(read(reference/name))==normalize(read(rerun/name)),name
    exact=sorted(p.name for p in reference.glob("*.gz")) + ["coverage_by_item.csv","coverage_by_layer.csv"]
    for name in exact:
        assert digest(reference/name)==digest(rerun/name),name
    for name, dump in databases.items():
        assert dump == sqlite_dump(rerun / name), name
    for folder in ("j-rerun", "p06-rerun"):
        owner_files = sorted((package / "evidence/owner_replays" / folder).iterdir())
        actual = rerun.parents[1] / folder
        assert {file.name for file in owner_files} == {file.name for file in actual.iterdir()}, folder
        for file in owner_files:
            assert digest(file) == digest(actual / file.name), file.name
            exact.append(f"{folder}/{file.name}")
    verified.update({"fresh_replay":True,"normalized_files":names,"byte_identical_files":exact,
                     "sqlite_logical_matches":sorted(databases)})
if len(sys.argv)>3:
    supplemental_rerun=Path(sys.argv[3]).resolve()
    for name in ("agenda.json", "p07_recent_receipt.json"):
        assert digest(addendum/name) == digest(supplemental_rerun/name)
    assert digest(addendum/"input_lock.json") == digest(supplemental_rerun.parent/"input_lock.json")
    verified["fresh_p07_v2_addendum"] = True
print(json.dumps(verified,ensure_ascii=False,indent=2,sort_keys=True))
