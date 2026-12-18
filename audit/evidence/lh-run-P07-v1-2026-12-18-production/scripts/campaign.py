"""Confrontation appariée de l'admission incarnée à worldfit et à la réception P05-J."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from calibrate import calibrate


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, value):
    path.write_bytes(json_bytes(value))


def outcome(rows, name, actual, expected, scope="SYNTHETIC"):
    rows.append({"test": name, "actual": actual, "expected": expected,
                 "scope": scope, "pass": actual == expected})


def digest(value):
    return hashlib.sha256(json_bytes(value)).hexdigest()


def command(actor, verb, args, *, tick=0, role="direct", knowledge=(), key="demande"):
    return {"id": key, "actor": actor, "verb": verb, "args": args,
            "time": tick, "role": role, "knowledge": list(knowledge)}


def refusals(factory, actor, partner, rows):
    from incarnation import Refusal, Session, Mandate

    game = factory("foyer-a")
    session = Session(actor)
    before = digest(game.save_world())
    ask = command(actor, "social.ask", {"target": partner})
    invalid = {
        "auteur": command(actor, "social.change_values", {"values": {"curiosity": 123}}),
        "politique_globale": command(actor, "set_policy", {}),
        "acteur_usurpe": command(partner, "social.ask", {"target": actor}),
        "acte_future": {**ask, "time": 1},
        "temps_booleen": {**ask, "time": False},
        "intrusion_champ_monde": {**ask, "args": {"target": partner, "delay": 1}},
        "connaissance_non_recue": {**ask, "knowledge": ["hors-audience"]},
        "destinataire_hors_contexte": {**ask, "args": {"target": "person-0002"}},
        "garde_sans_budget": command(actor, "social.childcare", {"hours": 1_000_000}),
        "garde_duree_booleenne": command(actor, "social.childcare", {"hours": True}),
    }
    for name, intent in invalid.items():
        try:
            game.step([(session, intent)])
        except Refusal as error:
            reason = str(error)
        else:
            reason = None
        outcome(rows, "refus/" + name, [bool(reason), digest(game.save_world()) == before], [True, True])

    delegate = Session(partner)
    delegated = {**ask, "role": "delegated"}
    for label, mandate_set in (
        ("revoque", ()),
        ("expire", (Mandate(partner, actor, "social.ask", -2, 0, partner),)),
        ("hors_portee", (Mandate(partner, actor, "social.ask", 0, 1, actor),)),
    ):
        try:
            game.step([(delegate, delegated)], mandates=mandate_set)
        except Refusal:
            refused = True
        else:
            refused = False
        outcome(rows, "mandat/" + label, [refused, digest(game.save_world()) == before], [True, True])

    for name, requests in (
        ("conflit_meme_acteur", [(session, ask), (session, {**ask, "id": "deux"})]),
        ("prefixe_valide", [(session, ask), (session, invalid["auteur"])]),
        ("id_duplique", [(session, ask), (delegate, command(partner, "social.ask", {"target": actor}))]),
    ):
        try:
            game.step(requests)
        except Refusal:
            refused = True
        else:
            refused = False
        outcome(rows, "lot/" + name, [refused, digest(game.save_world()) == before], [True, True])


def scenarios(factory, actor, partner, parameters, rows, reference):
    from incarnation import Game, Mandate, Session
    from worldfit.social_life import SocialWorld, create_social_world

    traces = []
    a, b = Session(actor), Session(partner)
    due = 2 * parameters["message_hours"]
    for seed in [f"foyer-p07-{index}" for index in range(12)]:
        plain, inspected, delegated, baseline, care = (factory(seed) for _ in range(5))
        ask = command(actor, "social.ask", {"target": partner})
        plain.step([(a, ask)])
        inspected.step([(a, ask)])
        delegated.step([(b, {**ask, "role": "delegated"})],
                       mandates=[Mandate(partner, actor, "social.ask", 0, 1, partner)])
        care.step([(a, command(actor, "social.childcare", {"hours": 3}))])
        baseline.step()
        care_snapshot, baseline_t1 = care.save_world(), baseline.save_world()
        care_event = [event for event in care.view(a)["received"] if event["type"] == "social_childcare_reserved"]
        cost = 3 * parameters["childcare_cost_per_hour"]
        cost_before = baseline_t1["accounts"][actor] - care_snapshot["accounts"][actor]
        credit = care_snapshot["accounts"]["institution"] - baseline_t1["accounts"]["institution"]
        balance = SocialWorld.from_snapshot(care_snapshot).conservation_report()["ok"]
        outcome(rows, seed + "/garde", [len(care_event), cost_before, credit, balance],
                [1, cost, cost, True], "FIXTURE_CAUSAL")

        frames = []
        for tick in range(1, due + 2):
            assert plain.tick == inspected.tick == delegated.tick == baseline.tick == tick
            order = (a, b) if tick % 2 else (b, a)
            before = digest(inspected.save_world())
            for watcher in order:
                view = inspected.view(watcher)
                view["received"].clear()
            after = digest(inspected.save_world())
            if tick == 1:
                checkpoint = json.loads(json_bytes(inspected.save_world()))
                inspected = Game(SocialWorld.from_snapshot(checkpoint))
            normal, viewed = plain.save_world(), inspected.save_world()
            delivered = [o for o in normal["environment"]["social_life"]["knowledge"][actor]
                         if o["proposition"] == "declared_schedule"]
            unasked = [o for o in baseline.save_world()["environment"]["social_life"]["knowledge"][actor]
                       if o["proposition"] == "declared_schedule"]
            delegated_knowledge = [
                o for o in delegated.save_world()["environment"]["social_life"]["knowledge"][actor]
                if o["proposition"] == "declared_schedule"
            ]
            outcome(rows, f"{seed}/tick-{tick}/neutralite",
                    [before == after, digest(normal) == digest(viewed)], [True, True])
            outcome(rows, f"{seed}/tick-{tick}/reception",
                    [len(delivered), len(unasked), len(delegated_knowledge)],
                    [int(tick > due), 0, int(tick > due)], "FIXTURE_CAUSAL")
            frame = {"tick": tick, "world": digest(normal), "receipts": delivered,
                     "idle_receipts": unasked, "delegated_receipts": delegated_knowledge}
            if delivered:
                before_projection = digest(plain.save_world())
                obs = delivered[0]
                # Binary projection of receipt existence, never of the assertion's truth.
                receipt = reference.Receipt(obs["source_event"], obs["observer"], obs["proposition"],
                                            "worldfit-social-fixture", True, due, obs["tick"])
                try:
                    reference.evidence_accept((), receipt, due - 1)
                except ValueError:
                    early_refusal = True
                else:
                    early_refusal = False
                seen, added = reference.evidence_accept((), receipt, tick)
                duplicate, added_again = reference.evidence_accept(seen, receipt, tick)
                outcome(rows, seed + "/composition-reception",
                        [early_refusal, added, added_again, len(duplicate), receipt.receiver],
                        [True, True, False, 1, actor], "P05_J_COMPOSITION_FIXTURE")
                outcome(rows, seed + "/projection-sans-ecriture",
                        digest(plain.save_world()), before_projection, "P05_J_COMPOSITION_FIXTURE")
                frame["p05j_receipt_key"] = list(receipt.key())
                frame["p05j_binary_projection"] = "received"
            frames.append(frame)
            if tick <= due:
                for game in (plain, inspected, delegated, baseline):
                    game.step()

        traces.append({"seed": seed, "horizon": due + 1, "frames": frames,
                       "book_direct": plain.save_world()["book"],
                       "book_delegated": delegated.save_world()["book"],
                       "care": {"events": care_event, "debit": cost_before, "credit": credit, "conservation": balance}})

    one = factory("foyer-a")
    two = factory("foyer-a")
    batch = [(a, command(actor, "social.ask", {"target": partner}, key="a")),
             (b, command(partner, "social.ask", {"target": actor}, key="b"))]
    one.step(batch)
    two.step(list(reversed(batch)))
    one.step()
    two.step()
    outcome(rows, "multi-incarnation/permutation", digest(one.save_world()), digest(two.save_world()))

    idle = factory("foyer-a")
    raw_world = create_social_world(seed="foyer-a")
    for h in range(4):
        idle.view(a)
        idle.step()
        raw_world.step()
        outcome(rows, f"simulation-ouverte/tick-{h+1}", digest(idle.save_world()),
                digest(raw_world.snapshot()))

    world = factory("foyer-a")
    destination = world.save_world()["social_config"]["persons"][1]["work"]["place"]
    world.step([(a, command(actor, "move", {"destination": destination}))])
    t1 = world.save_world()
    journey = t1["environment"]["social_life"]["journeys"][actor]
    outcome(rows, "deplacement/depart-et-arrivee-differee",
            [t1["persons"][actor]["position"], journey["destination"], journey["due"] > 0],
            ["transit", destination, True])
    for _ in range(journey["due"]):
        world.step()
    outcome(rows, "deplacement/arrivee-au-lieu", world.save_world()["persons"][actor]["position"], destination)

    world = factory("foyer-a")
    world.step([(a, command(actor, "social.job_join", {}))])
    alternatives = [e for e in world.view(a)["received"] if e["type"] == "social_application_rejected"]
    outcome(rows, "emploi/admission-puis-refus-metier", len(alternatives), 1)
    return traces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worldfit", type=Path)
    parser.add_argument("p05j", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    root, p05j = args.worldfit.resolve(), args.p05j.resolve()
    sys.path[:0] = [str(root), str(p05j / "scripts")]
    from incarnation import Game
    from trace import load_references
    from worldfit.social_life import create_social_world

    fixture = json.loads((root / "data/game/social_household.json").read_bytes())
    parameters = json.loads((root / "data/game/social_parameters.json").read_bytes())
    partner, actor = [person["id"] for person in fixture["persons"][:2]]
    procedure = json.loads((p05j / "data/fixture_policy.json").read_bytes())["examples"]["procedure"]
    references = load_references(p05j)

    def factory(seed):
        return Game(create_social_world(seed=seed))

    args.out.mkdir(parents=True, exist_ok=False)
    rows = []
    refusals(factory, actor, partner, rows)
    traces = scenarios(factory, actor, partner, parameters, rows, references["c"])
    fits = calibrate(parameters, procedure)
    for fit in fits["results"]:
        outcome(rows, fit["output"] + "/holdout-hors-simulation",
                [fit["mae_exact"]["holdout/proportionnel"], fit["mae_exact"]["holdout/constante"] != "0"],
                ["0", True], "SYNTHETIC_CALIBRATION")

    launch = [sys.executable, "-B", str(Path(__file__).with_name("play.py")), str(root)]
    smoke = subprocess.run(launch, input="question\nattendre\nattendre\nvoir\nquitter\n",
                           text=True, capture_output=True, timeout=30, check=False)
    (args.out / "playtest_smoke.log").write_text(smoke.stdout + smoke.stderr, encoding="utf-8")
    final_view = smoke.stdout.splitlines()[-1] if smoke.stdout else ""
    outcome(rows, "cli/session-synthetique", [smoke.returncode, "declared_schedule" in final_view], [0, True])
    with (args.out / "regression_worldfit.log").open("xb") as log:
        regression = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
                                    cwd=root, stdout=log, stderr=subprocess.STDOUT, timeout=120, check=False)
    outcome(rows, "worldfit/non-regression", regression.returncode, 0)
    write(args.out / "checks.json", rows)
    write(args.out / "trajectories.json", traces)
    write(args.out / "calibration.json", fits)
    failed = [row["test"] for row in rows if not row["pass"]]
    result = {"total": len(rows), "passed": len(rows) - len(failed), "failed": failed,
              "seeds": len(traces), "empirical_calibrations": 0, "human_sessions": 0,
              "synthetic_calibrations": len(fits["results"])}
    write(args.out / "summary.json", result)
    print(json.dumps(result, ensure_ascii=False))
    return not failed


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
