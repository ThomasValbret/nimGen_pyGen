# P02 v2 — livraison et lecture

Cette version complète la compilation et la qualification candidate du périmètre recensé. Elle ne remplace ni P00/P01 ni les fichiers historiques P02 v1. Aucun UID source supprimé, aucune fusion déclarée, aucune sélection finale, aucun passage automatique à une implémentation.

## Fichiers
- `candidate_items.jsonl` et `item_contracts/{couche}.jsonl`: 3 632 candidats, types, statut, domaine, autorité, porteur, horizon, parents, effets, preuves, alternatives et tests. Jointure par uid. commun = interface transversale, pas une couche.
- `crosswalk.csv`: 4 239 lignes, conserve les identités P00 et P02 v1; `historical_schema_fields.json`: six champs exacts des 693 sources historiques.
- `M40_port_spec.json`, `mechanism_contracts_candidates.jsonl`, `specialized_mechanism_review.jsonl`, `layer_mechanism_matrix.csv`: contrats M, spécialisations et six couches. Les options de port ne sont pas héritées automatiquement.
- `dependency_edges.csv`, `scc_plan.json`, `structural_ablation.csv`: 12 587 arêtes typées (y compris documentation), composantes et DAG; 649 nœuds de fermeture déclarée; 3 632 suppressions structurelles. Les cycles temporels ne sont pas des boucles algébriques instantanées.
- `semantic_correspondences.jsonl`, `semantic_review_pairs.jsonl`, `semantic_review_groups.jsonl`, `variant_review_status.jsonl`: comparaison de sens, non équivalence démontrée. 1 576 variantes ont un ensemble de comparaison; 341 demeurent isolées au sens du filtre, non rejetées.
- `historical_producer_routes.jsonl`: 281 états et 118 vues avec alternatives de production/projection et expériences de résolution. 388 ont au moins une route en accord avec le catalogue des participations, 11 propositions supplémentaires. Ne pas injecter ces hypothèses comme écritures ni dans la fermeture stricte.
- `functional_hierarchy.json`: six couches, cinq niveaux de conception, interfaces de frontière et tests, trois parcours à comparer.
- `selection_diff.json`, `gaps.csv`, `coverage_report.md`, `gate_receipt.json`, `review_receipt.json`, manifestes et sources: états d'avancement et traçabilité. Les gaps de compilation restent l'historique exact des ouvertures; les routes et revues apportent des candidats, pas des preuves de résolution.

## Rejeu
Depuis la racine du dépôt (Node.js avec support ESM, pas de dépendance npm):
```sh
node audit/P02/v2/compile_v2.mjs /tmp/p02-v2
node audit/P02/v2/review_gaps.mjs /tmp/p02-v2
```
Le premier compilateur lit les fichiers historiques au-dessus de v2 et ses entrées v2. Le second lit les résultats v2 du dépôt; pour une réexécution bout en bout, comparer les fichiers de /tmp/p02-v2 avec les fichiers versionnés. Les deux fonctions de compilation ont été exécutées dans V8. Le moteur de jeu, les coefficients, les ablations causales et les expériences humaines ne l'ont pas été dans ce passage.

## Porte
PASS pour conservation des identités, compilation des candidats, 40 contrats M au niveau propositionnel, matrice des 6 couches et fermeture/condensations déclarées. G2 global PARTIAL: l'extraction en prose n'est pas prouvée exhaustive, 399 routes ont une liaison exacte à démontrer, 157 spécialisations ont des directions/ports propres à arrêter, équivalences sémantiques non prouvées et autorités d'instance ouvertes. Les expériences de résolution sont définies; P03 et P04 peuvent consommer le sous-périmètre indépendant. P05/P06/P07 consomment les contrats candidats, P09 les tests, P10 l'arbitrage. Aucune ratification implicite, aucun quota et aucun rejet pour absence de formule.
