# Relais EXP-02 — Besoins et soins

Le [reçu](acceptance_receipt.json) qualifie la proposition de créneau pour une demande déclarée. Le lien propriétaire A/D reste bloqué pour l’activation et la validation. Le [contrat](contracts.json) fixe les attentes à la jonction et le [journal](witnesses.jsonl) donne les entrées, les reçus, les bilans et les motifs de refus observés.

| Destinataire | Relais |
| --- | --- |
| P05-A/D et P10 | Épingler la loi de réévaluation A et le contrat de durée D selon les conditions de reprise du dossier P05-A/D. Exécuter alors les quatre bras préenregistrés en contrôlant l’accès, les ressources et la fenêtre. |
| P11, intégration V2 | Consommer l’interface de proposition D dans le domaine déclaré. Conserver EXP-02 ouvert pour toute activation du service qui exige une demande réévaluée. Le DAG scellé ne déclare aucun consommateur à précédence dure de cette tâche. |
| H/E si l’accès devient causal | Fournir la preuve de présence ou de trajet à périmètre et date fixés. |

Le candidat D garde l’identité et la date de chaque demande en entrée, applique `care_tasks` à un gabarit explicite et donne la compétence et l’intervalle. La commande héritée `reserve_slot` contrôle la clé D, l’unité, le mandat G et la capacité lors de l’engagement. Les tests emploient le gabarit de banc d’une minute par unité de demande et conservent dans le même journal une réservation de stock F indépendante.

## Reproduction

Depuis un clone de la branche `audit/lh-impl-P11-EXP-02-v1`, exécuter à la racine du dépôt. Un clone mono-branche a besoin des objets Git des sources scellées.

```sh
git fetch --no-tags origin \
  refs/heads/audit/lh-run-P05-AD-EXP-02-v1-2026-12-21 \
  refs/heads/audit/lh-run-P10-v1-2026-12-21 \
  refs/heads/audit/lh-run-P09-v1-2026-12-20 \
  refs/heads/audit/lh-run-P05-J-integration-v1-verification-2026-12-19 \
  refs/heads/audit/p05-a-2026-12-16 \
  refs/heads/audit/lh-run-P05-D-v1-2026-12-18-recovery \
  refs/heads/audit/p02-2026-12-15 \
  refs/heads/audit/p03-r-2026-12-15 \
  refs/heads/audit/lh-orchestrateur-v2-controle
care=audit/implementation/care
g5=audit/evidence/lh-run-P11-v1-2026-12-21
checks=$(mktemp -d "${PWD}/../exp02-checks.XXXXXX")
sha256sum -c "$care/manifest.sha256"
python -B "$care/verify_inputs.py" > "$checks/inputs.json"
cmp "$checks/inputs.json" "$care/inputs-verified.json"
python -B "$g5/scripts/verify_g5.py" --package "$g5" > "$checks/g5.json"
cmp "$checks/g5.json" "$care/g5-verify.json"
P11_CARE_EVIDENCE="$checks/witnesses.jsonl" python -B -m unittest discover -s tests -v
cmp "$checks/witnesses.jsonl" "$care/witnesses.jsonl"
```
