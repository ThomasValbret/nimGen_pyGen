# Relais de P11-ENGINE-04 vers P11-ENGINE-05

Importer `InstitutionalServices` depuis `worldfit.institutional_services`. Cette composition réunit l’agenda d’IMP-02 et les ports civils d’EXP-03 dans le journal P08. Les registres portent les versions, les preuves et les occurrences. Le profil de référence qualifie un changement de porteur explicitement adjugé et la reprise d’un service pour une institution qui conserve la même identité juridique. [Contrats et blocages](junctions.json)

Pour le scénario attesté, importer le préfixe civil par les deux actes G. Livrer l’avis par C au destinataire, puis engager l’activité D sous son mandat et son consentement. `services.handover` inscrit la décision d’instance sur le titre, en référençant l’activité et l’interruption réelle. `services.resume` prend le reçu de succession et les conditions physiques soumises par le port H. Le reçu `agenda.step` référence la reprise dont dépend l’activité réservée. Au redémarrage, utiliser `expected_anchor` et reprendre les mêmes identifiants de commande pour obtenir les reçus déjà engagés. Les vues destinataires passent par `civil_view` et `observe`. `cases`, `read` et `dwelling` servent au contrôle par les producteurs habilités.

P11-ENGINE-05 peut reprendre le délai de bout en bout, le contraste sans coupure, la fenêtre censurée et la vérification des ancrages d’identité, de titre et d’engagement. Les mesures d’une heure appartiennent aux cas de référence. Une campagne à 100 ou 200 ans nécessite ses propres profils, échantillons et prérequis, dont EXP-05. Les changements de débiteur, les conflits de reprise par instrument et les liaisons de production restent ouverts. [Résultats](results.json) · [Reçu d’acceptation](acceptance_receipt.json)

## Rejeu

Utiliser Python 3.11 ou supérieur avec les dépendances du dépôt. Depuis un clone HTTPS complet sur la branche publiée, exécuter les commandes à la racine. Le répertoire de résultats doit être neuf.

```bash
a=audit/implementation/P11-ENGINE-04
g=audit/evidence/lh-run-P11-v1-2026-12-21
e=$(mktemp -d)
sha256sum -c "$a/manifest.sha256"
python -B "$g/scripts/fetch_inputs.py" --repo . --lock "$g/input_lock.json"
python -B -m audit.implementation.P11-ENGINE-04.verify_inputs > "$e/inputs.json"
cmp "$e/inputs.json" "$a/inputs-verified.json"
python -B "$g/scripts/compile_g5.py" --repo . --lock "$g/input_lock.json" --out "$e/g5"
python -B "$g/scripts/verify_g5.py" --package "$e/g5" --expected "$g" > "$e/g5.json"
cmp "$e/g5.json" "$a/g5-verify.json"
P11_ENGINE04_EVIDENCE="$e/witnesses.jsonl" python -B -m unittest discover -s tests -v
cmp "$e/witnesses.jsonl" "$a/witnesses.jsonl"
python -B "$a/summarize.py" "$e/witnesses.jsonl" > "$e/results.json"
cmp "$e/results.json" "$a/results.json"
```
