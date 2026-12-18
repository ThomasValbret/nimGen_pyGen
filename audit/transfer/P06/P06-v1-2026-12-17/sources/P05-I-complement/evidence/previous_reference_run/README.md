# P05-I v1 — lot éducation, recherche, savoir et innovation

Statut PARTIAL : référence expérimentale Python, aucune intégration runtime ou calibration empirique. Les deux copies de passe 1 sont exactes au texte fourni (export natif non attesté). Consulter gate_receipt.json, research_P05.md et composition_report.md.

Depuis une **copie neuve** de ce dossier, Python 3.11+ avec numpy 2.3.5, scipy 1.17.0 :

```sh
python -B scripts/build_scope.py
OPENBLAS_NUM_THREADS=1 python -B scripts/calibrate.py
python -B tests/run_reference.py
python -B scripts/discriminate.py
```

build_scope produit le registre structurel initial, puis la qualification éditoriale de cette livraison (function_registry et scope_items) est conservée telle quelle dans le manifeste. Pour le rejeu strict des fonctions, exécuter les trois dernières commandes et comparer les traces. Ne pas écraser le paquet de preuve scellé. Les archives G2/P04/P04x sont les sources autorisées originales, pas des ZIP de préparation. Le code historique est extrait dans un dossier temporaire, sans modification. Les paramètres des modèles sont des conventions synthétiques (pas des paramètres canoniques). Les modèles JSON ne constituent pas un contrat runtime G1R.

Le shell local ne résout pas github.com ; `lh.py` natif et Nim ne sont pas exécutés. L'import du rapport est une copie bytewise, pas un reçu d'import-report natif. La publication par connecteur doit être qualifiée séparément selon ce qui a réellement été transporté. Le paquet local comprend les preuves intégrales disponibles, y compris les résultats bruts. Ne pas considérer une publication partielle comme complète. Aucune fusion ou mise à jour de main.

## Publication indépendante

Commit 2d58d0b1540af62e84a890b9c5c291075ad7f096 sur audit/lh-run-P05-I-v1-2026-12-18-production-independent. Une livraison concurrente f6982f8288259e5889264eb74583c90cb3e38bb4 est apparue pendant les travaux. Même rapport transmis, deux périmètres et campagnes distincts, pas de fusion ni remplacement. Comparer les registres et preuves avant de désigner une référence commune. Rejeu 15/15 identique sur les trois scripts en copie neuve. La publication distante est partielle (21 fichiers dont 19 identiques à cette archive) ; le reste reste récupérable ici.
