# Lost Humanity — P07 — Complément discriminant EXP-09 v1

**Décision A pour les deux volets. EXP-09A et EXP-09B sont ouverts et non ratifiables sur les pièces disponibles.** Le contrôle des prémisses a été effectué sur G4 v1 et G5 v1. Le [préenregistrement](preregistration.md) fixe les critères de rejet qualitatifs. Le [reçu de porte](gate_receipt.json) enregistre zéro exécution et zéro participant.

| Volet | Périmètre G4 | Prémisse constatée | Décision |
| --- | --- | --- | --- |
| EXP-09A | P07 et intégration. `D.activity`, `D.care`, réservation, annulation, réception et consentement. | Il manque une autorité de réservation versionnée commune à SocialWorld et à l’agenda. Le pilote navigateur conserve deux états séparés sous une seule révision SQLite. Le propriétaire, les correspondances d’instances et les règles métier de concurrence, d’annulation et de suite ne sont pas établis pour un circuit commun. | `BLOCKS_ACTIVATION` et `DEFERRED_IMPLEMENTATION`. Le loisir reste candidat et les deux preuves gardent leurs domaines propres. |
| EXP-09B | P07 et participants. I3, I4, I6, I8, séances et télémétrie. | Les scènes « ordinaire » et « garde tardive » et le protocole sont disponibles. Aucune séance avec des participants réels et consentants n’est documentée. G4 ne fixe aucun seuil humain universel. | `BLOCKS_VALIDATION`. La lisibilité exploratoire reste à qualifier. Les instruments demeurent des éléments de contexte sans autorité causale et le pilote ne conditionne pas la sélection générale. |

## UID, autorités et versions

| Ancrage | UID G2 v2 | Autorité ou rôle |
| --- | --- | --- |
| Registre de soins du foyer, pour A et B | `p02:ede5e5ed5ccb6386` | Teneur du registre de soin, propriétaire candidat. D organise les soins, A porte l’effet différé sur sa propre clé. |
| Calendrier des opérations | `p02:e7f1ff88abbdfe9c` | Agenda du porteur, propriétaire candidat par personne et créneau. |
| Activités exécutées de la personne | `p02:37c2eff01b3b7698` | Journal d’activité, propriétaire candidat par personne et occurrence. |
| Observations disponibles de l’agent | `p02:82ebeee0068e4859` | Registre de réception, propriétaire candidat par agent, source et occurrence. La matrice G4 relie cet ancrage à `C.receive`. |
| I3, I4, I6, I8 | `p02:c8710dd8bfccd7b8`, `p02:c87114d8bfcce39d`, `p02:c87112d8bfcce037`, `p02:c87108d8bfcccf39` | Le protocole et l’audit détiennent les instruments. Le catalogue G2 leur attribue `audit_only`. |

G5 donne une autorité de production nulle pour les quatre ancrages d’instance ci-dessus. G1R exige une seule autorité logique de commit par clé et intervalle, des droits et mandats distincts et une réception traçable. Les décisions G4-D05 sur la qualification des preuves, G4-D04 sur la vacance disputée et P07-V2-D01 sur le stockage local restent applicables dans leurs domaines. Les [contrats G2](sources/G2-contrats-EXP-09.jsonl), les [autorités G5](sources/G5-autorites-EXP-09A.jsonl) et les [lignes P10 originales](sources/G4-EXP-09.csv) conservent les champs exacts.

Entrées épinglées au [verrou](input_lock.json) : G4 v1 scellé à `61d00c0d6e946a4047dae414fa35951419aeda2a`, reçu P10 à `a16c7b633a36636413e32075dd2dc3dc336402ed`, G2 v2 à `94fd654febe73f0c54c094fbd17e37aec80f8662`, P07 v2 consolidé à `0dc70931f74758664d29ddd1b7a507c589bfb422`, reprise P07 à `fbc61186086e2ac2f96e385be7e7a15631e17f28`, P09 à `edfc153789c692d519543bba7b70b190cb751e46` et G5 v1 scellé à `218da050bf0c65ccf1afaca51d7c3493fe75d5c0`. La vérification a rapproché les quatre références de preuve de P10 par chemin, taille et empreinte, les huit UID par G2/G4, et les ouvertures par G4/G5.

## Témoins et limites

- **Positifs historiques.** Le banc d’agenda P05-J/P07 admet un film hors conflit et conserve le coût dans ses comptes. P09 a obtenu un fichier d’agenda identique. Le prototype P07 a 37 contrôles techniques réussis, dont la reprise de la garde au même profil et la conservation du hash de SocialWorld après admission dans l’agenda. Ce dernier contrôle documente l’indépendance causale des deux circuits actuels. [Agenda brut](evidence/historical/P07-agenda-raw.json) · [Contrôles de reprise](evidence/historical/P07-browser-qualified.json)
- **Négatifs historiques.** L’agenda refuse le film en cas de travail tardif ou de concurrence avec la garde. Il conserve son état lors des refus de droits, de consentement ou de ressources testés. La journalisation navigateur conserve le hash causal et laisse les mesures humaines à leur valeur absente. [Agenda brut](evidence/historical/P07-agenda-raw.json) · [Trace synthétique](evidence/historical/P07-browser-synthetic.jsonl)
- **Échec historique préservé.** La tentative navigateur 01 a échoué sur l’affinité de thread SQLite et s’est terminée par un timeout Playwright. Le journal et ses résultats partiels sont conservés. [Journal](evidence/historical/P07-browser-attempt-01.log) · [Résultats partiels](evidence/historical/P07-browser-attempt-01-raw.json)

Les 24 trajectoires SocialWorld et les bases historiques conservent leurs locateurs Git et empreintes d’origine dans le verrou. La revue a porté sur les documents, les contrats et les preuves existantes. Aucun test ni rejeu scientifique nouveau, et aucun seuil humain déduit de la télémétrie synthétique.

Les relais [P10](handoffs/P10.json) et [P11](handoffs/P11.json) portent l’état des deux ouvertures. Voir [décisions](decision_register.jsonl), [manifeste](manifest.json) et reçu de publication sous `audit/orchestrator-receipts/P07-EXP-09-v1-2026-12-21/` sur la branche dédiée.
