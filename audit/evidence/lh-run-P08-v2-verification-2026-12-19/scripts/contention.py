"""Check the distinction between local writer order and market arbitration."""
import json
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys

from store import Store, canonical, diff, state_hash


def append(path, packet, ready, release):
    db = Store(path)
    try:
        if ready is not None:
            ready.put(packet["occurrence"])
            if not release.wait(25):
                raise TimeoutError("local worker start barrier")
        try:
            result = db.append(packet["occurrence"], packet["before"], packet["after"],
                               1, packet["fact"], operations=packet["operations"])
        except ValueError as exc:
            result = str(exc)
        return packet["occurrence"], result
    finally:
        db.close()


def run(p05j, scratch, check):
    sys.path[:0] = [str(p05j / "scripts"), str(p05j / "data/reference")]
    from ledger import Ledger, stamp
    from market_fixture import open_book, propose, commit_batch, obligations, verify

    book = open_book(cash=8, stock=1)
    orders = [dict(id=f"order-{buyer}", buyer=buyer, seller="s", currency="X",
                   good="food", qty=1, price=3, authorized=True) for buyer in ("b", "c")]
    origin = Ledger({"book": ("market", "order-book", book)})
    before = origin.snapshot()
    packets = {}
    for order in orders:
        occurrence = order["id"]
        proposed = propose(book, [order])
        selected = commit_batch(book, occurrence, 1, [order], proposed)
        ledger = Ledger.restore(origin.partition({"book"}))
        clause = ledger.proposal(occurrence, 1, {"book": selected},
                                 {"book": "market"}, {"book": "order-book"})
        ledger.commit(clause, stamp(1), add={"id": f"fulfill-{occurrence}",
                                            "key": "book", "due_us": 4_000_000})
        after = ledger.snapshot()
        packets[occurrence] = dict(occurrence=occurrence, before=before, after=after,
                                   operations=diff(before, after),
                                   fact={"audience": {"market-observer": 2},
                                         "public": {"reservation": occurrence}})

    priority = [order["id"] for order in orders]
    expected = None
    for i, batch in enumerate((orders, list(reversed(orders)))):
        unresolved = propose(book, batch)
        check(f"arbitration/{i}/equal-optimum", unresolved["status"], "nonunique")
        try:
            commit_batch(book, "batch-unresolved", 1, batch, unresolved)
        except ValueError as exc:
            check(f"arbitration/{i}/refused", str(exc), "stale or unresolved proposal")
        else:
            check(f"arbitration/{i}/refused", "commit", "stale or unresolved proposal")
        decision = propose(book, batch, priority)
        outcome = commit_batch(book, "batch-authorized", 1, batch, decision, priority)
        check(f"arbitration/{i}/priority", sorted(outcome["orders"]), priority[:1])
        if i == 0:
            expected = outcome
        check(f"arbitration/{i}/same-state", state_hash(outcome), state_hash(expected))

    observations = []
    context = get_context("spawn")
    with context.Manager() as manager, ProcessPoolExecutor(max_workers=2, mp_context=context) as pool:
        for i in range(14):
            path = scratch / f"local-contention-{i}.sqlite"
            Store(path, create=True, initial=before).close()
            order = priority if i % 2 == 0 else list(reversed(priority))
            if i < 2:
                got = dict(pool.submit(append, path, packets[key], None, None).result(timeout=30)
                           for key in order)
                check(f"competition/{i}/forced-order", got[order[0]], "committed")
            else:
                ready = manager.Queue()
                release = manager.Event()
                futures = [pool.submit(append, path, packets[key], ready, release) for key in order]
                reached = sorted(ready.get(timeout=30) for _ in futures)
                check(f"competition/{i}/both-ready", reached, sorted(priority))
                release.set()
                got = dict(future.result(timeout=30) for future in futures)
            result = sorted(got.values())
            check(f"competition/{i}/outcomes", result, ["committed", "stale state or commit date"])
            winner = next((key for key, value in got.items() if value == "committed"), None)
            if winner is None:
                raise RuntimeError(f"no durable winner: {got}")
            store = Store(path)
            recovered = store.restore()
            verify(recovered["cells"]["book"]["value"])
            _, held = obligations(recovered["cells"]["book"]["value"])
            check(f"competition/{i}/held-once", held["s|food"], 1)
            check(f"competition/{i}/prefix", store.verify_archive(), 1)
            check(f"competition/{i}/state", state_hash(recovered), state_hash(packets[winner]["after"]))
            check(f"competition/{i}/pending-once", sorted(recovered["pending"]), [f"fulfill-{winner}"])
            check(f"competition/{i}/no-early-receipt", store.visible("market-observer", 1), [])
            check(f"competition/{i}/receipt", store.visible("market-observer", 2),
                  [{"fact": {"reservation": winner}, "received": 2}])
            before_retry = list(store.head())
            store.close()
            check(f"competition/{i}/committed-retry",
                  list(append(path, packets[winner], None, None)), [winner, "duplicate"])
            store = Store(path)
            check(f"competition/{i}/retry-is-neutral", list(store.head()), before_retry)
            store.close()
            observations.append({"trial": i, "mode": "forced" if i < 2 else "released",
                                 "worker_submission": order, "outcomes": got, "winner": winner,
                                 "state_hash": state_hash(recovered), "head": before_retry})
    return {"priority": priority, "semantic_batch": expected, "local_trials": observations,
            "scope": "P05-J market arithmetic and durable two-writer exclusion, same Linux host"}
