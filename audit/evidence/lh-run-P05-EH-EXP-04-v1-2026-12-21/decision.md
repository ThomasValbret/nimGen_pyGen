# LOST HUMANITY — EXP-04 v1 — décision de maintien du blocage

**Décision visée.** L’activation du raccord H/E dans le circuit migration, transit, arrivée et établissement reste **non ratifiable**. EXP-04 conserve la classe G4 `BLOCKS_ACTIVATION` et le statut d’exécution `FUTURE_TEST`. Le 21 décembre 2026, la vérification des prémisses a arrêté le complément avant le premier essai. [Entrée EXP-04 et matrice G4](https://github.com/ThomasValbret/nimGen_pyGen/tree/61d00c0d6e946a4047dae414fa35951419aeda2a/audit/evidence/lh-run-P10-v1-2026-12-21)

## Prémisses d’instance

| Prémisse | Constat documentaire | Pièce nécessaire |
| --- | --- | --- |
| P1 — Engagement H | Le port `H.dispatch` appelle `Transport.admit` pour une obligation valide et un chargement typé dans le banc P05-J. Le brut P09 crée `move` directement via E et qualifie le départ H/E de production d’ouvert. | Un engagement de migration émis par H sur les deux sites, avec identités de la personne, du trajet et de l’occurrence, itinéraire, garde, départ et échéance datés, unité de temps et version. |
| P2 — Autorités | P05-E-D02 exige un seul commettant logique par clé partagée M04/M21. P05-H-D08 attribue à H l’achèvement physique et à E la décision de migration, tout en laissant ouverts l’autorité d’instance sur position et itinéraire et le raccord de garde. Les quatre lignes P05-J correspondantes portent `production_owner: null`. | Les clés propriétaires par instance, leurs versions et périodes d’effet, et l’arbitrage unique des propositions M04/M21 pour la position, la garde et l’itinéraire. |
| P3 — Reprise H → E | `H.advance` expose progression ou arrivée. `E.present` calcule présence et résidents à partir de l’arrivée et de la résidence. Dans le circuit de soin P05-J, le trajet porte un kit et la position de la personne est projetée dans une copie. G4-D01 couvre la reprise F/H de la commande `settle:o1`, avec son propre périmètre. | Une coupure en transit qui reprend l’engagement H avec ses clés, sa version, sa progression et son échéance, puis une interface E liée au reçu H daté sur la même occurrence. |
| P4 — Établissement | P05-G laisse l’autorité d’instance ouverte. Le port `G.right` du banc P05-J traite droits, mandat et temps d’effet. Le brut P09 passe `authorized: true` à `settle`. P05-E-A02 laisse ouverte la convention de résidence applicable selon la juridiction. | La règle d’établissement applicable aux sites, l’autorité émettrice, la preuve du mandat et sa version, sa période d’effet et les conditions distinctes d’appartenance. |

Les préférences explicites de P10 concernent la vacance disputée, la prise et la délégation, et le déploiement. EXP-04 dépend de la règle de résidence du propriétaire métier pour l’instance exercée. Une source G applicable suffit si elle prescrit cette règle. En l’absence de source, l’arbitrage reste au propriétaire métier. Le mandat de lancer EXP-04 ne fournit pas cette règle. [Dossier d’arbitrage G4](https://github.com/ThomasValbret/nimGen_pyGen/blob/61d00c0d6e946a4047dae414fa35951419aeda2a/audit/evidence/lh-run-P10-v1-2026-12-21/ratification_packet.md)

## Portée et révision

P10 peut rouvrir l’activation après fourniture conjointe de P1–P4 et exécution du contraste préenregistré. Le résultat doit établir les dates et les identités exactes, la conservation de la population et de la garde, un effet par occurrence, et des états distincts pour le transit, la présence, la résidence et l’appartenance. Une réussite ne concernerait que l’instance et le profil exercés.

P11 conserve les cinq ancrages, dont position et itinéraire protégés, l’appartenance canonique et la résidence territoriale comme vue dérivée. L’ouverture porte sur l’activation du raccord. Elle laisse les dispositions de sélection indépendantes disponibles. P05-E-D02, P05-H-D08 et les bornes G4-D01/G4-D05 restent applicables dans leurs domaines. Les preuves existantes et leurs versions sont épinglées dans le verrou d’entrées.
