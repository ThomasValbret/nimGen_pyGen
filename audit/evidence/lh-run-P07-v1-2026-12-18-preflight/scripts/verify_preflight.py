"""Contrôles bornés de worldfit et de l'interface civile publiée par P05-J."""
import argparse
from copy import deepcopy
from fractions import Fraction
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


def serialize(value):
    def exact(number):
        if isinstance(number, Fraction):
            return {"numerator": number.numerator, "denominator": number.denominator}
        raise TypeError(type(number).__name__)

    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       default=exact, allow_nan=False) + "\n").encode()


def record(rows, name, actual, expected, *, scope="INVARIANT"):
    rows.append({"check": name, "scope": scope, "actual": actual, "expected": expected,
                 "status": "PASS" if actual == expected else "FAIL"})


def snapshot_hash(world):
    from worldfit.game_core import canonical_bytes
    return hashlib.sha256(canonical_bytes(world.snapshot())).hexdigest()


def refuses(operation):
    try:
        operation()
    except ValueError as exc:
        return str(exc)
    return None


def read_only(world, reverse=False):
    people = list(world.persons)[:2]
    snapshot = world.snapshot()
    summary = world.summary()
    snapshot.clear()
    summary.get("resources", {}).clear()
    if hasattr(world, "observer_events"):
        viewers = [None, *people]
        for observer in reversed(viewers) if reverse else viewers:
            rows = world.observer_events(observer)
            if rows:
                rows[0]["facts"].clear()
        world.social_summary()


def social_knowledge(world, actor):
    return [obs for obs in world.social["knowledge"][actor]
            if obs["proposition"] == "declared_schedule"]


def worldfit_checks(root, rows, raw):
    sys.path.insert(0, str(root))
    from worldfit.game_core import GameWorld, create_world
    from worldfit.social_life import SocialWorld, create_social_world

    fixture = json.loads((root / "data/game/social_household.json").read_bytes())
    partner, actor = [person["id"] for person in fixture["persons"][:2]]
    ask = {"tick": 0, "kind": "social.ask", "actor": actor, "target": partner}
    raw["question_input"] = ask
    for seed in ("foyer-a", "foyer-b", "foyer-c"):
        opened = create_social_world(seed=seed)
        plain = create_social_world(seed=seed)
        idle = create_social_world(seed=seed)
        opened.schedule_inputs([ask])
        plain.schedule_inputs([ask])
        offset = 2 * opened.social_parameters["message_hours"]
        ticks = []
        for tick in range(24):
            before = snapshot_hash(opened)
            read_only(opened, reverse=tick % 2 == 1)
            after = snapshot_hash(opened)
            opened.step()
            plain.step()
            idle.step()
            if tick == 0:
                opened = SocialWorld.from_snapshot(json.loads(serialize(opened.snapshot())))
            ticks.append({"start_tick": tick, "before_views": before, "after_views": after,
                          "after_step": snapshot_hash(opened), "plain": snapshot_hash(plain),
                          "knowledge_with_question": deepcopy(social_knowledge(opened, actor)),
                          "knowledge_idle": deepcopy(social_knowledge(idle, actor))})
        raw[seed] = {"ticks": ticks, "book": opened.book,
                     "author_events": opened.observer_events(),
                     "actor_events": opened.observer_events(actor),
                     "partner_events": opened.observer_events(partner)}
        record(rows, seed + "/lectures-et-reprise",
               [tick["start_tick"] for tick in ticks
                if tick["before_views"] != tick["after_views"] or tick["after_step"] != tick["plain"]], [])
        record(rows, seed + "/aucune-reception-anticipee",
               [tick["start_tick"] for tick in ticks
                if tick["start_tick"] < offset and tick["knowledge_with_question"]], [])
        record(rows, seed + "/alternative-a-horizon-fixe",
               [len(ticks[offset]["knowledge_idle"]), len(ticks[offset]["knowledge_with_question"])],
               [0, 1], scope="CAUSAL_MOCK")
        author = {event["id"] for event in raw[seed]["author_events"]}
        visible = {event["id"] for event in raw[seed]["actor_events"]}
        invisible_parents = [parent for event in raw[seed]["actor_events"]
                             for parent in event["facts"].get("causal_event_ids", [])
                             if parent not in visible]
        record(rows, seed + "/public-et-provenance",
               [visible <= author, len(author - visible) > 0, invisible_parents],
               [True, True, []])

    world = create_social_world(seed="foyer-a")
    before = snapshot_hash(world)
    invalid = {**ask, "target": actor}
    error = refuses(lambda: world.step([ask, invalid]))
    record(rows, "refus-lot-atomique", [error, snapshot_hash(world) == before],
           ["Social act requires a different existing target", True])
    error = refuses(lambda: world.observer_events("invalid"))
    record(rows, "observateur-inconnu", [error, snapshot_hash(world) == before],
           ["Unknown observer", True])

    care = {"tick": 0, "kind": "social.childcare", "actor": actor, "hours": 3}
    trial = create_social_world(seed="foyer-a")
    baseline = create_social_world(seed="foyer-a")
    baseline.step()
    trial.step([care])
    relative = {
        "actor_delta": trial.accounts[actor] - baseline.accounts[actor],
        "institution_delta": trial.accounts["institution"] - baseline.accounts["institution"],
        "reserved_until": trial.social["childcare_until"][trial.persons[actor]["home"]],
        "conservation": trial.conservation_report()
    }
    raw["care"] = {"input": care, "relative_to_idle_at_tick_1": relative, "book": trial.book,
                   "events": [e for e in trial.observer_events(actor) if e["type"] == "social_childcare_reserved"]}
    cost = care["hours"] * trial.social_parameters["childcare_cost_per_hour"]
    record(rows, "garde-cout-et-echeance",
           [relative["actor_delta"], relative["institution_delta"], relative["reserved_until"],
            relative["conservation"]["ok"]],
           [-cost, cost, care["hours"], True], scope="CAUSAL_MOCK")

    first = create_social_world(seed="foyer-a")
    second = create_social_world(seed="foyer-a")
    changes = [{"id": uid, "tick": 0, "kind": "social.change_schedule", "actor": actor, "end": end}
               for uid, end in (("schedule-a", 18), ("schedule-b", 19))]
    first.step(changes)
    second.step(list(reversed(changes)))
    record(rows, "ordre-canonique-du-conflit-prototype",
           [snapshot_hash(first) == snapshot_hash(second),
            [a["id"] for a in first.book], first.profile(actor)["work"]["end"]],
           [True, [a["id"] for a in changes], 19])
    raw["schedule"] = {"book": first.book, "events": first.observer_events(actor)}

    village, visited = (create_world(seed="village-a", population=8) for _ in range(2))
    changes = []
    for tick in range(24):
        before = snapshot_hash(visited)
        read_only(visited)
        after = snapshot_hash(visited)
        village.step()
        visited.step()
        changes.append([tick, before, after, snapshot_hash(village), snapshot_hash(visited)])
    raw["village_read_only"] = changes
    record(rows, "village-neutralite-des-lectures", [t for t, a, b, c, d in changes if a != b or c != d], [])

    author = create_social_world(seed="foyer-a")
    author_action = {"tick": 0, "kind": "social.change_values", "actor": actor,
                     "values": {"curiosity": 123}}
    author.step([author_action])
    author_events = [e for e in author.observer_events(actor) if e["type"] == "social_values_changed"]
    record(rows, "commande-auteur-admise-par-le-point-d-entree-mixte",
           [len(author_events), [e["facts"]["status"] for e in author_events]],
           [1, ["author_intervention"]], scope="COUNTEREXAMPLE")
    record(rows, "snapshot-social-non-interchangeable-avec-le-village",
           refuses(lambda: GameWorld.from_snapshot(author.snapshot())),
           "Unsupported game snapshot version", scope="COUNTEREXAMPLE")
    raw["author"] = {"input": author_action, "events": author_events}


def civil_checks(root, rows, raw):
    sys.path.insert(0, str(root / "scripts"))
    from circuits import Checks, civil_circuit
    from trace import load_references

    contracts = {entry["node"]: entry
                 for entry in json.loads((root / "bound_ports.json").read_bytes())}
    procedure = json.loads((root / "data/fixture_policy.json").read_bytes())["examples"]["procedure"]
    references = load_references(root)
    checks = Checks()
    for allowed, conflicting in product((False, True), repeat=2):
        kwargs = dict(allowed=allowed, conflicting=conflicting, case=procedure["case"],
                      effective=procedure["effective_tick"],
                      notification_due=procedure["notification_due_tick"])
        plain, plain_trace = civil_circuit(references, contracts, checks, **kwargs)
        viewed, viewed_trace = civil_circuit(references, contracts, checks, observe=True, **kwargs)
        raw[plain_trace.scenario] = {"result": plain, "trace": plain_trace.rows,
                                     "dependencies": plain_trace.edges}
        raw[viewed_trace.scenario] = {"result": viewed, "trace": viewed_trace.rows,
                                      "dependencies": viewed_trace.edges}
        record(rows, plain_trace.scenario + "/lecture-neutre", viewed, plain, scope="P05_J_REPLAY")
        expected = [1, "activity", procedure["notification_due_tick"]] if allowed else [0, "wait", None]
        record(rows, plain_trace.scenario + "/droit-effet-reception",
               [plain["executions"], plain["choice"], plain.get("notice_at")], expected,
               scope="P05_J_REPLAY")
    raw["upstream_checks"] = checks.rows
    passed, total = checks.total()
    record(rows, "verifications-p05-j-circuit-civil", passed, total, scope="P05_J_REPLAY")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worldfit", type=Path)
    parser.add_argument("p05j", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--regression", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rows, raw_worldfit, raw_civil = [], {}, {}
    worldfit_checks(args.worldfit.resolve(), rows, raw_worldfit)
    civil_checks(args.p05j.resolve(), rows, raw_civil)
    if args.regression:
        command = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]
        with (args.output / "regression_worldfit.log").open("xb") as log:
            result = subprocess.run(command, cwd=args.worldfit, stdout=log, stderr=subprocess.STDOUT,
                                    timeout=240, check=False)
        record(rows, "suite-de-non-regression-worldfit", result.returncode, 0,
               scope="WORLDFIT_REGRESSION")
    for name, result in (("worldfit", raw_worldfit), ("civil_p05j", raw_civil)):
        (args.output / (name + ".json.gz")).write_bytes(gzip.compress(serialize(result), mtime=0))
    (args.output / "checks.json").write_bytes(serialize(rows))
    total = sum(row["status"] == "PASS" for row in rows)
    print(f"{total}/{len(rows)} assertions du précontrôle")
    return total == len(rows)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
