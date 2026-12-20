# Lost Humanity — P07 v2 — Reprise de la passe 2

Cette livraison restaure la trace SocialWorld v2 et conserve les deux sources de la demande. Elle ajoute un prototype navigateur avec sauvegarde P08 et un protocole de playtest utilisable. La porte scientifique reste PARTIAL. Aucun participant.

- [Analyse initiale en 24 sections](analysis_pass1.md) et [rapport P07‑R](analysis_P07-R_pass1.md). La [provenance](analysis_pass1.provenance.json) distingue les deux versions de l’analyse et l’empreinte historique de l’export.
- [Trajectoires SocialWorld](results/trajectories.json), [contrôles navigateur et de reprise](results/prototype/qualified.json), [capture mobile](results/prototype/browser-recording/mobile.png) et [tentative initiale](evidence/tentatives/01.log).
- [Playtest](playtest_protocol.md), [instruments et décisions](decision_P07.md), [relais P09](handoffs/P09.json).
- [P07 v2 antérieur, scripts et résultats KEEP](https://github.com/ThomasValbret/nimGen_pyGen/tree/0dc70931f74758664d29ddd1b7a507c589bfb422/audit/evidence/lh-run-P07-v2-consolidation-2026-12-20). Ses registres d’actions, d’événements, de rôles et d’observations restent la référence. Le gel de cette reprise indique les chemins exacts pour le catalogue, les instruments originaux et les contrats.

## Jouer dans le navigateur

Depuis un clone du dépôt où ce dossier est accessible, définir `P07` au chemin absolu de ce dossier et préparer trois répertoires neufs avec les commits épinglés ci-dessous. Python 3.11+ suffit au prototype.

```sh
export P07=/chemin/vers/le/dossier/de/livraison
p07_deps="$(mktemp -d)"
mkdir "$p07_deps/base" "$p07_deps/v2" "$p07_deps/p08"
git fetch origin 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29 0dc70931f74758664d29ddd1b7a507c589bfb422 f03a36b607c3efd380147104cb0ae470e6391ff9
git archive 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29 | tar -xf - -C "$p07_deps/base"
git archive 0dc70931f74758664d29ddd1b7a507c589bfb422 audit/evidence/lh-run-P07-v2-consolidation-2026-12-20 | tar -xf - -C "$p07_deps/v2" --strip-components=3
git archive f03a36b607c3efd380147104cb0ae470e6391ff9 audit/evidence/lh-run-P08-v2-2026-12-19/scripts | tar -xf - -C "$p07_deps/p08" --strip-components=4
python -B "$P07/scripts/prototype.py" --base "$p07_deps/base" --v2 "$p07_deps/v2" --p08 "$p07_deps/p08" --db "$p07_deps/partie.sqlite"
```

Ouvrir l’URL affichée, par défaut `http://127.0.0.1:8765/`. Essayer travail, déplacement, question à un proche, soutien et garde. Le profil `--case garde` donne des horaires plus tardifs. L’onglet agenda essaie les réservations P05‑J, dont bar, film, jeu et appel. Ces engagements restent dans le banc de référence. Fermer puis relancer avec la même commande et `--resume` pour restaurer la partie. Le programme conserve les intentions, les reçus et les obligations en attente. Il écoute sur la boucle locale.

## Reproduire les contrôles

Dans un dossier de sortie neuf, exécuter `scripts/verify.py` en reprenant les trois arguments de dépendances ci-dessus et en ajoutant `--out /chemin/neuf`. Les contrôles navigateur requièrent Playwright Python et Chromium (chemin par défaut `/usr/bin/chromium`, modifiable avec `--browser`). Le moteur, l’agenda et le magasin SQLite proviennent des versions gelées. Les recettes et reçus Codex de production figurent sous `evidence/`.

Les tests de reprise vérifient le même préfixe et les mêmes hashes aux horizons définis, la garde tardive, l’atomicité d’un échec de stockage et la neutralité d’une visite de l’agenda. Les mesures de visibilité dans la trace synthétique varient avec l’exécution. Le manifeste contrôle les octets livrés. Le rejeu contrôle les invariants et les résultats déterministes déclarés.

## Portée

Les 24 trajectoires ont été reconstruites avec la recette antérieure pour récupérer un fichier absent de GitHub. Le résultat de 4 807 873 octets correspond à l’empreinte publiée. Le ZIP historique et ses autres fichiers propres ne sont pas disponibles ici. Les journaux de cette exécution sont conservés avec leur propre provenance. Les contrôles P07 v1 et P09 existants sont référencés aux commits vérifiés.

La nouvelle sauvegarde qualifie un processus local et un profil de moteur. Les autorités de production, la priorité métier d’une vacance disputée, l’unification des loisirs et de l’agenda avec le monde, les capacités P06 d’instance, D3 et R2 restent ouverts.
