"""Verify what entered the P06 annual allocation, then audit a bounded settlement."""
from collections import Counter
from copy import deepcopy

from economy import settlement
from profile import right


DONOR, RECIPIENT = "workshop", "public-bio"
UNIT = "fixture-credit"


def allocate(requests, budget, priority):
    remaining = budget
    actual = {}
    for key in priority:
        assert type(requests[key]) is int and requests[key] >= 0
        actual[key] = min(remaining, requests[key])
        remaining -= actual[key]
    return actual | {"unspent": remaining}


def match(on, off):
    debit, credit = off[DONOR] - on[DONOR], on[RECIPIENT] - off[RECIPIENT]
    return {"debit": debit, "credit": credit, "matched": max(0, min(debit, credit))}


def commit_transfer(book, event, version, year, amount, *, recognized=True, revoked=None):
    if event in book["seen"]:
        raise ValueError("duplicate event")
    if version != book["version"]:
        raise ValueError("stale book version")
    if not right("chair", "fund", "N", RECIPIENT, year, recognized=recognized, revoked=revoked):
        raise ValueError("missing effective G mandate")
    balances = {(key, UNIT): value for key, value in book["balances"].items()}
    carried = settlement(balances, DONOR, RECIPIENT, UNIT, amount)
    after = {key: carried[key, UNIT] for key in book["balances"]}
    return {"version": version + 1, "seen": [*book["seen"], event], "balances": after}


def journal(seed, year, neutral, actual, transfer):
    before = {"version": 0, "seen": [], "balances": neutral}
    event = f"P06.fixture.transfer/{seed}/{year}"
    after = before
    if transfer:
        after = commit_transfer(before, event, 0, year, transfer)
    residual = {key: actual[key] - after["balances"][key] for key in actual}
    assert sum(residual.values()) == 0
    assert {key: after["balances"][key] + residual[key] for key in actual} == actual
    return {"event": event if transfer else None, "unit": UNIT, "amount": transfer,
            "before": before, "after": after, "other_allocation_deltas": residual}


def verify_finance(corpus, seeds, config, fixture):
    rows = []
    paired_patterns, same_state_patterns = Counter(), Counter()
    budget = fixture["annual_credits"]
    priority = config["priority"]
    nominal = fixture["biology_transfer"]
    for seed in seeds:
        experiment = corpus[config["scenario"], seed]["budget"]
        reference = corpus[config["comparison"], seed]["budget"]
        assert len(experiment) == len(reference) == 200
        for year in range(*config["years"]):
            control, treated = reference[year], experiment[year]
            assert control["year"] == treated["year"] == year
            assert control["biology_transfer"] == 0 and treated["biology_transfer"] == nominal
            assert right("chair", "fund", "N", RECIPIENT, year)
            books = []
            for entry in (control, treated):
                observed = entry["allocation"] | {"unspent": entry["unspent"]}
                assert sum(observed.values()) + entry["education"] == budget
                assert observed == allocate(entry["requested"], budget - entry["education"], priority)
                books.append(observed)
            off, on = books
            # Both affected active demands stay strictly positive after the nominal policy.
            assert fixture["projects"] and next(p["credits"] for p in fixture["projects"] if p["id"] == DONOR) > nominal
            requests = dict(treated["requested"])
            if requests[DONOR]:
                requests[DONOR] += nominal
            if requests[RECIPIENT]:
                requests[RECIPIENT] -= nominal
            same_state_off = allocate(requests, budget - treated["education"], priority)
            paired, held = match(on, off), match(on, same_state_off)
            assert held["matched"] <= nominal
            paired_patterns[paired["debit"], paired["credit"]] += 1
            same_state_patterns[held["debit"], held["credit"]] += 1
            rows.append({"seed": seed, "year": year, "nominal": nominal, "worlds_paired": paired,
                         "same_state": held, "published_reference": off, "published_policy": on,
                         "neutral_demands_same_state": requests,
                         "fixture_settlement": journal(seed, year, same_state_off, on, held["matched"])})
    assert rows and any(row["same_state"]["matched"] > 0 for row in rows)
    checks = negative_controls()
    def metrics(mode, patterns):
        return {"exact_two_sided": sum(row[mode]["debit"] == row[mode]["credit"] == nominal for row in rows),
                "positive_matched_periods": sum(row[mode]["matched"] > 0 for row in rows),
                "matched_fixture_credits": sum(row[mode]["matched"] for row in rows),
                "patterns": [{"debit": d, "credit": c, "periods": n} for (d, c), n in sorted(patterns.items())]}
    return rows, {"periods": len(rows), "nominal_per_period": nominal,
                  "worlds_paired": metrics("worlds_paired", paired_patterns),
                  "same_state": metrics("same_state", same_state_patterns), "negative_controls": checks}


def negative_controls():
    before = {"version": 3, "seen": [], "balances": {DONOR: 2, RECIPIENT: 1, "unspent": 4}}
    preserved = deepcopy(before)
    after = commit_transfer(before, "accepted", 3, 5, 2)
    assert after["balances"] == {DONOR: 0, RECIPIENT: 3, "unspent": 4}
    scenarios = [
        ("rights_unknown", before, {}, {"recognized": False}),
        ("rights_revoked", before, {}, {"revoked": 5}),
        ("stale_version", before, {"version": 2}, {}),
        ("insufficient_donor", before, {"amount": 3}, {}),
        ("duplicate", after, {"event": "accepted", "version": 4}, {}),
    ]
    outputs = []
    for label, book, changes, permission in scenarios:
        snapshot = deepcopy(book)
        params = {"event": "new", "version": 3, "year": 5, "amount": 2} | changes | permission
        try:
            commit_transfer(book, **params)
        except ValueError as exc:
            assert book == snapshot
            outputs.append({"name": label, "result": str(exc), "unchanged": True})
        else:
            raise AssertionError(f"Expected refusal: {label}")
    assert before == preserved
    assert match({DONOR: 1, RECIPIENT: 1}, {DONOR: 3, RECIPIENT: 1})["matched"] == 0
    assert match({DONOR: 1, RECIPIENT: 3}, {DONOR: 1, RECIPIENT: 1})["matched"] == 0
    outputs.extend([{"name": label, "matched": 0} for label in ("only_debit", "only_credit")])
    return outputs
