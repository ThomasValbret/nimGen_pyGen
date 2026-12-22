"""Descriptive telemetry with defined denominators and missing human results."""

from collections import Counter
import json
from pathlib import Path


def summarize(path):
    header, *rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    visible = Counter()
    committed = Counter()
    attempts = Counter()
    received = set()
    for row in rows:
        layer = row["layer"]
        if row["type"] == "attempt":
            key = row["outcome"]
            attempts[(layer, key)] += 1
            if key == "committed" and row["kind"] in {"act", "reserve"}:
                committed[layer] += 1
            received.update(row["actor_receipt_ids"])
        else:
            visible[layer] += row["visible_ms"]
    return {
        "condition": header["condition"],
        "complete": any(row["type"] == "end" for row in rows),
        "scope": "descriptive; browser visibility is only a proxy for exposure",
        "layers": {
            layer: {
                "visible_ms": visible[layer],
                "attempts": attempts[layer, "committed"] + attempts[layer, "refused"],
                "refusals": attempts[layer, "refused"],
                "committed_intentions": committed[layer],
                "intentions_per_visible_minute": (
                    committed[layer] * 60_000 / visible[layer] if visible[layer] else None
                ),
            }
            for layer in sorted(set(visible) | {key[0] for key in attempts})
        },
        "visible_receipt_ids_after_intentions_or_waits": sorted(received),
        "significance": None,
        "enjoyment": None,
        "perceived_agency": None,
        "regret": None,
        "attribution_accuracy": None,
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(args.log), ensure_ascii=False, indent=2))
