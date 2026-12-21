# Lost Humanity — P05-A/D — EXP-02 v1

**Décision : maintien ouvert.** La boucle propriétaire de réévaluation du besoin reste bloquée pour l’activation et la validation. Le contrôle des prémisses a identifié la loi A et le raccord de durée D encore ouverts au niveau de l’instance. Les quatre bras d’EXP-02 n’ont pas été lancés.

## Mandat et autorités

L’entrée exacte d’EXP-02 est conservée dans [`evidence/unresolved_experiments_EXP-02.csv`](evidence/unresolved_experiments_EXP-02.csv). Son statut source est `FUTURE_TEST`. Le contraste autorisé compare effet utile, effet nul, annulation et nouvel épisode à accès, ressource et fenêtre fixes. Il doit conserver la demande indépendante, le bilan et la date. H/E intervient si l’accès dépend du transport ou de la présence. La décision visée est l’admission de la boucle propriétaire dans les cas démontrés.

| UID G2 | Ancrage et rôle | Autorité constatée |
| --- | --- | --- |
| `p02:0f4a5fc1277326d9` | `individu.besoin_actif[besoin]`, vue historique à quatre régimes | G2 la protège comme vue. `A.need.out.declared_assistance_need` part d’un déficit déclaré dans P05-J. Le producteur du retour après effet reste à lier et la vue reste en lecture seule. |
| `p02:99158f290e8f7625` | `individu.integrite_organe[organe]`, ancrage de `A.effect.out.body_after_effect` | G2 préserve l’autorité canonique. A porte l’état corporel et l’effet dans le banc, avec transfert vers `A@compact` observé chez P09. Le producteur et la définition opérationnelle de la mesure d’organe restent ouverts en instance. |
| `p02:ede5e5ed5ccb6386` | `foyer_equipage.registre_soins`, ancrage de `D.care.in.care_demand` et du créneau | D organise l’acte, la couverture et l’engagement d’agenda dans le banc. L’instance du registre canonique et le contrat de durée consécutive à la réévaluation restent ouverts. |

P05-J observe `A.need.out.declared_assistance_need → D.care.in.care_demand`, puis dans le cas admissible `D.care → A.care → A.effect.out.body_after_effect`. Le retour de ce dernier port vers `declared_assistance_need` est `P05-J-OPEN-CARE-RETURN`. Le détenteur de chaque clé à l’instant du commit doit être prouvé conformément à G1R. Besoin, soin, créneau et preuve comptable gardent des identités distinctes.

## Contrôle des prémisses

- **A.** P05-A v1 au commit `3a3dff9df55066be1287bedd8a64058341e0e842` conserve l’opérateur de vue. Les opérateurs `care_proposal`, `delayed_effect`, `emax` et `regime_step` fournissent des témoins génériques ou synthétiques. Le registre A garde ouvert le binding de la vue et de l’intégrité d’organe. Les sources examinées ne définissent pas de fonction d’instance autorisée reliant un état d’organe après soin à une demande datée, avec seuils et identité d’épisode. Les projections historiques `worldfit/game_links.py` restent dans leur profil existant.
- **D.** P05-D v1, archive restaurée au commit `581bd2ed2cb22ae321a51f27fda6fc123234a65b`, conserve `care_tasks` et `allocate_exact`. `care_tasks` reçoit des déficits et une durée par unité issue d’un gabarit explicite. Le registre D garde ouvert le binding du soin. Le gabarit P09 d’une unité par demande est une donnée de banc. Il reste à qualifier le lien entre la demande réévaluée par A, la règle de durée D et la fenêtre effective.
- **Préférences.** Les trois préférences G4 concernent la vacance disputée, le degré d’autonomie hors pilote et le déploiement. Aucune ne conditionne le contraste à accès et mandat fixes. Les règles métier de soin réellement utilisées, dont consentement, qualité, compétence et conséquences de l’annulation, doivent provenir du profil propriétaire. Leur provenance reste à établir pour cette instance. Aucun choix de règle, coefficient ou seuil pour combler les lacunes n’a été effectué.

## Témoins préservés

Le brut historique P09 est archivé à l’identique. Dans `effective`, l’effet `care/1111/9` est enregistré à 5 000 000 µs et le nouveau créneau D va de 6 à 7 dans les unités du banc. `route_blocked` garde le refus `capacity` et le besoin non couvert. `before_effect` relève d’une coupure de lecture antérieure à l’effet. Ces deux contrastes gardent un créneau de 6 à 8. Les trois résultats conservent une demande indépendante. L’adaptateur P09 ferme la demande initiale sur présence du reçu, via `old_open = int(not effects)`. Le contraste historique entre accès disponible et accès bloqué et la lecture avant échéance ne documentent ni un effet nul à accès fixe, ni l’annulation, ni un épisode distinct. Ces résultats conservent leur portée de preuve comptable et d’agenda.

Les 9 fichiers G4 relus correspondent aux empreintes du reçu de publication P10. Les deux pièces de preuve de la ligne EXP-02 correspondent aux tailles et aux SHA-256 qui y sont publiés. [`input_lock.json`](input_lock.json) fixe les commits, chemins et empreintes des sources. [`preregistration.md`](preregistration.md) fixe les rejets structurels, les témoins attendus et les paramètres à épingler avant exécution. Le dossier contient les résultats historiques disponibles et le constat de blocage, avec zéro nouveau résultat brut et zéro échec de bras.

Les sources et règles historiques restent applicables dans leur portée. G4-D05 gouverne la distinction entre inventaire, disposition, activation et validation. Le relais P11 porte le blocage sur la boucle et laisse poursuivre la sélection indépendante. Le seuil de reprise se trouve dans [`handoffs/P10.json`](handoffs/P10.json). Le document constitue un contrôle documentaire. Une éventuelle nouvelle étude scientifique substantielle requiert deux passes distinctes, et tout playtest humain requiert des participants réels et consentants.
