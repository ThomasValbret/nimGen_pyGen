# P05-G v1 — dépôt partiel vérifiable

La livraison locale complète contient le rapport de recherche, les registres, données et résultats bruts. Ce commit contient 14 fichiers transférés et comparés par hash de blob Git, plus ce README et le reçu de transfert. Le shell de la passe 2 ne pouvait pas résoudre github.com et les connecteurs n'acceptaient pas le paquet local en entrée. Le reste est dans le ZIP remis à Quentin. Les scripts sont des références synthétiques ; aucune certification runtime ni empirique. Rejouer depuis la racine du checkout de cette branche avec Python 3.13, numpy 2.3.5, scipy 1.17.0:

```sh
export PYTHONPATH="$PWD"
cd audit/P05/P05-G/v1
mkdir -p evidence fixtures models
python -B tests/run_reference.py > evidence/reference_raw.json
OPENBLAS_NUM_THREADS=1 python -B scripts/calibrate.py
```

Comparer les fichiers obtenus aux SHA-256 du reçu de rejeu. Ce dépôt partiel ne contient pas encore tous les registres ni les preuves brutes. Ne pas considérer le lot comme intégré. Aucun autre lot, aucun registre parent ni main modifié.
