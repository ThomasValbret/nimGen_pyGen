# Lancer et reprendre Lost Humanity

Le profil produit `LH.product.household.v1` se lance depuis la racine d’un checkout complet ou d’une archive source avec Python 3.11+ sur Linux. Le jeu du foyer utilise la bibliothèque standard. Conserver les dossiers `worldfit/` et `data/` de la livraison.

```bash
mkdir -p parties
python -m worldfit play --db parties/foyer.sqlite
```

Ouvrir l’adresse affichée, par défaut `http://127.0.0.1:8765/`. Pour un port occupé, passer `--port 0` et ouvrir le port libre affiché. Une même sauvegarde s’ouvre dans un seul processus. Pour démarrer une autre partie, choisir un nouveau fichier. `--seed` permet de choisir une autre graine, à redonner lors de la reprise. La graine par défaut est `foyer-a`.

## Une première soirée

1. Réserver **Feuilleter un album** dans l’agenda. Le créneau **Jouer à la table** devient indisponible, car les personnes ont déjà un engagement à cette heure. Les accords sont des faits initiaux déclarés dans le scénario livré.
2. Choisir **Soutenir un proche**. Le compte du personnage prend en charge les 12 jetons. L’action avance d’une heure et le transfert suivant conserve sa place dans le même état du foyer.
3. Depuis 1 h, laisser passer 18 heures. À 19 h, attendre jusqu’au prochain avis. La première heure de l’activité est exécutée à la maison. L’agenda affiche **En cours**.
4. Arrêter le serveur avec `Ctrl+C`. Reprendre comme ci-dessous. Laisser passer une heure pour terminer le créneau. La vue du personnage conserve les deux avis d’exécution.

```bash
python -m worldfit play --db parties/foyer.sqlite --resume
```

Une commande acceptée est enregistrée dans SQLite. Le fichier `foyer.sqlite.resume.json` conserve l’identité, l’ancre et la tête attendue. Garder les deux fichiers ensemble. Pour transférer la partie, préférer une copie après fermeture propre. En cas de coupure, préserver aussi tout fichier SQLite `-wal` et `-shm` présent jusqu’à la reprise. Le raccourcissement d’un préfixe confirmé ou la perte d’un destinataire du journal provoque un refus de reprise.

Les fichiers legacy P07, les références `WorldActions` et les snapshots de ville ont chacun leur format. Une ancienne partie navigateur P07 se reprend avec le lanceur historique `audit/evidence/lh-run-P07-v2-reprise-codex-2026-12-20/scripts/prototype.py --resume` et les trois entrées exactes du mode d’emploi d’origine. Ce rejeu d’archive est indépendant du lancement produit. [Mode d’emploi P07 à sa révision publiée](https://github.com/ThomasValbret/nimGen_pyGen/blob/fbc61186086e2ac2f96e385be7e7a15631e17f28/audit/evidence/lh-run-P07-v2-reprise-codex-2026-12-20/README.md)

## Ville expérimentale

```bash
python -m worldfit town --seed town-a --population 166 --days 2 --output parties/ville-2j
```

Choisir un nouveau répertoire de résultats. L’export contient les positions, événements, comptes et bilans. Le format de génération `town-social-economy-prototype-2` ordonne les contacts des nouveaux mondes. Pour ouvrir un snapshot v1 via l’API, appeler explicitement `TownWorld.from_snapshot(snapshot, migrate_legacy=True)`. L’ordre des contacts et les engagements déjà persistés restent dans la sauvegarde migrée. Les profils institutionnels restent utilisables via leur propre API et journal.

## Rejouer le parcours navigateur

Installer Playwright Python et mettre Chromium à disposition. Fournir un chemin de sortie neuf. Le script lance puis ferme son propre serveur local et répète le parcours après fermeture et reprise.

```bash
python -B tests/browser_product.py --chromium /usr/bin/chromium --out parties/recette-navigateur
```
