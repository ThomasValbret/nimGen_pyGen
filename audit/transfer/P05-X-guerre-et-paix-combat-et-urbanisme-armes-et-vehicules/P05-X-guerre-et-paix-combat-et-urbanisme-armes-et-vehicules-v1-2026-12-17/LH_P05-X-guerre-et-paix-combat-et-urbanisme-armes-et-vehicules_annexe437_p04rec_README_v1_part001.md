# P04 v2 — complément ciblé, 17 décembre 2026

KEEP des 34 fichiers de passe 2 au commit `9fb1c032d4410293086d6b88a503efb9ea2cad97` et des D01/D02 déjà ratifiés. Aucun nouveau D. Le dossier contient un test de frontière multiclés nouveau (15/15, dont un témoin historique invalide attendu), et la préparation réduite d'entrées (12 blobs G2 exacts, 17/17 contrôles d'entrée par le harnais historique inchangé). Ne pas assimiler cette préparation au ZIP initial de 194 entrées ni à un rejeu complet. Les archives P04x de reconstruction et P04 v2 ont des reçus distincts. Aucune campagne historique rejouée ici. Pas de modification du moteur, des seuils R2, des registres G2/G1R ou du code historique.

## Reproduction depuis Git

Depuis un clone authentifié du dépôt, récupérer les commits référencés (notamment G2 et P04 v2). Exécuter `python prepare_replay.py --repo /chemin/clone --out /tmp/p04_reduced.zip`. Copier `audit/P04/v2/recovery/local_2026-12-16` hors du dépôt avant tout rejeu ; dans cette copie, `python scripts/run_delta.py --inputs /tmp/p04_reduced.zip`. Les reçus d'entrée changeront (12 vs 194), les preuves historiques ne sont pas écrasées. L'assemblage a été testé depuis le ZIP G2 exact (pas de clone distant dans ce runtime).

Test ciblé : `python multi_key_fixture.py --historical /chemin/clone/audit/P04/v2/scripts/run_delta.py --out /tmp/multi_key_receipt.json`. Le prototype historique est un fixture à une clé : l'extension multiclés refuse les snapshots d'autorité mixte, requiert toutes les versions et le stamp de commit. Elle préserve les quantités du fixture, pas une preuve de l'atomicité concurrente ni du binding réel des résidus. Les snapshots sont conservés dans le reçu.

## Transport des archives exactes (optionnel, Git natif)

Les 3 ZIP ne sont pas publiés par ce complément ; les 34 membres de la passe 2 le sont déjà au SHA ci-dessus. `publish_archives.py --repo /chemin/clone --archives /chemin/zip --publish` vérifie les SHA, crée un worktree détaché, dépose uniquement les ZIP dans la branche audit P04 et vérifie les bytes du commit distant. Le préflight local a été exécuté ; la publication native ne l'a pas été (DNS). Le script n'altère pas main. La reconstruction P04x n'est pas le ZIP original de recherche.
