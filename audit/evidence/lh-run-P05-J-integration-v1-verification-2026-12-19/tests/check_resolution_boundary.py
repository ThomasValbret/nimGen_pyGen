"""Run checkpoint controls across pending commitments of the four circuits."""

from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from exact_checkpoint import restore_exact
from ledger import Ledger, Refused, canonical, sha, stamp


def main():
    # Synthetic fixture units. A value of one records one occurrence, never an effect size.
    owners = {"payment": "F", "journey": "H", "care": "A", "practice": "I", "notice": "G"}
    due = {"payment": 5, "journey": 4, "care": 3, "practice": 5, "notice": 6}
    ledger = Ledger({key: (owner, "Q:occurrence", 0) for key, owner in owners.items()})
    for key, owner in owners.items():
        proposal = ledger.proposal(f"schedule/{key}", 1, {key: 0}, {key: owner}, {key: "Q:occurrence"})
        ledger.commit(proposal, stamp(1), add={"id": key, "key": key, "due_us": stamp(due[key])[0]})
    before_handoff = ledger.snapshot()
    ledger.partition_at_boundary(list(owners), 2, {key: f"{owner}/detail" for key, owner in owners.items()})
    active = ledger.snapshot()
    anchors = {"journey", "notice"}
    packet = json.loads(canonical(ledger.partition(anchors)))
    expected = sha(active)
    results = []

    def check(name, passed):
        results.append({"name": name, "pass": bool(passed)})
        if not passed:
            raise AssertionError(name)

    rebuilt = restore_exact(packet, expected)
    check("serialized_partition_preserves_entire_source_snapshot", rebuilt.snapshot() == active)
    check("partition_is_non_mutating", ledger.snapshot() == active)
    check("all_deadlines_and_occurrences_survive_authority_transfer",
          active["pending"] == before_handoff["pending"] and active["committed"] == before_handoff["committed"])
    check("all_authority_epochs_move_together",
          len(active["authority_transfers"]) == 1 and
          all(active["cells"][key]["epoch"] == before_handoff["cells"][key]["epoch"] + 1 for key in owners))

    def reject(name, operation):
        before = rebuilt.snapshot()
        try:
            operation()
        except Refused as error:
            check(name, rebuilt.snapshot() == before)
            results[-1]["reason"] = str(error)
        else:
            raise AssertionError(name)

    missing = deepcopy(packet)
    del missing["anchors"]["notice"]
    check("historical_unchecked_restore_accepts_omitted_anchor",
          "notice" not in Ledger.restore(missing).cells)
    reject("lossless_restore_refuses_omitted_anchor", lambda: restore_exact(missing, expected))

    changed_deadline = deepcopy(packet)
    changed_deadline["pending"]["journey"]["due_us"] += 1
    reject("lossless_restore_refuses_changed_deadline", lambda: restore_exact(changed_deadline, expected))

    missing_occurrence = deepcopy(packet)
    del missing_occurrence["committed"]["schedule/notice"]
    reject("lossless_restore_refuses_missing_occurrence", lambda: restore_exact(missing_occurrence, expected))

    duplicate = deepcopy(packet)
    duplicate["residual"]["journey"] = duplicate["anchors"]["journey"]
    reject("lossless_restore_refuses_duplicate_authority", lambda: restore_exact(duplicate, expected))

    early = rebuilt.proposal("finish/care", 2, {"care": 1}, {"care": "A/detail"}, {"care": "Q:occurrence"})
    reject("restored_care_cannot_apply_early", lambda: rebuilt.commit(early, stamp(2), finish="care"))
    history = []
    for key in sorted(owners, key=lambda item: (due[item], item)):
        tick = due[key]
        owner = owners[key] + "/detail"
        proposal = ledger.proposal(f"finish/{key}", tick, {key: 1}, {key: owner}, {key: "Q:occurrence"})
        check(f"{key}_completion_agrees_after_restore",
              ledger.commit(proposal, stamp(tick), finish=key)
              == rebuilt.commit(proposal, stamp(tick), finish=key) == "committed")
        before_duplicate = rebuilt.snapshot()
        check(f"{key}_duplicate_is_neutral",
              rebuilt.commit(proposal, stamp(tick), finish=key) == "duplicate"
              and rebuilt.snapshot() == before_duplicate)
        history.append({"key": key, "due_us": stamp(tick)[0], "completed_us": rebuilt.now[0]})
    check("continued_replay_matches_source_and_resolves_all_pending_once",
          ledger.snapshot() == rebuilt.snapshot() and not rebuilt.pending)

    print(json.dumps({"checks": results, "count": len(results), "scope": "exact lossless reference ledger",
                      "authority_before": before_handoff, "authority_after": active,
                      "completions": history, "source_snapshot_sha256": expected,
                      "final_snapshot": rebuilt.snapshot()}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
