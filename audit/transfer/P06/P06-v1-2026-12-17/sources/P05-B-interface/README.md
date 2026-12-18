# Lost Humanity — P05-B v1 — Actualisation du 18 décembre 2026

Le [dossier historique intégral](https://github.com/ThomasValbret/nimGen_pyGen/tree/dce7aadc10dc89043c592c9ca29936463a0a53eb/audit/P05/P05-B/v1) contient le périmètre, les registres, les recettes, les données autorisées, les témoins bruts et les deux copies exactes du rapport. [ZIP de transport vérifié](https://github.com/ThomasValbret/nimGen_pyGen/blob/dce7aadc10dc89043c592c9ca29936463a0a53eb/audit/P05/P05-B/transport-v1/Lost_Humanity_P05-B_v1_2026-12-17.zip) · [Reçu du dossier historique](https://github.com/ThomasValbret/nimGen_pyGen/blob/7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab/audit/orchestrator-receipts/p05-b-v1.json)

Ce complément isole l'expérience empirique disponible et les contrôles d'interface des sources récupérées depuis v1. La [note de recherche](research_P05.md) donne les résultats par forme et le [rapport de composition](composition_report.md) les garanties et limites des contrôles. La porte scientifique reste PARTIAL. La [note Notion](notion_update.md) est prête à être reprise.

## Rejeu

Cloner le dépôt privé dans un répertoire neuf et ouvrir l'orchestrateur au commit `7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab`. Extraire le complément depuis son propre commit vers une autre destination. Le bundle minimal des deux versions de la recette contient uniquement le script et la préinscription. Il s'appuie sur le commit du lanceur déjà dans le clone. Les données publiques sont lues au commit d'origine. Le contrôle des droits et les trois empreintes de recettes sont documentés dans `approval_receipt.json`.

```bash
git fetch /chemin/complement/recipes/fit-source-reviewed.bundle HEAD
git fetch https://github.com/drbenvincent/skrynka-vincent.git b20c581febce5631b6d67edc4caa99c5a5442e83
python -B audit/orchestrator/lh.py run /chemin/complement/recipes/run_discount.json \
  42152af38e6af9f8eb64bb27c5eb5a99b29f988076c6976b07f38dd2463af785 /chemin/neuf/empirique
python -B /chemin/complement/scripts/check_upstream.py . /chemin/neuf/interfaces
python -B audit/orchestrator/lh.py verify-publication /chemin/recu/publication_receipt.json
```

Versions du run empirique. Python 3.12.14, NumPy 2.3.5 et SciPy 1.17.0. Les agrégats, grilles et modèles peuvent être comparés aux SHA-256 de `tests/replay.json`. Le reçu extérieur de publication est au chemin inscrit dans `handoff.json`.
