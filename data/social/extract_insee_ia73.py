#!/usr/bin/env python3
"""Rebuild auditable fixtures from the primary INSEE HTML table extraction.

No observations are generated. Decimal strings preserve source precision.
Run: python extract_insee_ia73.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source_tables_insee_ia73.json"
RAW = json.loads(SOURCE.read_text(encoding="utf-8"))
TABLES = {table["figure"]: table for table in RAW["tables"]}
URL = RAW["source_url"]


def dec(value: str) -> Decimal:
    return Decimal(value.strip().replace(",", "."))


def cells(row: dict) -> list[str]:
    return [cell.strip() for cell in row["text"].split("|")]


def source_fields(figure: int, row: dict, label: str) -> dict:
    return {
        "source_url": URL,
        "source_figure": str(figure),
        "source_row_label": label,
        "extraction_line": str(row["line"]),
    }


def save_csv(filename: str, rows: list[dict]) -> None:
    assert rows, filename
    with (ROOT / filename).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


rank_rows = []
for row in TABLES[1]["rows"]:
    cs = cells(row)
    if len(cs) != 5 or not cs[0].isdigit():
        continue
    parent, mean, q25, median, q75 = cs
    rank_rows.append({
        "parent_income_ventile": parent,
        "child_income_mean_rank": mean,
        "child_income_q25_rank": q25,
        "child_income_median_rank": median,
        "child_income_q75_rank": q75,
        "rank_unit": "percentile_rank_0_to_100",
        "child_birth_year": "1990",
        "child_income_year": "2018",
        "parent_income_year": "2010",
        "evidence_type": "observational_conditional_summary",
        **source_fields(1, row, parent),
    })

mobility_rows = []
movement_rows = [row for row in TABLES[2]["rows"]
                 if cells(row)[0].startswith(("descend", "reste", "monte"))]
assert len(movement_rows) == 9
for delta, row in zip(range(-4, 5), movement_rows):
    cs = cells(row)
    assert len(cs) == 6
    for parent, value in enumerate(cs[1:], 1):
        child = parent + delta
        if value == "///":
            assert child < 1 or child > 5
            continue
        assert 1 <= child <= 5
        pct = dec(value)
        mobility_rows.append({
            "parent_income_quintile": str(parent),
            "child_income_quintile": str(child),
            "quintile_change": str(delta),
            "percentage_as_published": str(pct),
            "probability_as_published": str(pct / Decimal(100)),
            "parent_context_sum_pct": "",
            "quality_status": "",
            "ready_for_categorical_sampling": "",
            "child_birth_year": "1990",
            "child_income_year": "2018",
            "parent_income_year": "2010",
            "evidence_type": "observational_conditional_probability",
            **source_fields(2, row, cs[0]),
        })
mobility_rows.sort(key=lambda row: (int(row["parent_income_quintile"]),
                                   int(row["child_income_quintile"])))
context_sums = {
    str(parent): sum((dec(row["percentage_as_published"])
                     for row in mobility_rows
                     if row["parent_income_quintile"] == str(parent)), Decimal(0))
    for parent in range(1, 6)
}
for row in mobility_rows:
    total = context_sums[row["parent_income_quintile"]]
    row["parent_context_sum_pct"] = str(total)
    valid = total == Decimal(100)
    row["quality_status"] = ("published_context_sum_100" if valid else
                             "published_context_sum_inconsistent")
    row["ready_for_categorical_sampling"] = "true" if valid else "false"

risk_rows = []
group = None
for row in TABLES[3]["rows"]:
    cs = cells(row)
    if cs[0] and len(cs) > 1 and not any(cs[1:]):
        group = cs[0]
        continue
    if len(cs) != 4 or "," not in cs[1]:
        continue
    assert group
    label, rr, low, high = cs
    risk_rows.append({
        "context_variable_as_published": group,
        "category_as_published": label,
        "is_reference_category": "true" if "(Réf.)" in label else "false",
        "risk_ratio": str(dec(rr)),
        "ci95_low": str(dec(low)),
        "ci95_high": str(dec(high)),
        "effect_measure": "adjusted_relative_risk_modified_poisson",
        "outcome": "child_top40_given_parent_bottom40",
        "child_birth_year_min": "1989",
        "child_birth_year_max": "1992",
        "child_income_year": "2018",
        "parent_income_year": "2010",
        "evidence_type": "observational_adjusted_association",
        **source_fields(3, row, label),
    })

region_rows = []
for row in TABLES[4]["rows"]:
    cs = cells(row)
    if len(cs) != 2 or cs[0] in {"Région", "---"}:
        continue
    region, value = cs
    missing = value == "données insuffisantes"
    pct = None if missing else dec(value)
    region_rows.append({
        "region_2010_as_published": region,
        "upward_mobility_pct": "" if missing else str(pct),
        "upward_mobility_probability": "" if missing else str(pct / Decimal(100)),
        "missing_reason": value if missing else "",
        "outcome": "child_quintile5_given_parent_quintile1",
        "child_birth_year_min": "1989",
        "child_birth_year_max": "1992",
        "child_income_year": "2018",
        "parent_income_year": "2010",
        "region_year": "2010",
        "evidence_type": "observational_conditional_probability",
        **source_fields(4, row, region),
    })

# Only structural and source-consistency checks: no invented sampling errors.
assert len(rank_rows) == 20
assert sorted(int(row["parent_income_ventile"]) for row in rank_rows) == list(range(1, 21))
for row in rank_rows:
    qs = [int(row[name]) for name in ("child_income_q25_rank", "child_income_median_rank", "child_income_q75_rank")]
    assert 0 <= qs[0] <= qs[1] <= qs[2] <= 100
    assert 0 <= int(row["child_income_mean_rank"]) <= 100
assert len(mobility_rows) == 25
assert len({(row["parent_income_quintile"], row["child_income_quintile"]) for row in mobility_rows}) == 25
assert all(Decimal(0) <= dec(row["probability_as_published"]) <= Decimal(1) for row in mobility_rows)
assert len(risk_rows) == 35
assert len({row["context_variable_as_published"] for row in risk_rows}) == 8
assert sum(row["is_reference_category"] == "true" for row in risk_rows) == 8
for row in risk_rows:
    assert Decimal(0) < dec(row["ci95_low"]) <= dec(row["risk_ratio"]) <= dec(row["ci95_high"])
assert len(region_rows) == 13
assert sum(bool(row["missing_reason"]) for row in region_rows) == 1
assert all(Decimal(0) <= dec(row["upward_mobility_probability"]) <= Decimal(1)
           for row in region_rows if not row["missing_reason"])

datasets = {
    "insee_ia73_fig1_income_rank_by_parent_ventile.csv": rank_rows,
    "insee_ia73_fig2_income_mobility_quintiles.csv": mobility_rows,
    "insee_ia73_fig3_adjusted_relative_risks.csv": risk_rows,
    "insee_ia73_fig4_upward_mobility_by_region.csv": region_rows,
}
for filename, rows in datasets.items():
    save_csv(filename, rows)

metadata = {
    "source": {key: value for key, value in RAW.items() if key != "tables"},
    "scope": {
        "geography": "France métropolitaine",
        "fiscal_attachment": "Children fiscally attached to a parent in 2010, 2011 or 2012",
        "income_restriction": "Individual income nonnegative in 2018",
        "figures_1_2_birth_cohort": [1990],
        "figures_3_4_birth_cohorts": [1989, 1990, 1991, 1992],
        "child_income_year": 2018,
        "parent_income_year": 2010,
        "region_year_figures_3_4": 2010,
        "income_definition": "Net taxable individual employment and self-employment income plus unemployment benefits and pensions; not household disposable income; capital income is not included in this ranking measure.",
        "parent_measure": "Mean of the two parents' individual incomes for jointly taxed married/PACS parents, otherwise the individual income of the parent of fiscal attachment.",
        "ranks": "Children ranked within their same-age generation; parents ranked among parents of the corresponding child generation.",
        "parent_covariates_fig3": "Migration background, education and occupational class of the highest-income parent, observed 1999–2012. Family situation and capital-income grouping observed in 2010; geographical mobility between birth and adulthood.",
    },
    "tables": {
        "figure_1": {"rows": len(rank_rows), "unit": "percentile rank on published 0–100 scale", "fit_use": "Conditional mean and three conditional quantiles by parent income ventile. These summaries do not identify a full conditional distribution.", "sampling_uncertainty": "No confidence intervals, standard errors or cell sample sizes supplied in this table."},
        "figure_2": {"rows": len(mobility_rows), "unit": "percent; probability obtained only by division by 100", "fit_use": "Conditional categorical income-rank mobility matrix. Parent context Q4 is flagged and excluded from direct sampling until an explicit coherence policy is applied.", "sampling_uncertainty": "No confidence intervals, standard errors or cell sample sizes supplied in this table.", "structural_marker": "The published /// entries represent impossible movement/parent combinations; they are not observed zero probabilities or missing cells of the complete 5×5 parent/child matrix."},
        "figure_3": {"rows": len(risk_rows), "unit": "relative risk, dimensionless", "fit_use": "Adjusted relative-risk targets with 95% confidence intervals; not absolute event probabilities and not odds ratios.", "outcome": "Expanded upward mobility: parent bottom 40%, child top 40%", "method": "Modified Poisson regression robust to variance misspecification, according to the source methods section.", "unavailable": ["Intercept or reference-group absolute risk", "Coefficient covariance", "Individual microdata", "A causal identification strategy"], "reference_rows": "1.00 and [1.00,1.00] are normalisation of reference categories, not empirical certainty."},
        "figure_4": {"rows": len(region_rows), "numeric_rows": 12, "missing_rows": 1, "unit": "percent; probability obtained only by division by 100", "fit_use": "Conditional Bernoulli event probability by 2010 region, among children whose parents were in the first income quintile.", "sampling_uncertainty": "No confidence intervals, standard errors or cell sample sizes supplied in this table.", "missing": "Corse: données insuffisantes; keep null, never convert to zero."},
    },
    "integrity": {
        "source_extraction_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "csv_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in datasets},
        "source_row_identity": "Figure number and original row label are publisher-facing identifiers; extraction_line is a retrieval-tool line locator, not a row number in the workbook.",
    },
    "restrictions": [
        "These are descriptive or adjusted observational associations, never identified causal laws.",
        "No portability to another country, cohort, 2030, or later simulated centuries is established by these tables.",
        "Do not combine figures 1/2 and 3/4 as if they were the same birth-cohort sample.",
        "Do not combine the standard upward-mobility outcome with the expanded outcome of figure 3.",
        "Do not turn parent-ventile indices into measured parent-income amounts or within-bin empirical means.",
        "Do not treat the overall study sample size as the sample size or effective sample size of every cell.",
        "Do not average regional probabilities without the relevant conditional population weights.",
        "Neither uncertainty from rounding nor missing sampling uncertainty should be replaced by invented confidence intervals.",
    ],
}
(ROOT / "metadata_insee_ia73.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

validation = {
    "structural_checks": "passed",
    "files_and_rows": {name: len(rows) for name, rows in datasets.items()},
    "figure2_parent_context_sums_pct": {key: str(value) for key, value in context_sums.items()},
    "figure2_flagged_parent_contexts": [key for key, value in context_sums.items() if value != Decimal(100)],
    "figure2_contexts_ready_for_categorical_sampling": [key for key, value in context_sums.items() if value == Decimal(100)],
    "figure3_effect_measure_verified_from_methods": "relative_risk_not_odds_ratio",
    "figure4_missing_regions": [row["region_2010_as_published"] for row in region_rows if row["missing_reason"]],
    "warnings": ["Figure 2 parent quintile 4 sums to 99.6% in the extracted publisher HTML. Raw values are preserved; no automatic renormalisation or guessed correction has been applied."],
}
(ROOT / "validation_insee_ia73.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(validation, ensure_ascii=False, indent=2))
