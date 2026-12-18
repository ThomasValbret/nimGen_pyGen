# Lost Humanity — P05-F v1 — production à partir de l’export (19)

**Statut scientifique PARTIAL.** Dossier cumulatif pour la simulation et le jeu. Le rapport fourni pour cette exécution figure sous `analysis_pass1.md` et sous son nom canonique, tous deux de 41 539 octets. L’import de l’orchestrateur a repris la date du titre, le 18 décembre 2026. Provenance et empreinte dans `import.json`.

Le [parent de production](https://github.com/ThomasValbret/nimGen_pyGen/tree/8ad791e28dfc2532237c088ec631b90ae9491958/audit/P05/P05-F/v1) et le [complément additif](https://github.com/ThomasValbret/nimGen_pyGen/tree/895f06f796bcb71010336f71b046364016ff9d23/audit/P05/P05-F/v1/completion_2026-12-18) gardent leur provenance propre. Le rapport antérieur homonyme (34 214 octets) et ses métadonnées sont consultables sous `history/production_8ad791e2/`. Rattacher la carte des citations historiques à cette seule version. Les registres hérités, preuves brutes, modèles et données redistribuables restent présents.

## Consultation

- `research_P05.md`, `composition_report.md` et `gate_receipt.json` donnent les qualifications par preuve. Le verrou et les empreintes des sources sont dans `input_lock.json` et `source_manifest.json`.
- `evidence/export19/composition_results.json` contient douze variantes, la comparaison avec l’autorisation mise en cache et la trace réservation → expédition → livraison. Les 20 tests hérités ont été exécutés dans chaque run. Les résultats des fits historiques restent dans `evidence/` et `models/`.
- La destination est `audit/evidence/lh-run-P05-F-v1-2026-12-18-export19`. Le reçu extérieur figure sous `audit/evidence/lh-run-P05-F-v1-2026-12-18-export19-publication/publication_receipt.json` sur la branche de livraison. Le reçu désigne le commit dont l’orchestrateur a relu le manifeste.

## Rejeu du témoin exact

Dans un clone privé, récupérer les révisions du verrou. Le bundle Git contient le commit de la campagne et son protocole, avec pour parent la livraison complémentaire déjà publiée. Utiliser un répertoire neuf et Python avec assertions actives. Les deux bibliothèques de référence du témoin utilisent la bibliothèque standard.

```bash
git bundle verify "$dossier/evidence/export19/experiment-source.bundle"
git fetch "$dossier/evidence/export19/experiment-source.bundle" refs/heads/local/p05f-attachment19-experiment
git worktree add --detach "$orchestration" ba70ba3ffc697fbdaaebcec69f54d598b99a8665
python -B "$orchestration/audit/orchestrator/lh.py" run \
  "$dossier/recipes/rights_composition_run.json" \
  6d5057dd56e2c9cdac930ed294cf662671f31c41bdecbd355fcc1b6a1c644f01 "$run_neuf"
cmp "$run_neuf/run.log" "$dossier/evidence/export19/composition_run_1.log"
```

Effectuer le fetch et créer le worktree dans le même dépôt local afin que l’orchestrateur voie les objets du bundle. Les résumés historiques distinguent les capacités du précédent environnement des exécutions Codex Cloud de cette livraison.
