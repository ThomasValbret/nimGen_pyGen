# Codex — Lost Humanity — P11-ENGINE-00 — Frontière de réservation v1

Construire le premier lot défini dans `implementation_dag.json`. Le checkout de travail part de `9307df90f0258ccb39aae0e8c9f38f76b7b0dd29` sur `audit/lh-impl-P11-ENGINE-00-v1`. Le lancement fournit le chemin local du paquet G5 scellé et le SHA publié. Lire son reçu, son manifeste et ses fichiers de contrat. Les références G1R, P05-J, P08 et P10 sont épinglées dans le verrou.

## Objectif

Introduire une frontière de proposition et commit unique utilisable par la réservation ordinaire de temps et de capacité. Une proposition comporte acteur, mandat, occurrence, échéance, clé propriétaire, version attendue, unité et quantité. Une action refusée laisse état, journal, horloge et occurrences intacts. Un commit admissible produit un reçu déterministe, puis une notification. Une lecture passive ne consomme aucun tirage. Réutiliser les méthodes de transaction et de reprise en place lorsqu’elles satisfont ces contrats.

## Périmètre et tests

- Livrer `worldfit/world_boundary.py`, `tests/test_world_boundary.py` et `audit/implementation/P11-ENGINE-00/receipt.json`. Si une méthode existante accepte la frontière sans nouvelle abstraction, modifier l’entrée existante et consigner le chemin et la preuve dans le reçu.
- Rejouer une commande exacte puis une tentative de réutilisation conflictuelle de la même occurrence. Vérifier que le premier effet apparaît une seule fois.
- Comparer lecture et version périmées, mandat absent ou révoqué, unité incompatible, capacité insuffisante et conflit de réservation. Vérifier l’égalité du préfixe et l’absence de mutation lors du refus.
- Simuler une coupure avant commit et une reprise après commit dans le profil mono-hôte testé. Vérifier préfixe, propriétaire et reçu, ainsi que l’ordre de notification.
- Rejouer les tests existants pertinents de `worldfit` et enregistrer commandes, résultats et limites. Les fixtures d’admission et de reprise restent qualifiées dans leur profil.

UID d’entrée et invariants à vérifier dans le DAG. Commencer par `commun.engagements`, `commun.mandats`, `commun.droits_reconnus`, `extension.activites_executees[personne]`, `extension.calendrier_operations` et `commun.observations_disponibles[agent]`.

Destination Git isolée donnée ci-dessus. L’autorisation de construire ce lot est distincte de celle de publier une nouvelle livraison. Conserver les preuves, `main` et les branches d’audit historiques.
