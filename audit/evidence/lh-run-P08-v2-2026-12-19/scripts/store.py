"""Single-host P08 storage experiment. IDs here belong to fixtures and wrappers."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

FORMAT = "p08-experimental-json-sqlite-v1"
SCHEMA = """
CREATE TABLE config(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE journal(
    seq INTEGER PRIMARY KEY, occurrence TEXT NOT NULL UNIQUE,
    previous_hash TEXT NOT NULL, row_hash TEXT NOT NULL, state_hash TEXT NOT NULL,
    request_hash TEXT NOT NULL, stamp INTEGER NOT NULL, payload BLOB NOT NULL,
    fact BLOB NOT NULL
);
CREATE TABLE checkpoints(
    seq INTEGER PRIMARY KEY, state_hash TEXT NOT NULL, row_hash TEXT NOT NULL,
    state BLOB NOT NULL
);
CREATE TABLE access(
    audience TEXT NOT NULL, received INTEGER NOT NULL, seq INTEGER NOT NULL,
    PRIMARY KEY (audience, received, seq)
) WITHOUT ROWID;
CREATE TABLE outbox(
    notice TEXT PRIMARY KEY, seq INTEGER NOT NULL, due INTEGER NOT NULL,
    acknowledged INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE received(notice TEXT PRIMARY KEY, seq INTEGER NOT NULL);
"""


def canonical(value):
    """Fixture encoding. The upstream codecs stay versioned separately."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def state_hash(value):
    return digest(canonical(value))


def diff(old, new, path=()):
    if isinstance(old, dict) and isinstance(new, dict):
        operations = [["del", [*path, key]] for key in sorted(old.keys() - new.keys())]
        for key in sorted(new):
            if key not in old:
                operations.append(["set", [*path, key], new[key]])
            else:
                operations.extend(diff(old[key], new[key], (*path, key)))
        return operations
    if canonical(old) == canonical(new):
        return []
    return [["set", list(path), new]]


def apply(state, operations):
    state = deepcopy(state)
    for operation, path, *values in operations:
        if operation not in {"set", "del"}:
            raise ValueError("unknown delta operation")
        if not path:
            if operation != "set" or len(values) != 1:
                raise ValueError("invalid root replacement")
            state = deepcopy(values[0])
            continue
        node = state
        for key in path[:-1]:
            node = node[key]
        if operation == "set":
            node[path[-1]] = deepcopy(values[0])
        else:
            del node[path[-1]]
    return state


class Store:
    def __init__(self, path, *, create=False, initial=None, period=16, index=True):
        self.path = Path(path)
        if create:
            self.path.touch(exist_ok=False)
        self.db = sqlite3.connect(self.path.resolve().as_uri() + "?mode=rw", uri=True, isolation_level=None,
                                  timeout=12)
        self.db.row_factory = sqlite3.Row
        if self.db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
            raise ValueError("WAL unavailable")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("PRAGMA wal_autocheckpoint=0")
        if create:
            if period < 1:
                raise ValueError("invalid checkpoint period")
            self.db.executescript(SCHEMA)
            raw = canonical(initial)
            zero = digest(raw)
            self.db.execute("BEGIN IMMEDIATE")
            self.db.executemany("INSERT INTO config VALUES (?,?)",
                                [("format", FORMAT), ("period", str(period)), ("index", str(int(index))),
                                 ("seq", "0"), ("head", zero), ("state_hash", zero)])
            self.db.execute("INSERT INTO checkpoints VALUES (0,?,?,?)", (zero, zero, raw))
            self.db.execute("COMMIT")
        config = dict(self.db.execute("SELECT key,value FROM config"))
        if config["format"] != FORMAT:
            raise ValueError("unsupported storage envelope")
        self.period = int(config["period"])
        self.index = bool(int(config["index"]))

    def close(self):
        self.db.close()

    def head(self):
        values = dict(self.db.execute("SELECT key,value FROM config WHERE key IN ('seq','head','state_hash')"))
        return int(values["seq"]), values["head"], values["state_hash"]

    @staticmethod
    def seal(previous, sequence, occurrence, request_hash, after_hash, stamp, delta, fact):
        return state_hash([previous, sequence, occurrence, request_hash, after_hash, stamp, delta, fact])

    def append(self, occurrence, before, after, stamp, fact, hook=lambda stage: None, *, operations=None):
        before_hash, after_hash = state_hash(before), state_hash(after)
        request_hash = state_hash([before_hash, after_hash, stamp, fact])
        if operations is not None and canonical(apply(before, operations)) != canonical(after):
            raise ValueError("business delta does not reconstruct the proposed state")
        delta = (diff(before, after) if operations is None else operations) if self.period != 1 else []
        self.db.execute("BEGIN IMMEDIATE")
        try:
            seq, previous, current = self.head()
            old = self.db.execute("SELECT request_hash FROM journal WHERE occurrence=?", (occurrence,)).fetchone()
            if old:
                if old[0] != request_hash:
                    raise ValueError("conflicting occurrence")
                self.db.execute("ROLLBACK")
                return "duplicate"
            prior = self.db.execute("SELECT stamp FROM journal WHERE seq=?", (seq,)).fetchone()
            if current != before_hash or (prior and stamp < prior[0]):
                raise ValueError("stale state or commit date")
            seq += 1
            row_hash = self.seal(previous, seq, occurrence, request_hash, after_hash, stamp, delta, fact)
            self.db.execute("INSERT INTO journal VALUES (?,?,?,?,?,?,?,?,?)",
                            (seq, occurrence, previous, row_hash, after_hash, request_hash, stamp,
                             canonical(delta), canonical(fact)))
            hook("after_journal")
            if self.index:
                self.db.executemany("INSERT INTO access VALUES (?,?,?)",
                                    [(actor, time, seq) for actor, time in fact.get("audience", {}).items()])
            if notice := fact.get("notice"):
                self.db.execute("INSERT INTO outbox(notice,seq,due) VALUES (?,?,?)",
                                (notice["id"], seq, notice["due"]))
            if seq % self.period == 0:
                self.db.execute("INSERT INTO checkpoints VALUES (?,?,?,?)",
                                (seq, after_hash, row_hash, canonical(after)))
            self.db.executemany("UPDATE config SET value=? WHERE key=?",
                                [(str(seq), "seq"), (row_hash, "head"), (after_hash, "state_hash")])
            hook("before_commit")
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        hook("after_commit")
        return "committed"

    def restore(self):
        self.db.execute("BEGIN")
        try:
            end, head, expected = self.head()
            marker = self.db.execute("SELECT * FROM checkpoints WHERE seq<=? ORDER BY seq DESC LIMIT 1", (end,)).fetchone()
            state = json.loads(marker["state"])
            seq, previous = marker["seq"], marker["row_hash"]
            if state_hash(state) != marker["state_hash"]:
                raise ValueError("checkpoint checksum")
            if seq:
                row = self.db.execute("SELECT row_hash,state_hash FROM journal WHERE seq=?", (seq,)).fetchone()
                if not row or tuple(row) != (previous, marker["state_hash"]):
                    raise ValueError("checkpoint anchor")
            for row in self.db.execute("SELECT * FROM journal WHERE seq>? AND seq<=? ORDER BY seq", (seq, end)):
                seq += 1
                delta, fact = json.loads(row["payload"]), json.loads(row["fact"])
                self.check_row(row, seq, previous, delta, fact)
                state = apply(state, delta)
                if state_hash(state) != row["state_hash"]:
                    raise ValueError("restored state mismatch")
                previous = row["row_hash"]
            if seq != end or previous != head or state_hash(state) != expected:
                raise ValueError("incomplete durable prefix")
            return state
        finally:
            self.db.execute("ROLLBACK")

    def check_row(self, row, seq, previous, delta, fact):
        computed = self.seal(previous, seq, row["occurrence"], row["request_hash"],
                             row["state_hash"], row["stamp"], delta, fact)
        if row["seq"] != seq or row["previous_hash"] != previous or computed != row["row_hash"]:
            raise ValueError("broken causal prefix")

    def verify_archive(self):
        self.db.execute("BEGIN")
        try:
            seq, head, _ = self.head()
            zero = self.db.execute("SELECT * FROM checkpoints WHERE seq=0").fetchone()
            previous = digest(zero["state"])
            if previous != zero["row_hash"] or previous != zero["state_hash"]:
                raise ValueError("initial anchor")
            count = 0
            for count, row in enumerate(self.db.execute("SELECT * FROM journal ORDER BY seq"), 1):
                self.check_row(row, count, previous, json.loads(row["payload"]), json.loads(row["fact"]))
                previous = row["row_hash"]
            if count != seq or previous != head:
                raise ValueError("archive head mismatch")
            return count
        finally:
            self.db.execute("ROLLBACK")

    def visible(self, actor, time):
        if self.index:
            rows = self.db.execute("""SELECT j.fact FROM access a JOIN journal j ON j.seq=a.seq
                            WHERE a.audience=? AND a.received<=? ORDER BY a.seq""", (actor, time))
        else:
            rows = self.db.execute("SELECT fact FROM journal ORDER BY seq")
        facts = map(lambda row: json.loads(row[0]), rows)
        return [{"fact": f["public"], "received": f["audience"][actor]} for f in facts
                if actor in f.get("audience", {}) and f["audience"][actor] <= time]

    def deliver(self, notice, time, hook=lambda stage: None):
        row = self.db.execute("SELECT seq,due FROM outbox WHERE notice=?", (notice,)).fetchone()
        if not row or time < row["due"]:
            return "not-due"
        inserted = self.db.execute("INSERT OR IGNORE INTO received VALUES (?,?)", (notice, row["seq"])).rowcount
        hook("after_receipt")
        self.db.execute("UPDATE outbox SET acknowledged=1 WHERE notice=?", (notice,))
        return "received" if inserted else "duplicate"

    def compact(self, hook=lambda stage: None):
        seq, prefix, expected = self.head()
        state = self.restore()
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self.head() != (seq, prefix, expected):
                raise ValueError("compaction head moved")
            self.db.execute("INSERT OR REPLACE INTO checkpoints VALUES (?,?,?,?)",
                            (seq, expected, prefix, canonical(state)))
            self.db.execute("DELETE FROM checkpoints WHERE seq NOT IN (0,?)", (seq,))
            hook("before_commit")
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        hook("after_commit")
        return self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0]
