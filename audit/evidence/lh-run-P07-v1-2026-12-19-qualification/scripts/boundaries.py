"""Consume P05-J and the P06 interface in the P07 fixture scope."""
import argparse
import json
from pathlib import Path
import sys

from experiment import check, rejected, write


def permission(g, tick, *, revoked):
    scope = [["fund", "region", "research"]]
    rights = [{"id": "research", "subject": "delegate", "jurisdiction": "region", "status": "recognized",
               "start": 0, "end": 10}]
    mandate = {"agent": "delegate", "scope": scope, "start": 0, "end": 10,
               "parent": None, "root_authorized": True}
    if revoked:
        mandate["revoked_at"] = 3
    return bool(g.rights_at(rights, "delegate", tick, "region")) and g.competence(
        {"start": 0, "end": 10, "scope": scope}, {"mandate": mandate}, "mandate",
        "delegate", "fund", "region", "research", tick)


def civil(ref, rows, *, revoked):
    from ledger import Ledger, QUANTUM, stamp

    mode = "revoked" if revoked else "allowed"
    g, c = ref["g"], ref["c"]
    ledger = Ledger({"case": ("G", "case/register", {"decision": False, "effect": False})})

    # Initiate the registered dossier at 2, then validate the P05-G mandate again at execution.
    permission_at_decision = permission(g, 2, revoked=revoked)
    service = g.case_service([{"id": "fixture-p07-civil", "arrival": 2 * QUANTUM, "remaining": 1}],
                             1, 2 * QUANTUM)
    check(rows, f"{mode}/file-completed-and-authorized", [service["completed"], permission_at_decision],
          [["fixture-p07-civil"], True])
    decision = ledger.proposal("fixture-p07-decision", 2, {"case": {"decision": True, "effect": False}},
                               {"case": "G"}, {"case": "case/register"})
    ledger.commit(decision, stamp(2), add={"id": "fixture-p07-effect", "key": "case", "due_us": 3 * QUANTUM})
    before = ledger.snapshot()
    allowed = permission(g, 3, revoked=revoked)
    check(rows, f"{mode}/rights-at-execution", allowed, not revoked)
    if not allowed:
        check(rows, f"{mode}/leave-case-unchanged", ledger.snapshot(), before)
        return {"decision": before, "effect": None, "receipt": None, "permission_before": permission_at_decision,
                "permission_at_effect": allowed, "resolution": "APPLICATION_WITHHELD_PENDING_OWNER_POLICY"}
    effect = ledger.proposal("fixture-p07-effective", 3, {"case": {"decision": True, "effect": True}},
                             {"case": "G"}, {"case": "case/register"})
    check(rows, f"{mode}/commit-effective", ledger.commit(effect, stamp(3), finish="fixture-p07-effect"), "committed")
    check(rows, f"{mode}/retry", ledger.commit(effect, stamp(3), finish="fixture-p07-effect"), "duplicate")
    notice = c.Receipt("fixture-p07-effective", "delegate", "effective", "civil", True, 5, 5)
    check(rows, f"{mode}/notice-before-reception", bool(rejected(lambda: c.evidence_accept((), notice, 4))), True)
    originals, first = c.evidence_accept((), notice, 5)
    after, second = c.evidence_accept(originals, notice, 5)
    check(rows, f"{mode}/duplicate-receipt", [first, second, len(after)], [True, False, 1])
    conflict = c.Receipt(notice.origin, notice.receiver, notice.proposition, notice.domain, False, 5, 5)
    check(rows, f"{mode}/conflicting-receipt", bool(rejected(lambda: c.evidence_accept(after, conflict, 5))), True)
    return {"decision": before, "effect": ledger.snapshot(), "receipt": vars(after[0]),
            "permission_before": permission_at_decision, "permission_at_effect": allowed}


def research(ref, rows, p06):
    i, ic, g = (ref[key] for key in ("i", "i_complement", "g"))
    acts = [json.loads(line) for line in (p06 / "policy_acts.jsonl").read_text().splitlines()]
    assert len(acts) == 6 and all(item["binding"] == "OPEN_INSTANCE" for item in acts)
    trace = []
    for owner, version, permitted, equipped, label in [
        ("P05-G", 1, None, True, "unknown"),
        ("P05-G", 0, True, True, "stale"),
        ("P07", 1, True, True, "foreign_owner"),
        ("P05-G", 1, permission(g, 3, revoked=True), True, "revoked"),
        ("P05-G", 1, permission(g, 3, revoked=False), False, "no_equipment"),
        ("P05-G", 1, permission(g, 3, revoked=False), True, "valid"),
    ]:
        packet = {"source_owner": owner, "version": version, "permission": permitted}
        try:
            right = ic.read_permission(packet, 1)
        except ValueError as exc:
            check(rows, "P06/" + label, True, label in {"stale", "foreign_owner"})
            trace.append({"label": label, "packet": packet, "refused": str(exc)})
            continue
        proposed = i.apply_policy({"budget": 0}, [
            {"order": 1, "start": 3, "end": 9, "field": "budget", "target": "campus", "value": 2}
        ] if right is True else [], "campus", 3)
        learners = i.enroll(["learner"], ["learner"], i.places([proposed["budget"], int(equipped), 1]))
        local = ic.local_capability(["method"], ["method"] if learners else [], equipped, right)
        check(rows, "P06/" + label + "/capability-and-archive",
              [local["executable"], local["codified"]],
              [["method"] if label == "valid" else [], ["method"]])
        trace.append({"label": label, "packet": packet, "proposal": proposed,
                      "practice": learners, "local": local})
    return {"acts_source": "P06 policy_acts.jsonl", "fixture_vectors": trace, "production_owner": None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    p05 = args.inputs.resolve() / "p05"
    sys.path.insert(0, str(p05 / "scripts"))
    from trace import load_references

    rows = []
    ref = load_references(p05)
    civil_cases = [civil(ref, rows, revoked=revoke) for revoke in (False, True)]
    research_cases = research(ref, rows, args.inputs / "p06")
    write(args.destination / "results", "boundaries.json", {
        "scope": "COMPOSITION_FIXTURE_ONLY",
        "civil": civil_cases, "research": research_cases,
        "checks": rows,
        "production_authority": "OPEN_INSTANCE",
    })
    failed = [row for row in rows if not row["pass"]]
    print(json.dumps({"checks": len(rows), "failed": len(failed)}))
    for row in failed:
        print(json.dumps(row, ensure_ascii=False))
    raise SystemExit(bool(failed))
