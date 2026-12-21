# Relais P11-ENGINE-00

La frontière de référence se trouve dans `worldfit/world_boundary.py`. Le [reçu](receipt.json) donne la portée d’acceptation, et [les sources vérifiées](sources.json) conservent les six UID, les ports G5 et les décisions applicables. La branche d’intégration est `audit/lh-impl-P11-ENGINE-00-v1`.

## Interface disponible

Instancier `WorldBoundary.create` avec des autorités versionnées, des créneaux, des mandats et des droits explicites. Construire une `Reservation` à partir de la demande et de la version de créneau lue. Le planificateur fournit les ticks de simulation. Appeler `propose`, `resolve` puis `engage`. Le résultat contient l’occurrence, les versions lues, le propriétaire et sa source, les dates de proposition, résolution et engagement, ainsi que l’unité et les deux termes du mouvement de capacité. Un rejeu exact retrouve ce reçu même après échéance. Une nouvelle demande utilise une nouvelle occurrence et la version courante. `Refusal.code` donne le motif d’un refus. En cas de `snapshot_moved`, le planificateur peut retenter la même résolution après une écriture indépendante. Toute lecture devenue périmée exige une nouvelle proposition.

`notify(receipt, tick=...)` livre au récepteur local de façon idempotente. `observe(actor_uid, tick=...)` lit passivement les faits engagés visibles pour cet acteur et cette date. `head`, `balance` et `clock` fournissent les contrôles d’état. Conserver `source_anchor` pour identifier l’état initial attendu à la réouverture. Le Store P08 est repris octet pour octet dans le paquet Python pour exécuter ce profil local.

| Consommateur direct | Interface disponible et condition aval |
| --- | --- |
| `P11-ENGINE-01` | Raccorder les états propriétaires D/F/G/H/E à la frontière versionnée. Établir le calendrier, le droit, la loi et l’autorité d’établissement du profil activé. |
| `EXP-05` | Utiliser le refus et le reçu comme observables d’intervention. Établir la nécessité ou la substituabilité de l’arc choisi et qualifier l’autorité de son port. |
| `EXP-06` | Utiliser l’occurrence et les dates comme références causales. Fournir l’objet ou la dyade, le domaine, la mesure indépendante et l’intervention requis. |
| `META-01` | Exercer son propre contrat de séquence ordonnée et son aller-retour sur une instance autorisée. |
| `META-02` | Établir l’autorité de la relation dans sa juridiction avant de proposer son activation. |

Le profil réserve un créneau et produit un engagement. Le port `extension.activites_executees[personne]` exige le fait d’exécution et son producteur. Les opérateurs historiques de marché, d’activité et de réception gardent leurs instances et leurs qualifications. La concurrence SQLite éprouve le contrôle de version. Les propositions métier concurrentes qui requièrent un choix commun gardent leur prémisse de politique explicite.

## Vérification

Depuis la racine du dépôt, après récupération des refs consignées dans [sources.json](sources.json), exécuter les contrôles suivants.

```sh
python -B audit/implementation/P11-ENGINE-00/verify_inputs.py
python -B audit/evidence/lh-run-P11-v1-2026-12-21/scripts/verify_g5.py --package audit/evidence/lh-run-P11-v1-2026-12-21
sha256sum -c audit/implementation/P11-ENGINE-00/manifest.sha256
python -B -m unittest discover -s tests -v
```

La variable `P11_BOUNDARY_EVIDENCE` permet d’écrire le journal brut dans un nouveau fichier de sortie. L’identité du premier écrivain lors d’une course dépend de l’ordonnancement local. Le contrôle porte sur l’unicité du commit, la neutralité du perdant et le bilan.
