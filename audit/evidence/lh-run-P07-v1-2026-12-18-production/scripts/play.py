"""Session locale sur une fixture fictive, avec écran texte et temps explicite."""
import argparse
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worldfit", type=Path)
    parser.add_argument("--seed", default="foyer-a")
    args = parser.parse_args()
    root = args.worldfit.resolve()
    sys.path.insert(0, str(root))
    from incarnation import Game, Refusal, Session
    from worldfit.social_life import create_social_world

    fixture = json.loads((root / "data/game/social_household.json").read_bytes())
    partner, actor = [row["id"] for row in fixture["persons"][:2]]
    game = Game(create_social_world(seed=args.seed))
    session = Session(actor)
    print("Commandes disponibles — voir, question, garde, attendre, quitter.")
    print("Question : demander l'horaire. Garde : réserver trois heures.")
    index = 0
    for line in sys.stdin:
        command = line.strip()
        if command == "quitter":
            break
        if command == "voir":
            print(json.dumps(game.view(session), ensure_ascii=False))
            continue
        if command == "attendre":
            game.step()
            print(f"Heure simulée {game.tick}")
            continue
        commands = {"question": ("social.ask", {"target": partner}),
                    "garde": ("social.childcare", {"hours": 3})}
        if command not in commands:
            print("Commande inconnue.")
            continue
        verb, values = commands[command]
        index += 1
        intent = {"id": f"commande-{index}", "actor": actor, "role": "direct", "verb": verb,
                  "time": game.tick, "knowledge": [], "args": values}
        try:
            result = game.step([(session, intent)])
        except Refusal as error:
            print(f"Refus avant engagement — {error}")
        else:
            print(f"Intention admise. Heure simulée {result['tick']}.")


if __name__ == "__main__":
    main()
