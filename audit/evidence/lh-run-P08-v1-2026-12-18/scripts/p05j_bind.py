"""Observe the unmodified P05-J fixture Ledger, then replay its boundary calls."""
from dataclasses import asdict
from fractions import Fraction
import importlib
import json
from pathlib import Path
import sys

from store import canonical


def capture(root):
    sys.path.insert(0, str(root / "scripts"))
    circuits = importlib.import_module("circuits")
    upstream = importlib.import_module("ledger")
    traces = importlib.import_module("trace")
    references = traces.load_references(root)
    policy = json.loads((root / "data/fixture_policy.json").read_bytes())["examples"]
    contracts = {item["node"]: item for item in json.loads((root / "bound_ports.json").read_bytes())}
    original = upstream.Ledger
    cases = {}
    archived = {}

    for name in ("market", "care", "civil", "learning"):
        commands = []

        class RecordingLedger(original):
            def commit(self, proposal, time, **keywords):
                before = self.snapshot()
                status = super().commit(proposal, time, **keywords)
                if status == "committed":
                    commands.append({"operation": "commit", "id": proposal.occurrence, "time": list(time),
                                     "proposal": asdict(proposal), "keywords": keywords,
                                     "before": before, "after": self.snapshot()})
                return status

            def partition_at_boundary(self, keys, tick, owners, microstep=0):
                before = self.snapshot()
                result = super().partition_at_boundary(keys, tick, owners, microstep)
                commands.append({"operation": "transfer", "id": "p08-boundary-" + str(len(commands)),
                                 "time": list(upstream.stamp(tick, microstep=microstep)), "keys": keys,
                                 "owners": owners, "tick": tick, "microstep": microstep,
                                 "before": before, "after": self.snapshot()})
                return result

        circuits.Ledger = RecordingLedger
        try:
            checks = circuits.Checks()
            if name == "market":
                result, trace = circuits.market_circuit(references, contracts, checks, closed=True,
                    revoked=False, late_revoke=True, observe=True, **policy["market"])
            elif name == "care":
                care = policy["care"]
                result, trace = circuits.house_circuit(references, contracts, checks,
                    supply=care["stock"], amount=care["unit"], delay=care["effect_delay_quanta"],
                    care_window=care["care_window_start"])
            elif name == "civil":
                procedure = policy["procedure"]
                result, trace = circuits.civil_circuit(references, contracts, checks,
                    observe=True, conflicting=True, case=procedure["case"],
                    effective=procedure["effective_tick"], notification_due=procedure["notification_due_tick"])
            else:
                learning = policy["learning"]
                result, trace = circuits.learning_circuit(references, contracts, checks, observe=True,
                    pause=True, prior=Fraction(learning["prior_fixture_score"]),
                    feedback=Fraction(learning["observed_fixture_feedback"]), weight=Fraction(learning["fixture_weight"]))
        finally:
            circuits.Ledger = original
        if checks.total()[0] != checks.total()[1] or not commands:
            raise ValueError(f"upstream fixture failed: {name}")
        for command in commands:
            command["fact"] = {"kind": command["operation"], "scope": trace.scenario}
        if name == "civil":
            execute = next(row for row in commands if row["id"] == "case-execute")
            notice_time = procedure["notification_due_tick"] * upstream.QUANTUM
            receipt = next(row for row in trace.rows if row["node"] == "G.notify")
            execute["fact"].update({"notice": {"id": "p08-civil-notice", "due": notice_time},
                                    "audience": {"p": notice_time},
                                    "public": {"case": procedure["case"], "effective": procedure["effective_tick"]},
                                    "trace_occurrence": receipt["occurrence"], "source": "P05-J civil fixture"})
        cases[name] = json.loads(canonical(commands))
        archived[name] = {"scenario": trace.scenario, "result": result, "trace": trace.rows, "checks": checks.rows}
    return cases, archived, upstream


def replay(upstream, start, commands):
    ledger = upstream.Ledger.restore({"anchors": {}, "residual": start["cells"],
              "pending": start["pending"], "committed": start["committed"],
              "authority_transfers": start["authority_transfers"], "now": start["now"]})
    for command in commands:
        if canonical(ledger.snapshot()) != canonical(command["before"]):
            raise ValueError("boundary replay before mismatch")
        if command["operation"] == "transfer":
            ledger.partition_at_boundary(command["keys"], command["tick"], command["owners"], command["microstep"])
        else:
            values = command["proposal"].copy()
            values["time"], values["valid_until"] = tuple(values["time"]), tuple(values["valid_until"])
            ledger.commit(upstream.Proposal(**values), tuple(command["time"]), **command["keywords"])
        if canonical(ledger.snapshot()) != canonical(command["after"]):
            raise ValueError("boundary replay result mismatch")
    return ledger.snapshot()
