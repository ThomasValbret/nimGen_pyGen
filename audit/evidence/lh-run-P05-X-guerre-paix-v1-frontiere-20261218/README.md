# Lost Humanity — P05-X Guerre et paix, combat et urbanisme, armes et véhicules

Complément de la passe 2 v1 du 18 décembre 2026. Le dossier principal, au commit `8b355179308cb377c6a84deca7d904675cacd10a`, conserve `analysis_pass1.md`, le rapport nommé, les registres et la campagne intégrale. Le reçu original est disponible au commit additif `11c1a749e99fff9d421afdd6407a245647ec676f`. Ce complément corrige le statut documentaire de P04x et qualifie une lecture de la trace de transport civil P05-H. [Dossier principal](https://github.com/ThomasValbret/nimGen_pyGen/tree/8b355179308cb377c6a84deca7d904675cacd10a/audit/evidence/lh-run-P05-X-guerre-paix-v1-pass2-20261218)

## Reproduction

Utiliser Python 3.11+ dans un clone de travail du dépôt privé sur `7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab`. Désigner par `DOSSIER` le chemin absolu de ce paquet et par `NOUVEAU_DOSSIER` une destination libre. Depuis la racine du clone, effectuer les contrôles suivants.

```sh
git apply "$DOSSIER/evidence/orchestrator_scope.patch"
git bundle verify "$DOSSIER/evidence/recipe_source.bundle"
git fetch "$DOSSIER/evidence/recipe_source.bundle" refs/heads/evidence/p05x-v1-boundary
python3 -B audit/orchestrator/lh.py run "$DOSSIER/recipes/orchestrator_run.json" 058accd05f8b479c5755780248dca5a732d6b9c0396704c6c7f562eee6407870 "$NOUVEAU_DOSSIER"
cmp "$DOSSIER/results/boundary_trace.json" "$NOUVEAU_DOSSIER/boundary_trace.json"
```

Le verrou énumère les fichiers extraits par l’orchestrateur. Le script lit quatre fichiers provenant de deux commits scellés. Leurs chemins et SHA-256 figurent dans `source_manifest.json`. Les deux traces de rejeu sont conservées sous `results/`. Le registre de décisions contient la qualification locale de la projection et `g2_delta.jsonl` est vide. Le reçu de publication est conservé dans le répertoire latéral indiqué au handoff.
