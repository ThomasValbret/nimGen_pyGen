# Lost Humanity — P06 — Complément v2 — 2026-12-20

Le complément s’appuie sur P06 v2 scellé au commit d76c1fb2cc9e431637496065011283f70156378b et sur ses reçus au commit 13af7527701d9631759e9b4001c3ad802fedf6ab. Il est publié séparément. La porte scientifique reste PARTIAL, avec 32 ports historiques ouverts, la seconde inscription toujours ouverte en production et un delta G2 vide. Les décisions antérieures et les résultats de campagne v2 gardent leur portée.

- `pilot/source/` restitue les six fichiers du pilote depuis l’arbre original 8d2555f179cf64cb71b0173e260272f45cddfe1f. `pilot/raw/` conserve ses six sorties exactes, dont la trajectoire compressée. `pilot/original/` conserve manifeste, verrou, recette et reçus. Les entrées P05-J sont désignées par leur commit d’origine et revérifiées avec le manifeste.
- `tech_campaign_specs/preregistration.json` fixe les essais. `campaign.diff` montre les seules différences apportées à la campagne héritée pour rendre le facteur contrôlable et journaliser son application.
- `evidence/delta/raw/` porte les paires, les trajectoires et intervalles du terminal, les 480 lignes de financement et le résumé. `composition_report.md` donne les résultats et leurs limites.
- `publication_receipt.json` localise le reçu externe au manifeste. Son dossier contient les recettes et les résultats du rejeu depuis le commit publié.

## Reproduire

Les recettes indépendantes publiées pointent vers le paquet scellé. Exécuter avec l’orchestrateur épinglé à ba70ba3ffc697fbdaaebcec69f54d598b99a8665, en vérifiant le SHA-256 de la recette, avec le profil Python 3.12.14 et NumPy utilisé pour le pilote. Le rejeu du pilote lit `pilot/source`. Le delta lit le P06 v2 scellé, les opérateurs P05-J de la vérification du 19 décembre et `settlement` du lot F épinglé. Les six sorties du pilote et les cinq sorties du complément sont comparables octet pour octet. Le premier précontrôle du complément a rejeté un compte de 29 lignes codé en dur alors que le manifeste originel en porte 30. La correction vérifie désormais la liste exacte des bruts du manifeste. Le reçu d’échec est conservé.
