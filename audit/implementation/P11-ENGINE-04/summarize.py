"""Summarize the committed reference witnesses without pooling unlike scenarios."""

from collections import Counter
import json
from pathlib import Path
import sys


def main():
    rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    result = {}
    for row in rows:
        if "configuration_refusal" in row:
            result[row["case"]] = {k: v for k, v in row.items() if k != "case"}
            continue
        trace = row["trace"]
        committed = [item["receipt"] for item in trace if item["receipt"]
                     and item["head_before"] != item["head_after"]]
        final = row["final"]
        final_state = {"housing_habitable": final["dwelling"]["habitable"],
                       "booking": final["bookings"]["film"]["status"], "worked_hours": final["worked_hours"],
                       "carrier": final["titles"], "instruments": final["instruments"]}
        summary = {
            "commits": len(committed),
            "replays": sum(item["receipt"] is not None and item["head_before"] == item["head_after"] for item in trace),
            "refusals": dict(Counter(item["refusal"] for item in trace if item["refusal"])),
            "rollback_before_commit": sum(item["cut_before_commit"] for item in trace),
            "final": final_state,
        }
        for item in committed:
            if item["action"] == "services.resume":
                summary["interruption_us"] = item["fact"]["interruption_us"]
            if item["action"] == "receive_civil_notice":
                observed = item["fact"]["observation"]
                summary["notice"] = {key: observed[key] for key in ("due_tick", "delivery_tick")}
        for key in ("interruption_us", "right_censored_at_us", "elapsed_at_cut_us"):
            if key in row:
                summary[key] = row[key]
        result[row["case"]] = summary
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
