# Lost Humanity — EXP-08 v1

**D3 intégré reste ouvert et non ratifiable, y compris dans le périmètre visé par EXP-08.** Le contrôle des prémisses a retrouvé une référence Python et des preuves natives partielles. Les sources épinglées ne fournissent pas le même circuit causal admissible et exécutable dans les deux profils, avec horloge, codec, conversions, tirage et distribution consommée, checkpoint, journal et vue. Aucun bras expérimental n’a été exécuté.

G4 v1 classe EXP-08 `BLOCKS_VALIDATION | DEFERRED_IMPLEMENTATION` et garde le test à `FUTURE_TEST`. G5 confirme ce statut et place la tâche après `P11-ENGINE-02`. Le relevé des références GitHub ne contient ni branche de ce lot ni branche du portage EXP-08 prévu par G5. [Ligne P10](sources/EXP-08.csv) · [Extrait du DAG G5](sources/P11-EXP-08.json)

## Ports et responsabilités

| UID G2 v2 | Ancrage G4 | Autorité |
| --- | --- | --- |
| `p02:0e51afcfd1890036` | `35a:variables:commun.engagements`. `F.reserve`, `F.delivery` sont des ancrages de fixture. | Canonique. Relation ou enregistrement identifié, parties et intervalle, une autorité logique par clé et intervalle. Le propriétaire d’instance du circuit commun reste à documenter. |
| `p02:82ebeee0068e4859` | `35a:variables:commun.observations_disponibles[agent]`. `C.receive` est un ancrage de fixture. | Canonique. Lier le porteur et le propriétaire à l’agent indexé. Distinguer auteur, émetteur, récepteur, droits et audience. La vue autorisée s’appuie sur la réception effective. |
| `p02:c8710fd8bfccdb1e` | `35h:instrument:I1`. Rejeu à code et manifeste fixés. | Audit et protocole. Lecture passive sans autorité sur le monde, le temps ou les tirages. |

G1R fixe les règles de liaison et de commit. P03 fournit l’horloge de référence `P03R.time.int64-us.v1`, le profil RNG historique `P03.v2.0-candidate` et le profil de tests de frontière distinct `P03R.rng.sha256-framed.v1`. Aucun des deux profils RNG ne désigne à lui seul la chaîne native intégrée. P08 qualifie la persistance et des morceaux natifs, dont un résultat renormalisé côté Python. P07 qualifie l’attente et la réception dans son propre banc. [Verrou des sources](input_lock.json) · [Prémisses](evidence/prerequisites.json)

## Préférences et preuves

P10 ne demande aucune préférence supplémentaire pour un contraste borné qui exerce une politique déjà déclarée. La priorité `order-b` avant `order-c` appartient au banc marché P05-J. Elle n’est pas transférable à la vacance P07. Si le circuit finalement fourni impose de résoudre cette vacance, `PREF-01` et la preuve de politique d’instance restent requises. `PREF-02` et `PREF-03` portent sur de futurs choix de prise en main et de déploiement.

Les résultats historiques sont indexés avec leurs octets, leur empreinte et leur provenance. Le paquet conserve les témoins positifs, le contre-exemple de la vacance, les résultats bruts pertinents et les échecs historiques sélectionnés. Les fichiers sources de P03, P07, P08 et P09 restent accessibles à leurs commits. [Index des preuves](input_lock.json) · [Critères de rejet](preregistration.md)

Le [reçu de porte](gate_receipt.json) enregistre zéro exécution, zéro nouveau témoin et zéro participant. La [décision](decision_register.jsonl) et les relais [P10](handoffs/P10.json) et [P11](handoffs/P11.json) maintiennent l’ouverture dans le dossier publié.
