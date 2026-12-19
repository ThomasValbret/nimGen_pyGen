# Lost Humanity — P08 v2 — Mémoire et performances

Dossier logique audit/P08/v2. Destination de l’orchestrateur audit/evidence/lh-run-P08-v2-2026-12-19. Le reçu de publication est associé à ce commit dans audit/orchestrator-receipts/P08-v2-2026-12-19.

## Lire les preuves

- analysis_pass1.md et le fichier nommé préservent les octets fournis et déjà publiés dans P08 v1. Le reçu v1, son protocole, son manifeste et ses décisions figurent sous evidence/v1.
- input_lock.json épingle les contrats et sources utilisés. P05-J et P07 incluent les compléments du 19 décembre. Le banc P06 réutilise les opérateurs de composition et le checkpoint F/H de la livraison v2 du 19 décembre. Aucun lot supplémentaire n’est requis pour ces essais.
- Le premier lancement et son contrôle garde contradictoire sont conservés sous evidence/pilot. Le second compare au bras au même tick. Le troisième réexécute la campagne avec la correction du résumé de l’enquête et le handoff P06 v2. campaign_revisions.md documente l’écart d’oracle et l’alignement du comparateur natif. L’état et les traces du moteur amont restent épinglés.
- benchmark_P08.csv combine les mesures du stockage P05-J, des appels P07, du noyau natif et des trajectoires P03. Les données brutes par répétition, distributions, paramètres, architectures et journaux sont conservés sous evidence/raw et logs. Les marches d’année P03 utilisent le modèle réduit original.
- P09 reçoit les contrats, statuts et témoins par handoffs/P09.json. La note pour Notion est fournie sous notion_update.md.

## Rejouer

Dans un clone privé isolé, récupérer le commit ba70ba3ffc697fbdaaebcec69f54d598b99a8665 de l’orchestrateur. Importer le bundle local du harnais avec `git fetch /chemin/evidence/harness.bundle refs/heads/p08-v2-harness-final`. Utiliser Python, les versions BASE et un compilateur Nim selon evidence/raw/environment.json. Comparer les octets de la recette avant le lancement.

```sh
sha256sum /chemin/evidence/recipe-attempt-03.json
python -B audit/orchestrator/lh.py run /chemin/evidence/recipe-attempt-03.json 352db74050a46918fb90b22c9381739ef13b9877475be44f7debc7b464bae90b /chemin/nouveau-run
python -B /chemin/scripts/summarize.py /chemin/nouveau-run/work/evidence /chemin/nouvelle-synthese
```

Le banc rejoue le suffixe et vérifie aussi le journal séparément. Les benchmarks d’I/O utilisent un cache système chaud. Un succès sur SIGKILL local ne couvre ni l’OS ni la coupure électrique. La porte scientifique reste PARTIAL.
