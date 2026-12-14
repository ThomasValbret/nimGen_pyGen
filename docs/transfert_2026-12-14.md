# Transfert dans nimGen_pyGen — 14 décembre 2026

Demande : transférer dans le dépôt le prototype individuel et social exécuté, sa documentation et ses preuves. Le dépôt privé ne contenait que son titre et sa licence MIT avant cet import.

## Source et intégrité

- Version source : `worldfit 0.3.0`.
- Archive : `artifacts/releases/atelier_relations_social_2026-12-14.zip`.
- SHA-256 : `cbdbf17d5c4c0291825ab79d686dd91e12af8851fc6b905e2b7b573ccd811bc9`.
- Taille : 4 411 185 octets.
- Les 300 fichiers décrits par le manifeste de l'archive ont été vérifiés avant copie.
- Le code de simulation, les tests, les paramètres et les données importés restent identiques aux sources de la campagne certifiée. Seul le README importé est adapté pour expliquer les chemins du dépôt ; une règle d'exclusion des fichiers locaux générés est ajoutée.
- La licence préexistante du dépôt est conservée. Les attributions et sources des données restent dans `data/SOURCES.md` et les documents associés.

## Organisation

Le moteur Python est directement à la racine, avec `worldfit`, `data`, `tests`, les recettes et commandes d'audit. Aucun portage Nim n'est déclaré réalisé.

Les gros journaux, observations et états générés des sept exécutions sociales sont conservés intégralement dans l'archive, afin de ne pas dupliquer ces sorties volumineuses dans l'arbre de travail. Les résumés, comparaisons, livres et chroniques Markdown restent directement versionnés. `docs/import_manifest.json` énumère la répartition exacte.

Les rapports historiques de l'atelier empirique et de la campagne village gardent leur statut historique ; ils ne sont pas transformés en preuves nouvelles par l'import. Les chemins absolus mentionnés dans certains anciens reçus désignent l'environnement qui a produit ces reçus. Les commandes courantes résolvent leurs fichiers depuis la racine du projet.

## Validation de transfert

La validation après copie est consignée dans `results/transfer_validation`. Elle relance les tests logiciels existants et compare les empreintes des sources à la campagne sociale déjà exécutée. Elle ne prétend pas avoir exécuté une nouvelle campagne quand le reçu existant est réutilisé.

Les limitations scientifiques et de gameplay restent celles de la livraison : approximation de jeu, racines synthétiques, mode social expérimental et absence de certification de toutes les couches ou des changements de granularité.
