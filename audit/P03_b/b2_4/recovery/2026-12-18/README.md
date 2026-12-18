# P03-b2.4 — récupération du 18 décembre 2026

Cette livraison conserve les dix fichiers du commit `080ee489282d1237e1f4dea136e9004da2dd7564` à leur chemin historique, sans en modifier les octets. Le README et le manifeste situés deux niveaux au-dessus restent les originaux. Le présent dossier contient les contrôles de récupération et le nouveau manifeste de publication.

Le rapport original amont P03-b/b1 est accessible à la racine du lot sous `analysis_pass1.md` et `LH_P03-b_moteurs-temps-arithmetiques-rng_analysis_pass1_b1_original.md`. Ces copies exactes ne sont **pas un rapport distinct P03-b2.4**. Leur provenance, leur empreinte et cette limite sont enregistrées dans `../../analysis_pass1_provenance.json`. Aucun rapport propre à b2.4 n'a été identifié dans les sources accessibles ; son inexistence n'est pas affirmée. Les preuves brutes b1 citées dans le rapport restent indisponibles.

Les archives originales b2.4, b2 avec rapport b1, et b2.2 sont conservées dans `archives/`. Les quatre preuves de l'archive b2.4 sont déjà présentes, identiques, à la racine du lot ; ses deux fichiers de contexte sont extraits dans `original/local_subset/`. L'original Markdown b1 est conservé dans `original/b1/`. Le ZIP G2 et le complément P02 sont accessibles aux chemins Git immuables consignés dans `../../input_lock.json` ; aucune nouvelle copie G2 n'est créée. Les deux pièces jointes b2.2 sont identiques et stockées une seule fois.

## Vérification et restauration

Depuis un clone authentifié du dépôt, récupérer les commits épinglés dans `../../input_lock.json` si le clone ne les contient pas. Aucun téléchargement Internet scientifique ni dépendance Python externe n'est nécessaire.

```sh
python -B audit/P03_b/b2_4/recovery/2026-12-18/scripts/verify_recovery.py
python -B audit/P03_b/b2_4/recovery/2026-12-18/scripts/verify_recovery.py --restore
```

Le mode par défaut vérifie les sources Git, SHA-256, tailles, blobs, membres et CRC des archives, les 28 entrées des manifestes d'entrée historiques G2 et le manifeste de cette livraison. Le mode `--restore` écrit seulement les originaux absents à partir des objets Git ou archives exactes ; un fichier existant divergent provoque un échec. Il n'exécute aucun script historique d'expérience. Les archives de transport restent nécessaires pour restaurer leurs membres ; elles sont elles-mêmes conservées et vérifiées.

Les journaux documentent la découverte et le plan de l'orchestrateur, les branches distantes, les différences P02 et orchestrateur plus récentes, ainsi que les contrôles des octets et de restauration. `lh.py recover` couvre d'autres lots et n'a pas été appelé. `lh.py run`, la campagne temporelle, les scripts b2/b2.2 et les compilateurs G2 n'ont pas été exécutés. La publication utilise Git directement depuis le parent historique ; aucune branche historique n'est fusionnée.

Le manifeste `manifest.json` de ce dossier couvre les fichiers du lot, dont le manifeste historique. Il s'exclut lui-même ainsi que les reçus de publication ajoutés après vérification distante ; ces derniers désignent leurs commits vérifiés pour éviter toute autoréférence. Le reçu de publication est `../../publication_receipt.json`, complété par les reçus de contrôle sous `publication/`.

La porte scientifique demeure **PARTIAL** pour simulation **et** jeu. Les résultats historiques 73/73 sont conservés sans nouveau rejeu. Les 37 adaptateurs, autorités d'instance, lois causales et échantillonnage, validation complète G2/R2, Nim/D3, rollback distribué et validation de monde sur 200 ans restent ouverts. G2 v2, G1R et les décisions KEEP demeurent applicables dans leur portée.
