# Lost Humanity — P05-X — Passions, criminalités, tabous et châtiments

Passe 2 du §8, v1, 18 décembre 2026. Lot documentaire demandé `audit/P05/P05-X-passions-criminalite-tabous-et-chatiments/v1/`. Livraison par l’orchestrateur sous `audit/evidence/lh-run-P05-X-passions-criminalite-tabous-et-chatiments-v1-2026-12-18/`. La version de passe 1, plus récente que le nom initialement indiqué, a pour titre et nom canonique les variantes au pluriel du 18 décembre. Les deux fichiers du rapport sont des copies exactes de l’export natif. `evidence/report_import.json` consigne le refus du titre par le catalogue de l’orchestrateur et la conservation des octets.

## Lire les preuves

- `research_P05.md` porte l’analyse de production et le statut des interprétations.
- `scope_items.csv`, `port_bindings.jsonl`, `dependencies_scoped.csv` et les projections temporelles citent les UID et ports amont, avec l’autorité d’instance ouverte. `source_manifest.json` et `input_lock.json` verrouillent les entrées.
- `decision_register.jsonl` contient les KEEP et ratifications logiques locales. Les propositions de `g2_delta.jsonl` sont des corrections de métadonnées à examiner en réconciliation.
- `composition_report.md` et `tests/experiment_status.csv` donnent la portée de chaque témoin et les expériences ouvertes. `results/` contient les comparaisons, traces, cibles héritées et journaux bruts.
- `manifest.json` décrit le paquet scellé. Le reçu postérieur à la publication est dans `audit/orchestrator-receipts/P05-X-passions-criminalite-tabous-et-chatiments/v1/publication_receipt.json` sur la branche de livraison. Son commit désigne le paquet immuable.

## Rejouer

Dans un clone authentifié du dépôt, disposer de Python 3.12.14 avec NumPy 2.3.5 et SciPy 1.17.0, et du commit orchestrateur `ba70ba3ffc697fbdaaebcec69f54d598b99a8665`. Depuis ce checkout, avec `DOSSIER_P05` pointant sur une copie de la livraison, utiliser une destination de run neuve. Le bundle contient les seuls commits du banc au-dessus de l’orchestrateur. L’empreinte est celle de la recette relue et exécutée dans le mandat de passe 2.

```bash
git bundle verify "$DOSSIER_P05/recipes/release-commits.bundle"
git fetch "$DOSSIER_P05/recipes/release-commits.bundle" refs/heads/p05-x-passions-v1-release
python -B audit/orchestrator/lh.py run "$DOSSIER_P05/recipes/run.json" \
  df8db3e1f9dc32375a79c78d5e6f33f01c768cfe99da9851ddf40e291ba63438 "$NOUVEAU_RUN_P05"
```

Comparer `calibration.json`, `composition.json` et `path_control.json` octet pour octet. Les chemins locaux et durées des journaux dépendent du runtime. Pour régénérer la projection documentaire à partir des Git épinglés, exécuter `python -B "$DOSSIER_P05/scripts/source_audit.py" "$NOUVEL_INVENTAIRE_P05"` depuis la racine du clone. Pour la relecture de publication, utiliser `lh.py verify-publication` avec le reçu externe.

Le premier lancement a échoué sur la syntaxe CLI de découverte unittest après les calculs, avant la régression worldfit. Le correctif et le contrôle de permutation des témoignages ont chacun leur commit, et les preuves intermédiaires sont conservées dans `evidence/`.

## Portée

Les coefficients ne valent que pour les profils fictifs indiqués. Les contrôles de justice et de normes portent sur une fixture abstraite, les cibles PATH restent des observations agrégées à horizon d’enquête et les tests worldfit portent sur sa version Python historique. Les autorités d’instance, la validité empirique hors PATH, R2 en production, D3 natif et la jouabilité humaine sont des portes ouvertes.
