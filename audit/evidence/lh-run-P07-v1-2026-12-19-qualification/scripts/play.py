"""Jouer localement dans le foyer expérimental P07."""
import argparse
import json
from pathlib import Path
import sys

from session import load_worldfit, new_session


def display(view, machine_readable):
    if machine_readable:
        print(json.dumps(view, ensure_ascii=False))
        return
    print(f"Heure {view['heure']} · {view['position']} · {view['occupation']}")
    for event in view["reçus"]:
        details = event["details"]
        moment = f"h{event['tick']}"
        if details.get("proposition") == "declared_schedule":
            value = details["value"]
            print(f"{moment} · {details['source']} déclare finir à {value['work_end']} h.")
        elif event["type"] == "social_childcare_reserved":
            print(f"{moment} · Garde réservée pour {details['hours']} h, coût {details['cost']} unités.")
        elif event["type"] == "social_application_rejected":
            print(f"{moment} · Candidature refusée pour {details['workplace']}.")
        elif event["type"] == "social_employment_started":
            print(f"{moment} · Candidature acceptée pour {details['workplace']}.")
        elif event["type"] == "social_arrival":
            print(f"{moment} · Arrivée à {details['place']}.")
        elif event["type"] == "social_question_sent":
            print(f"{moment} · Question envoyée. Réponse en attente.")


def new_events(session, seen):
    view = session.view()
    view["reçus"] = [event for event in view["reçus"] if event["id"] not in seen]
    return view


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worldfit", type=Path)
    parser.add_argument("--case", choices=("foyer", "garde"), default="garde")
    parser.add_argument("--perspective", choices=("foyer", "travail"), default="foyer")
    parser.add_argument("--seed", default="p07-protocole")
    parser.add_argument("--json", action="store_true", help="Produire la trace lisible par machine.")
    args = parser.parse_args()
    base = args.worldfit.resolve()
    load_worldfit(base)
    from incarnation import Refusal
    session = new_session(base, args.seed, args.case, args.perspective)
    acts = {"aller travail": ("move", {"destination": session.work}),
            "rentrer": ("move", {"destination": session.home}),
            "candidater": ("social.job_join", {})}
    if args.perspective == "foyer":
        acts.update({"question": ("social.ask", {"target": session.other}),
                     "garde": ("social.childcare", {"hours": 4}),
                     "déléguer la garde": ("social.childcare", {"hours": 4})})
    print("P07 — Foyer expérimental")
    print("L'heure avance d'un pas à chaque commande admise. La consultation est passive.")
    print("Le mandat de garde est une permission fournie par la fixture pour l'heure courante.")
    if args.case == "garde" and args.perspective == "foyer":
        print("Ce jour-là, les parents travaillent tard. La fenêtre de garde commence à 18 h.")
    print("Commandes disponibles — " + ", ".join(["voir", "attendre [1 à 24]", *acts, "quitter"]))
    seen = set()
    for line in sys.stdin:
        command = line.strip()
        if command == "quitter":
            break
        if command == "attendre" or command.startswith("attendre "):
            parts = command.split()
            duration = int(parts[1]) if len(parts) == 2 and parts[1] in {str(n) for n in range(1, 25)} else None
            if len(parts) == 1:
                duration = 1
            if duration is None:
                print("Indiquez un nombre entier d'heures compris entre 1 et 24.")
                continue
            for _ in range(duration):
                session.game.step()
                if any(event["type"] == "social_observation" for event in new_events(session, seen)["reçus"]):
                    break
        elif command in acts:
            verb, payload = acts[command]
            try:
                session.submit(verb, payload, delegate=command == "déléguer la garde")
            except Refusal:
                print("Demande refusée avant engagement. L’heure du monde est inchangée.")
                continue
            print("Demande admise. Consultez le retour du monde.")
        elif command != "voir":
            print("Commande inconnue. Utilisez l’une des commandes affichées.")
            continue
        view = new_events(session, seen)
        seen.update(event["id"] for event in view["reçus"])
        display(view, args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
