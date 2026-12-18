# Lost Humanity P05-F v1 — production partielle (2026-12-18)

Portée : économie, production, marchés, monnaie, dette, droits de propriété. Lire `research_P05.md`, `composition_report.md`, `gate_receipt.json`, `handoff.json`, `manifest.json`. `analysis_pass1.md` est le texte intégral de la réponse native remise par Quentin (54 offsets de citation concordants) ; pas de contrôle binaire de l'export téléchargé. Conserver `analysis_pass1.citation_sources.json` séparément. Statut historique INPUTS_UNVERIFIED inchangé.

## Reproduction locale
Python 3, NumPy et SciPy versions dans `evidence/run_receipt.json`. Depuis ce répertoire :
```
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest discover -s tests -v
python -B scripts/calibrate.py /chemin/vers/G2_ROOT
python -B scripts/credit_calibrate.py
python -B scripts/witnesses.py
python -B scripts/journal_witness.py
python -B scripts/scope.py /chemin/vers/G2_ROOT /chemin/P04X_RECONSTRUCTION /chemin/P05_D /chemin/P05_E
(cd /chemin/vers/G2_ROOT && python -B -m pytest -q -p no:cacheprovider)
```
Le socle G2 doit être au commit 94fd654f… ou archive exacte ; les fichiers BASE utilisés ont les mêmes blobs que 9307df90… . Le dossier P04x est celui de la reconstruction (SHA archive dans source_manifest), non l'original. Aucun téléchargement de corpus confidentiel n'est requis pour les tests locaux. Les données d'observation redistribuables sont dans `data/` ; les autres corpus sont des références à vérifier.

Le lancement et les preuves sont locaux, pas une exécution orchestrateur : DNS Git indisponible dans le shell, pas de Nim. Le connecteur GitHub authentifié sert de repli pour dépôt isolé. Le reçu réel est `publication_receipt.json` ; le manifeste couvre les fichiers de livraison, pas le reçu postérieur ni lui-même. Ne pas modifier main, ne pas fusionner, ne pas écraser. Aucun PASS global.
