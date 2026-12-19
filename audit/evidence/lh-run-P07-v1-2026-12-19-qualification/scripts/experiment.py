"""Targeted P07 delta. No historical campaign authorizes or measures human play."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from session import SessionGame, load_worldfit, new_session


def write(folder, name, value):
    (folder / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def check(rows, test, actual, expected):
    rows.append({"test": test, "actual": actual, "expected": expected, "pass": actual == expected})


def rejected(action):
    try:
        action()
    except ValueError as exc:
        return str(exc)
    return None


def digest(snapshot):
    from worldfit.game_core import canonical_bytes
    return sha256(canonical_bytes(snapshot)).hexdigest()


def welfare(session):
    snapshot = session.game.save_world()
    social = snapshot["environment"]["social_life"]
    actor = session.actor
    return {
        "child_care_deficit_hours": {uid: value for uid, value in social["care_deficit"].items()
                                     if snapshot["persons"][uid]["age_years"] < 18},
        "own_paid_work_hours": social["attendance_hours"][actor],
        "own_balance_tokens": snapshot["accounts"][actor],
        "own_declared_schedules_received": sum(
            knowledge["proposition"] == "declared_schedule" for knowledge in social["knowledge"][actor]),
        "reservation_available_until": social["childcare_until"].get(session.home),
    }


def policies(base, rows):
    from worldfit.social_life import SocialWorld

    traces = []
    for case in ("foyer", "garde"):
        for seed in ("p07-protocole", "p07-variation"):
            results = {}
            for policy in ("inaction", "simple", "delegation", "detaille", "detaille_sans_recu"):
                session = new_session(base, seed, case)
                timeline = []
                for tick in range(22):
                    request = None
                    knowledge = []
                    view = session.view()
                    receipts = [e for e in view["reçus"] if e["details"].get("proposition") == "declared_schedule"]
                    if tick == 0 and policy in {"detaille", "detaille_sans_recu"}:
                        request = ("social.ask", {"target": session.other})
                    if tick == 18:
                        reserve = policy in {"simple", "delegation", "detaille_sans_recu"}
                        if policy == "detaille":
                            knowledge = [e["id"] for e in receipts]
                            # Conservative fallback if the other adult has sent no reply.
                            reserve = not receipts or receipts[-1]["details"]["value"]["work_end"] >= 21
                        if reserve:
                            request = ("social.childcare", {"hours": 4})
                        timeline.append({"tick": tick, "admissible_options_probed": probe_care(session),
                                         "received_available": [e["id"] for e in receipts],
                                         "received_consulted_by_policy": knowledge,
                                         "decision": "reserve" if reserve else "wait"})
                    if request:
                        session.submit(request[0], request[1], delegate=policy == "delegation", knowledge=knowledge)
                    else:
                        session.game.step()
                    if tick in (0, 2, 18, 21):
                        timeline.append({"through_tick": tick, "observable": welfare(session)})
                snapshot = session.game.save_world()
                inputs = [a for a in snapshot["book"] if a["id"].startswith("p07-fixture-")]
                effects = [e for e in session.view()["reçus"] if (
                    e["type"] in ("social_question_sent", "social_childcare_reserved")
                    or e["details"].get("proposition") == "declared_schedule")]
                check(rows, f"{case}/{seed}/{policy}/conservation", SocialWorld.from_snapshot(snapshot).conservation_report()["ok"], True)
                results[policy] = {"observables": welfare(session), "input_count": len(inputs),
                                   "inputs": inputs, "attribution": effects, "trace": timeline}
            idle = results["inaction"]["observables"]
            pair = {}
            for policy, result in results.items():
                obs = result["observables"]
                pair[policy] = {key: obs[key] - idle[key] for key in ("own_paid_work_hours", "own_balance_tokens",
                                                                    "own_declared_schedules_received")}
                pair[policy]["child_deficit_hours"] = {uid: value - idle["child_care_deficit_hours"][uid]
                                                        for uid, value in obs["child_care_deficit_hours"].items()}
            objective = lambda item: sum(item["observables"]["child_care_deficit_hours"].values())
            minimum = min(objective(result) for result in results.values())
            regret = {policy: objective(result) - minimum for policy, result in results.items()}
            same = results["simple"]["observables"] == results["delegation"]["observables"]
            check(rows, f"{case}/{seed}/delegated-same-world-outcome", same, True)
            check(rows, f"{case}/{seed}/information-received",
                  results["detaille"]["observables"]["own_declared_schedules_received"], 1)
            if case == "garde":
                check(rows, f"{case}/{seed}/care-beyond-payment", objective(results["detaille"]) < objective(results["inaction"]), True)
            traces.append({"case": case, "seed": seed, "arms": results, "paired_delta_vs_inaction": pair,
                           "regret_child_hours_vs_best_tested_same_case_seed": regret,
                           "information_contrast_full_vs_receipt_ignored": {
                               "balance_tokens": results["detaille"]["observables"]["own_balance_tokens"] -
                               results["detaille_sans_recu"]["observables"]["own_balance_tokens"],
                               "child_deficit_hours": objective(results["detaille"]) -
                               objective(results["detaille_sans_recu"])},
                           "human_active_time": None, "human_micro_management": None})
    return traces


def probe_care(session):
    from incarnation import Game, Refusal
    from worldfit.social_life import SocialWorld
    trial = SessionGame(Game(SocialWorld.from_snapshot(session.game.save_world())), session.session,
                        session.actor, session.other, session.work, session.home)
    try:
        trial.submit("social.childcare", {"hours": 4})
    except Refusal:
        return ["attendre"]
    return ["attendre", "garde_4h"]


def differential(base, rows):
    from worldfit.game_core import GameWorld, create_world
    from worldfit.social_life import SocialWorld, create_social_world

    recorded = []
    seed = "p07-common-transfer"
    actor, target = "person-0000", "person-0001"
    common = {"id": "p07-shared-fixture-transfer", "tick": 0, "actor": actor, "target": target,
              "kind": "transfer", "amount": 1, "resource": "money", "delay": 2}
    for model, factory in ((GameWorld, lambda: create_world(seed=seed, population=6)),
                           (SocialWorld, lambda: create_social_world(seed=seed))):
        idle, acted = factory(), factory()
        check(rows, model.VERSION + "/paired-start", digest(acted.snapshot()), digest(idle.snapshot()))
        acted.schedule_inputs([common])
        epochs = []
        for tick in range(1, 5):
            idle.step()
            acted.step()
            if tick == 1:
                encoded = acted.snapshot()
                check(rows, model.VERSION + "/native-roundtrip", digest(model.from_snapshot(encoded).snapshot()), digest(encoded))
                foreign = SocialWorld if model is GameWorld else GameWorld
                check(rows, model.VERSION + "/foreign-rejected",
                      bool(rejected(lambda: foreign.from_snapshot(encoded))), True)
            snapshots = [world.snapshot() for world in (idle, acted)]
            pair = [acted.accounts[uid] - idle.accounts[uid] for uid in (actor, target)]
            escrow = sum(value for key, value in acted.accounts.items() if key.startswith("escrow:")) - sum(
                value for key, value in idle.accounts.items() if key.startswith("escrow:"))
            check(rows, model.VERSION + f"/transfer-{tick}", [*pair, escrow],
                  [-1, 0, 1] if tick <= 2 else [-1, 1, 0])
            epochs.append({"state_hash_idle": digest(snapshots[0]), "state_hash_acted": digest(snapshots[1]),
                           "tick": tick, "actor_effect": pair, "escrow_effect": escrow,
                           "phase_and_law_observations": [
                               {"activity": world.persons[actor]["activity"]["current"],
                                "position": world.persons[actor]["position"],
                                "water_source": world.environment["water_source"],
                                "history_event_types": [event["type"] for event in world.events]}
                               for world in (idle, acted)]})
        recorded.append({"profile": model.VERSION, "transfer": common, "epochs": epochs})
    return recorded


def storage(inputs, dest, rows):
    sys.path.insert(0, str(inputs / "p08/scripts"))
    from store import Store
    from incarnation import Game
    from worldfit.social_life import SocialWorld

    session = new_session(inputs / "base", "p07-durable", "foyer")
    before = {"world": session.game.save_world()}
    session.submit("social.ask", {"target": session.other})
    queued = {"world": session.game.save_world()}
    pending = queued["world"]["environment"]["social_life"]["messages"]
    check(rows, "P08/pending-active-question", len(pending), 1)
    fact = {"kind": "fixture-p07-input", "audience": {session.actor: 1}}
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        path = Path(temp) / "p07.sqlite"
        store = Store(path, create=True, initial=before, period=2)
        check(rows, "P08/commit-suffix", store.append("p07-fixture-durable", before, queued, 1, fact), "committed")
        check(rows, "P08/idempotent-suffix", store.append("p07-fixture-durable", before, queued, 1, fact), "duplicate")
        check(rows, "P08/conflicting-occurrence",
              bool(rejected(lambda: store.append("p07-fixture-durable", before, before, 1, fact))), True)
        store.close()
        store = Store(path)
        restored = store.restore()
        head = store.head()
        store.close()
    check(rows, "P08/restore-pending-hash", digest(restored["world"]), digest(queued["world"]))
    resumed = Game(SocialWorld.from_snapshot(restored["world"]))
    for _ in range(2):
        resumed.step()
        session.game.step()
    check(rows, "P08/resume-commit-and-observation", digest(resumed.save_world()), digest(session.game.save_world()))
    check(rows, "P08/observation-count", welfare(session)["own_declared_schedules_received"], 1)
    return {"store_head": head, "pending": pending, "resumed": digest(resumed.save_world()),
            "resumed_observations": session.view()["reçus"], "qualification": "P08_MONO_HOST_BOUND_P07_INFLIGHT"}


def ordinary_life(base, rows):
    from incarnation import Game, Session
    from session import config_for
    from worldfit.game_core import create_world
    from worldfit.social_life import create_social_world

    actor, other = "person-0000", "person-0001"
    sociability = []
    for seed, expected in (("p07-friendship", True), ("p07-social", False)):
        pair = {}
        for activity in ("socialize", "rest"):
            world = create_world(seed=seed, population=6)
            options = world.decision_options(actor)
            selected = [option for option in options if option["action"] == activity][0]
            check(rows, f"{seed}/{activity}/known-feasible-at-entry", selected["feasible"], True)
            assert world.persons[actor]["position"] == world.persons[other]["position"]
            command = {"id": "p07-ordinary-fixture", "actor": actor, "tick": 0, "kind": "assign", "activity": activity}
            if activity == "socialize":
                command["target"] = other
            world.run(5, actions=[command])
            person = world.persons[actor]
            pair[activity] = {"trust": person["relations"][other]["trust"],
                              "attachment": person["relations"][other]["attachment"],
                              "boredom": person["mind"]["boredom"],
                              "occurrences": [event for event in world.events
                                              if event["actor"] == actor and event["tick"] <= 1]}
        effect = pair["socialize"]["trust"] - pair["rest"]["trust"]
        check(rows, f"{seed}/directed-positive-trust-effect", effect > 0, expected)
        sociability.append({"seed": seed, "arms": pair, "trust_delta": effect, "profile": "GAMEWORLD_AUTHOR_FIXTURE"})

    # A direct actor-specific UI view must remain stable and drop the employer's hidden conditions.
    session = new_session(base, "p07-vacancy-view", "foyer")
    before = digest(session.game.save_world())
    session.view()
    session.view()
    check(rows, "UI/passive-observation", digest(session.game.save_world()), before)
    session.submit("social.job_join", {})
    failure = next(e for e in session.view()["reçus"] if e["type"] == "social_application_rejected")
    check(rows, "UI/application-facts-whitelist", list(failure["details"]), ["workplace"])

    # Preserve a negative D2 witness from the unmodified engine. These IDs carry no métier priority.
    results = []
    for first_id in ("a", "z"):
        config = config_for(base, "foyer")
        config["initial_inputs"] = []
        first, second = config["persons"][2:4]
        second["work"]["active"] = False
        world = Game(create_social_world(seed="p07-vacancy", config=config))
        intents = []
        for handler, key in ((first["id"], first_id), (second["id"], "z" if first_id == "a" else "a")):
            intents.append((Session(handler), {"id": key, "actor": handler, "role": "direct", "verb": "social.job_join",
                                                "time": 0, "knowledge": [], "args": {}}))
        world.step(intents)
        results.append({"first_candidate_id": first_id,
                        "winners": [u for u in (first["id"], second["id"]) if
                                    world.save_world()["environment"]["social_life"]["profiles"][u]["work"]["active"]]})
    check(rows, "D2/counterexample-vacancy-winner-changes-with-command-id", [r["winners"] for r in results],
          [[first["id"]], [second["id"]]])
    return {"sociability": sociability, "vacancy_counterexample": results,
            "projected_failed_application": failure,
            "coverage_limit": "Rest/socialize is an author fixture, not a consent-checked P07 friendship or leisure UI."}


def smoke(inputs, dest, rows):
    text = "voir\nquestion\nattendre 4\nvoir\nquitter\n"
    command = [sys.executable, "-B", str(Path(__file__).with_name("play.py")), str(inputs / "base"), "--json"]
    result = subprocess.run(command, input=text, capture_output=True, text=True, check=False)
    (dest / "results/session_smoke.log").write_text(result.stdout + result.stderr)
    check(rows, "session/console-with-delayed-receipt", [result.returncode, result.stdout.count("declared_schedule")], [0, 1])
    last_frame = json.loads(result.stdout.splitlines()[-1])
    check(rows, "session/wait-pauses-on-receipt", last_frame["heure"], 3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    inputs, dest = args.inputs.resolve(), args.destination.resolve()
    load_worldfit(inputs / "base")
    rows = []
    write(dest / "results", "policies.json", policies(inputs / "base", rows))
    write(dest / "results", "differential.json", differential(inputs / "base", rows))
    write(dest / "results", "p08_resume.json", storage(inputs, dest, rows))
    write(dest / "results", "ordinary_life.json", ordinary_life(inputs / "base", rows))
    smoke(inputs, dest, rows)
    write(dest / "results", "checks.json", rows)
    failed = [row for row in rows if not row["pass"]]
    print(json.dumps({"checks": len(rows), "failed": len(failed), "human_sessions": 0}))
    for row in failed:
        print(json.dumps(row, ensure_ascii=False))
    raise SystemExit(bool(failed))
