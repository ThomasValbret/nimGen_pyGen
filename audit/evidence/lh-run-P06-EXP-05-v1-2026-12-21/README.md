# LOST HUMANITY — Complément discriminant EXP-05 v1

Les relectures indépendantes de l’orchestrateur ont vérifié 27 entrées de P10 et 79 de P11. Les trois preuves épinglées dans la ligne EXP-05 correspondent aux tailles et aux empreintes publiées. La ligne originale est préservée avec son en-tête dans `evidence/EXP-05.source.csv`. Le verrou indique le commit, le blob, le chemin, la taille et l’empreinte des pièces consultées.

| UID de P10 | Objet et qualification |
| --- | --- |
| `p02:4480fbe28c4f44fd` | `individu.competence_effective[competence]`, protégé. `B.learning` ancré en banc, règle de validité d’instance ouverte. |
| `p02:37c2eff01b3b7698` | `extension.activites_executees[personne]`, dépendance conservée. `D.activity` et `I.practice` ancrés en banc, propriétaire du journal et liaison d’instance ouverts. |
| `p02:e550a13e26388f36` | ARC-T-012, automatisation flexible d’atelier, candidat. |
| `p02:07bfcd3e39a9b432` | ARC-T-016, logistique conteneurisée intermodale, candidat. |
| `p02:1296b188d9b5e2a1` | Port candidat d’accélération de l’ARC-T-016, traçage et automatisation conditionnels, rattachement différé. |

| Port → candidat | Rôles documentaires | Conditions et observables P06 |
| --- | --- | --- |
| `p02:530816831921809e` → atelier | F atelier, H état de l’actif | Opération pilotée et mesurée dans sa fenêtre. Mise en service et série. Pièces/heure et tolérance. Répétabilité et fonctionnement dégradé à prouver. |
| `p02:01ec15fe0a1cea05` → atelier | F intégrateur, H entretien | Vision ou matériaux propres à la tâche. Essais de série. Temps de cycle et fraction de rebut. Coût et qualité à tâche fixée à documenter. |
| `p02:c3f3ad10b1216e42` → terminal | H garde et passage, F réservation, G normes | Interfaces compatibles et manutention effective. Réservation, transfert et arrivée. Conteneurs/heure, tonnes et créneaux. Compatibilités et congestion à documenter. |
| `p02:1296b188d9b5e2a1` → terminal | H terminal, F exploitant | Automatisation et traçage conditionnels. Obligation engagée et transferts. Fraction traçable et durée. Effet isolé sous interruption et congestion à établir. |

Les quatre identifiants d’arc de P11, les locateurs G2 et les états de liaison se trouvent dans `evidence/contract_extracts.json`, avec les décisions G4-D02/D05. P05-J consigne `P05-J-OPEN-I-FOLLOW-ON` sur `prior_skill_for_follow_on_view / enrolled_place`. P05-I-C1-D01 exige des droits et compétences effectifs de leurs propriétaires. Dans le circuit historique, I réserve et porte la pratique, B détient le score d’apprentissage, G donne le droit à la date d’effet et D journalise l’activité. Les autres entrées G4 (fournisseur, mandat, équipement, preuve, service) restent à établir pour l’instance d’EXP-05.

## Témoins et résultats

- Dans le témoin positif P09, `second-seat` porte une réservation de 6 à 9, la place est en version 2 sous `I@compact` (epoch 1), et B passe de 1/2 à 2/3 en version 2 après `second-practice`. Le seuil 2/3 appartient au banc G4-D02. Dans les témoins négatifs, l’absence d’inscription, la compétence périmée et le droit révoqué conduisent respectivement à `new_enrollment_required`, `stale_skill` et `practice_unavailable`, avec service indisponible. Les reçus historiques couvrent aussi la répétition d’occurrence. [Bruts](evidence/p09/learning.json) · [Reçus d’apprentissage](evidence/p09/learning-receipts.extract.json)
- P06 a comparé le facteur 5/4 et le contrôle à 1 sur les mêmes paramètres et graines du banc. Le rapport conserve le témoin sans exposition et la trace des 1 248 lectures de compétence périmées du pilote initial. [Rapport P06](evidence/p06-complement-composition.md) · [Bruts appariés](evidence/p06-terminal-paired.json)
- Les échecs techniques historiques P09 portent sur un module manquant et sur le tri de l’inventaire. [Tentative 1](evidence/p09/historical-run-01.log) · [Tentative 2](evidence/p09/historical-run-02-error.json)
- Le préenregistrement fixe les critères de rejet. Le reçu indique zéro bras exécuté, zéro résultat expérimental nouveau et aucune nouvelle étude scientifique ni playtest. Le collecteur de prévol a corrigé une lecture de champ facultatif avant le contrôle documentaire final. [Préenregistrement](preregistration.json) · [Reçu du prévol](gate_receipt.json)

La décision et les relais portent le blocage ciblé. [Décision](decision.md) · [Relais P10](handoffs/P10.json) · [Relais P11](handoffs/P11.json)
