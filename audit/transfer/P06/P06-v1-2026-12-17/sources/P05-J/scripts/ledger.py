"""Small versioned instance boundary used by the four P05-J experiments."""
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json


MAX_INT = 2**63 - 1
QUANTUM = 10**6
PHASE = {"snapshot": 0, "propose": 1, "resolve": 2, "commit": 3, "notify": 4}


class Refused(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Refused(reason)


def stamp(tick, phase="commit", microstep=0):
    require(type(tick) is int and 0 <= tick <= MAX_INT // QUANTUM, "tick out of range")
    require(type(microstep) is int and 0 <= microstep <= MAX_INT, "microstep out of range")
    return tick * QUANTUM, microstep, PHASE[phase]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Proposal:
    occurrence: str
    time: tuple
    valid_until: tuple
    reads: dict
    updates: dict
    owners: dict
    units: dict


class Ledger:
    def __init__(self, seeds):
        self.cells = {key: {"owner": owner, "unit": unit, "version": 0, "epoch": 0,
                            "since_us": 0, "value": deepcopy(value)}
                      for key, (owner, unit, value) in seeds.items()}
        self.pending = {}
        self.committed = {}
        self.authority_transfers = []
        self.now = stamp(0, "snapshot")

    def snapshot(self):
        return deepcopy({"cells": self.cells, "pending": self.pending,
                         "committed": self.committed, "authority_transfers": self.authority_transfers,
                         "now": list(self.now)})

    def partition(self, anchors):
        require(set(anchors) <= self.cells.keys(), "unknown anchor")
        packet = self.snapshot()
        cells = packet.pop("cells")
        packet["anchors"] = {key: cells[key] for key in cells if key in anchors}
        packet["residual"] = {key: cells[key] for key in cells if key not in anchors}
        return packet

    @classmethod
    def restore(cls, packet):
        require(not packet["anchors"].keys() & packet["residual"].keys(), "duplicate authority")
        restored = cls({})
        restored.cells = deepcopy(packet["anchors"] | packet["residual"])
        restored.pending = deepcopy(packet["pending"])
        restored.committed = deepcopy(packet["committed"])
        restored.authority_transfers = deepcopy(packet["authority_transfers"])
        restored.now = tuple(packet["now"])
        return restored

    def version(self, key):
        cell = self.cells[key]
        return [cell["version"], cell["epoch"]]

    def read(self, key):
        return deepcopy(self.cells[key]["value"])

    def proposal(self, occurrence, tick, updates, owners, units, read=(), horizon=None, microstep=0):
        time = stamp(tick, "propose", microstep)
        expires = stamp(horizon if horizon is not None else tick, "commit", microstep)
        keys = set(updates) | set(read)
        return Proposal(occurrence, time, expires,
                        {key: self.version(key) for key in sorted(keys)},
                        deepcopy(updates), dict(owners), dict(units))

    def commit(self, proposal, time, *, add=None, finish=None):
        descriptor = {"reads": proposal.reads, "updates": proposal.updates,
                      "owners": proposal.owners, "units": proposal.units, "time": list(time),
                      "proposed": list(proposal.time), "until": list(proposal.valid_until),
                      "add": add, "finish": finish}
        fingerprint = sha(descriptor)
        occurrence = proposal.occurrence
        require(bool(occurrence), "empty occurrence")
        if occurrence in self.committed:
            require(self.committed[occurrence] == fingerprint, "conflicting occurrence")
            return "duplicate"
        require(time[2] == PHASE["commit"] and time >= self.now, "commit phase or order")
        require(proposal.time <= time <= proposal.valid_until, "expired or premature proposal")
        require(proposal.updates.keys() == proposal.owners.keys() == proposal.units.keys(),
                "incomplete declaration")
        require(proposal.updates.keys() <= proposal.reads.keys(), "write without version")
        for key, expected in proposal.reads.items():
            require(self.version(key) == expected, "stale version or authority")
        for key, value in proposal.updates.items():
            cell = self.cells[key]
            require(cell["owner"] == proposal.owners[key] and time[0] >= cell["since_us"], "wrong owner")
            require(cell["unit"] == proposal.units[key], "wrong unit")
            if cell["unit"].startswith(("Q:", "JPY:", "USD:", "X:")):
                require(type(value) is int and 0 <= value <= MAX_INT, "invalid integer balance")
        if add:
            require(add["id"] not in self.pending and add["key"] in proposal.updates, "duplicate or unanchored obligation")
            require(type(add["due_us"]) is int and time[0] <= add["due_us"] <= MAX_INT, "invalid deadline")
        if finish:
            obligation = self.pending.get(finish)
            require(obligation is not None and time[0] >= obligation["due_us"], "pending or already fulfilled")
            require(obligation["key"] in proposal.updates, "completion without owner")
        for key, value in proposal.updates.items():
            self.cells[key]["value"] = deepcopy(value)
            self.cells[key]["version"] += 1
        if add:
            self.pending[add["id"]] = deepcopy(add)
        if finish:
            del self.pending[finish]
        self.committed[occurrence] = fingerprint
        self.now = time
        return "committed"

    def transfer(self, expected, replacements, time):
        require(time[2] == PHASE["commit"] and time >= self.now, "transfer phase or order")
        require(replacements and expected.keys() == replacements.keys(), "partial transfer")
        require(all(self.version(key) == version for key, version in expected.items()), "stale authority")
        require(all(owner and owner != self.cells[key]["owner"]
                    and time[0] > self.cells[key]["since_us"]
                    for key, owner in replacements.items()), "invalid transfer")
        changes = {key: {"previous_owner": self.cells[key]["owner"], "owner": owner,
                         "prior_start_us": self.cells[key]["since_us"], "previous_end_us": time[0],
                         "new_epoch": self.cells[key]["epoch"] + 1}
                   for key, owner in sorted(replacements.items())}
        for key, owner in replacements.items():
            cell = self.cells[key]
            cell.update(owner=owner, epoch=cell["epoch"] + 1, since_us=time[0])
        self.authority_transfers.append({"time": list(time), "changes": changes})
        self.now = time

    def partition_at_boundary(self, keys, tick, owners, microstep=0):
        """The trial validates the entire packet before replacing the current authority map."""
        require(set(keys) == owners.keys(), "omitted authority key")
        trial = self.restore(self.partition(keys))
        trial.transfer({key: self.version(key) for key in keys}, owners,
                       stamp(tick, microstep=microstep))
        self.cells = trial.cells
        self.authority_transfers = trial.authority_transfers
        self.now = trial.now
