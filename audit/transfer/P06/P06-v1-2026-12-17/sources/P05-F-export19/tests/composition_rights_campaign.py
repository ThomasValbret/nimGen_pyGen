"""Composition witness using immutable local reference implementations from F and G."""

import json
import sys
import unittest
from copy import deepcopy
from io import StringIO
from pathlib import Path


F = Path(sys.argv[1]).resolve()
G = Path(sys.argv[2]).resolve()
sys.path[:0] = [str(F / "completion_2026-12-18"), str(F / "scripts"), str(G)]
import hardening
import market_fixture as market
import reference as institution
from journal import economic_admissibility


ACT, PLACE, TARGET = "transfer", "market-a", "lot-food-a"
SELLER, MANDATE = "s", "seller-mandate"
RESERVE_TICK = 2


def rights_and_mandates():
    right = {
        "id": "transfer-grant",
        "subject": SELLER,
        "jurisdiction": PLACE,
        "object": TARGET,
        "kind": ACT,
        "status": "recognized",
        "start": 0,
        "end": 6,
    }
    mandate = {
        "agent": SELLER,
        "scope": [[ACT, PLACE, TARGET]],
        "start": 0,
        "end": 6,
        "root_authorized": True,
    }
    rule = {"scope": [[ACT, PLACE, TARGET]], "start": 0, "end": 6}
    return [right], {MANDATE: mandate}, rule


def permission(rights, mandates, rule, tick):
    subject_rights = [
        right for right in rights
        if right["object"] == TARGET and right["kind"] == ACT
    ]
    grants = institution.rights_at(subject_rights, SELLER, tick, PLACE)
    competent = institution.competence(rule, mandates, MANDATE, SELLER, ACT, PLACE, TARGET, tick)
    return economic_admissibility({ACT: bool(grants) and competent}, ACT)


def reserve(book, order, proposal, rights, mandates, rule):
    current_order = order | {"authorized": permission(rights, mandates, rule, RESERVE_TICK)}
    return hardening.commit(book, "reserve", RESERVE_TICK, [current_order], proposal, None)


def run():
    book = market.open_book(cash=4, stock=1)
    rights, mandates, rule = rights_and_mandates()
    order = {
        "id": "food-order", "buyer": "b", "seller": SELLER, "currency": "X",
        "good": "food", "qty": 1, "price": 2,
        "authorized": permission(rights, mandates, rule, tick=0),
    }
    assert order["authorized"]
    proposal = hardening.propose(book, [order], None, valid_until=4)
    baseline = hardening.commit(book, "reserve", RESERVE_TICK, [order], proposal, None)
    held_cash, held_goods = market.obligations(baseline)
    assert (held_cash["b|X"], held_goods["s|food"]) == (2, 1)
    assert book["money"] == baseline["money"] and book["stock"] == baseline["stock"]
    dispatched = market.step(baseline, "dispatch", 1, 3, order["id"], "dispatch", True)
    delivered = market.step(dispatched, "deliver", 2, 4, order["id"], "deliver", True)
    assert (delivered["stock"]["b|food"], delivered["stock"]["s|food"]) == (1, 0)
    assert (delivered["money"]["b|X"], delivered["money"]["s|X"]) == (2, 2)

    right = rights[0]
    mandate = mandates[MANDATE]
    scenarios = [
        ("unchanged", rights, mandate, True),
        ("unrelated_right_added", rights + [right | {"id": "other", "object": "other-lot"}], mandate, True),
        ("revocation_not_yet_effective", rights, mandate | {"revoked_at": 3}, True),
        ("claim_only", [right | {"status": "claimed"}], mandate, False),
        ("use_only", [right | {"kind": "use"}], mandate, False),
        ("wrong_object_right", [right | {"object": "other-lot"}], mandate, False),
        ("wrong_subject_right", [right | {"subject": "b"}], mandate, False),
        ("wrong_jurisdiction_right", [right | {"jurisdiction": "market-b"}], mandate, False),
        ("transfer_expired", [right | {"end": 2}], mandate, False),
        ("mandate_revoked_at_commit", rights, mandate | {"revoked_at": 2}, False),
        ("mandate_expired", rights, mandate | {"end": 2}, False),
        ("wrong_mandate_target", rights, mandate | {"scope": [[ACT, PLACE, "other-lot"]]}, False),
    ]
    observations = []
    for case, current_rights, current_mandate, expected in scenarios:
        current_mandates = {MANDATE: current_mandate}
        inputs = [book, order, proposal, current_rights, current_mandates, rule]
        before = deepcopy(inputs)
        try:
            result = reserve(*inputs)
        except ValueError as exc:
            assert not expected, (case, str(exc))
            assert str(exc) == "authorization or identity", (case, str(exc))
            reserved = False
        else:
            assert expected and result == baseline, case
            reserved = True
        assert inputs == before, case
        observations.append({"case": case, "expected": expected, "reserved": reserved,
                             "reservation_with_cached_flag": order["id"] in baseline["orders"],
                             "inputs_preserved": inputs == before})

    output = StringIO()
    suite = unittest.defaultTestLoader.discover(str(F / "tests"))
    tests = unittest.TextTestRunner(stream=output, verbosity=0).run(suite)
    assert tests.wasSuccessful() and tests.testsRun == 20, output.getvalue()
    return {
        "qualification": "SYNTHETIC_CONDITIONAL_ONLY",
        "profile": "one individually addressed lot and order; execution-time grant and mandate required",
        "scenarios": observations,
        "accepted": sum(row["reserved"] for row in observations),
        "rejected": sum(not row["reserved"] for row in observations),
        "cached_flag_ablation": sum(not row["reserved"] and row["reservation_with_cached_flag"] for row in observations),
        "positive_trace": {"reservation": baseline, "dispatch": dispatched, "delivery": delivered},
        "non_regression": {"parent_f_unittest": tests.testsRun, "failures": len(tests.failures), "errors": len(tests.errors)},
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("The witness requires Python assertions")
    print(json.dumps(run(), sort_keys=True, indent=2))
