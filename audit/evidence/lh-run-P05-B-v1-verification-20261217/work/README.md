# Lost Humanity — P05-B v1

Statut PARTIAL. Lot cognitif uniquement, rapport original intact, preuves locales exécutées et reproductibles. Ne pas importer les paramètres synthétiques dans le jeu. Les résultats sont dans `research_P05.md`, `composition_report.md`, `gate_receipt.json` et `handoff.json`.

## Reproduction dans un dossier neuf
Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0 (voir reçu). Décompresser l'archive G2 fournie dans `inputs/` dans une destination distincte. Vérifier son SHA-256 contre `source_manifest.json`. Depuis la racine du paquet, exécuter (remplacer les chemins par les chemins réels) :

```sh
export G2=/chemin/nimGen_pyGen-94fd654febe73f0c54c094fbd17e37aec80f8662
export OUT=/chemin/neuf/p05b-replay
mkdir -p "$OUT"/{evidence,fixtures,models}
python -B scripts/scope.py "$G2" "$OUT"
OPENBLAS_NUM_THREADS=1 python -B scripts/campaign.py "$G2" "$OUT"
# Delta lit scripts/campaign.py dans OUT ; copier le script exact avant ce test.
mkdir -p "$OUT/scripts"
cp scripts/campaign.py "$OUT/scripts/"
python -B tests/test_delta.py "$G2" "$OUT"
```

Les recettes sont les fichiers de préinscription et le script `campaign.py` (générateurs, partitions, objectifs, bornes). Les modèles JSON et les données de fixture contiennent les résultats réels, pas des données humaines. Le script `finalize.py` compile les métadonnées à partir de la campagne et du scope ; il ne refait pas de calibration. Les 21 tests ciblés corrigent les limites du pilote, conservé dans `evidence/pilot_v1/`. Le manifeste de livraison peut être vérifié avec `python -B scripts/verify_manifest.py .`.

## Publication
Le shell local n'a pas d'accès Git HTTPS (DNS bloqué). Le connecteur GitHub a un canal texte séparé. Le reçu distant et les limites sont documentés dans `publication_receipt.json`. Ne jamais écraser une branche ou modifier main. Dans un shell authentifié, `scripts/publish_existing.py` fournit la publication contrôlée du paquet exact sur branche d'audit uniquement ; inspecter son `--help`, et utiliser un checkout propre. Le script n'a pas été exécuté ici et ne remplace pas l'orchestrateur quand celui-ci est utilisable ; aucune approbation inventée. Les ZIP de sources restent privés et ne doivent pas être envoyés à des tiers.
