# Lost Humanity — P11 — Registre canonique G5 v1

L’entrée de construction est le catalogue versionné. Chaque ligne conserve l’UID de G2, le statut hérité, la disposition opérable pour cette version, la portée des décisions et l’état de qualification. Une fiche différée reste référencée et exploitable pour préparer son test propriétaire. Les registres spécialisés contiennent aussi les entrées différées. Le champ `selection` ou `g5_disposition` commande leur usage.

- `source_crosswalk.csv` conserve les 4 239 occurrences de G2 et les cinq références à résolution ouverte. Il indexe aussi les variantes de fonction et les entrées de paramètres, recettes et profils admissibles. Les clés des enregistrements supplémentaires identifient le registre de preuve, avec les éventuels UID G2 dans `related_g2_uids`.
- `selection_diff.csv` trace les dispositions ajoutées. `deltas.jsonl` contient les cinq raccords documentaires et deux surcouches META. Les deux surcouches restent explicitement ouvertes pour la sérialisation ou l’autorité d’instance. Les fichiers `aliases.jsonl` et `rejections.jsonl` sont des registres vides valides. Les 2 410 comparaisons restent consultables dans `alias_candidates.jsonl`.
- `dependency_analysis.json` donne les graphes recalculés, leurs SCC et la fermeture candidate. La fermeture d’instance a ses ports et blocages dans `ports.jsonl` et `blocked_items.csv`. Les dénominations « writes » des parents restent des propositions jusqu’au commit d’une autorité d’instance.
- `implementation_dag.json`, `implementation_plan.md` et `implementation/P11-ENGINE-00.md` décrivent le chantier aval. Les tâches portent leurs UID et leurs conditions d’acceptation.
- `analysis_pass1.md` et sa copie au nom canonique sont les octets transcrits de la réponse originale visible, avec provenance et SHA-256. `analysis_pass1.provenance.json` consigne la limite de comparaison avec l’export natif.
- Le reçu réel de publication désigne le paquet scellé depuis un répertoire frère `audit/orchestrator-receipts/P11-v1-2026-12-21/`. Ce placement permet de publier le SHA du paquet après sa création. Le `manifest.json` scelle le contenu du paquet.

## Reproduire et vérifier

Utiliser Python 3.11 ou supérieur et Git. Le validateur de schémas utilise facultativement `jsonschema`. Le reste des contrôles utilise la bibliothèque standard. Depuis le répertoire de la livraison, récupérer les révisions complètes listées dans le verrou dans un clone de lecture, puis compiler vers un répertoire neuf.

~~~sh
python3 -B scripts/fetch_inputs.py --repo /chemin/clone --lock input_lock.json
python3 -B scripts/compile_g5.py --repo /chemin/clone --lock input_lock.json --out /chemin/rejeu-neuf
python3 -B scripts/verify_g5.py --package /chemin/rejeu-neuf --expected .
~~~

Le reçu de compilation répertorie les fichiers reproduits. Les reçus de contrôle indépendant, le manifeste de publication et le reçu distant sont des preuves postérieures à cette compilation.

Le périmètre de porte est la sélection documentaire et ses dépendances/instructions. G3 reste partiel. D1, R0 et R1 restent bornés, D2 est partiel, D3 et R2 restent ouverts et le nombre de participants humains est zéro. La qualification de chaque loi demeure celle de son profil source.
