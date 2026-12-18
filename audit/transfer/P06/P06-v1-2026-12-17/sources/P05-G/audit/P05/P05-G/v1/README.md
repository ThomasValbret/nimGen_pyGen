# Lost Humanity — P05-G v1

Livraison PARTIAL. Rapport de passe 1, registres de périmètre, scripts, recettes, données synthétiques, modèles, traces, reçus et manifestes. Le rapport nommé est une copie de la version intégrale visible dans la conversation, pas un export source vérifié octet pour octet. Aucun delta sur G2. Voir `gate_receipt.json`, `research_P05.md` et `composition_report.md`.

## Reproduction locale

Dans une copie du lot et un checkout distinct du dépôt au SHA G2 `94fd654febe73f0c54c094fbd17e37aec80f8662` (ou extraction de son archive vérifiée), fournir le chemin absolu de cette copie dans `G2`. Utiliser Python 3.13, numpy 2.3.5 et scipy 1.17.0 pour le rejeu strict local. Les scripts lisent G2, ne le modifient pas. Refaire le lot dans une copie, pas sur l'archive de preuves.

```sh
python -B scripts/qualify.py "$G2"
PYTHONPATH="$G2" python -B tests/run_reference.py > /tmp/reference_raw.json
cmp /tmp/reference_raw.json evidence/reference_raw.json
OPENBLAS_NUM_THREADS=1 PYTHONPATH="$G2" python -B scripts/calibrate.py
python -B scripts/finalize.py
python -B scripts/verify_manifest.py
```

La dernière commande est à lancer sur le paquet d'origine avant de régénérer des fichiers, ou après rejeu strict sans changements. Le manifest exclut sa propre empreinte et le reçu externe de publication. Les références Git sont dans `source_manifest.json`. Les fichiers P04x et G2 historiques ne sont pas dupliqués dans le paquet. D3/R2 et autorités runtime non certifiés.
