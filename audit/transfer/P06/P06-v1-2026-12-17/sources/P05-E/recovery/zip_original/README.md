# Lost Humanity P05-E v1 — archive de reprise

STATUT PARTIAL. Rapport passe 1 exact et séparé, essais synthétiques, contrats d'interface et décisions logiquement nécessaires. Pas de calibration humaine ni de moteur de production certifié. Consulter `research_P05.md` et `gate_receipt.json` en premier.

Reproduction locale (Python 3.13, NumPy 2.3.5, SciPy 1.17.0; source historique immuable) :

```sh
python -m pip install -r requirements.txt
python src/qualify.py inputs/G2_v2_nimGen_pyGen_94fd654.zip
python src/campaign.py
python tests/test_boundary_delta.py
python src/finalize.py
```

Les scripts régénèrent les sorties de fixture: conserver une copie du dossier de preuves avant de rejouer. `src/reference_initial.py` sert à rejouer la première campagne; `src/reference.py` est le correctif ciblé. Ne jamais substituer la première fixture corrigée aux résultats bruts originaux. Les données synthétiques ne sont pas des données humaines, leurs coefficients ne sont pas des paramètres du jeu. `inputs/` contient les fichiers historiques copiés du snapshot et les extractions. Les fichiers distants immuables sont référencés avec leur SHA Git; leur copie intégrale n'est pas nécessaire lorsqu'ils sont récupérables via le dépôt autorisé. Les reçus P04x ne remplacent pas ses ZIP bruts absents. Aucune modification de main ou d'un registre amont.
