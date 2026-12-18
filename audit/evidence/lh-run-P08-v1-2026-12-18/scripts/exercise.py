"""Crash, archive, concurrency and legacy interfaces for the P08 experiment."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import time

from p05j_bind import capture, replay
from store import Store, apply, canonical, diff, state_hash

SELF = Path(__file__).resolve()


def save(path, value):
    def exact(obj):
        if isinstance(obj, Fraction):
            return {"numerator": obj.numerator, "denominator": obj.denominator}
        raise TypeError(type(obj).__name__)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, default=exact) + "\n")


def append(db, row, hook=lambda stage: None):
    return db.append(row["id"], row["before"], row["after"], row["time"][0], row["fact"], hook)


def child(mode, files):
    path, *args = files
    if mode == "legacy":
        base, kind, packet, steps, result = args
        sys.path.insert(0, base)
        from worldfit.game_core import GameWorld, canonical_bytes
        from worldfit.social_life import SocialWorld
        cls = GameWorld if kind == "game" else SocialWorld
        resumed = cls.from_snapshot(json.loads(Path(packet).read_bytes()))
        resumed.run(int(steps))
        Path(result).write_bytes(canonical_bytes(resumed.snapshot()))
        return
    db = Store(path)
    try:
        if mode == "restore":
            print(canonical(db.restore()).decode())
            return
        if mode == "contest":
            row_path, barrier = map(Path, args)
            print("ready", flush=True)
            until = time.monotonic() + 8
            while not barrier.exists():
                if time.monotonic() >= until:
                    raise TimeoutError("contest barrier")
                time.sleep(0.002)
            try:
                print(append(db, json.loads(row_path.read_bytes())))
            except ValueError as exc:
                print(str(exc))
            return
        failpoint = args[-1]

        def kill(stage):
            if stage == failpoint:
                os.kill(os.getpid(), signal.SIGKILL)

        if mode == "append":
            append(db, json.loads(Path(args[0]).read_bytes()), kill)
        elif mode == "compact":
            db.compact(kill)
        elif mode == "deliver":
            db.deliver(args[0], int(args[1]), kill)
        else:
            raise ValueError(mode)
    finally:
        db.close()


class Checks:
    def __init__(self):
        self.rows = []

    def check(self, name, actual, expected):
        self.rows.append({"test": name, "pass": actual == expected, "actual": actual, "expected": expected})

    def rejects(self, name, call, reason):
        try:
            call()
        except (ValueError, KeyError, sqlite3.DatabaseError) as exc:
            self.check(name, reason in str(exc), True)
        else:
            self.check(name, "accepted", reason)


def run_child(mode, *args):
    return subprocess.run([sys.executable, "-B", str(SELF), mode, *(str(x) for x in args)],
                          capture_output=True, timeout=16)


def fixture_database(path, commands, period):
    return Store(path, create=True, initial=commands[0]["before"], period=period)


def crash_matrix(scratch, cases, upstream, checks):
    recovery = []
    for case in ("market", "care", "civil", "learning"):
        rows = cases[case]
        transfer_at = next(i for i, row in enumerate(rows) if row["operation"] == "transfer")
        for period in (1, 16):
            for target in sorted({0, transfer_at, len(rows) - 1}):
                for stage in ("after_journal", "before_commit", "after_commit"):
                    test = f"{case}/{period}/{target}/{stage}"
                    root = scratch / f"{case}-{period}-{target}-{stage}"
                    root.mkdir()
                    path = root / "state.db"
                    db = fixture_database(path, rows, period)
                    for row in rows[:target]:
                        append(db, row)
                    db.close()
                    incoming = root / "incoming.json"
                    save(incoming, rows[target])
                    crashed = run_child("append", path, incoming, stage)
                    checks.check(test + "/killed", crashed.returncode, -signal.SIGKILL)
                    expected = target + (stage == "after_commit")
                    prefix = rows[expected - 1]["after"] if expected else rows[0]["before"]
                    fresh = run_child("restore", path)
                    checks.check(test + "/fresh-reader", fresh.returncode, 0)
                    db = Store(path)
                    checks.check(test + "/prefix", (db.head()[0], db.verify_archive()), (expected, expected))
                    checks.check(test + "/exact-recovery", state_hash(json.loads(fresh.stdout)), state_hash(prefix))
                    nth = sum("notice" in row["fact"] for row in rows[:expected])
                    checks.check(test + "/transactional-outbox", db.db.execute("SELECT count(*) FROM outbox").fetchone()[0], nth)
                    checks.check(test + "/upstream-continuation", state_hash(replay(upstream, db.restore(), rows[expected:])),
                                 state_hash(rows[-1]["after"]))
                    for row in rows[target:]:
                        append(db, row)
                    checks.check(test + "/final-state", state_hash(db.restore()), state_hash(rows[-1]["after"]))
                    checks.check(test + "/once", db.head()[0], len(rows))
                    recovery.append({"case": test, "killed_status": crashed.returncode,
                                     "expected_prefix_after_kill": expected, "final": list(db.head())})
                    db.close()
    return recovery


def archive_checks(scratch, rows, upstream, checks):
    path = scratch / "civil.db"
    db = fixture_database(path, rows, 2)
    for row in rows:
        append(db, row)
    seq, head, world = db.head()
    expected = rows[-1]["after"]
    notice = next(row["fact"]["notice"] for row in rows if "notice" in row["fact"])
    visible = db.visible("p", notice["due"])
    checks.check("civil/withheld-until-receipt", db.visible("p", notice["due"] - 1), [])
    checks.check("civil/audience", db.visible("other", notice["due"] + 2), [])
    checks.check("civil/authorized-record", visible, [{"fact": {"case": "civil-case-1", "effective": 3},
                                                    "received": notice["due"]}])
    checks.check("civil/passive-view-neutral", db.head(), (seq, head, world))
    checks.check("civil/no-early-delivery", db.deliver(notice["id"], notice["due"] - 1), "not-due")
    db.close()

    for stage in ("before_commit", "after_commit"):
        killed = run_child("compact", path, stage)
        checks.check("civil/compaction/" + stage + "/killed", killed.returncode, -signal.SIGKILL)
        db = Store(path)
        checks.check("civil/compaction/" + stage + "/head", db.head(), (seq, head, world))
        checks.check("civil/compaction/" + stage + "/state", db.restore(), expected)
        checks.check("civil/compaction/" + stage + "/view", db.visible("p", notice["due"]), visible)
        db.close()

    killed = run_child("deliver", path, notice["id"], notice["due"], "after_receipt")
    checks.check("civil/kill-after-receipt-before-ack", killed.returncode, -signal.SIGKILL)
    db = Store(path)
    checks.check("civil/one-outbox-receipt", db.deliver(notice["id"], notice["due"]), "duplicate")
    checks.check("civil/receipt-acknowledged", db.db.execute("SELECT acknowledged FROM outbox").fetchone()[0], 1)
    checks.check("civil/exactly-one-receipt-for-fixture", db.db.execute("SELECT count(*) FROM received").fetchone()[0], 1)
    checks.check("civil/receipt-does-not-rewrite-world", db.head(), (seq, head, world))
    checks.check("civil/archive-fully-verified", db.verify_archive(), seq)
    checks.check("civil/after-compaction-replay", replay(upstream, db.restore(), []), expected)
    db.compact()
    db.close()

    damaged = scratch / "civil-damaged.db"
    damaged.write_bytes(path.read_bytes())
    db = Store(damaged)
    db.db.execute("UPDATE journal SET fact=? WHERE seq=1", (canonical({"changed": True}),))
    checks.rejects("civil/corrupt-archive-rejected", db.verify_archive, "broken causal prefix")
    db.db.execute("UPDATE checkpoints SET state=? WHERE seq>0", (canonical({"changed": True}),))
    checks.rejects("civil/corrupt-checkpoint-rejected", db.restore, "checkpoint checksum")
    db.close()
    return {"actor_view": visible, "durable_head": [seq, head, world],
            "persistence_scope": "notification sink represented by this SQLite test; no external exactly-once claim"}


def contention(scratch, checks):
    initial = {"on_hand": 1, "allocated": 0}
    path = scratch / "contention.db"
    first = {"id": "contention-fixture-a", "before": initial,
             "after": {"on_hand": 0, "allocated": 1, "winner": "a"},
             "time": [1], "fact": {"kind": "test-initial-authorization"}}
    rival = deepcopy(first)
    rival["id"], rival["after"]["winner"] = "contention-fixture-b", "b"
    db = Store(path, create=True, initial=initial, period=4)
    incoming = scratch / "same-proposal.json"
    save(incoming, first)
    gate = scratch / "contest-gate"
    processes = [subprocess.Popen([sys.executable, "-B", str(SELF), "contest", str(path),
                                  str(incoming), str(gate)], stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True) for _ in range(2)]
    try:
        time.sleep(0.08)
        gate.touch()
        observed = []
        for process in processes:
            out, err = process.communicate(timeout=14)
            if process.returncode:
                raise RuntimeError(err)
            observed.append(out.splitlines()[-1])
    finally:
        for process in processes:
            if process.poll() is None:
                process.kill()
                process.wait()
    checks.check("contention/same-occurrence-across-processes", sorted(observed), ["committed", "duplicate"])
    checks.rejects("contention/stale-rival-refused", lambda: append(db, rival), "stale")
    rival["id"] = first["id"]
    checks.rejects("contention/conflicting-identity-refused", lambda: append(db, rival), "conflicting occurrence")
    checks.check("contention/single-winner", db.restore(), first["after"])
    checks.check("contention/no-archive-row-for-rejections", db.verify_archive(), 1)
    db.close()
    return observed


def legacy(base, out, checks):
    sys.path.insert(0, str(base))
    from worldfit.game_core import canonical_bytes, create_world
    from worldfit.social_life import create_social_world

    results = {}
    for kind, uninterrupted, segmented, steps, tail, actions in [
        ("game", create_world(seed="review-resume", population=6),
         create_world(seed="review-resume", population=6), 5, 7,
         [{"tick": 0, "actor": "person-0000", "kind": "assign", "activity": "rest"},
          {"tick": 7, "actor": "person-0000", "kind": "assign", "activity": "work"}]),
        ("social", create_social_world(seed="social-review-checkpoint"),
         create_social_world(seed="social-review-checkpoint"), 19, 29, None)
    ]:
        uninterrupted.run(steps + tail, actions=actions)
        segmented.run(steps, actions=actions)
        origin = out / f"{kind}-snapshot.json"
        origin.write_bytes(canonical_bytes(segmented.snapshot()))
        restored = out / f"{kind}-resumed.json"
        completed = run_child("legacy", "unused", base, kind, origin, tail, restored)
        checks.check(f"legacy/{kind}/process-exit", completed.returncode, 0)
        if completed.returncode:
            raise RuntimeError(completed.stderr)
        expected = canonical_bytes(uninterrupted.snapshot())
        observed = restored.read_bytes()
        checks.check(f"legacy/{kind}/byte-continuation", sha256(observed).hexdigest(), sha256(expected).hexdigest())
        decoded = json.loads(origin.read_bytes())
        db = Store(out / f"{kind}-wrapper.db", create=True,
                   initial={"legacy": {}, "profile": "p08-test-container"})
        pre = db.restore()
        post = pre | {"legacy": decoded, "legacy_byte_hash": sha256(origin.read_bytes()).hexdigest()}
        fact = {"kind": "migration-envelope-test", "profile": decoded["version"]}
        checks.check(f"legacy/{kind}/migration-committed", db.append("p08-legacy-import", pre, post, 0, fact), "committed")
        checks.check(f"legacy/{kind}/migration-idempotent", db.append("p08-legacy-import", pre, post, 0, fact), "duplicate")
        recovered = db.restore()["legacy"]
        checks.check(f"legacy/{kind}/wrapped-original-profile", sha256(canonical_bytes(recovered)).hexdigest(),
                     sha256(origin.read_bytes()).hexdigest())
        checks.check(f"legacy/{kind}/archive-migration-hash", db.restore()["legacy_byte_hash"],
                     sha256(origin.read_bytes()).hexdigest())
        db.close()
        results[kind] = {"original_checkpoint": sha256(origin.read_bytes()).hexdigest(),
                         "resumed": sha256(observed).hexdigest(), "expected": sha256(expected).hexdigest(),
                         "cut": steps, "suffix": tail}
    return results


def extension_checks(checks):
    base = {"circuit": {"balance": 0}, "old_pending": {"tick": "9007199254740993"}, "epoch": 1}
    after = {"circuit": {"balance": 1}, "old_pending": base["old_pending"], "epoch": 2}
    for ext in (False, True):
        start = base | ({"independent": {"received": []}} if ext else {})
        end = after | ({"independent": {"received": [{"fixture": 9}]}} if ext else {})
        survivor = apply(start, diff(start, end))
        checks.check(f"extension/{ext}/old-state-and-precise-time",
                     {key: survivor[key] for key in after}, after)
    checks.check("delta/bool-int-distinct", type(apply({"v": True}, diff({"v": True}, {"v": 1}))["v"]).__name__, "int")
    checks.rejects("delta/invalid-operation", lambda: apply({}, [["unknown", ["x"], 1]]), "operation")


def run(base, p05j, out, scratch):
    scratch.mkdir(parents=True, exist_ok=False)
    checks = Checks()
    cases, archived, upstream = capture(p05j)
    save(out / "boundary_commands.json", cases)
    save(out / "upstream_fixture_traces.json", archived)
    for name, rows in cases.items():
        state = replay(upstream, rows[0]["before"], rows)
        checks.check(f"upstream/{name}/original-ledger-boundary-replay", state_hash(state),
                     state_hash(rows[-1]["after"]))
        db = fixture_database(scratch / f"complete-{name}.db", rows, 2)
        for row in rows:
            append(db, row)
        checks.check(f"upstream/{name}/durable-boundary-replay", state_hash(db.restore()), state_hash(state))
        db.close()
    evidence = {"crashes": crash_matrix(scratch, cases, upstream, checks),
                "archive": archive_checks(scratch, cases["civil"], upstream, checks),
                "contention": contention(scratch, checks), "legacy": legacy(base, scratch, checks)}
    extension_checks(checks)
    save(out / "persistence_raw.json", evidence)
    save(out / "checks.json", checks.rows)
    if any(not row["pass"] for row in checks.rows):
        raise ValueError("persistence checks failed; see checks.json")
    return len(checks.rows)


if __name__ == "__main__":
    child(sys.argv[1], sys.argv[2:])
