# EXP-06 — Relations et calibration

Le lot livre une projection passive de rapports reçus, la conservation de la mesure ordinale qualifiée et un contrôle de séparation des épisodes. Le banc compare les trois bras synthétiques à action, état initial, exposition et contexte fixes. La loi adressée reste ouverte pour la validation et l’activation. Les quatre prémisses du dossier d’instance sont consignées dans le [reçu](acceptance_receipt.json).

Le banc part d’ENGINE-00 et garde son profil de réservation. Il relève le tick de la première réussite de `notify` dans chaque bras. Le champ `received` retourné par `observe` date la visibilité au commit. L’enveloppe binaire et le relais de même origine sont injectés par le banc. Une livraison issue d’une autre origine reste un rapport de dépendance inconnue. Le code historique P05-C est utilisé comme oracle de réception dans son périmètre commun. La distinction P07 entre acte, effet, avis reçu et exposition s’applique aux traces.

L’observation garde la valeur ordinale, le bloc, l’heure écoulée du questionnaire et le motif d’absence lorsqu’il est connu. Les chiffres openESM proviennent de la qualification P05-J. Les lignes publiées ici sont synthétiques. Le contrôle des partitions porte sur le chevauchement des identifiants déclarés et des intervalles. La préinscription scientifique, la mesure indépendante et l’évaluation effective attendent le dossier propriétaire.

## Rejouer depuis la racine du dépôt

Le contrôle des sources lit les objets Git des branches publiées suivantes.

~~~sh
git fetch --no-tags origin \
  refs/heads/audit/lh-run-P05-C-P07-EXP-06-v1-2026-12-21 \
  refs/heads/audit/p05-c-v1-recovery-verification-2026-12-18 \
  refs/heads/audit/lh-run-P05-C-v1-2026-12-18-pass2 \
  refs/heads/audit/lh-run-P05-J-integration-v1-verification-2026-12-19 \
  refs/heads/audit/lh-run-P07-v2-reprise-codex-2026-12-20 \
  refs/heads/audit/lh-run-P07-v2-consolidation-2026-12-20

sha256sum -c audit/implementation/P11-ENGINE-00/manifest.sha256
sha256sum -c audit/implementation/relational_feedback/manifest.sha256
python -B audit/implementation/relational_feedback/verify_sources.py
python -B audit/evidence/lh-run-P11-v1-2026-12-21/scripts/verify_g5.py \
  --package audit/evidence/lh-run-P11-v1-2026-12-21
python -B -m unittest discover -s tests -v
~~~

`P11_EXP06_EVIDENCE` peut pointer vers un nouveau fichier JSONL pour capturer le rejeu des témoins. Le [relais](handoff.json) indique les usages aval et renvoie le dossier d’instance aux propriétaires P05-C et P07.
