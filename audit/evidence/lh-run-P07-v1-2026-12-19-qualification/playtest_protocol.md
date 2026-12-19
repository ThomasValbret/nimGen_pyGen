# Protocole de playtest P07 pour Quentin

**Statut** — prêt pour un essai exploratoire local. Aucun participant n’a été observé pour cette livraison. Les commandes de l’interface agissent dans le modèle SocialWorld de référence, avec personnages fictifs et droits de fixture.

## Matériel et lancement

Lancer les deux commandes depuis le checkout de qualification après avoir préparé les entrées épinglées selon le README.

```sh
python -B "$qual/scripts/play.py" "$inputs/base" --case foyer --seed p07-protocole
python -B "$qual/scripts/play.py" "$inputs/base" --case garde --seed p07-protocole
```

Le participant peut lire les événements avec `voir`, demander l’horaire avec `question`, prendre une garde avec `garde`, transférer la commande dans le cadre fourni avec `déléguer la garde`, ou attendre jusqu’à 24 heures si nécessaire. Une attente groupée s’interrompt à la réception d’une observation. Changer la perspective avec `--perspective travail` permet d’essayer un autre titulaire, de candidater et de se déplacer. Pour consulter le banc institutionnel, ouvrir `results/boundaries.json` et le scénario du §4 ci-dessous.

## Préparer la séance

- Fixer le commit, le scénario, la graine, l’ordre des variantes, l’objectif de jeu et l’horizon de décision avant la séance. Utiliser une nouvelle session pour chaque variante. Faire jouer l’ordre inverse au participant suivant lors d’une comparaison.
- Noter seulement un pseudonyme, la familiarité pertinente, le scénario et la version. Demander l’accord avant d’enregistrer l’écran, la voix ou une trace nominative. Séparer la preuve de simulation des observations humaines.
- Proposer un temps libre sans commentaire continu. Noter les hésitations, les demandes d’aide et les lectures répétées. Revenir après la partie sur quelques décisions à l’aide du journal produit. Indiquer les explications offertes par le modérateur.
- La fenêtre d’observation est définie avant la séance. Dans les deux scénarios de garde ci-dessous, observer l’information après son arrivée, le choix autour de l’heure 18 et les suites à l’heure 22. Commencer par un essai exploratoire sans seuil de réussite humaine.

## Situations jouables

1. **Foyer ordinaire.** Organiser une soirée en gardant la routine de travail et les enfants en tête. Laisser au participant le choix d’attendre, de demander une information, de réserver une garde ou de déléguer. Demander après coup si la dépense a été comprise et à qui la décision a été attribuée.
2. **Foyer tardif.** Les horaires se prolongent et les enfants reviennent. Essayer prise directe puis délégation sur deux parties appariées. Consigner ce que la personne pense déléguer, ce qu’elle croit acquis à la réservation et comment elle vérifie le résultat après l’échéance. Le modérateur garde les déficits des enfants dans sa grille technique si la vue de l’acteur ne les a pas reçus.
3. **Travail et déplacement.** Dans la perspective travail, candidater au studio ou différer et se déplacer. S’arrêter à une admission, une réponse métier ou une arrivée. Demander qui détenait la place, quels renseignements étaient légitimement visibles et quelles suites restaient ouvertes.
4. **Institution.** Donner au participant une vue de procédure issue du témoin civil, avec l’heure de décision et la date de réception. Discuter l’acte disponible, le droit, le choix entre attendre, engager ou transmettre et la révocation avant l’effet. Ce matériel est un exercice d’interprétation du banc. Un poste institutionnel interactif repose sur des autorités et des dossiers à qualifier.
5. **Amitiés, couple et loisirs.** Le témoin GameWorld oppose sociabilité adressée et repos, et les tests BASE gardent les conséquences d’occasions, de présence et de consentement. Dans le scénario foyer, demander quel choix la personne aurait souhaité proposer pour une amitié, une sortie, une soirée, un film ou un jeu. Coder les affordances manquantes séparément des actes déjà utilisables. Ne pas compter une proposition recueillie en entretien comme acte implémenté.
6. **Prises simultanées et espèce.** Les présenter comme arbitrages ouverts. L’essai réel de concurrence attend une règle métier de contention et un sujet abstrait attend un contrat d’identité et de conséquences.

## Fiche minimale à relever par décision

| Champ | Relevé |
| --- | --- |
| Entrées de session | Variante, graine, heure mondiale, temps actif et durée d’attente hors engagement. |
| Alternatives | Ce que le participant envisage, ce que le contrat admet, l’acte choisi et l’alternative abandonnée. |
| Information et attribution | Observations effectivement reçues, confiance, acteur réputé responsable, ce qui explique selon le participant la différence observée. |
| Engagement et microgestion | Nombre d’interventions de commande, reprises manuelles et consultations répétées. Noter le temps actif et la charge d’attention rapportée séparément. |
| Suite et regret | Issue sémantique ou nouvelle possibilité, décision qu’il referait, préférence déclarée et raison. Demander s’il souhaiterait poursuivre dans ce rôle. |

Comparer les quatre politiques synthétiques dans `results/policies.json` à droit et information déclarés. Utiliser le regret mesuré dans le banc pour expliquer le modèle de garde, et recueillir séparément le regret ressenti. Les instruments I1–I10 et leurs définitions sources figurent dans `instruments_spec.json`. Les seuils humains et l’échantillon confirmatoire restent à établir après les premiers retours.
