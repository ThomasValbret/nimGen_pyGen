# Lost Humanity — P05-A v1 (PARTIAL)

Périmètre : physiologie, métabolisme, besoins, organes, expositions reçues et effets de soin. Rapport initial intact dans `analysis_pass1.md`. Les conclusions de la passe 2 sont dans `research_P05.md` et `composition_report.md`. Le registre est un overlay, pas une modification des 158 fiches historiques ni une sélection finale G2.

## Reproduction

Utiliser le snapshot privé G2 v2 au commit `94fd654febe73f0c54c094fbd17e37aec80f8662` (ou le parent G1R `6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa`, qui préserve les fichiers baseline) ; les références P04/P04x sont épinglées séparément dans `source_manifest.json`. Depuis la racine de ce dossier de livraison :

```sh
python -m pip install -r requirements.txt
BASE=/chemin/vers/nimGen_pyGen
python -B src/scope.py "$BASE"
python -B src/campaign.py "$BASE"
python -B tests/test_composition.py "$BASE"
python -B src/finalize.py "$BASE"
python -B src/verify_manifest.py --input manifest.json
```

La vérification du manifeste porte sur l'édition livrée. Une reproduction dans un environnement différent peut modifier les résultats numériques ou les reçus de solveur et doit générer un nouveau manifeste ; ne pas écraser une preuve historique. `src/verify_manifest.py` signale tout écart, et non une équivalence statistique. Les traces synthétiques brutes sont dans `results/`. Les données FAO et six modèles BMR sont référencés au commit G2, pas redistribués comme un nouveau dataset. Aucun fichier patient ni donnée MIMIC/NHANES n'a été acquis. La campagne ne valide aucun traitement ou seuil biologique.

Pour le successeur : `scope.json`, `scope_items.csv`, `function_registry.jsonl`, `parameter_registry.jsonl`, `port_bindings.jsonl`, `decision_register.jsonl`, `dependencies_and_handoffs.json`, `gate_receipt.json`, `source_manifest.json` et `manifest.json`. L'absence de delta G2 est intentionnelle (`g2_delta.jsonl` vide).
