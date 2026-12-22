"""EXP-04 transport and accounting contrasts in the ENGINE-01 reference profile."""

from contextlib import closing
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_world_ports import command, fixture
from worldfit._p08_store import Store
from worldfit.mobility_presence import mobility_balance
from worldfit.world_boundary import Refusal
from worldfit.world_ports import WorldPorts


DISPATCH = command("H:depart", "H", 0, "dispatch",
                   {"cargo": "b", "route": ["NS"], "unit_uid": "person"}, permission=True)
DEPARTURE = command("E:depart", "E", 0, "record_departure",
                    {"person_uid": "b", "transport_receipt": DISPATCH.occurrence_uid})
ARRIVAL = command("E:arrive", "E", 1, "record_arrival",
                  {"person_uid": "b", "transport_receipt": "H:arrive"})
SETTLEMENT = command("E:settle", "E", 2, "settle",
                     {"person_uid": "b", "destination": "S"})


def advance(occurrence, version, availability=None):
    payload = {} if availability is None else {"availability": {"NS": availability}}
    return command(occurrence, "H", version, "advance", payload)


def receipt_data(receipt):
    data = asdict(receipt)
    del data["_fact"]
    return data | {"fact": receipt.fact}


class MobilityPresenceTests(unittest.TestCase):
    def execute(self, *, cut=False, delay=False, refuse=False, rollback=False, duplicates=False,
                no_mandate=False):
        ports, owners = fixture()
        timeline = []
        receipts = []

        with TemporaryDirectory() as directory:
            path = Path(directory) / "mobility.sqlite"
            world = WorldPorts.create(path, world_uid="EXP-04:reference", authorities=owners, ports=ports)
            anchor = world.source_anchor

            def snapshot():
                head = world.head()
                ports = {key: world.read(key) for key in ("H", "E", "G")}
                accounting = mobility_balance(world, "E")
                self.assertEqual(world.head(), head)
                self.assertEqual(accounting["world"], 2)
                self.assertEqual(accounting["physical_residual"], 0)
                self.assertEqual(accounting["unlocated"], [])
                self.assertEqual(accounting["without_residence"], [])
                self.assertEqual(accounting["residences"]["N"]["people"], ["b", "c"])
                self.assertEqual(accounting["residences"]["N"]["entries"], 2)
                for ledger in accounting["residences"].values():
                    self.assertEqual(ledger["residual"], 0)
                    self.assertEqual(ledger["exits"], 0)
                quantity = world.balance("H")["quantity"]
                self.assertEqual(quantity["total"], 1)
                self.assertEqual(quantity["lost"], 0)
                self.assertEqual(quantity["held"] + quantity["in_transit"], 1)
                return {"head": head, "ports": ports, "accounting": accounting,
                        "transport_balance": world.balance("H")}

            def commit(request, tick, *, hook=None):
                before = snapshot()
                resolution = world.resolve(world.propose(request, tick=tick))
                receipt = world.engage(resolution, tick=tick, **({} if hook is None else {"hook": hook}))
                timeline.append({"command": asdict(request), "tick": tick, "before": before,
                                 "after": snapshot(), "receipt": receipt_data(receipt)})
                if receipt.occurrence_uid not in receipts:
                    receipts.append(receipt.occurrence_uid)
                return receipt

            def rejected(request, tick, reason):
                before = snapshot()
                with self.assertRaisesRegex(Refusal, f"^{reason}$"):
                    commit(request, tick)
                after = snapshot()
                self.assertEqual(before, after)
                timeline.append({"command": asdict(request), "tick": tick, "reason": reason,
                                 "before": before, "after": after})

            def reopen(label, *, checkpoint=False):
                nonlocal world
                before = snapshot()
                world.close()
                cut = {"reopen": label, "anchor": anchor, "before": before}
                if checkpoint:
                    with closing(Store(path)) as store:
                        self.assertEqual(store.compact(), 0)
                        row = store.db.execute("SELECT * FROM checkpoints WHERE seq=?",
                                               (before["head"][0],)).fetchone()
                        self.assertEqual(row["row_hash"], before["head"][1])
                        self.assertEqual(row["state_hash"], before["head"][2])
                        cut["checkpoint"] = dict(row) | {"state": json.loads(row["state"])}
                world = WorldPorts(path, expected_anchor=anchor)
                after = snapshot()
                self.assertEqual(before, after)
                timeline.append(cut | {"after": after})

            try:
                initial = snapshot()
                self.assertEqual(initial["accounting"]["present"], {"N": ["b", "c"]})
                if no_mandate:
                    rejected(replace(DISPATCH, permission=None), 0, "permission_missing")
                departed = commit(DISPATCH, 0)
                self.assertEqual(departed.fact["earliest_tick"], 20)
                self.assertEqual(departed.fact["quantum_us"], 10)
                projected = commit(DEPARTURE, 0)
                self.assertEqual(projected.dependencies, (departed.authority,))
                self.assertEqual(world.read("H")["state"]["departures"], {"b": departed.occurrence_uid})
                self.assertEqual(mobility_balance(world, "E")["in_transit"], {"b": departed.occurrence_uid})
                self.assertEqual(mobility_balance(world, "E")["present"], {"N": ["c"]})

                tick, version = 10, 1
                if delay:
                    stalled = commit(advance("H:stall", version, False), tick)
                    self.assertEqual(stalled.fact["arrivals"], {})
                    self.assertEqual(world.read("H")["state"]["transport"]["trips"]["b"]["remaining"], 2)
                    tick, version = 20, 2
                progress = commit(advance("H:progress", version, True), tick)
                self.assertEqual(progress.fact["arrivals"], {})
                self.assertEqual(world.read("H")["state"]["transport"]["trips"]["b"]["remaining"], 1)
                if cut:
                    reopen("in_transit", checkpoint=True)
                    self.assertEqual(world.receipt(DISPATCH.occurrence_uid), departed)
                    self.assertEqual(world.receipt("H:progress"), progress)
                if refuse:
                    rejected(ARRIVAL, tick, "transport_receipt_missing")
                    rejected(replace(ARRIVAL, payload=ARRIVAL.payload |
                                     {"transport_receipt": progress.occurrence_uid}), tick + 1,
                             "arrival_unconfirmed")
                self.assertEqual(world.presence("E", "S")["physical"], 0)

                lands_at = tick + 10
                arrived = commit(advance("H:arrive", version + 1), lands_at)
                self.assertEqual(arrived.fact["arrivals"], {
                    "b": {"departure": departed.occurrence_uid, "destination": "S",
                          "unit": "person", "quantity": 1},
                })
                self.assertEqual(arrived.authority, departed.authority)
                self.assertEqual(arrived.committed_at.tick, lands_at)
                self.assertEqual(world.read("H")["state"]["transport"]["custody"], {"b": ["S", 1]})
                self.assertEqual(world.presence("E", "S")["physical"], 0)

                # Commit H and receive it at E in two independently dated writes.
                recorded_at = lands_at + 1
                if rollback:
                    before = snapshot()

                    def fail(stage):
                        if stage == "before_commit":
                            raise RuntimeError(stage)

                    with self.assertRaisesRegex(RuntimeError, "^before_commit$"):
                        commit(ARRIVAL, recorded_at, hook=fail)
                    reopen("after_E_rollback")
                    self.assertIsNone(world.receipt(ARRIVAL.occurrence_uid))
                    self.assertEqual(world.receipt(arrived.occurrence_uid), arrived)
                    self.assertEqual(snapshot(), before)
                    timeline.append({"command": asdict(ARRIVAL), "tick": recorded_at,
                                     "reason": "before_commit", "before": before, "after": snapshot()})
                recorded = commit(ARRIVAL, recorded_at)
                self.assertEqual(recorded.dependencies, (arrived.authority,))
                self.assertEqual(recorded.committed_at.tick, recorded_at)
                self.assertEqual(recorded.fact, {
                    "person_uid": "b", "source_receipt": "H:arrive", "effective_tick": lands_at,
                    "location": "S", "residence": "N",
                })
                self.assertEqual(mobility_balance(world, "E")["present"], {"N": ["c"], "S": ["b"]})
                self.assertEqual(mobility_balance(world, "E")["in_transit"], {})
                self.assertEqual(mobility_balance(world, "E")["residences"]["S"]["people"], [])

                if duplicates:
                    reopen("after_E_arrival")
                    before = snapshot()
                    self.assertEqual(commit(ARRIVAL, recorded_at + 1), recorded)
                    self.assertEqual(snapshot(), before)
                    rejected(replace(ARRIVAL, payload=ARRIVAL.payload | {"person_uid": "c"}),
                             recorded_at + 1, "occurrence_conflict")
                    rejected(replace(ARRIVAL, occurrence_uid="E:duplicate", expected_version=2),
                             recorded_at + 1, "transport_receipt_used")
                if no_mandate:
                    # Revoke the supplied transport mandate after the arrival.
                    # The fixture has neither an establishment rule nor a mandate for it.
                    commit(command("G:revoke", "G", 0, "revoke_mandate",
                                   {"mandate_uid": "m", "receipt_tick": recorded_at + 1},
                                   actor="registrar"), recorded_at + 1)
                    rejected(SETTLEMENT, recorded_at + 2, "unsupported_action")
                    self.assertEqual(world.receipt(ARRIVAL.occurrence_uid), recorded)

                result = {"anchor": anchor, "timeline": timeline, "final": snapshot(),
                          "receipts": [receipt_data(world.receipt(uid)) for uid in receipts]}
            finally:
                world.close()

            with closing(Store(path)) as store:
                store.verify_archive()
                result["journal"] = [
                    dict(row) | {"payload": json.loads(row["payload"]), "fact": json.loads(row["fact"])}
                    for row in store.db.execute("SELECT * FROM journal ORDER BY seq")
                ]
        return result

    def witness(self, case, **result):
        if path := os.environ.get("EXP04_WITNESSES"):
            with Path(path).open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"case": case, **result}, sort_keys=True) + "\n")

    def test_continuous_and_resumed_commit_sequences_match(self):
        continuous = self.execute()
        resumed = self.execute(cut=True)
        self.assertEqual(continuous["timeline"], [step for step in resumed["timeline"] if "reopen" not in step])
        for key in ("final", "journal", "receipts", "anchor"):
            self.assertEqual(continuous[key], resumed[key])
        self.witness("resume_in_transit", continuous=continuous, resumed=resumed)

    def test_delay_and_premature_arrival(self):
        self.witness("delay_and_premature", **self.execute(cut=True, delay=True, refuse=True))

    def test_retry_after_h_commit_and_duplicate_e_delivery(self):
        self.witness("rollback_retry_and_duplicate", **self.execute(cut=True, rollback=True, duplicates=True))

    def test_arrival_survives_unsupported_settlement_without_mandate(self):
        self.witness("establishment_unavailable", **self.execute(no_mandate=True))


if __name__ == "__main__":
    unittest.main()
