#!/usr/bin/env python3
"""Extract published PATH targets without fitting causal or hazard models.

Only Python standard-library dependencies. Input files are archived next to this file.
"""
import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KASZA = ROOT / "PMC6266124_source.xml"
EDWARDS = ROOT / "source_edwards_table3_rows.json"
KURL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6266124/"
EURL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/"


def text(el):
    return " ".join("".join(el.itertext()).split())


def csv_write(name, rows):
    assert rows
    with (ROOT / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def prob(value):
    return str(Decimal(value) / Decimal(100))


article = ET.parse(KASZA).getroot()
table = article.find(".//table-wrap[@id='ijerph-15-02556-t002']")
assert table is not None
states = [
    (1, "cigarette_yes_ends_no", "Cigarette use; no ENDS use; other tobacco products unrestricted"),
    (4, "cigarette_yes_ends_yes", "Cigarette and ENDS use; other tobacco products unrestricted"),
    (9, "cigarette_no_ends_yes", "ENDS use; no cigarette use; other tobacco products unrestricted"),
    (14, "cigarette_no_ends_no", "No cigarette or ENDS use; other tobacco products unrestricted"),
]
kasza_rows = []
summary_rows = []
context_checks = []
group = "overall"
for source_row, tr in enumerate(table.findall(".//tr")):
    cells = list(tr)
    values = [text(cell) for cell in cells]
    if source_row < 4:
        continue
    assert len(values) == 19
    if not values[1]:
        group = values[0]
        continue
    label = values[0]
    row_n = sum(int(values[start]) for start, _, _ in states)
    row_pct = sum(Decimal(values[start + 1]) for start, _, _ in states)
    ctx = "overall" if label == "Overall" else group
    context_checks.append({"context_variable": ctx, "context_category": label,
                           "unweighted_denominator_derived_from_cells": row_n,
                           "published_pct_sum": str(row_pct)})
    for start, state, definition in states:
        n, pct, se = values[start:start + 3]
        unstable = any("background:" in cell.attrib.get("style", "") for cell in cells[start:start + 3])
        assert 0 <= Decimal(pct) <= 100 and Decimal(se) >= 0
        kasza_rows.append({
            "baseline_state": "exclusive_current_cigarette_use",
            "context_variable_as_published": ctx,
            "context_category_as_published": label,
            "followup_state": state,
            "followup_state_definition": definition,
            "unweighted_event_n": n,
            "unweighted_context_n_derived": str(row_n),
            "weighted_transition_pct": pct,
            "weighted_transition_probability": prob(pct),
            "standard_error_percentage_points": se,
            "standard_error_probability": prob(se),
            "source_flags_unstable_estimate": str(unstable).lower(),
            "source_context_sum_pct": str(row_pct),
            "baseline_wave": "W1_2013_2014",
            "followup_wave": "W2_2014_2015",
            "followup_duration": "approximately_one_year_actual_dates_not_available_per_person",
            "estimand": "weighted_endpoint_transition_probability",
            "causal_interpretation": "none",
            "source_url": KURL,
            "source_doi": "10.3390/ijerph15112556",
            "source_table": "Table 2",
            "source_xml_table_id": table.attrib["id"],
            "source_table_tr_index_zero_based": str(source_row),
            "source_column_positions_one_based": f"{start+1}-{start+3}",
        })
    no_cig_pct = Decimal(values[10]) + Decimal(values[15])
    summary_rows.append({
        "baseline_state": "exclusive_current_cigarette_use",
        "context_variable_as_published": ctx,
        "context_category_as_published": label,
        "followup_state": "no_current_cigarette_use_other_products_unrestricted",
        "unweighted_event_n_derived": str(int(values[9]) + int(values[14])),
        "unweighted_context_n_derived": str(row_n),
        "weighted_transition_pct_derived": str(no_cig_pct),
        "weighted_transition_probability_derived": str(no_cig_pct / 100),
        "standard_error": "",
        "standard_error_missing_reason": "Covariance of the two published component estimates is not supplied",
        "derivation": "Sum of the two mutually exclusive no-current-cigarette outcomes in the same source row; source rounding retained",
        "followup_duration": "approximately_one_year_actual_dates_not_available_per_person",
        "source_url": KURL,
        "source_table": "Table 2",
        "source_table_tr_index_zero_based": str(source_row),
    })

assert len(kasza_rows) == 108
assert len(context_checks) == 27
assert context_checks[0]["unweighted_denominator_derived_from_cells"] == 4893
assert all(abs(Decimal(check["published_pct_sum"]) - 100) <= Decimal("0.2") for check in context_checks)
csv_write("path_kasza2018_table2_transitions.csv", kasza_rows)
csv_write("path_kasza2018_cigarette_nonuse_derived.csv", summary_rows)

edwards_raw = json.loads(EDWARDS.read_text(encoding="utf-8"))
selected_lines = {
    400: "overall", **{i: "age_group" for i in range(403, 407)},
    **{i: "sex" for i in range(408, 410)},
    **{i: "educational_attainment" for i in range(421, 425)},
    **{i: "annual_household_income" for i in range(426, 430)},
    **{i: "time_since_last_cigarette_use" for i in range(447, 450)},
}
edwards_rows = []
for row in edwards_raw["rows"]:
    line = row["extraction_line"]
    if line not in selected_lines:
        continue
    cells = [cell.strip() for cell in row["text"].split("|")]
    label, pct, ci = cells[0], cells[6], cells[7]
    low, high = re.fullmatch(r"\(([\d.]+)[–−-]([\d.]+)\)", ci).groups()
    assert 0 <= Decimal(low) <= Decimal(pct) <= Decimal(high) <= 100
    edwards_rows.append({
        "baseline_state": "former_established_cigarette_user_no_past30day_cigarette_use",
        "context_variable": selected_lines[line],
        "context_category_as_published": label,
        "followup_state": "current_everyday_or_someday_cigarette_use",
        "weighted_transition_pct": pct,
        "weighted_transition_probability": prob(pct),
        "ci95_low_pct": low,
        "ci95_high_pct": high,
        "ci95_low_probability": prob(low),
        "ci95_high_probability": prob(high),
        "unweighted_event_n": "",
        "unweighted_context_n": "",
        "denominator_missing_reason": "Subgroup probability denominators not supplied in Table 3; 7032 refers to the adjusted cigarette aOR model, not to this subgroup",
        "wave_pairs": "W1_W2_and_W2_W3_pooled",
        "followup_duration": "two_pooled_approximately_one_year_intervals_not_one_two_year_risk",
        "survey_weighting": "W3_all_wave_longitudinal_weights_BRR_Fay_0.3",
        "estimand": "weighted_endpoint_relapse_probability",
        "causal_interpretation": "none",
        "source_url": EURL,
        "source_doi": "10.1136/tobaccocontrol-2020-055660",
        "source_table": "Table 3",
        "source_columns": "Cigarettes: percent and percent confidence interval; not the adjacent adjusted odds ratio",
        "extraction_line": str(line),
    })
assert len(edwards_rows) == 18
csv_write("path_edwards2020_table3_cigarette_relapse.csv", edwards_rows)

metadata = {
    "datasets": {
        "kasza2018": {
            "publication_date": "2018-11-14", "primary_url": KURL,
            "downloaded_xml_url": "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6266124/fullTextXML",
            "source_table": "Table 2", "source_population": "Civilian noninstitutionalized US adults age18+ at W1, exclusive current cigarette smokers at W1, interviewed at W2",
            "overall_unweighted_n": 4893,
            "baseline_window": ["2013-09-12", "2014-12-14"],
            "followup_window": ["2014-10-23", "2015-10-30"],
            "weighting": "W2 longitudinal population weights; BRR variances with Fay adjustment0.3; displayed standard errors are in percentage points",
            "unweighted_counts": "The four raw event counts sum to the context denominator. Weighted probabilities must not be replaced by raw event count divided by this denominator.",
            "current_cigarette_definition": "At least100 lifetime cigarettes and now smoking every day or some days",
            "baseline_exclusive_definition": "Current cigarettes, no current use of any other tobacco product",
            "followup_definition": "Four mutually exclusive states defined only by current cigarette and current ENDS use. Other tobacco products are unrestricted at followup.",
            "nicotine_dependence": "Source-specific quartiles of a scaled16-item nicotine dependence score among W1 exclusive cigarette smokers; no universal numeric cutpoints supplied here.",
            "instability": "Source grey-cell flags retained; source rule is denominator below50 or relative standard error above30 percent. Source flags must not be inferred solely from the raw event count.",
        },
        "edwards2020": {
            "publication_date": "2020-05", "primary_url": EURL, "source_table": "Table 3",
            "source_population": "US civilian noninstitutionalized adults age18+ at each baseline wave; former established cigarette users with no cigarette use in the prior30 days",
            "baseline_established_definition": "Previously smoked at least100 lifetime cigarettes, currently not smoking every day or some days, and no cigarette use in the past30 days. Other tobacco use can be present.",
            "wave1_window": ["2013-09-12", "2014-12-14"], "wave2_window": ["2014-10-23", "2015-10-30"], "wave3_window": ["2015-10-19", "2016-10-23"],
            "intervals": "W1→W2 and W2→W3 pooled as two approximately one-year intervals; a participant can contribute up to two correlated observations",
            "weighting": "W3 all-wave population and replicate weights; BRR variance with Fay adjustment0.3; GEE model accounts for repeated-person dependence for reported associations",
            "what_is_extracted": "Published descriptive weighted transition percentages and their95percent confidence intervals; no adjusted odds ratios extracted",
            "aor_model_n_for_cigarettes": 7032,
            "n_warning": "7032 is explicitly the unweighted observation denominator for the adjusted aOR model. It is not a per-cell denominator or an effective independent sample size; no per-cell counts fabricated.",
            "time_since_last_use_bins": ["More than30 days and up to1 year", "More than1 year and up to2 years", "More than2 years"],
        },
    },
    "interpretation_limits": [
        "These are endpoint transition probabilities across known survey wave pairs, not cross-sectional prevalences, instantaneous hazards, or person-time incidence rates.",
        "State changes and reversals between interviews are unobserved; an endpoint non-user is not proven continuously abstinent throughout the interval.",
        "A full multistate transition matrix is not supplied: Kasza begins only with exclusive cigarette users, Edwards with a differently defined former-cigarette group.",
        "Do not stitch the two populations into a validated stationary Markov chain without explicit reconciliation and calibration assumptions.",
        "Separate subgroup estimates overlap and are not a joint conditional model of all attributes. Do not multiply subgroup probabilities.",
        "The derived no-cigarette event combines two source outcomes. Its standard error cannot be computed by adding component SEs or assuming independence; covariance is unavailable.",
        "Published sums may differ from100percent through rounding; raw values are retained and no silent normalisation is applied.",
        "No price variable or identified price-policy effect is present. No causal effect of e-cigarettes, income, dependence, age, or quit duration is established here.",
        "US2013–2016 relationships are not automatically portable to France,2030, later products, or later simulated centuries.",
        "A continuous-time hazard or a shorter simulation-step kernel requires additional assumptions and cannot be identified uniquely from these endpoint probabilities alone.",
    ],
}
(ROOT / "metadata_path_targets.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
validation = {
    "checks": "passed", "kasza_transition_rows": len(kasza_rows),
    "kasza_conditional_contexts": len(context_checks),
    "kasza_source_flagged_unstable_cells": sum(row["source_flags_unstable_estimate"] == "true" for row in kasza_rows),
    "kasza_context_checks": context_checks,
    "edwards_relapse_rows": len(edwards_rows),
    "edwards_selected_cis_contain_estimates": True,
    "input_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in [KASZA, EDWARDS]},
}
(ROOT / "validation_path_targets.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({key: value for key, value in validation.items() if key != "kasza_context_checks"}, ensure_ascii=False, indent=2))
