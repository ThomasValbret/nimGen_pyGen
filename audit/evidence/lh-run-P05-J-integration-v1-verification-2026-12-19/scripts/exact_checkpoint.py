"""Lossless checkpoint boundary for the P05-J reference ledger."""

from ledger import Ledger, require, sha


def restore_exact(packet, expected_snapshot_sha256):
    restored = Ledger.restore(packet)
    snapshot = restored.snapshot()
    require(sha(snapshot) == expected_snapshot_sha256, "checkpoint differs from source snapshot")
    require(all(obligation["key"] in snapshot["cells"] for obligation in snapshot["pending"].values()),
            "checkpoint obligation has no instance")
    return restored
