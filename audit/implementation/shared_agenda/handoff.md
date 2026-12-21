# Relais EXP-09A

La branche `audit/lh-impl-P11-EXP-09A-v1` livre le profil local `LH.P11-EXP-09A.shared-agenda-reference.v1`. Elle part du reçu ENGINE-02 `56495500d10a96e55eb1a3aec86676d25e330a04`. Les [contrats](contracts.json) et le [reçu d’acceptation](acceptance_receipt.json) fixent la portée. Les [entrées vérifiées](inputs-verified.json) relient la tâche, ses UID, les ports, les décisions et les verrous G5.

## Utilisation par l’hôte

Construire `SharedAgenda` avec un port `D.social`, un instantané SocialWorld initial sans entrées scénarisées et un registre G de juridiction déclarée. Voir `compose` dans [les tests](../../../tests/test_g5_shared_agenda.py) pour les champs et les mandats. Le port D porte le calendrier, les offres et le SocialWorld avec ses comptes. Les participants utilisent leurs UID SocialWorld. Le propriétaire D est déclaré pour tout l’horizon éprouvé. Le tick commun d’une heure est `origin_tick + hour * HOUR_US`. Les intervalles sont fermés au début et ouverts à la fin.

Les commandes `agenda.reserve`, `agenda.cancel` et `agenda.step` utilisent `propose → resolve → engage`. L’hôte authentifie l’acteur, présente ses droits et choisit la commande à soumettre. Le reçu d’admission contient le créneau, l’occurrence, les versions lues, les consentements de fixture et l’écriture comptable en jetons. `agenda.step` fait avancer une heure du même SocialWorld. Le temps d’activité et l’événement observé portent l’identité de la réservation. Une garde familiale engagée occupe le parent et son enfant dans D. Le SocialWorld applique son calcul de garde existant à leur présence au domicile. Le registre de soins et l’effet A de soin médical gardent leurs propres contrats.

Une occupation de travail déclarée et tout engagement incompatible déjà pris bloquent une nouvelle demande. Une intention de départage entre demandes contemporaines doit être fournie par le métier. Le test SQLite établit l’exclusion mutuelle du commit sur une version commune. `options(commands, tick=...)` est une lecture de l’hôte sur une version unique. Elle vérifie les demandes de réservation fournies, retourne les motifs de refus et propose une suite seulement si un seul choix est admissible. Soumettre ensuite cette commande et relire les versions après un changement de tête.

Le profil autorise le retrait des offres gratuites explicitement marquées par la fixture, avant toute exécution et avec un mandat d’annuler. Une demande de retrait payant retourne `cancellation_terms_unbound`. Le consommateur utilise `observe` pour les faits d’engagement visibles à leur date et `notify` pour l’acquittement idempotent. Les refus retournent au demandeur synchrone sans écrire au journal. Les événements d’exécution SocialWorld citent la présence des participants et la réservation. Si le contexte ou le consentement est indisponible à l’exécution, le pas échoue sans mutation. Une règle de reprise métier est nécessaire pour les profils pouvant rencontrer durablement cette situation.

## Consommateurs du DAG

| Consommateur | Relais |
| --- | --- |
| P11-ENGINE-03 | Composer les actes du foyer avec ce propriétaire D et projeter les options et effets selon les droits de la vue. La branche ENGINE-03 déjà publiée indique le raccord encore ouvert dans son profil. |
| IMP-02 | Reprendre les réservations, le temps, les bilans et les motifs de refus pour le service d’agenda. Qualifier les producteurs, droits, autres prérequis et dénominateurs propres à chaque jonction. |
| EXP-09B, circuit confirmatoire | Utiliser l’occurrence et ses dates pour distinguer engagement, exécution et réception. L’essai intégré demande également ENGINE-03, un protocole et des sessions humaines consenties. |

Le profil de jeu cible demande un propriétaire D et des identités d’instance validés, des consentements applicables, des règles de départage et d’annulation payante, et une reprise métier après perte de contexte. Le loisir reste candidat dans G5. Les contrats et résultats historiques P07, P09 et G5 conservent leurs qualifications.

## Reproduction

Dans un clone HTTPS complet, depuis la racine du dépôt, choisir un répertoire neuf pour les sorties. Le paquet G5 exige Python 3.11 ou ultérieur et vérifie aussi ses schémas avec `jsonschema` si la bibliothèque est installée.

```sh
a=audit/implementation/shared_agenda
g=audit/evidence/lh-run-P11-v1-2026-12-21
evidence=$(mktemp -d)
sha256sum -c "$a/manifest.sha256"
python -B "$a/verify_inputs.py" > "$evidence/inputs.json"
cmp "$evidence/inputs.json" "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > "$evidence/g5.json"
cmp "$evidence/g5.json" "$a/g5-verify.json"
P11_SHARED_AGENDA_EVIDENCE="$evidence/witnesses.jsonl" python -B -m unittest discover -s tests -v
python -B "$a/verify_witnesses.py" "$evidence/witnesses.jsonl"
```

Le nom du premier écrivain lors de la course SQLite peut varier. Le vérificateur compare les autres témoins octet par octet. Pour la course, il vérifie les deux demandes déclarées, la neutralité du perdant, le reçu du gagnant, la réservation unique et le bilan.
