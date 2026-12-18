# Lost Humanity — P08 v1 — Mémoire et performances

Dépôt logique audit/P08/v1. Destination effective de l’orchestrateur audit/evidence/lh-run-P08-v1-2026-12-18. Le manifeste désigne les fichiers livrés. Le reçu de publication est un sidecar, ce qui lui permet de référencer le commit exact de ce paquet.

- Le rapport nommé et analysis_pass1.md ont les octets du fichier Texte collé.txt fourni dans le fil. Le reçu import.json conserve le titre réel du 18 décembre, le nom reçu et son empreinte brute.
- Le contrat de persistance, la spécification de migration, le modèle et la décision bornent la mise en œuvre. Le benchmark canonique correspond au run-02. Le run-01 conserve le contrôle de mise au point avec un suffixe initialement vide. Le run-03 répète le run-02 après l’import du rapport, avec résultats déterministes rapprochés et métriques de temps conservées séparément.
- Les décisions de simulation et les témoins côté joueur proviennent des mêmes profils de référence. Les tests de programme sont synthétiques. Le rapprochement des mesures ne calibre aucune fonction métier et ne certifie pas l’expérience d’un joueur humain.

## Relire ou reproduire

Dans une copie isolée disposant de Git authentifié et de l’orchestrateur ba70ba3ffc697fbdaaebcec69f54d598b99a8665, importer le bundle avec `git fetch /chemin/evidence/harness.bundle refs/heads/p08-harness-sealed`. Vérifier que le commit de la recette se résout. Utiliser Python 3.12.14 et les dépendances épinglées BASE numpy 2.3.5 et scipy 1.17.0, et rendre Nim 2.2.6 ainsi que les compilateurs disponibles. Depuis la copie de l’orchestrateur, vérifier les octets de la recette puis lancer explicitement dans un espace neuf.

```sh
sha256sum /chemin/evidence/recipe-v2.json
python -B audit/orchestrator/lh.py run /chemin/evidence/recipe-v2.json bee922eff1edc04fe13f8d41b39c78c823c4ba378ebe9eebca1c649c366a6bce /chemin/vers/nouveau-run
```

Le sous-répertoire storage_and_concurrency_tests décrit les oracles. Les fichiers d’entrée sont épinglés par le verrou du lot et les verrous de chaque run. Les snapshots et la petite base de procédure dans evidence/data sont des données de fixture. Les preuves de périmètre et les limites sont dans gate_receipt.json et handoff.json.
