# Lost Humanity — P05-X Guerre et paix, combat et urbanisme, armes et véhicules

Passe 2 du §8, v1, 18 décembre 2026. **Porte scientifique PARTIAL.** Le pilote Python couvre l’accès et la continuité d’un service civil, la disponibilité d’un parc fictif, le suivi d’un accord et la résolution symbolique d’un incident de jeu. Aucun changement de registre ou d’autorité G2/G1R n’est proposé.

## Fichiers de référence

- `analysis_pass1.md` et le rapport nommé du 18 décembre sont deux copies binaires du même export original. `import.json` consigne le titre, le producteur et l’empreinte.
- `source_manifest.json`, `input_lock.json` et `evidence/source_verification.json` verrouillent les entrées, la version de l’orchestrateur, les reçus consultés et l’archive de reconstruction P04x. Le manifeste historique sous `inputs/` conserve le statut de la session de recherche.
- `scope_items.csv`, `port_bindings.jsonl` et `evidence/dependency_details.jsonl` donnent les rôles documentaires, les contrats et la portée des correspondances. Les identités locales dans les fixtures sont des libellés synthétiques.
- `research_P05.md`, `composition_report.md`, `decision_register.jsonl` et `gate_receipt.json` donnent les constats et leur portée. `empirical_gaps.csv` décrit les données et tests qui manquent par sortie.
- `manifest.json` contrôle les fichiers du commit scellé. Le reçu de publication est ajouté séparément et pointe vers ce commit immuable.

## Rejeu

Python 3.11+ suffit au pilote. Depuis la racine du dossier, utiliser un nouveau répertoire de résultats. L’ajustement, les prédictions, les interventions et la comparaison de rejeu sont déterministes.

```sh
python3 -B -m unittest discover -v -s tests
p05x_replay_dir=$(mktemp -d)
python3 -B scripts/campaign.py "$p05x_replay_dir/results.json"
cmp results/results.json "$p05x_replay_dir/results.json"
```

La commande native `lh.py run` a été exécutée à partir de la révision révisée 7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab et de la déclaration locale du lot personnalisé dans `evidence/orchestrator_scope.patch`. Le bundle mince `evidence/recipe_source.bundle` préserve le commit du code demandé par la recette. Dans un clone isolé disposant du prérequis, `git bundle verify`, puis `git fetch /chemin/recipe_source.bundle refs/heads/evidence/p05x-v1-recipe` rendent ce commit accessible à l’orchestrateur. Depuis son dossier avec le patch appliqué, utiliser `lh.py run /chemin/recipes/orchestrator_run.json SHA256_APPROUVÉ NOUVEAU_DOSSIER`. L’exécution de cette livraison a été contrôlée avec l’empreinte consignée dans `evidence/execution_authorization.json`.

`scripts/verify_sources.py` reproduit le contrôle de transport avec un clone contenant le commit du transfert, ses parents historiques et les cinq pièces documentaires en sous-dossiers. Les données externes sont référencées dans leurs dépôts d’origine. Les expériences utilisent uniquement les fixtures de ce paquet.
