# Lost Humanity P05-D v1 — passe 2 partielle

Python 3.13, dépendances standard. Conserver `analysis_pass1.md` tel quel. Extraire G2 v2 (commit 94fd654febe73f0c54c094fbd17e37aec80f8662) depuis son archive originale ou checkout privé; aucun besoin de réseau pour les tests. Depuis ce dossier :

```sh
python -B src/build_scope.py /chemin/checkout_G2
python -B tests/run_campaign.py
python -B tests/check_historical.py /chemin/checkout_G2
python -B src/build_delivery.py /chemin/checkout_G2
```

Les fichiers raw contiennent les preuves effectivement exécutées. Les logs v0 documentent un exemple de mandat inadéquat corrigé; le glouton sous-optimal est un échec de candidat, pas un échec d'invariant. `source_manifest.json` référence les blobs et SHA-256 locaux; vérifier avec le commit distant. `manifest.json` couvre tous les fichiers livrés sauf lui-même. Les pièces scientifiques externes sont référencées dans le rapport original; aucun jeu de données externe sous licence non vérifiée n'est redistribué. Les scripts/fixtures sont privés, pour le projet. Ne pas traiter les coefficients de fixture comme des paramètres de production.
