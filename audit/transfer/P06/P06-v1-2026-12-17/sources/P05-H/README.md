# Lost Humanity — P05-H v1

Production §8 pour **environnement, géographie, énergie, transport et infrastructures**. Le rapport de passe 1, reproduit à l’identique, se lit dans `analysis_pass1.md`. `research_P05.md` donne les résultats par sortie et `composition_report.md` détaille les témoins d’intervention. La porte scientifique est **PARTIAL**.

## Dossier

- `scope.json`, `scope_items.csv`, `function_registry.jsonl` et `port_bindings.jsonl` relient les candidats à G2 v2 et indiquent les ouvertures.
- `analysis_pass1_provenance.json`, `source_manifest.json` et `input_lock.json` fixent les entrées, la provenance, les empreintes des copies et les vérifications des archives exactes.
- `results/`, `recipes/`, `scripts/`, `models/`, `fixtures/`, `tests/` et `data/` remettent les modèles, cibles, mesures, traces et entrées d’exécution.
- `decision_register.jsonl`, `keep_or_delta.csv`, `g2_delta.jsonl`, `empirical_gaps.csv` et `dependencies_and_handoffs.json` consignent les choix et les frontières. Le delta G2 est vide.
- `evidence/orchestrator/` contient les empreintes, journaux et reçus par recette, y compris le premier échec et le rejeu final.
- `manifest.json`, `gate_receipt.json`, `handoff.json` et `notion_update.md` donnent l’état de qualification et de transfert. Le reçu de publication est un fichier frère de l’enveloppe scellée, pointé dans `handoff.json`.

## Rejouer les références

Avec Python 3.12, NumPy 2.3.5 et SciPy 1.17.0, depuis ce dossier, utiliser un répertoire de résultats neuf. Nim 2.2.6 permet de rejouer le témoin entier indépendant.

```sh
python -B scripts/run_campaign.py --out replay_p05h
nim c -r --nimcache:./nimcache_p05h --out:./witness_p05h scripts/numeric_witness.nim
```

Pour rejouer les commandes orchestrées, partir d’un clone neuf du dépôt, disposer du commit de l’orchestrateur de contrôle `7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab`, puis importer les commits d’exécution contenus dans `evidence/orchestrator/campaign_commits.bundle`.

```sh
git fetch /chemin/vers/P05-H/evidence/orchestrator/campaign_commits.bundle refs/heads/p05h-execution
cd audit/orchestrator
python -B lh.py run /chemin/vers/P05-H/recipes/campaign_v3.json "$(cat /chemin/vers/P05-H/recipes/campaign_v3.sha256)" /chemin/vers/rejeu-neuf
```

Les recettes `nim.json` et `baseline.json` utilisent le même mécanisme. La recette `campaign.json` est historique et reproduit le premier échec de calendrier. Les archives P04/P04x et les références D/E/F restent accessibles à leurs commits épinglés. L’archive E complète et trois enveloppes de transfert exactes ne sont pas présentes dans cette livraison. Les annexes reçues, les sources et les contrôles réellement utilisés sont disponibles dans `source_manifest.json`.
