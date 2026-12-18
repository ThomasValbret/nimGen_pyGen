# Lost Humanity — P07 v1 — Incarnation et jouabilité

La passe 2 livre un prototype de commande incarnée instrumenté avec le moteur SocialWorld existant. La porte scientifique reste **PARTIAL**. Les essais servent au jeu et à la simulation à profil fixé. La livraison prolonge le précontrôle publié au commit 1b0eeb81c5fde8cadfc752bb0714bf683ff4a61e.

## Entrée de passe 1

Quentin a confirmé que la passe 1 avait été transmise intégralement dans le fil et qu'un fichier autonome n'existait pas. Les deux fichiers Markdown de passe 1 sont des copies identiques de la transmission textuelle visible, dont l'en-tête porte « Prompt 2/2 ». La capture UTF-8 et son empreinte sont documentées dans [analysis_pass1.provenance.json](analysis_pass1.provenance.json). Cette clarification lève le blocage de transmission du précontrôle.

## Jeu et rejeu

Avec Python 3.12.14, NumPy 2.3.5 et SciPy 1.17.0, préparer deux répertoires à partir de Git. Le premier contient la racine worldfit au commit 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29. Le second contient le sous-arbre P05-J à audit/evidence/lh-run-P05-J-integration-v1-2026-12-18 du commit 45e3160ad9150a6cc13e38a496fcdda0c208414d.

    python -B scripts/play.py "$WORLDFIT"
    python -B scripts/campaign.py "$WORLDFIT" "$P05J" "$SORTIE_NEUVE"

La session texte accepte voir, question, garde, attendre et quitter. Question déclenche une demande incarnée d'horaire. Garde engage trois heures si l'acteur possède les moyens et les droits du scénario. Attendre fait avancer l'horloge du monde d'une heure. Le moteur SocialWorld détermine les résultats. Le pilote de test automatisé est conservé dans results/playtest_smoke.log.

L'adaptateur attend une session établie par l'hôte et une horloge centrale. L'hôte doit garantir l'identité du principal. L'admission et la résolution sont testées à l'intérieur du même processus. Les actions de l'auteur restent hors de l'interface joueur. Le snapshot mondial contient le livre et les actions déjà engagées. L'hôte restaure la session et ses mandats séparément.

Pour un rejeu par lh.py run, épingler le sous-répertoire scripts du commit de livraison et les entrées des recettes, puis vérifier l'empreinte de la nouvelle recette. Le verrou d'origine décrit le commit de gel local et les octets exacts utilisés lors de l'exécution. Comparer les résultats et le transcript de la session sur une destination neuve. Le temps du journal unittest varie.

## Pièces pour P09

Le registre d'actions G2 v2 conserve ses 245 candidats et leurs UID. Les quatre primitives du prototype et les domaines d'admission sont documentés dans data/worldfit_primitives.jsonl. Les traces, les ajustements séparés par sortie et les preuves de refus se lisent dans results/. Les tests de neutralité et les limites sont décrits dans [game_world_neutrality_tests/README.md](game_world_neutrality_tests/README.md).

Le chemin logique est audit/P07/v1. La publication utilise audit/evidence/lh-run-P07-v1-2026-12-18-production. Le reçu post-publication réside dans audit/orchestrator-receipts/P07-v1-2026-12-18-production sur la branche dédiée et donne le commit exact de ce paquet.
