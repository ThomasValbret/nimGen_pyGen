"""Reconcile P06 artifacts and execute only the scoped complement."""
from argparse import ArgumentParser
import difflib
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def archive_status(j_reference):
    pilot = ROOT / "pilot"
    inventory = read(pilot / "original/manifest.json")["files"]
    lookup = {"work": pilot / "source", "raw": pilot / "raw", "inputs": j_reference}
    for row in inventory:
        location, _, rel = row["path"].partition("/")
        if location == "inputs":
            owner, _, rel = rel.partition("/")
            assert owner == "p05j"
        path = lookup[location] / rel if rel else pilot / "original" / location
        data = path.read_bytes()
        assert len(data) == row["bytes"], row["path"]
        assert sha256(data).hexdigest() == row["sha256"], row["path"]
    lock = read(pilot / "original/input_lock.json")
    assert sha256((pilot / "original/recipe.json").read_bytes()).hexdigest() == lock["approval"]
    received_raw = sorted((pilot / "raw").iterdir())
    assert {file.name for file in received_raw} == {
        Path(row["path"]).name for row in inventory if row["path"].startswith("raw/")
    }
    assert len(received_raw) == 6
    return {"source_recipe_commit": lock["recipe"]["commit"], "original_manifest_verified": len(inventory),
            "raw": [{"file": x.name, "bytes": x.stat().st_size, "sha256": sha256(x.read_bytes()).hexdigest()}
                    for x in received_raw]}


def endpoint(row, horizon):
    events = [e for e in row["events"] if e["project"] == "terminal" and e["year"] < horizon]
    candidates = [e["year"] for e in events if e["stage"] == "candidate"]
    return {
        "first_candidate_year": min(candidates) if candidates else None,
        "candidate_count": len(candidates),
        "corroborations": sum(e["stage"] == "corroborated" for e in events),
        "adoption_sites": sorted(e["site"] for e in events if e["stage"] == "adopted"),
        "credits": sum(b["allocation"]["terminal"] for b in row["budget"][:horizon]),
        "service_years": {site: service_years(events, site, horizon) for site in ("N", "S")},
    }


def service_years(events, site, horizon):
    changes = {e["year"]: e["available_service"] for e in events if e["stage"] == "service" and e["site"] == site}
    total, active = 0, False
    for year in range(horizon):
        active = changes.get(year, active)
        total += active
    return total


def terminal_trial(corpus, spec, contrast):
    from campaign_variant import portfolio
    from profile import crossing

    off_factor, on_factor = Fraction(contrast["control_factor"]), Fraction(contrast["exposed_factor"])
    counterfactuals, trace_rows, comparisons = [], [], []
    stock = {"remaining": "9/8", "elapsed": "0", "event_time": None}
    assert crossing(stock, 1, on_factor)["event_time"] == "9/10"
    assert crossing(stock, 1, off_factor)["event_time"] is None
    for scenario in contrast["scenarios"]:
        for seed in spec["seeds"]:
            off_trace, on_trace = [], []
            off = portfolio(seed, scenario, spec, terminal_rate_factor=off_factor, terminal_trace=off_trace)
            on = portfolio(seed, scenario, spec, terminal_rate_factor=on_factor, terminal_trace=on_trace)
            assert on == corpus[scenario, seed], (scenario, seed, "parent non-reproduction")
            for arm, factor, trace in (("off", off_factor, off_trace), ("on", on_factor, on_trace)):
                for entry in trace:
                    effective = Fraction(entry["effective_rate"])
                    assert entry["credits"] > 0
                    assert effective == Fraction(entry["base_rate"]) * (
                        factor if entry["prior_workshop_service"] else 1)
                    trace_rows.append({"scenario": scenario, "seed": seed, "arm": arm, **entry})
            assert [e for e in on["events"] if e["project"] != "terminal"] == [
                e for e in off["events"] if e["project"] != "terminal"]
            for a, b in zip(on["snapshots"], off["snapshots"], strict=True):
                assert a["skills"] == b["skills"]
                assert all(a["projects"][k] == b["projects"][k] for k in a["projects"] if k != "terminal")
            if not any(t["prior_workshop_service"] for t in on_trace + off_trace):
                assert on == off
            off_by_interval = {(t["year"], t["attempt"]): t for t in off_trace}
            for horizon in contrast["horizons"]:
                shared = [t for t in on_trace if t["year"] < horizon and
                          (t["year"], t["attempt"]) in off_by_interval]
                exposed = [t for t in shared if t["prior_workshop_service"]]
                for t in shared:
                    other = off_by_interval[t["year"], t["attempt"]]
                    assert [t[k] for k in ("base_rate", "prior_workshop_service")] == [
                        other[k] for k in ("base_rate", "prior_workshop_service")]
                left, right = endpoint(off, horizon), endpoint(on, horizon)
                late, early = left["first_candidate_year"], right["first_candidate_year"]
                assert late is None or (early is not None and early <= late)
                comparisons.append({"scenario": scenario, "seed": seed, "horizon": horizon,
                                    "off": left, "on": right, "common_exposed_intervals": len(exposed)})
            counterfactuals.append({"scenario": scenario, "seed": seed, "off": off, "on": on})
    assert any(row["common_exposed_intervals"] for row in comparisons)
    def summarize(rows):
        return {"pairs": len(rows), "common_exposed_intervals": sum(row["common_exposed_intervals"] for row in rows),
                "pairs_with_exposure": sum(row["common_exposed_intervals"] > 0 for row in rows),
                "first_candidate_earlier": sum(row["off"]["first_candidate_year"] is not None and
                    row["on"]["first_candidate_year"] < row["off"]["first_candidate_year"] for row in rows),
                "first_candidate_only_on": sum(row["off"]["first_candidate_year"] is None and
                    row["on"]["first_candidate_year"] is not None for row in rows),
                "candidate_count_delta": sum(row["on"]["candidate_count"] - row["off"]["candidate_count"] for row in rows),
                "corroboration_count_delta": sum(row["on"]["corroborations"] - row["off"]["corroborations"] for row in rows),
                "service_years_delta": {site: sum(row["on"]["service_years"][site] - row["off"]["service_years"][site]
                    for row in rows) for site in ("N", "S")}}
    summary = {scenario: {str(h): summarize([row for row in comparisons if row["scenario"] == scenario and
               row["horizon"] == h]) for h in contrast["horizons"]} for scenario in contrast["scenarios"]}
    return comparisons, counterfactuals, trace_rows, summary


def main():
    parser = ArgumentParser()
    for name in ("p06", "p05j", "p05f", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    base, j, f = args.p06.resolve(), args.p05j.resolve(), args.p05f.resolve()
    sys.path[1:1] = [str(base / "scripts"), str(j), str(f)]
    from finance import verify_finance
    from profile import canonical

    config = read(ROOT / "tech_campaign_specs/preregistration.json")
    published_spec = read(base / "tech_campaign_specs/preregistration.json")
    # Reject offsets against a different source tree or type of prior fixture.
    actual_diff = "".join(difflib.unified_diff(
        (base / "scripts/campaign.py").read_text().splitlines(keepends=True),
        (ROOT / "scripts/campaign_variant.py").read_text().splitlines(keepends=True),
        fromfile="P06-v2/scripts/campaign.py", tofile="scripts/campaign_variant.py"))
    assert actual_diff == (ROOT / "tech_campaign_specs/campaign.diff").read_text()
    with gzip.open(base / "evidence/python/raw/trajectories.jsonl.gz", "rt", encoding="utf-8") as source:
        corpus = {(row["scenario"], row["seed"]): row for row in map(json.loads, source)}
    assert len(corpus) == 240
    history = archive_status(j)
    ports = (base / "open_ports.jsonl").read_bytes()
    historic = [row for row in map(json.loads, ports.splitlines()) if row["status"] == "OPEN"]
    assert len(historic) == 32 and len({row["uid"] for row in historic}) == 32
    assert all(not row["enforce_runtime"] and row["binding"] is None and row["authority_key"] is None
               for row in historic)
    assert (ROOT / "g2_delta.jsonl").stat().st_size == 0
    finance_rows, finance = verify_finance(corpus, published_spec["seeds"], config["financing"], published_spec["fixture"])
    observations, pairs, trace, terminal = terminal_trial(corpus, published_spec, config["terminal"])
    summary = {"terminal": terminal, "financing": finance, "pilot": history, "open_historic_ports": len(historic),
               "parent_open_ports_sha256": sha256(ports).hexdigest(), "scientific_status": "PARTIAL_SYNTHETIC"}
    args.out.mkdir()
    for name, output in (("summary", summary), ("financing", finance_rows), ("terminal-paired", observations)):
        save(args.out / f"{name}.json", output)
    for name, output in (("terminal-trajectories", pairs), ("terminal-active-intervals", trace)):
        with (args.out / f"{name}.jsonl.gz").open("xb") as file, gzip.GzipFile(
                filename="", fileobj=file, mode="wb", mtime=0) as target:
            for row in output:
                target.write((canonical(row) + "\n").encode())
    print(canonical(summary))


if __name__ == "__main__":
    main()
