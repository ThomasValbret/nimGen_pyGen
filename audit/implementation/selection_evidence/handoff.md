# Relais SEL-01

Le [reçu](acceptance_receipt.json) motive le maintien distinct de deux paires dans les bancs livrés. Les [contrats](contracts.json) relient leurs UID aux ports et décisions G5. Les [témoins](witnesses.jsonl) donnent les états, versions, reçus, bilans et refus à départ commun. Les dispositions décrivent ces jonctions dans leurs profils de référence. Les consommateurs reprennent les UID et les qualifications du catalogue G5.

| Consommateur du DAG | Preuve réutilisable |
| --- | --- |
| EXP-02 et P11-ENGINE-03 | Pour le fret F/H sans perte, le règlement exige un reçu d’arrivée H lié au lot. À livre F identique, fermeture puis réouverture du tronçon décalent l’arrivée et la disponibilité du stock acheteur. Le stock alimentaire P07 et le stock F livré exigent toujours un raccord d’instance. |
| EXP-09A et EXP-09B | Une inscription versionnée D laisse la participation ouverte jusqu’au constat de pratique. Le profil SharedAgenda publié lie déjà une exécution SocialWorld à une réservation dans son banc local. Le raccord avec le profil ENGINE-03 et la qualification des droits, consentements et règles de l’instance cible restent propres à ces lots. [Reçu EXP-09A](https://github.com/ThomasValbret/nimGen_pyGen/blob/03e1f9fe9c87514b40c72d53ed116f46448f1dc1/audit/implementation/shared_agenda/acceptance_receipt.json) |
| EXP-08 et IMP-02 | Réutiliser les deux contre-exemples pour une comparaison de frontières, de représentations ou de coût. Préserver les versions et les faits admissibles sous intervention. Les qualifications du périmètre intégré et de la compaction suivent leurs propres contrats. |
| P11-ENGINE-05 | Le changement de score exige le fait exécuté dans le banc de pratique. La preuve porte sur deux pratiques et une échelle rationnelle propre au banc. |

L’inventaire individuel 35f:74 garde sa disposition G5. La comparaison avec l’inventaire physique par bien et lieu reprend lorsque le lot propriétaire publie le contrat d’instance pour la personne, l’objet, son état et son lieu, avec unités, intervalle, producteur et intervention admissible. Les trois décisions couvrent uniquement les paires indiquées dans le reçu.

## Reproduction

Dans un clone HTTPS de la branche SEL-01, récupérer aussi les branches sources G2, P05-J, P09 et P10 et le relais EXP-09A. Les quatre reçus ENGINE et la publication G5 sont dans l’ascendance de la branche.

```sh
git fetch origin audit/p02-2026-12-15 \
  audit/lh-run-P05-J-integration-v1-verification-2026-12-19 \
  audit/lh-run-P09-v1-2026-12-20 audit/lh-run-P10-v1-2026-12-21 \
  audit/lh-impl-P11-EXP-09A-v1

a=audit/implementation/selection_evidence
g=audit/evidence/lh-run-P11-v1-2026-12-21
e=$(mktemp -d)
sha256sum -c "$a/manifest.sha256"
python -B "$a/verify_inputs.py" > "$e/inputs.json"
cmp "$e/inputs.json" "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > "$e/g5.json"
cmp "$e/g5.json" "$a/g5-verify.json"
PYTHONPATH=tests:. SEL01_EVIDENCE="$e/witnesses.jsonl" python -B "$a/test_discriminators.py"
cmp "$e/witnesses.jsonl" "$a/witnesses.jsonl"
python -B -m unittest discover -s tests -v
```
