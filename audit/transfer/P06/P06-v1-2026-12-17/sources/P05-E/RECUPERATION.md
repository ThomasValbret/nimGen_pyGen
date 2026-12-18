# Lost Humanity — P05-E v1 — Récupération du 18 décembre 2026

Le rapport de passe 1 est conservé octet pour octet dans [analysis_pass1.md](analysis_pass1.md) et dans sa [copie nommée](LH_P05-E_demographie-reproduction-migration-epidemiologie_analysis_pass1_v1_2026-12-16.md). Les six pièces jointes individuelles concordent avec les membres du [ZIP original](recovery/archives/Lost_Humanity_P05-E_v1_2026-12-16.zip). Le SHA-256 externe, tous les CRC et les 74 entrées du manifeste interne ont été vérifiés.

Les 36 fichiers de la livraison Git historique sont conservés à leur emplacement et avec leurs octets d’origine. Des 75 membres du ZIP, 49 ont été restaurés au chemin historique, 3 y étaient déjà identiques et 23 versions distinctes ont été déposées sous [recovery/zip_original/](recovery/zip_original/). Le [reçu d’intégrité](recovery/logs/integrity.json) indique les chemins et les empreintes des deux versions. Le [README du ZIP](recovery/zip_original/README.md) documente la campagne originale dans un répertoire extrait du ZIP.

Deux empreintes de l’[index historique](evidence/local_payload_sha256.json) demeurent sans copie identifiée, pour `src/finalize.py` et `decision_register.jsonl`. Les versions présentes dans le ZIP concordent avec son propre manifeste. Le reçu d’intégrité conserve les empreintes antérieures et les références vérifiées. Les horodatages et mentions de publication des reçus d’origine décrivent l’état du 16 décembre.

## Contrôle documentaire

Depuis le dossier de livraison, `python3 -B recovery/verify_originals.py` vérifie le [manifeste de livraison](manifest.json), le ZIP, son fichier SHA-256, ses 75 membres et les deux copies exactes du rapport. La commande `unzip -t recovery/archives/Lost_Humanity_P05-E_v1_2026-12-16.zip` vérifie les CRC. Après extraction du ZIP dans un dossier vide, `sha256sum -c manifest.sha256` vérifie les 74 empreintes originales. Les scripts de campagne historiques écrivent leurs sorties et sont réservés aux copies de travail.

Les références effectivement lues sont dans le [verrou des entrées](input_lock.json). La validation P04x du 18 décembre publie le rapport exact et la reconstruction G1R validée par son propre reçu. P04 v2 a publié ses ZIP de passe 2 et d’entrées. Les rapports et registres de P05-E gardent leurs références de production. Les preuves synthétiques restent limitées aux cas documentés pour la simulation et le jeu. La [porte scientifique](gate_receipt.json) demeure **PARTIAL**. Aucun rejeu, recalibrage ou nouvel arbitrage n’a été exécuté pendant la récupération.

[Handoff](handoff.json) · [Reçu de récupération](recovery/gate_receipt.json) · [Reçu de publication](publication_receipt.json)
