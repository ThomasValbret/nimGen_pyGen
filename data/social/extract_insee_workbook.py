#!/usr/bin/env python3
"""Check HTML fixtures against the official workbook and export extra tables.

Dependency: openpyxl. Run after extract_insee_ia73.py.
The workbook is the exact downloaded publisher file; it is never modified.
"""
from __future__ import annotations

import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path
import openpyxl

ROOT = Path(__file__).resolve().parent
BOOK = ROOT / "ia73_official.xlsx"
URL = "https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx"
wb = openpyxl.load_workbook(BOOK, data_only=True, read_only=True)


def load_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save_csv(name, rows):
    with (ROOT / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def ds(value):
    return str(Decimal(str(value)))


def provenance(sheet, row, last_column):
    return {
        "source_url": URL,
        "source_sheet": sheet,
        "source_cells": f"A{row}:{last_column}{row}",
    }


checks = []
for row in load_csv("insee_ia73_fig1_income_rank_by_parent_ventile.csv"):
    source_row = int(row["parent_income_ventile"]) + 3
    keys = ["child_income_mean_rank", "child_income_q25_rank", "child_income_median_rank", "child_income_q75_rank"]
    for column, key in enumerate(keys, 2):
        observed = wb["Figure 1"].cell(source_row, column)
        assert Decimal(row[key]) == Decimal(str(observed.value))
        checks.append({"sheet": "Figure 1", "cell": observed.coordinate, "value": ds(observed.value), "match": True})

for row in load_csv("insee_ia73_fig2_income_mobility_quintiles.csv"):
    source_row = int(row["quintile_change"]) + 9
    source_column = int(row["parent_income_quintile"]) + 1
    observed = wb["Figure 2"].cell(source_row, source_column)
    assert Decimal(row["percentage_as_published"]) == Decimal(str(observed.value))
    checks.append({"sheet": "Figure 2", "cell": observed.coordinate, "value": ds(observed.value), "match": True})

fig3_lookup = {}
group = None
for source_row, values in enumerate(wb["Figure 3"].iter_rows(min_row=5, max_row=47, max_col=4, values_only=True), 5):
    label, rr, low, high = values
    if rr is None:
        group = label
    else:
        fig3_lookup[(group, label)] = (source_row, rr, low, high)
for row in load_csv("insee_ia73_fig3_adjusted_relative_risks.csv"):
    source_row, *values = fig3_lookup[(row["context_variable_as_published"], row["category_as_published"])]
    for column, key, value in zip(["B", "C", "D"], ["risk_ratio", "ci95_low", "ci95_high"], values):
        assert Decimal(row[key]) == Decimal(str(value))
        checks.append({"sheet": "Figure 3", "cell": f"{column}{source_row}", "value": ds(value), "match": True})
for source_row, row in enumerate(load_csv("insee_ia73_fig4_upward_mobility_by_region.csv"), 4):
    observed = wb["Figure 4"].cell(source_row, 2)
    if row["missing_reason"]:
        assert row["missing_reason"] == observed.value
    else:
        assert Decimal(row["upward_mobility_pct"]) == Decimal(str(observed.value))
        checks.append({"sheet": "Figure 4", "cell": observed.coordinate, "value": ds(observed.value), "match": True})

rank_columns = ["child_income_mean_rank", "child_income_q10_rank", "child_income_q20_rank",
                "child_income_q25_rank", "child_income_median_rank", "child_income_q75_rank",
                "child_income_q80_rank", "child_income_q90_rank"]
exports = {}
for number, count, grouping, birth_min, birth_max in [(1, 20, "ventile", 1990, 1990), (2, 100, "centile", 1989, 1992)]:
    sheet_name = f"Tableau complémentaire {number}"
    rows = []
    for source_row, values in enumerate(wb[sheet_name].iter_rows(min_row=4, max_row=count + 3, max_col=9, values_only=True), 4):
        index, *statistics = values
        quantiles = [Decimal(str(value)) for value in statistics[1:]]
        assert all(Decimal(0) <= value <= Decimal(100) for value in quantiles)
        assert quantiles == sorted(quantiles)
        rows.append({
            f"parent_income_{grouping}": str(index),
            **{name: ds(value) for name, value in zip(rank_columns, statistics)},
            "rank_unit": "percentile_rank_0_to_100",
            "child_birth_year_min": str(birth_min),
            "child_birth_year_max": str(birth_max),
            "child_income_year": "2018",
            "parent_income_year": "2010",
            "evidence_type": "observational_conditional_summary",
            **provenance(sheet_name, source_row, "I"),
        })
    assert len(rows) == count
    name = f"insee_ia73_complement{number}_rank_by_parent_{grouping}.csv"
    save_csv(name, rows)
    exports[name] = len(rows)

indicator_columns = ["upward_mobility_pct", "expanded_upward_mobility_pct",
                     "downward_mobility_pct", "sticky_floor_pct", "different_quintile_pct",
                     "rank_rank_slope", "expected_child_rank_if_parent_rank25"]
indicator_definitions = {
    "upward_mobility_pct": "P(child top20 | parent bottom20, subgroup), percent",
    "expanded_upward_mobility_pct": "P(child top40 | parent bottom40, subgroup), percent",
    "downward_mobility_pct": "P(child bottom20 | parent top20, subgroup), percent",
    "sticky_floor_pct": "P(child bottom20 | parent bottom20, subgroup), percent",
    "different_quintile_pct": "P(child quintile differs from parent quintile | subgroup), percent",
    "rank_rank_slope": "Estimated linear rank-rank slope beta within subgroup; dimensionless",
    "expected_child_rank_if_parent_rank25": "Regression-predicted mean child rank for parent rank25, on the 0–100 rank scale; this is not a transition probability",
}
social_rows = []
group = None
for source_row, values in enumerate(wb["Tableau complémentaire 3"].iter_rows(min_row=4, max_row=48, max_col=8, values_only=True), 4):
    label, *statistics = values
    if statistics[0] is None:
        group = label
        continue
    social_rows.append({
        "context_variable_as_published": "population_ensemble" if label == "Ensemble" else group,
        "category_as_published": label,
        **{name: ds(value) for name, value in zip(indicator_columns, statistics)},
        "child_birth_year_min": "1989",
        "child_birth_year_max": "1992",
        "child_income_year": "2018",
        "parent_income_year": "2010",
        "evidence_type": "observational_subgroup_summary_not_joint_adjusted_risk",
        **provenance("Tableau complémentaire 3", source_row, "H"),
    })
name = "insee_ia73_complement3_mobility_by_social_context.csv"
save_csv(name, social_rows)
exports[name] = len(social_rows)

regional_rows = []
for source_row, values in enumerate(wb["Tableau complémentaire 4"].iter_rows(min_row=4, max_row=15, max_col=8, values_only=True), 4):
    label, *statistics = values
    regional_rows.append({
        "region_2010_as_published": label,
        **{name: ds(value) for name, value in zip(indicator_columns, statistics)},
        "child_birth_year_min": "1989",
        "child_birth_year_max": "1992",
        "child_income_year": "2018",
        "parent_income_year": "2010",
        "region_year": "2010",
        "evidence_type": "observational_regional_summary",
        **provenance("Tableau complémentaire 4", source_row, "H"),
    })
name = "insee_ia73_complement4_mobility_by_region.csv"
save_csv(name, regional_rows)
exports[name] = len(regional_rows)

q4 = [Decimal(str(wb["Figure 2"].cell(row, 5).value)) for row in range(6, 11)]
report = {
    "source_url": URL,
    "workbook_sha256": hashlib.sha256(BOOK.read_bytes()).hexdigest(),
    "workbook_bytes": BOOK.stat().st_size,
    "html_numeric_cells_checked": len(checks),
    "all_checked_numeric_cells_match_official_workbook": True,
    "figure2_parent_quintile4": {
        "sheet": "Figure 2", "cells": "E6:E10",
        "percentage_values": [str(value) for value in q4],
        "sum_pct": str(sum(q4)),
        "diagnostic": "The 99.6% sum is present in the official workbook as well as the publisher HTML; it is not an HTML extraction error.",
        "policy": "Raw observations preserved. Any normalisation must be stored as a separate modelling transformation, not a corrected empirical measurement.",
    },
    "additional_exports_rows": exports,
    "indicator_definitions": indicator_definitions,
    "published_correction": {
        "date": "2023-10-05",
        "scope": "Complementary tables 3 and 4, column F",
        "correction": "Different quintile replaces Same quintile; the current workbook is already corrected.",
    },
    "limitations": [
        "Complement1 extends Figure1 and must not be treated as an independent sample. It reports means with one decimal place rather than integer rounding, plus additional quantiles.",
        "Complement2 pools cohorts 1989–1992 and has 100 parent-income centile contexts; it must not be merged as if identical to the single-cohort20-context figure1.",
        "Complement3 gives separate subgroup summaries, not a joint conditional table. It cannot identify P(outcome | all covariates jointly) and cannot provide the baseline for the adjusted Figure3 model.",
        "Published conditional means and quantiles do not uniquely identify full conditional distributions.",
        "No standard errors, confidence intervals, or cell sample sizes are supplied for these complementary tables.",
        "No causal intervention effect is identified by these descriptive relationships.",
        "The workbook complementary table2 illustrative prose does not match all displayed row values; fixtures preserve numeric cells rather than repairing them from the prose.",
    ],
    "checked_cells": checks,
}
(ROOT / "validation_workbook_insee_ia73.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({key: value for key, value in report.items() if key != "checked_cells"}, ensure_ascii=False, indent=2))
