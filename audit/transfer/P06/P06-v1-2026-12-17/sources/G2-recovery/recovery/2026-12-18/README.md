# P02 v2 — récupération du 18 décembre 2026

Le dossier [P02 v2](../../README.md) reste la référence du catalogue, des contrats candidats, du graphe et des dépendances. Cette livraison ajoute, sous le chemin historique, le ZIP original du complément du 15 décembre et ses 25 fichiers extraits à l’identique. Le [rapport de récupération](LH_P02_catalogue-et-dependances_rapport-recuperation_v1_2026-12-18.md) décrit les contrôles et les pièces encore indisponibles.

- [Archive originale du complément](archives/Lost_Humanity_P02_complement_historique_2026-12-15.zip) et [arborescence d’origine](original/README.md), avec données, scripts, reçu d’enrichissement, sortie standard et résultats bruts de la compilation historique.
- [Snapshot G2 v2 original](https://github.com/ThomasValbret/nimGen_pyGen/blob/0a90a12ec2083bba9d99c5d3d6756f91e465c884/audit/P04x/reconstruction_G1R_2026-12-15/sources/inputs/G2_v2_nimGen_pyGen_94fd654.zip), accessible à son emplacement Git vérifié.
- [Verrou des entrées](input_lock.json), [contrôle des archives et manifestes](evidence/archive_and_manifest_verification.json), [manifeste](manifest.json), [reçu de porte](gate_receipt.json) et [handoff](handoff.json).
- [Reçu de publication](publication_receipt.json), ajouté après relecture du commit de livraison sur GitHub.

## Vérification depuis un clone Git authentifié

Cloner le dépôt privé sans limiter le clone à une seule branche, puis ouvrir la branche `audit/p02-v2-recovery-2026-12-18`. Le script utilise Python 3 et les objets Git des références épinglées.

```sh
python -B audit/P02/v2/recovery/2026-12-18/scripts/verify_recovery.py
```

Le mode `--restore` recrée les fichiers originaux manquants à partir du ZIP Git et échoue si un fichier présent diffère. Les deux modes vérifient les SHA-256, CRC, manifestes, contenus Git sources et fichiers extraits. Les scripts historiques conservés dans le complément restent disponibles pour leurs usages d’origine.
