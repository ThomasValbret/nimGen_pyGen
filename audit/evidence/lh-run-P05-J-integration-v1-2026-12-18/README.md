# Lost Humanity — P05-J — Intégration expérimentale v1

Le paquet logique `audit/P05/integration/v1/` est publié par l’orchestrateur sous `audit/evidence/lh-run-P05-J-integration-v1-2026-12-18/`. Les chemins internes sont identiques. Le reçu post-publication réside dans `audit/orchestrator-receipts/P05-J-integration-v1-2026-12-18/`, sur la même branche. Le reçu pointe le commit immuable du paquet et reste extérieur à son manifeste.

Les quatre circuits tournent sur un exécutable de référence avec des opérateurs P05 épinglés et des adaptateurs P05-J. Les valeurs d’exercice, les politiques et les clés d’instance sont déclarées dans `data/fixture_policy.json`, `data/adapter_contracts.json` et les scénarios. Consulter `composition_report.md` et `gate_receipt.json` pour la portée de la preuve.

## Rejeu

Avec Python 3.12 et les dépendances épinglées du parent (NumPy 2.3.5, SciPy 1.17.0), exécuter depuis ce dossier dans des destinations neuves.

```sh
python -B scripts/run.py /chemin/neuf/run1
python -B scripts/run.py /chemin/neuf/run2
nim c -r --nimcache:/chemin/neuf/cache --out:/chemin/neuf/native tests/native_vectors.nim data/fixture_policy.json > /chemin/neuf/nim.log
python -B scripts/compare_runs.py /chemin/neuf/run1 /chemin/neuf/run2 /chemin/neuf/nim.log
```

Le registre peut être régénéré dans une **copie de travail** de ce paquet par `python -B scripts/reconcile.py /chemin/clone/nimGen_pyGen`. Ce clone doit contenir les SHA de `data/input_refs.tsv`. Les treize opérateurs lus par l’exécutable sont fournis, avec les SHA des blobs parents et leur dictionnaire de provenance dans `input_manifest.json`. Les preuves historiques volumineuses et les données de tiers restent référencées par Git. Aucune microdonnée humaine brute n’est ajoutée.

Les recettes et journaux de l’orchestrateur figurent dans `evidence/`. Le commit local de gel mentionné par une recette sert à attester l’exécution initiale. Un tiers peut utiliser les commandes ci-dessus ou une recette de l’orchestrateur qui désigne le paquet publié et ses mêmes octets. Les résultats scientifiques des lots ne sont pas recalculés.
