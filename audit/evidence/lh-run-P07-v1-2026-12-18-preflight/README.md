# Lost Humanity — P07 v1 — Contrôles indépendants

Ce dossier publie un précontrôle **PARTIAL**. Il est destiné à la reprise de audit/P07/v1/. Le chemin effectif est audit/evidence/lh-run-P07-v1-2026-12-18-preflight/. Les conclusions sont dans [decision_P07.md](decision_P07.md). Les autorisations d'instance et les essais humains restent ouverts.

## Rapport original

Le rapport attendu est LH_P07_incarnation-et-jouabilite_analysis_pass1_v1_2026-12-17.md ou l'export original identifiable attribué au Prompt 1. Les recherches sur les branches actuelles, l'historique des chemins Git, Notion, Drive et les pièces montées dans l'environnement ont retrouvé des références amont et des relais P07. Les octets de l'original restent à transférer. Le verrou consigne l'état NOT_LOCATED. Les deux chemins du rapport sont réservés au même original.

Après transfert, vérifier le titre et la provenance puis utiliser lh.py import-report si la première ligne utile suit la convention v2. Pour un autre format, conserver deux copies exactes et enregistrer le nom reçu, l'origine et le SHA-256. L'analyse de passe 1 fixe la campagne, les sorties à ajuster et les écarts à traiter dans un run distinct.

## Rejeu

1. Préparer deux répertoires à partir des entrées exactes. Utiliser worldfit à 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29 et le sous-arbre audit/evidence/lh-run-P05-J-integration-v1-2026-12-18/ à 45e3160ad9150a6cc13e38a496fcdda0c208414d. Les commandes ci-dessous supposent des chemins déjà extraits.
2. Utiliser Python 3.12.14, NumPy 2.3.5 et SciPy 1.17.0. Pour les contrôles de provenance, disposer d'un clone privé contenant les SHA du verrou. Les fixtures d'origine sont fictives. Les données empiriques historiques restent référencées par Git avec leurs métadonnées et licences existantes. Aucune microdonnée humaine brute n'est reprise.
3. Rejouer le script dans une destination neuve ou utiliser l'orchestrateur au commit 7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab. Les recettes initiale et finale correspondent à des commits locaux de gel et les octets du script sont conservés dans le paquet. Pour un rejeu par run depuis Git, épingler le commit publié et le sous-répertoire scripts, puis contrôler la nouvelle empreinte de recette.

    python -B scripts/verify_preflight.py "$WORLDFIT" "$P05J" "$SORTIE_NEUVE" --regression
    python -B scripts/lock_sources.py "$CLONE_PRIVE" "$DOSSIER_TRAVAIL"

Le second appel doit viser une copie de travail avec un sous-dossier results/. La synthèse des assertions, les traces brutes compressées, la non-régression et le contrôle initial sont conservés. Comparer les trois résultats déterministes checks.json, worldfit.json.gz et civil_p05j.json.gz. Le temps du journal unittest varie selon l'exécution.

Le reçu post-publication réside dans audit/orchestrator-receipts/P07-v1-2026-12-18-preflight/publication_receipt.json sur la branche dédiée, en dehors du manifeste du paquet. Le contrôle de publication compare l'intégralité des octets relus. [handoff.json](handoff.json) donne la portée pour P09.
