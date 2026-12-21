# Relais IMP-01

Le [contrat](contracts.json) et le [reçu](acceptance_receipt.json) qualifient trois profils P08 SQLite WAL/FULL sur les charges ENGINE-02. Le snapshot par commit sert d’oracle. Le diff structurel et le delta des écritures de frontière restaurent le même état, les mêmes faits et les mêmes vues dans le domaine mesuré. Les têtes causales restent propres aux encodages. Les tests comparent chaque tête d’état intermédiaire et chaque résultat métier.

Les deux coupures avant commit laissent le préfixe précédent. Après commit, l’engagement durable reste accessible à l’audience autorisée, à partir de la date du fait. Après réception et avant acquittement, le retry retrouve la réception locale et termine l’acquittement. Après acquittement, il reste idempotent. Les récupérations SIGKILL ouvrent une copie SQLite/WAL dans un processus neuf. Le témoin sans WAL illustre la nécessité de contrôler une tête attendue en plus de l’ancre initiale.

La vérification de l’audience par balayage du journal et la comparaison à une tête attendue appartiennent au banc. Un index incomplet peut supprimer une observation sans faire échouer l’ouverture standard du runtime. La comparaison directe avec le journal détecte ce cas. L’ancre contrôlée correspond au checkpoint initial de cette instance locale. La restauration d’une branche d’histoire depuis un parent archivé à distance attend son propre contrat.

| Destinataire | Reprise |
| --- | --- |
| P08, intégration et exploitant | Consommer le contrat, la matrice de coupures et les mesures brutes. Établir PREF-03 et reprendre sur le matériel et la charge cibles avant de décider backend, cadence, RPO et RTO. |
| IMP-02 | Réutiliser la recette appariée et les compteurs sur le périmètre de service réellement intégré à ce futur lot. Les ordres et tailles observés ici concernent les fixtures de stockage ENGINE-02. |
| EXP-08 | Réutiliser les témoins locaux de reprise et de refus de delta incomplet comme contrepartie de référence, dans les limites du banc Python. |

Le DAG scellé ne déclare aucun successeur qui exige IMP-01 comme prérequis dur. Ces relais transmettent des preuves réutilisables. Le dossier reprend G5 et les reçus de publication par référence. Les essais de déploiement, la calibration, D3, R2 et la jouabilité humaine restent ouverts.

## Reproduction locale

Depuis la racine d’un clone, avec Python 3.11+ et les dépendances du projet. Les révisions P08 v2 vérification et P10 doivent être présentes pour le contrôle des sources.

```sh
a=audit/implementation/storage_profiles
g=audit/evidence/lh-run-P11-v1-2026-12-21
git fetch origin audit/lh-run-P08-v2-verification-2026-12-19 audit/lh-run-P10-v1-2026-12-21
sha256sum -c "$a/manifest.sha256"
python -B "$a/verify_inputs.py" > /workspace/imp01-inputs.check.json
cmp /workspace/imp01-inputs.check.json "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g"
python -B -m unittest discover -s tests -v
PYTHONPATH=.:tests python -B -m audit.implementation.storage_profiles.campaign \
  --root /workspace --pairs 6 > /workspace/imp01-replay.json
python -B "$a/verify_replay.py" "$a/raw_results.json" /workspace/imp01-replay.json
```

Le contrôle de rejeu compare les préfixes, les états, les reçus, les refus, les vues et l’issue des coupures. Les latences, compteurs I/O, RSS et empreintes d’images SQLite/WAL sont des observations propres à chaque exécution.
