# P07 v2 — Consolidation additive, 2026-12-20

Qualification PARTIAL. Base de cette branche : e5f50af606d9afde8b4d6b6c6d0f6533011f11c5. Les anciennes branches et main ne sont pas modifiées. Les cinq scripts et résultats sélectionnés proviennent des exécutions locales; leurs blobs sont confrontés aux fichiers locaux. Les originaux complets et les traces volumineuses sont conservés dans le ZIP livré dans la conversation, pas encore tous transférés sur GitHub. Voir publication_status.json.

## Jouer/reproduire
Python 3.11+. Extraire le code moteur et les données de BASE 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29 dans un répertoire séparé. Depuis ce dossier de preuves, lancer python -B scripts/web_ui.py --base /chemin/vers/BASE --case ordinaire (ouvrir http://127.0.0.1:8765). Le serveur est local; ne pas l'exposer. Deux profils distincts SocialWorld et agenda P05-J; aucun effet psychologique simulé par le second.

Pour rejouer, créer une copie de ce dossier et lancer python -B scripts/campaign.py --base /chemin/vers/BASE --out . puis python -B scripts/agenda.py --campaign results/agenda.json puis python -B scripts/test_web_ui.py --base /chemin/vers/BASE --out results/web_ui.json. Ne pas écraser les preuves de cette livraison.

124/124 contrôles SocialWorld sur 24 trajectoires, 38/38 agenda, 8/8 HTTP. 0 humain. D2 général, D3, R2, ports d'instance et intérêt humain OPEN. Ne pas substituer une référence aux traces originales.

Parents exacts : G2 94fd654febe73f0c54c094fbd17e37aec80f8662; G1R 6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa; P05-J 68cf4aef937da1a4d7f13e7b90efea4dc548ba6d; P06 81b95cdca2a53bf78a5e12c87621cfccbac3c9d5; P08 eb6d22b5770553a0585dac032b0dd1ff97376705; orchestrateur ba70ba3ffc697fbdaaebcec69f54d598b99a8665. Codex et orchestrateur non disponibles dans le conteneur local; publication additive par connecteur.
