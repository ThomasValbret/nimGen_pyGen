# Playtest P07 — journée ordinaire et garde

Le protocole P07 v2 définit huit contrastes et les instruments de référence. Le présent mode opératoire permet un pilote exploratoire des deux scènes effectivement jouables. Les contrastes de délégation, de multi-incarnation, de poste institutionnel et de changement de résolution attendent chacun un profil qualifié. [Protocole P07 v2](https://github.com/ThomasValbret/nimGen_pyGen/blob/0dc70931f74758664d29ddd1b7a507c589bfb422/audit/evidence/lh-run-P07-v2-consolidation-2026-12-20/playtest_protocol.md)

## Préparer une séance

1. Recruter des adultes volontaires et recueillir l’accord sur le déroulement, la possibilité de quitter et l’usage des données avant toute collecte. Indiquer qui peut lire les résultats, la durée de conservation choisie et la procédure de retrait. Conserver l’accord et la correspondance d’identité hors du dépôt.
2. Figer pour chaque séance le commit, le scénario, la graine, l’ordre, la familiarité, les consignes, le support et les interruptions attendues. Utiliser une base de partie neuve par scène. Sans option de collecte, aucun fichier de télémétrie n’est créé.
3. Si la collecte a été acceptée, lancer le prototype avec `--human-log /chemin/prive/seance-A.jsonl --pseudonyme P07A --condition ordinaire-premier`. Affecter un nouveau fichier à chaque redémarrage du serveur. Séparer temps sans réseau, fenêtre masquée, aide de l’observateur, abandon, incident logiciel et réponse absente. La commande « Terminer la séance » clôt la trace de l’interface et garde la sauvegarde.

## Déroulement

| Phase | Consigne et observation |
| --- | --- |
| Prise en main | Faites une action libre et expliquez votre lecture de l’heure, de l’intention et de la section des avis. Faire une démonstration identique pour tout le monde sur une partie d’entraînement. |
| Vie ordinaire | Organisez la fin d’une journée selon ce qui vous importe. Laisser le participant choisir ses priorités, consulter une information, agir ou patienter. Recueillir l’alternative envisagée, l’information attendue et la suite souhaitée. |
| Garde tardive | Le foyer doit organiser l’après-travail. Laisser choisir entre rentrer, demander l’heure, prendre une garde ou attendre. Dans un sous-essai distinct de planification, tenter un film, un jeu ou du repos. Attribuer explicitement les réservations à la fixture P05‑J. |
| Suspendre et reprendre | Au signal, fermer la page ou, pour une reprise de processus, rouvrir le serveur avec `--resume`. Demander ce qui était déjà engagé, ce qui reste à recevoir et ce que la personne fera ensuite. |
| Entretien | Pour un refus ou un retour, demander « Qu’est-ce qui a produit ce résultat ? », « Quelles informations aviez-vous avant ? » et « Que voudriez-vous faire maintenant ? ». Recueillir effort perçu, compréhension, agence, intérêt et regret séparément. |

Contrebalancer l’ordre des scènes et la reprise lorsque la comparaison est pertinente. Fixer avant les séances la question principale, les observables, les cas exclus et les règles de traitement des incidents. Pour une phase confirmatoire, établir sa puissance, le niveau de familiarité et le plan d’analyse avant recrutement. Un pilote peut réfuter une affordance quand les mêmes ruptures observables empêchent régulièrement la découverte de l’acte, la compréhension du refus ou l’attribution de l’effet.

## Rendre les résultats interprétables

- Les logs permettent de comptabiliser tentatives, admissions, refus, avis visibles et durée de visibilité de l’onglet. `scripts/instruments.py` produit le résumé technique. Les durées de visibilité comprennent des périodes possibles d’inattention. Les diviseurs nuls donnent une valeur absente.
- Les objectifs, options perçues, erreurs d’attribution, efforts et envies de poursuivre sont saisis à part par l’observateur. Utiliser une grille comportant pseudonyme de séance, scène, ordre, profil, occurrence, observation disponible, attribution, alternative, événement manqué et résultat humain. Conserver le verbatim autorisé et entourer les valeurs manquantes de leur motif.
- Comparer par participant et par scénario. Conserver écarts, dispersion, ordre, abandons, aides et cas qui contredisent la tendance. Publier uniquement les résultats anonymisés autorisés. Traiter les scripts automatiques comme qualification de l’instrument.
- Les questionnaires et références de P07‑R guident la mesure des construits humains. Pour employer un instrument validé, conserver son libellé et sa règle de score dans une version et une traduction autorisées. Les mesures ad hoc d’entretien gardent leur portée exploratoire.
