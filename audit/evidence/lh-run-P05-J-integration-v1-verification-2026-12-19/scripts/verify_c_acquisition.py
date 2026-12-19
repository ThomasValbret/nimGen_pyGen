"""Verify the openESM intake and emit only corpus-level counts and provenance."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path


METADATA = "openESM_0054_tammilehto_22953122_metadata.json"
TABLE = "0054_tammilehto_ts.tsv"
CODEBOOK = "0054_tammilehto_codebook.pdf"
REGULATION = ("reappraisal", "rumination", "suppression")
ATTACHMENT = ("feel_loved", "rely_on", "need_love", "share_feelings",
              "keep_distance", "closeness_nervous")
ITEMS = REGULATION + ATTACHMENT
COLUMNS = ("id", "discrete_time", "time_elapsed", *ITEMS, "day", "beep")


def qualify(root):
    metadata_bytes = (root / METADATA).read_bytes()
    source = json.loads(metadata_bytes)
    assert source["id"] == 22953122
    assert source["metadata"]["version"] == "2.0.0"
    assert source["metadata"]["license"]["id"] == "cc-by-4.0"
    issuer_files = {item["key"]: item for item in source["files"]}
    files = {METADATA: {"bytes": len(metadata_bytes), "sha256": hashlib.sha256(metadata_bytes).hexdigest(),
                        "issuer_check": "metadata obtained from the Notion attachment"}}
    for name in (TABLE, CODEBOOK):
        payload = (root / name).read_bytes()
        issuer = issuer_files[name]
        # Compare the issuer's published integrity checksum for these data files.
        checksum = "md5:" + hashlib.md5(payload, usedforsecurity=False).hexdigest()
        assert checksum == issuer["checksum"] and len(payload) == issuer["size"]
        files[name] = {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
                       "issuer_checksum": checksum, "issuer_check": "MATCH"}

    seen = set()
    blocks = defaultdict(set)
    responses = defaultdict(list)
    items_present = Counter()
    coverage = Counter()
    time_on_response = Counter()
    with (root / TABLE).open(encoding="utf-8", newline="") as stream:
        table = csv.DictReader(stream, delimiter="\t")
        assert tuple(table.fieldnames) == COLUMNS
        for row in table:
            assert None not in row and all(value is not None for value in row.values())
            assert row["id"] not in ("", "NA")
            subject, block = row["id"], int(row["discrete_time"])
            assert 1 <= block <= 92 and (subject, block) not in seen
            seen.add((subject, block))
            blocks[subject].add(block)
            present = {item for item in ITEMS if row[item] not in ("", "NA")}
            for item in present:
                value = Decimal(row[item])
                assert value == value.to_integral_value()
                assert 1 <= value <= (5 if item in REGULATION else 7)
            coverage[len(present)] += 1
            items_present.update(present)
            has_time = row["time_elapsed"] not in ("", "NA")
            if present:
                time_on_response["present" if has_time else "missing"] += 1
                if has_time:
                    time = Decimal(row["time_elapsed"])
                    assert time.is_finite() and time >= 0
                    responses[subject].append((block, time))
            assert row["day"] in ("", "NA") and row["beep"] in ("", "NA")
    assert len(blocks) == 122 and all(len(values) == 92 for values in blocks.values())
    assert len(seen) == sum(coverage.values())
    pairs = Counter()
    for measures in responses.values():
        ordered = sorted(measures)
        for (before_block, before), (after_block, after) in zip(ordered, ordered[1:]):
            pairs["total"] += 1
            pairs["block_gap"] += after_block - before_block > 1
            pairs["non_increasing_elapsed_hours"] += after <= before

    return {
        "dataset": {"id": 22953122, "version": "2.0.0", "license": "CC BY 4.0",
                    "doi": "10.5281/zenodo.22953122", "article_doi": "10.1080/02699931.2022.2081534",
                    "attribution": "Tammilehto et al.; cleaning and harmonization by openESM",
                    "notion": "https://app.notion.com/p/43870f92670b81e38485f69e14c191ff"},
        "files": files,
        "grid_rows": len(seen),
        "participants": len(blocks),
        "blocks_per_participant": 92,
        "rows_with_any_questionnaire_item": len(seen) - coverage[0],
        "rows_by_count_of_non_missing_items": dict(coverage),
        "non_missing_by_item": dict(items_present),
        "elapsed_time_in_questionnaire_rows": dict(time_on_response),
        "pairs_of_consecutive_available_timestamped_responses": dict(pairs),
        "time": {"time_elapsed": "questionnaire reception, hours since study start (codebook aika)",
                 "discrete_time": "1 h 43 min blocks; preserve gaps and use actual elapsed time for rates",
                 "unavailable": ["day", "beep", "response event timestamp", "simulation occurrence"]},
        "measurement": {
            "attachment": {"items": list(ATTACHMENT), "scale": [1, 7], "kind": "ordinal state items"},
            "regulation": {"items": list(REGULATION), "scale": [1, 5], "kind": "ordinal reported strategies"},
            "missing_for_directed_trust": ["partner/dyad key", "domain", "addressed origin", "receiver",
                                           "delivered feedback occurrence and effective outcome"],
            "missing_for_relation_law": ["target object or partner", "observed intervention", "external validation"]
        },
        "result": "EMPIRICAL_MEASUREMENT_INPUT_ONLY",
        "fit_executed": False,
        "raw_redistributed": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private_inputs", type=Path)
    args = parser.parse_args()
    print(json.dumps(qualify(args.private_inputs), indent=2, sort_keys=True))
