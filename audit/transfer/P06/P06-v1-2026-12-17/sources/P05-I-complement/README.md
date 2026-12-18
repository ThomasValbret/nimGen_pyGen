# P05-I v1 — complément exécuté depuis le rapport original joint

Statut scientifique PARTIAL ; les contrôles de logiciel/fixture et la qualification empirique sont séparés dans gate_receipt.json. Ne pas mélanger cette livraison aux deux campagnes historiques.

Python 3.11+ avec numpy 2.3.5 et scipy 1.17.0. Reproduction dans un dossier **neuf** : récupérer les commits et sous-dossiers de sources/pins.json, puis `python -B scripts/campaign.py --inputs /chemin/inputs --out /chemin/nouveau-dossier`. Les chemins sont des arguments littéraux. Ne jamais exécuter dans un paquet de preuve scellé. Les recettes locales et cibles synthétiques sont dans recipes/ et fixtures/. Le reçu externe de lh.py run fournit le commit exact de ce code et son empreinte approuvée.

Les deux rapports originaux sont distincts et conservés. Ne pas demander d’autres P04/P04x : le corpus Git et sa validation sont les seules pièces attendues. Aucune donnée humaine nouvelle n’est redistribuée ; aucun secret ou paramètre de service dans les scripts. Les UID appartiennent à G2 ; les noms de DTOs, modèles et scénarios sont seulement des identifiants locaux de fixtures.

## Publication et paquet scellé

Destination autorisée effective : `audit/evidence/lh-run-P05-I-v1-complement-20261218`. Le fichier `publication_receipt.json` est le pointeur vers le reçu réel de `lh.py publish`, placé hors du manifeste auto-référent. Après publication, relire ce reçu et lancer `lh.py verify-publication /chemin/recu.json`. Les sources de run et les échecs sont dans evidence/orchestrator ; les recettes de nouveaux fits ne remplacent pas les quatre modèles conservés à l’identique.
