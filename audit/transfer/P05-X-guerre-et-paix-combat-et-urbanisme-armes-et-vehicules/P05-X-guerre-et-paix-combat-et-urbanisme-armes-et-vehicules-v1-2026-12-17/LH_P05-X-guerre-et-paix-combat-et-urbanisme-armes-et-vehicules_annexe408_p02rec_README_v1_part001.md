# Lost Humanity — P02 : complément historique local, 15 décembre 2026

Le registre candidat complet pour le périmètre P00 recensé, les matrices et le graphe sont publiés sur la branche `audit/p02-2026-12-15` de `ThomasValbret/nimGen_pyGen`. Snapshot de la livraison principale : `13748a1a4a0d5ee27cbe6e4ea07806994819115b`. Ce complément local contient les données originales Notion de P00, les 693 fiches historiques détaillées, les 197 déclarations, les 158 fiches arbitrées et les contrats de compilation (967 candidats historiques). Il ne remplace pas le registre GitHub de 2936 candidats, qui contient les 1945 occurrences complémentaires et les autres éléments. Les deux utilisent les mêmes UID candidats, calculés par FNV-1a 64 bits sur l'identité source UTF-8 et vérifiés sans collision dans leurs périmètres respectifs. Aucun UID d'instance moteur n'est modifié.

## Reproduction du complément local (Python standard)

```bash
python compile_historical.py --sources sources --out historical_recompiled
```

Les huit empreintes originales et cinq empreintes de blobs Git sont vérifiées avant compilation. Les deux parties Notion reconstituent à l'identique les 158 fiches individuelles du blob historique. Les 5153 participations M sont conservées sans les convertir en causalité. Le reçu distingue références, projection et dépendances de transition.

## Registre enrichi avec les données originales du catalogue

```bash
git clone --branch audit/p02-2026-12-15 --single-branch https://github.com/ThomasValbret/nimGen_pyGen.git
node nimGen_pyGen/audit/P02/compile_P02.mjs nimGen_pyGen /tmp/p02-recompiled
python enrich_candidate_registry.py --repo nimGen_pyGen --out p02_enriched
```

Le dernier script joint exactement les UID et les identités source; aucune fusion par nom. Il complète les domaines historiques, les fiches et les contrats d'origine, tout en préservant les statuts candidats et toutes les occurrences du registre distant. La jointure a été testée sur une fixture locale de même structure, pas sur le fichier distant complet (DNS GitHub inaccessible dans l'environnement Python). Le registre GitHub reste la référence pour les comptes complets. G2 PARTIAL, aucune sélection finale, aucun D nouveau. Les fichiers sources sont inchangés.
