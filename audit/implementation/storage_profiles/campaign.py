"""Rejeu P08 sur les commandes et autorités des fixtures ENGINE-02."""
import argparse
from contextlib import closing
from dataclasses import asdict, replace
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import sqlite3
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from test_world_circuits import SHIP, act, revoke, seat, settle, setup_world
from test_world_ports import command, order
from worldfit._p08_store import canonical, state_hash
from worldfit.world_boundary import Refusal
from worldfit.world_circuits import WorldCircuits

PROFILES = {
    "snapshot": (1, False),
    "diff": (16, False),
    "frontiere": (16, True),
}
CUTS = ("after_journal", "before_commit", "after_commit", "after_receipt", "after_acknowledgement")
AUDIENCES = ("b", "registrar", "fixture:outsider")
ROOT = Path(__file__).resolve().parents[3]


def advance(tick, **availability):
    request = command("h" + str(tick), "cargo", tick - 1, "advance", {"availability": availability})
    return replace(request, owner_uid="H")


# Commandes des contrastes ENGINE-02. Le troisième champ désigne le refus attendu.
WORKLOADS = {
    "fret_pratiques": (
        (seat("seat1", 0, 1, 5), 0, None),
        (order("o1"), 1, None),
        (SHIP, 1, None),
        (advance(2), 2, None),
        (advance(3), 3, None),
        (act("first", 0, "seat1"), 3, None),
        (advance(4), 4, None),
        (settle("h4"), 4, None),
        (act(), 5, "new_enrollment_required"),
        (seat("seat2", 1, 6, 9), 6, None),
        (act(completed=False), 7, "practice_unavailable"),
        (act(), 7, None),
    ),
    "fret_retarde": (
        (order("o1"), 1, None),
        (SHIP, 1, None),
        (revoke(2), 2, None),
        (advance(2), 2, None),
        (advance(3, bc=False), 3, None),
        (advance(4, bc=True), 4, None),
        (settle("h4"), 4, "arrival_unconfirmed"),
        (advance(5), 5, None),
        (settle("h4"), 5, "arrival_unconfirmed"),
        (settle("h5"), 5, None),
    ),
}
TARGETS = {"fret_pratiques": "second", "fret_retarde": "shipment"}


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def process_io():
    stats = {}
    for line in Path("/proc/self/io").read_text().splitlines():
        key, value = line.split(":")
        stats[key] = int(value)
    return stats


def measure(samples, stage, fn, *args, **kwargs):
    initial = process_io()
    started = perf_counter_ns()
    try:
        return fn(*args, **kwargs)
    finally:
        elapsed = perf_counter_ns() - started
        final = process_io()
        samples.append({"stage": stage, "ns": elapsed,
                        "io": {key: final[key] - value for key, value in initial.items()},
                        "rss_peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})


def open_world(path, profile=None, anchor=None):
    return WorldCircuits(path, expected_anchor=anchor,
                         boundary_deltas=PROFILES[profile][1] if profile else False)


def create_world(path, profile):
    period, boundary = PROFILES[profile]
    return setup_world(path, checkpoint_period=period, boundary_deltas=boundary)


def execute(world, case, samples, *, hook=None):
    request, tick, refusal = case
    before = world.head()
    stages = {}

    def mark(stage):
        stages[stage] = perf_counter_ns()
        if hook is not None:
            hook(stage)

    try:
        proposal = measure(samples, "propose", world.propose, request, tick=tick)
        resolved = measure(samples, "resolve", world.resolve, proposal)
        receipt = measure(samples, "engage", world.engage, resolved, tick=tick, hook=mark)
    except Refusal as exc:
        require(exc.code == refusal and world.head() == before, (request.occurrence_uid, exc.code, refusal))
        return {"command": asdict(request), "tick": tick, "result": exc.code, "head": list(before)}
    require(refusal is None and world.head()[0] == before[0] + 1, request.occurrence_uid)
    notification = measure(samples, "notify", world.notify, receipt, tick=tick, hook=mark)
    require(notification == "received", notification)
    return {"command": asdict(request), "tick": tick, "result": "committed", "notification": notification,
            "receipt": receipt.fact, "head": list(world.head()),
            "sqlite_commit_ns": stages["after_commit"] - stages["before_commit"],
            "local_ack_ns": stages["after_acknowledgement"] - stages["after_receipt"]}


def files(path):
    sizes = {}
    for suffix in ("", "-wal", "-shm"):
        file = Path(str(path) + suffix)
        sizes[suffix or "db"] = file.stat().st_size if file.exists() else 0
    return sizes


def inspect(world, samples, tick):
    store = world._store
    head = list(world.head())
    archived = measure(samples, "verify_archive", store.verify_archive)
    state = measure(samples, "restore", store.restore)
    require(archived == head[0] and state_hash(state) == head[2], "archive/ref-state")
    journal = [json.loads(row[0]) for row in store.db.execute("SELECT fact FROM journal ORDER BY seq")]
    views = {}
    for actor in AUDIENCES:
        views[actor] = {}
        for at in sorted({0, tick - 1, tick, 10} - {-1}):
            expected = [{"fact": row["public"], "received": row["audience"][actor]} for row in journal
                        if actor in row["audience"] and row["audience"][actor] <= at]
            view = measure(samples, "observe", world.observe, actor, tick=at)
            require(view == expected, f"audience mismatch for {actor} at {at}")
            views[actor][str(at)] = [entry["fact"]["occurrence_uid"] for entry in view]
    require(list(world.head()) == head, "lecture passive")
    outbox = [list(row) for row in store.db.execute(
        "SELECT notice,seq,due,acknowledged FROM outbox ORDER BY seq")]
    received = [list(row) for row in store.db.execute("SELECT notice,seq FROM received ORDER BY seq")]
    return {
        "anchor": world.source_anchor, "head": head, "views": views, "facts": journal,
        "outbox": outbox, "received": received, "receipt_ids": sorted(state["receipts"]),
        "versions": {key: row["version"] for key, row in state["ports"].items()},
        "balance": {key: world.balance(key) for key in ("F", "cargo")},
        "score": state["ports"]["B"]["state"]["score"],
    }


def physical(world):
    db = world._store.db
    checkpoints = [row[0] for row in db.execute("SELECT seq FROM checkpoints ORDER BY seq")]
    payload_bytes = db.execute("SELECT coalesce(sum(length(payload)),0) FROM journal").fetchone()[0]
    checkpoint_bytes = db.execute("SELECT sum(length(state)) FROM checkpoints").fetchone()[0]
    return {"files_bytes": files(world._store.path), "checkpoints": checkpoints,
            "suffix_rows": world.head()[0] - checkpoints[-1],
            "page_size_bytes": db.execute("PRAGMA page_size").fetchone()[0],
            "journal_payload_bytes": payload_bytes, "checkpoint_payload_bytes": checkpoint_bytes}


def benchmark(path, profile, workload):
    samples = []
    steps = WORKLOADS[workload]
    with measure(samples, "create", create_world, path, profile) as world:
        commands = [execute(world, case, samples) for case in steps]
        before = inspect(world, samples, steps[-1][1])
        layout = physical(world)
    # Le lecteur froid s'exécute avant toute compaction.
    read = worker("cold", path, profile, workload, before["anchor"], before["head"])
    require(before == read["state"], "reprise froide exacte")

    with open_world(path, profile, before["anchor"]) as world:
        require(measure(samples, "compact", world._store.compact) == 0, "checkpoint TRUNCATE occupé")
        compacted = physical(world)
        require(compacted["checkpoints"] == [0, before["head"][0]], "checkpoints conservés")
    after = worker("cold", path, profile, workload, before["anchor"], before["head"])
    require(before == after["state"], "reprise compacte exacte")
    return {"profile": profile, "workload": workload, "commands": commands, "state": before,
            "layout": layout, "compacted_layout": compacted, "samples": samples,
            "cold_samples": read["samples"], "compact_cold_samples": after["samples"]}


def verify_head(world, expected):
    if list(world.head()) != expected:
        raise ValueError("durable head mismatch against recorded witness")


def cold(path, profile, workload, anchor, head, *, tick=None):
    samples = []
    with measure(samples, "cold_open", open_world, path, profile, anchor) as world:
        verify_head(world, head)
        state = inspect(world, samples, WORKLOADS[workload][-1][1] if tick is None else tick)
    return {"state": state, "samples": samples}


def target(workload):
    steps = WORKLOADS[workload]
    index = next(i for i, (cmd, _, refusal) in enumerate(steps)
                 if cmd.occurrence_uid == TARGETS[workload] and refusal is None)
    return steps[:index], steps[index]


def kill_writer(path, profile, workload, cut):
    _, case = target(workload)

    def cut_at(stage):
        if stage == cut:
            os.kill(os.getpid(), signal.SIGKILL)

    with open_world(path, profile) as world:
        execute(world, case, [], hook=cut_at)
    raise AssertionError(f"point de coupure non atteint: {cut}")


def copy_image(source, destination, *, wal=True):
    # Le processus d'écriture est arrêté. Le fichier SHM est reconstruit par SQLite.
    image = {}
    for suffix in ("", "-wal") if wal else ("",):
        original = Path(str(source) + suffix)
        if original.exists():
            copy = Path(str(destination) + suffix)
            shutil.copyfile(original, copy)
            raw = copy.read_bytes()
            image[suffix or "db"] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    return image


def fault(path, profile, workload, cut):
    prefix, case = target(workload)
    request, tick, _ = case
    occurrence = request.occurrence_uid
    with create_world(path, profile) as world:
        for step in prefix:
            execute(world, step, [])
        before = inspect(world, [], tick)
    oracle = path.with_name("oracle.sqlite")
    copy_image(path, oracle)
    with open_world(oracle, profile, before["anchor"]) as world:
        execute(world, case, [])
        expected = inspect(world, [], tick)

    exitcode = worker("kill_writer", path, profile, workload, cut, signal_expected=signal.SIGKILL)
    recovered = path.with_name("restored.sqlite")
    image = copy_image(path, recovered)
    committed = CUTS.index(cut) >= CUTS.index("after_commit")
    want = expected if committed else before
    restarted = worker("cold", recovered, profile, workload, before["anchor"], want["head"], tick)
    got = restarted["state"]
    row = next((entry for entry in got["outbox"] if entry[0] == occurrence), None)
    copied = occurrence in [entry[0] for entry in got["received"]]
    acknowledged = bool(row and row[3])
    require((row is not None, copied, acknowledged) ==
            (committed, cut in {"after_receipt", "after_acknowledgement"}, cut == "after_acknowledgement"),
            (cut, row, copied, acknowledged))
    for key in ("head", "anchor", "receipt_ids", "versions", "balance", "score", "views", "facts"):
        require(got[key] == want[key], (cut, key))
    require((occurrence in got["views"][request.actor_uid][str(tick)]) == committed, "date d'audience")
    require(occurrence not in got["views"][request.actor_uid][str(tick - 1)], "avis avant date")
    require(not got["views"]["fixture:outsider"][str(tick)], "divulgation après reprise")

    with open_world(recovered, profile, before["anchor"]) as world:
        with_expected_head = world.head()
        receipt = world.engage(world.resolve(world.propose(request, tick=tick)), tick=tick)
        require((world.head() == with_expected_head) == committed, "idempotence du commit")
        outcome = world.notify(receipt, tick=tick)
        require(outcome == ("duplicate" if copied else "received"), "idempotence locale")
        require(world.notify(receipt, tick=tick) == "duplicate", "deuxième réception")
        final = inspect(world, [], tick)
        require(final == expected, "divergence après retry")

    loss = None
    if committed:
        incomplete = path.with_name("db-only.sqlite")
        copy_image(path, incomplete, wal=False)
        try:
            cold(incomplete, profile, workload, before["anchor"], expected["head"], tick=tick)
        except ValueError as exc:
            require(str(exc) == "durable head mismatch against recorded witness", str(exc))
            loss = str(exc)
        else:
            raise AssertionError("l'image sans son WAL a accepté la tête attendue")
    return {"profile": profile, "workload": workload, "cut": cut, "exitcode": exitcode,
            "image": image, "before_head": before["head"], "cold_state": got,
            "commit_survived": committed, "retry_notify": outcome, "final_head": final["head"],
            "without_wal": loss, "cold_samples": restarted["samples"]}


def negative_controls(path, profile):
    with create_world(path, profile) as world:
        execute(world, WORKLOADS["fret_retarde"][0], [])
        expected = inspect(world, [], 1)
    results = {}
    cases = (
        ("wrong_parent", None, "source anchor mismatch"),
        ("missing_journal", "DELETE FROM journal WHERE seq=1", "archive head mismatch"),
        ("missing_audience", "DELETE FROM access WHERE seq=1", "audience mismatch for b at 1"),
    )
    for label, corruption, message in cases:
        archive = path.with_name(label + ".sqlite")
        copy_image(path, archive)
        anchor = expected["anchor"]
        if corruption is None:
            anchor = "0" * 64
        else:
            with closing(sqlite3.connect(archive, isolation_level=None)) as connection:
                connection.execute(corruption)
        try:
            cold(archive, profile, "fret_retarde", anchor, expected["head"], tick=1)
        except (ValueError, AssertionError) as exc:
            require(message in str(exc), (label, str(exc)))
            results[label] = str(exc)
        else:
            raise AssertionError(f"contrôle négatif accepté: {label}")
    return results


def worker(action, path, profile, workload, *args, signal_expected=None):
    env = os.environ | {"PYTHONPATH": os.pathsep.join(map(str, (ROOT, ROOT / "tests")))}
    result = subprocess.run(
        [sys.executable, "-B", "-m", "audit.implementation.storage_profiles.campaign",
         "--worker", action, str(path), profile, workload, json.dumps(args)],
        capture_output=True, text=True, timeout=30, check=False, env=env,
    )
    if signal_expected:
        require(result.returncode == -signal_expected, (result.returncode, result.stderr))
        return result.returncode
    require(result.returncode == 0, (action, path.name, result.returncode, result.stderr))
    return json.loads(result.stdout)


def compare(records):
    """Le hash de ligne inclut son payload. Comparer les têtes d'état et les faits."""
    reference = records[0]
    for result in records[1:]:
        require([r["head"][2] for r in reference["commands"]] ==
                [r["head"][2] for r in result["commands"]], "états après chaque commande")
        require([(r["result"], r.get("receipt")) for r in reference["commands"]] ==
                [(r["result"], r.get("receipt")) for r in result["commands"]], "résultats métier")
        require({k: v for k, v in reference["state"].items() if k != "head"} ==
                {k: v for k, v in result["state"].items() if k != "head"}, "histoire et vues")


def environment(root):
    mount = subprocess.check_output(["stat", "-f", "-c", "%T", root], text=True).strip()
    return {"python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
            "system": platform.system(), "kernel": platform.release(), "machine": platform.machine(),
            "filesystem": mount}


def summary(records):
    def latency(values):
        return {"n": len(values), "median_ns": statistics.median(values), "max_ns": max(values)}

    result = {}
    for workload in WORKLOADS:
        result[workload] = {}
        for profile in PROFILES:
            group = [r for r in records if r["workload"] == workload and r["profile"] == profile]
            samples = [s for r in group for s in r["samples"]]
            cold_samples = [s for r in group for key in ("cold_samples", "compact_cold_samples") for s in r[key]]
            stages = {}
            for stage in sorted({s["stage"] for s in samples}):
                stages[stage] = latency([s["ns"] for s in samples if s["stage"] == stage])
            for label, key in (("cold_open", "cold_samples"), ("compact_cold_open", "compact_cold_samples")):
                stages[label] = latency([s["ns"] for r in group for s in r[key] if s["stage"] == "cold_open"])
            for key in ("sqlite_commit_ns", "local_ack_ns"):
                stages[key.removesuffix("_ns")] = latency([step[key] for r in group for step in r["commands"]
                                                          if key in step])
            result[workload][profile] = {
                "stages": stages, "rss_peak_kib": max(s["rss_peak_kib"] for s in samples + cold_samples),
                "median_db_wal_bytes": statistics.median(r["layout"]["files_bytes"]["db"]
                                                         + r["layout"]["files_bytes"]["-wal"] for r in group),
                "median_kernel_write_bytes_create_through_observe": statistics.median(
                    sum(s["io"]["write_bytes"] for s in r["samples"] if s["stage"] != "compact") for r in group),
            }
    return result


def campaign(root, pairs):
    runs, cuts = [], []
    profiles = list(PROFILES)
    with TemporaryDirectory(dir=root, prefix="imp01-") as directory:
        path = Path(directory)
        for workload in WORKLOADS:
            for pair in range(pairs):
                subset = []
                for profile in profiles[pair % len(profiles):] + profiles[:pair % len(profiles)]:
                    database = path / f"{workload}-{pair}-{profile}.sqlite"
                    result = worker("benchmark", database, profile, workload)
                    subset.append(result | {"pair": pair})
                compare(subset)
                runs.extend(subset)
            for profile in profiles:
                for cut in CUTS:
                    case = path / f"{workload}-{profile}-{cut}"
                    case.mkdir()
                    cuts.append(fault(case / "live.sqlite", profile, workload, cut))
        controls = {}
        for profile in profiles:
            case = path / (profile + "-controls")
            case.mkdir()
            controls[profile] = negative_controls(case / "live.sqlite", profile)
    return {"environment": environment(root), "pairs_per_workload": pairs,
            "profiles": PROFILES, "runs": runs, "cuts": cuts, "negative_controls": controls,
            "summary": summary(runs)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--pairs", type=int, default=3)
    parser.add_argument("--worker", nargs=5, metavar=("ACTION", "PATH", "PROFILE", "WORKLOAD", "ARGS"))
    args = parser.parse_args()
    if args.worker:
        action, path, profile, workload, rest = args.worker
        functions = {"cold": lambda p, profile, w, anchor, head, tick=None:
                     cold(p, profile, w, anchor, head, tick=tick),
                     "benchmark": benchmark, "kill_writer": kill_writer}
        report = functions[action](Path(path), profile, workload, *json.loads(rest))
    else:
        if args.root is None or args.pairs < 1:
            parser.error("--root et --pairs > 0 sont requis")
        report = campaign(args.root, args.pairs)
    print(canonical(report).decode())


if __name__ == "__main__":
    main()
