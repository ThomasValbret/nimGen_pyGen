# Lost Humanity — P05-J — Intégration expérimentale v1

Le paquet logique `audit/P05/integration/v1/` est publié par l’orchestrateur sous `audit/evidence/lh-run-P05-J-integration-v1-verification-2026-12-19/`. Les chemins internes sont identiques. Le reçu post-publication réside dans `audit/orchestrator-receipts/P05-J-integration-v1-verification-2026-12-19/`, sur la même branche. Le reçu pointe le commit immuable du paquet et reste extérieur à son manifeste.

Les quatre circuits tournent sur un exécutable de référence avec des opérateurs P05 épinglés et des adaptateurs P05-J. Les valeurs d’exercice, les politiques et les clés d’instance sont déclarées dans `data/fixture_policy.json`, `data/adapter_contracts.json` et les scénarios. Consulter `composition_report.md` et `gate_receipt.json` pour la portée de la preuve.

## Rejeu

Avec Python 3.12 et les dépendances épinglées du parent (NumPy 2.3.5, SciPy 1.17.0), exécuter depuis ce dossier dans des destinations neuves.

```sh
python -B scripts/run.py /chemin/neuf/run1
python -B scripts/run.py /chemin/neuf/run2
nim c -r --nimcache:/chemin/neuf/cache --out:/chemin/neuf/native tests/native_vectors.nim data/fixture_policy.json > /chemin/neuf/nim.log
python -B scripts/compare_runs.py /chemin/neuf/run1 /chemin/neuf/run2 /chemin/neuf/nim.log
```

Le registre historique peut être régénéré depuis une **copie de travail** du paquet initial au commit `45e3160ad9150a6cc13e38a496fcdda0c208414d` par `python -B scripts/reconcile.py /chemin/clone/nimGen_pyGen`. Ce clone doit contenir les SHA de `data/input_refs.tsv`. Les treize opérateurs lus par l’exécutable sont fournis, avec les SHA des blobs parents et leur dictionnaire de provenance dans `input_manifest.json`. Les preuves historiques volumineuses et les données de tiers restent référencées par Git. Aucune microdonnée humaine brute n’est ajoutée.

Les recettes et journaux de l’orchestrateur figurent dans `evidence/`. Le commit local de gel mentionné par une recette sert à attester l’exécution initiale. Un tiers peut utiliser les commandes ci-dessus ou une recette de l’orchestrateur qui désigne le paquet publié et ses mêmes octets. Les résultats scientifiques des lots ne sont pas recalculés.


## Contrôles de la vérification complémentaire

```sh
sha256sum -c SHA256SUMS
python -B scripts/recompute_port_graph.py evidence/raw > graphe.json
python -B tests/check_resolution_boundary.py > reprise.json
cmp graphe.json evidence/verification_2026-12-19/linked_port_graph.json
cmp reprise.json evidence/verification_2026-12-19/resolution_boundary_raw.json
```

Le script `scripts/verify_c_acquisition.py DOSSIER_PRIVE` lit les trois pièces de la note Notion P05-C et émet uniquement métadonnées et agrégats. Comparer sa sortie à `evidence/verification_2026-12-19/p05c_openesm_qualification.json`. Le dossier privé doit contenir la notice Zenodo et les deux fichiers dont elle donne les empreintes. L’acquisition est attribuée à Tammilehto et al. et à l’harmonisation openESM. DOI de l’article `10.1080/02699931.2022.2081534`, DOI des données `10.5281/zenodo.22953122`. Les microdonnées ne font pas partie du paquet. [Note P05-C](https://app.notion.com/p/43870f92670b81e38485f69e14c191ff)

Les recettes du rejeu Python/Nim, les sorties brutes du banc et du complément, la vérification des entrées et la régénération des registres figurent dans `evidence/`. Après régénération des fichiers historiques dans des copies de travail, `scripts/apply_verification_overlay.py PAQUET_DE_TRAVAIL REGISTRE_REGENERE` applique les ajouts de provenance et de qualification au paquet de travail doté des preuves de vérification. La décision de porte est dans `gate_receipt.json`.

Pour les relais, ouvrir `handoff.json` puis le fichier du chantier concerné sous `handoffs/`. Les relais décrivent les entrées, les tests qui les étayent et les identifiants des blocages dans `open_ports.jsonl`.
