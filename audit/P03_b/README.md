# P03-b2 — livraison de reprise indépendante
Parent G2 v2 94fd654febe73f0c54c094fbd17e37aec80f8662. Ne pas lire anciens P03/P04–P11. Tous résultats nouveaux dans audit/P03_b, statuts R/A.
- research_P03_b.md ; scheduler_candidates_b.md ; numeric_rng_protocol_b.json ; decision_P03_b.md.
- contracts/ six interfaces P04/P05/P08 ; g2_bindings_b.json ; g2_coverage_b.jsonl ; g1_coverage_b.json.
- tests/test_vectors_b.json ; results/benchmark_P03_b.csv ; results/scaling_b.csv ; results/rng_benchmark_b.csv ; results/campaign_receipt_b.json et données brutes.
- preregistration_b2.json, preregistration_python_b2.json, historical/ et historical_needs_stdout.txt.

Rejeu depuis la racine du dépôt :
```sh
python -m pip install numpy==2.3.5
python -B audit/P03_b/historical/besoins.py
python -B audit/P03_b/src/python_supplement_b2.py --root . > replay_python_b2.json
node audit/P03_b/src/supplement_b2.mjs > replay_v8_b2.json
node audit/P03_b/src/algorithms_b2.mjs > replay_algorithms_b2.json
node audit/P03_b/src/check_contracts_b2.mjs
```
Les mesures de temps/RSS changent selon environnement. Comparer champs déterministes séparément. Le rapport b1 n'est pas l'archive originale ; celle-ci est manquante. Gate PARTIAL.
