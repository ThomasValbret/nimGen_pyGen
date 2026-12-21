"""EXP-08 differential at the published P08 delta boundary and its Python producer."""
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from test_world_ports import command, fixture
from worldfit import _p05j_h as freight, _p05j_market_fixture as market
from worldfit._p08_store import canonical, digest
from worldfit.world_boundary import Authority, Interval, MAX_TICK, Refusal
from worldfit.world_circuits import WorldCircuits
from worldfit.world_ports import Port


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = json.loads((ROOT / "audit/implementation/portable_reference/contracts.json").read_bytes())
PRIORITY = CONTRACT["reference"]["contention"]["priority"]
READS = [(reader, tick) for reader in ("b", "outside")
         for tick in CONTRACT["reference"]["observe_ticks"]]
CUT = CONTRACT["reference"]["cut"]["tick"]


def record(name, result):
    if output := os.environ.get("EXP08_EVIDENCE"):
        (Path(output) / name).write_bytes(canonical(result) + b"\n")


def new_market(path):
    base, authorities = fixture()
    registry = next(p.state for p in base if p.kind == "G")
    # Same dispatch grant binding pattern as ENGINE-02, with the P08 order ID.
    grant_scope = ["dispatch", "J", PRIORITY[0]]
    registry["rule"]["scope"] = [*registry["rule"]["scope"], grant_scope]
    registry["mandates"]["m"]["scope"] = [*registry["mandates"]["m"]["scope"], grant_scope]
    registry["rights"].append(registry["rights"][0] | {"id": PRIORITY[0]})
    links = {"ab": freight.Link("a", "b", 2, 1, 2, 0), "bc": freight.Link("b", "c", 2, 2, 3, 0)}
    transport = Port("H", "cargo", "freight", "food", {
        "transport": asdict(freight.Transport(0, links, {}, {}, 20)),
        "departures": {}, "origin_tick": 1, "quantum_us": 1,
        "book_key": "F", "sites": {"s": "a", "b": "c"},
    })
    terms = CONTRACT["reference"]["contention"]
    book = market.open_book(cash=terms["buyer_cash_X"], stock=terms["stock_food"])
    base = tuple(replace(port, state=book) if port.kind == "F" else port for port in base)
    return WorldCircuits.create(path, world_uid="EXP-08:P05J-market",
                                authorities=(*authorities, Authority("cargo", "H", "fixture:P09",
                                                                     Interval(0, 100))),
                                ports=(*base, transport))


def prefix(store):
    rows = store.db.execute("SELECT * FROM journal ORDER BY seq")
    return [{key: json.loads(value) if key in {"payload", "fact"} else value
             for key, value in dict(row).items()} for row in rows]


def trace(test, path, *, resume=False, reverse=False):
    """Run the same decisions on the owner boundary, recording exact audit data."""
    observations = []
    controls = []
    world = new_market(path)
    try:
        # Store access here is passive I1 evidence for the pinned ENGINE-02 schema.
        store = world._store
        initial = store.restore()
        book = world.read("F")["state"]
        terms = CONTRACT["reference"]["contention"]
        orders = [{"id": uid, "buyer": actor, "seller": "s", "currency": "X", "good": "food",
                   "qty": terms["order_food"], "price": terms["price_X"], "authorized": True}
                  for uid, actor in zip(PRIORITY, ("b", "c"))]
        if reverse:
            orders.reverse()

        def apply(request, tick):
            return world.engage(world.resolve(world.propose(request, tick=tick)), tick=tick)

        def refuse(label, reason, operation, error=Refusal):
            head, state = world.head(), canonical(store.restore())
            with test.assertRaises(error) as failure:
                operation()
            test.assertEqual(str(failure.exception), reason)
            test.assertEqual(world.head(), head)
            test.assertEqual(canonical(store.restore()), state)
            controls.append({"case": label, "reason": reason, "head": head})

        def observe(read_at):
            head = world.head()
            for reader, tick in READS:
                if tick <= read_at:
                    observations.append({"sample_after": read_at, "reader": reader, "as_of": tick,
                                         "view": world.observe(reader, tick=tick)})
            test.assertEqual(world.head(), head)

        unresolved = market.propose(book, orders)
        test.assertEqual(unresolved["status"], "nonunique")
        refuse("contention_without_priority", "stale or unresolved proposal",
               lambda: market.commit_batch(book, "tie", 1, orders, unresolved), ValueError)
        resolution = market.propose(book, orders, PRIORITY)
        test.assertEqual(resolution["selected"], ("order-b",))
        selected = next(row for row in orders if row["id"] in resolution["selected"])
        uid = selected["id"]
        buy = command(uid, "F", 0, "reserve_order", {
            "seller": selected["seller"], "currency": selected["currency"], "good": selected["good"],
            "quantity": selected["qty"], "price": selected["price"],
        }, permission=True, actor=selected["buyer"])
        refuse("noninteger_tick", "expected an exact integer in range", lambda: apply(buy, True), ValueError)
        refuse("out_of_range_tick", "tick exceeds the elapsed int64 time profile",
               lambda: apply(buy, MAX_TICK + 1), ValueError)
        apply(buy, 1)
        ship = command("shipment", "F", 1, "ship",
                       {"order": uid, "transport": "cargo", "route": ["ab", "bc"]}, permission=True)
        test.assertEqual(apply(ship, 1).fact["earliest_tick"], 4)

        def advance(tick, *, version=None, **availability):
            request = command(f"h{tick}", "cargo", tick - 1 if version is None else version,
                              "advance", {"availability": availability})
            return apply(replace(request, owner_uid="H"), tick)

        def settle(arrival):
            return command("pay", "F", 2, "settle", {"arrival": arrival, "order": uid})

        refuse("skipped_transport_tick", "transport_tick", lambda: advance(3, version=1, bc=False))
        advance(2)
        advance(3, bc=False)
        cut_state, cut_head, cut_rows = store.restore(), world.head(), prefix(store)
        test.assertEqual(cut_rows[-1]["occurrence"], CONTRACT["reference"]["cut"]["after_occurrence"])
        test.assertEqual(cut_state["ports"]["cargo"]["state"]["transport"]["trips"][uid]["quantity"], 1)
        observe(CUT)
        marker = None
        if resume:
            anchor = world.source_anchor
            store.compact()
            row = store.db.execute("SELECT * FROM checkpoints WHERE seq=?", (cut_head[0],)).fetchone()
            marker = {key: value.decode() if key == "state" else value for key, value in dict(row).items()}
            test.assertEqual(marker["state"].encode(), canonical(cut_state))
            test.assertEqual([marker["seq"], marker["row_hash"], marker["state_hash"]], list(cut_head))
            world.close()
            world = None
            # Constructor failure closes its own connection.
            with test.assertRaisesRegex(ValueError, "source anchor mismatch") as failure:
                WorldCircuits(path, expected_anchor="incorrect-anchor")
            marker["wrong_anchor_refusal"] = str(failure.exception)
            world = WorldCircuits(path, expected_anchor=anchor)
            store = world._store
            test.assertEqual(world.head(), cut_head)
            test.assertEqual(prefix(store), cut_rows)
            test.assertEqual(canonical(store.restore()), canonical(cut_state))
        test.assertEqual(advance(4, bc=True).fact["arrivals"], {})
        refuse("settlement_without_arrival", "arrival_unconfirmed", lambda: apply(settle("h4"), 4))
        observe(4)
        test.assertEqual(advance(5).fact["arrivals"][uid]["quantity"], 1)
        paid = apply(settle("h5"), 5)
        test.assertEqual((paid.fact["amount"], paid.fact["currency"]), (3, "X"))
        head = world.head()
        test.assertEqual(apply(settle("h5"), 6), paid)
        test.assertEqual(world.head(), head)
        refuse("changed_occurrence", "occurrence_conflict", lambda: apply(settle("h4"), 6))
        final = store.restore()
        test.assertEqual(final["ports"]["F"]["state"]["money"], {"b|X": 5, "c|X": 8, "s|X": 3, "b|Y": 9})
        test.assertEqual(final["ports"]["F"]["state"]["stock"]["b|food"], 1)
        test.assertEqual(list(final["ports"]["F"]["state"]["orders"]), [uid])
        observe(5)
        test.assertEqual(store.verify_archive(), head[0])
        journal = prefix(store)
        test.assertEqual(journal[:len(cut_rows)], cut_rows)
        for sample in observations:
            expected = [r["occurrence"] for r in journal
                        if r["stamp"] <= sample["as_of"] <= sample["sample_after"] and sample["reader"] == "b"]
            test.assertEqual([v["fact"]["occurrence_uid"] for v in sample["view"]], expected)
        return {"initial": initial, "cut": cut_state, "cut_head": cut_head, "final": final,
                "head": head, "journal": journal, "observations": observations, "controls": controls,
                "selection": resolution, "paid": paid.fact}, marker
    finally:
        if world is not None:
            world.close()


class PortableReference(unittest.TestCase):
    def test_reference_continuous_checkpoint_and_permuted_proposals(self):
        with TemporaryDirectory() as work:
            folder = Path(work)
            continuous, _ = trace(self, folder / "continuous.sqlite")
            resumed, checkpoint = trace(self, folder / "resumed.sqlite", resume=True)
            permuted, _ = trace(self, folder / "permuted.sqlite", reverse=True)
        self.assertEqual(canonical(continuous), canonical(resumed))
        self.assertEqual(canonical(continuous), canonical(permuted))
        record("python.json", continuous | {"checkpoint": checkpoint,
               "comparisons": {"checkpoint": "exact", "permutation": "exact"}})


@unittest.skipUnless(os.environ.get("EXP08_NIM"), "set EXP08_NIM to run the pinned Nim boundary")
class NativeProjection(unittest.TestCase):
    def test_committed_delta_projection(self):
        locked = CONTRACT["history"]["p08_native"]
        with TemporaryDirectory() as work:
            folder = Path(work)
            src, binary, packet_path = (folder / name for name in ("native.nim", "native", "packet.json"))
            source = subprocess.check_output(
                ["git", "show", f"{locked['commit']}:{locked['path']}"], cwd=ROOT)
            self.assertEqual(digest(source), locked["sha256"])
            src.write_bytes(source)
            nim = os.environ["EXP08_NIM"]
            args = ["c", "--hints:off", "--stackTrace:off", "--lineTrace:off",
                    "--nimcache:cache", "--out:native", "native.nim"]
            version = subprocess.run([nim, "--version"], capture_output=True, check=True, cwd=folder)
            build = subprocess.run([nim, *args], capture_output=True, cwd=folder)
            evidence = {"compiler": version.stdout.decode(), "flags": args, "runs": {},
                        "build": {"exit": build.returncode, "stdout": build.stdout.decode(),
                                  "stderr": build.stderr.decode()}}
            record("nim.json", evidence)
            self.assertEqual(build.returncode, 0, build.stderr.decode())
            expected, _ = trace(self, folder / "oracle.sqlite")
            changes = [{"operations": r["payload"], "fact": r["fact"]} for r in expected["journal"]]
            split = expected["cut_head"][0]

            def run(label, initial, transactions, reader, tick):
                packet = {"initial": initial, "transactions": transactions, "reader": reader, "as_of": tick}
                wire = canonical(packet)
                packet_path.write_bytes(wire)
                result = subprocess.run([binary, packet_path], capture_output=True)
                evidence["runs"][label] = {"packet_sha256": digest(wire), "exit": result.returncode,
                                           "stdout": result.stdout.decode(), "stderr": result.stderr.decode()}
                record("nim.json", evidence)
                return result

            for reader, tick in READS:
                continuous = run(f"continuous:{reader}:{tick}", expected["initial"], changes, reader, tick)
                first = run(f"prefix:{reader}:{tick}", expected["initial"], changes[:split], reader, tick)
                self.assertEqual(first.returncode, 0, first.stderr.decode())
                before = json.loads(first.stdout)
                self.assertEqual(canonical(before["state"]), canonical(expected["cut"]))
                second = run(f"suffix:{reader}:{tick}", before["state"], changes[split:], reader, tick)
                self.assertEqual(second.returncode, 0, second.stderr.decode())
                after = json.loads(second.stdout)
                resumed = after | {"observations": before["observations"] + after["observations"]}
                self.assertEqual(continuous.returncode, 0, continuous.stderr.decode())
                self.assertEqual(canonical(json.loads(continuous.stdout)), canonical(resumed))
                view = next(row["view"] for row in expected["observations"]
                            if row["sample_after"] == 5 and row["reader"] == reader and row["as_of"] == tick)
                self.assertEqual(canonical(resumed), canonical({"state": expected["final"], "observations": view}))
            invalid = run("root_deletion", expected["initial"],
                          [{"operations": [["del", []]], "fact": {}}], "b", CUT)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn(b"root deletion", invalid.stderr)
            self.assertEqual(invalid.stdout, b"")


if __name__ == "__main__":
    unittest.main()
