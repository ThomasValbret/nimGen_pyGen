# Relais ENGINE-03 après EXP-09A

Le [reçu ENGINE-03 partagé](receipt.json) succède au [reçu partiel](../receipt.json). La branche ENGINE-03 réunit la première livraison `8d4b28b` et le [reçu EXP-09A](../../shared_agenda/acceptance_receipt.json) `03e1f9f` sur la base commune ENGINE-02 `5649550`. Les paquets de preuve précédents se vérifient chacun à leur révision. Le [manifeste](manifest.sha256) couvre le delta intégré.

## Interface

L’hôte ouvre `EmbodiedWorld` avec le port `D.social`, les offres, le calendrier, le registre G et les consentements du profil livré par EXP-09A. Les actes directs du foyer, les réservations et les effets vivent dans le même instantané et le même journal P08. Le `WorldActions` de la première livraison reste le point d’entrée de ses sauvegardes. Le profil partagé ouvre ses propres sauvegardes sous l’identifiant `LH.P11-ENGINE-03.shared-household-reference.v1`. La composition `compose_embodied` des tests donne un exemple complet des droits ajoutés.

`view(key, actor, permission)` exige le droit `household.view` du titulaire. La vue expose les réservations dont il est demandeur, puis les événements d’exécution effectivement reçus par ce titulaire. Elle montre l’occurrence, la date et le type de l’exécution sans exposer la liste ou la situation privée des autres participants. Avec `requests`, l’hôte peut présenter des commandes `agenda.reserve` destinées au même acteur et au même agenda. La vue vérifie chaque droit sur l’offre et exécute la lecture d’admissibilité d’EXP-09A. Elle renvoie une suite uniquement lorsque la liste contient un seul choix admissible. Une lecture concurrente qui voit une autre tête invite l’hôte à relire les versions.

`social.ask`, `social.support`, `move`, `social.job_join`, `household.wait` et `agenda.step` empruntent la même routine de l’heure. Les activités engagées, les consentements et les contextes d’exécution sont vérifiés avec les actes directs. Ainsi, un déplacement incompatible pendant le film est refusé avec état intact. Une candidature qui introduit une plage de travail incompatible laisse la vacance et l’engagement intacts. La garde partagée passe par `agenda.reserve` sur une offre `care` consentie. L’achat de garde du premier profil P07 relève de sa propre sauvegarde. Les annulations gratuites utilisent `agenda.cancel`, selon les mandats et les offres d’EXP-09A.

## Relais aval

| Consommateur | Preuve et prémisse restante |
| --- | --- |
| EXP-09B, circuit confirmatoire | Apparier les occurrences de réservation et d’exécution avec les avis réellement reçus. Le scénario de référence est instrumenté. Les sessions consenties, l’attribution par le participant et la lisibilité humaine relèvent du protocole EXP-09B. |
| IMP-02 et intégration V1 | Reprendre ce propriétaire D, ses bilans en jetons et ses refus. Raccorder le foyer aux autorités d’instance E, F et de soins selon leurs contrats. La disponibilité clinique, le logement d’instance et le stock F livré à une personne attendent ces liaisons. |
| Intégration de production | Qualifier le droit situé de consentir et de recevoir, le départage de propositions contemporaines, l’annulation payante et la reprise après perte de contexte. Le statut catalogue du loisir reste candidat dans G5. |

## Rejeu

Depuis un clone HTTPS complet, depuis la racine du dépôt, définir `v` comme un répertoire neuf de vérification. La preuve EXP-09A vérifie les invariants de la course SQLite même si le gagnant varie. Les témoins déterministes du profil partagé et ceux du foyer historique se comparent octet par octet.

```sh
a=audit/implementation/P11-ENGINE-03/shared-profile
g=audit/evidence/lh-run-P11-v1-2026-12-21
e=audit/implementation/shared_agenda
sha256sum -c "$a/manifest.sha256"
python -B "$a/verify_inputs.py" > "$v/inputs.json"
cmp "$v/inputs.json" "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > "$v/g5.json"
cmp "$v/g5.json" "${a%/*}/g5-verify.json"
P11_EMBODIED_EVIDENCE="$v/new.jsonl" P11_HOUSEHOLD_EVIDENCE="$v/old.jsonl" \
  P11_SHARED_AGENDA_EVIDENCE="$v/exp.jsonl" python -B -m unittest discover -s tests -v
cmp "$v/new.jsonl" "$a/witnesses.jsonl"
cmp "$v/old.jsonl" "${a%/*}/witnesses.jsonl"
python -B "$e/verify_witnesses.py" "$v/exp.jsonl"
```
