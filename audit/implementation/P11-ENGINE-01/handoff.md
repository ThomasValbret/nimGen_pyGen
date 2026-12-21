# Relais P11-ENGINE-01

Le profil de référence relie les cinq producteurs à une frontière d’engagement commune. Les versions d’état, les autorités et les reçus de transport sont accessibles aux consommateurs du DAG. Le [reçu](receipt.json) délimite la validation et les [contrats](instance_contracts.json) donnent les dix UID, les ports et les prémisses ouvertes.

## Interface

Créer un `WorldPorts` avec les clés, les propriétaires, leurs périodes d’effet et les états des ports. Pour écrire, enchaîner `propose`, `resolve`, puis `engage` avec les ticks du planificateur. `Receipt` expose l’occurrence, les dates, les autorités, les versions lues et le résultat. `receipt` récupère une occurrence du journal. `notify` livre le fait après commit et `observe` filtre les faits par audience et date. Relire la version via `read` après un conflit et reconstruire la proposition à partir de la version courante. `balance` et `presence` sont des lectures passives.

D réserve un créneau déclaré. G vérifie droit, juridiction et mandat. F engage une réserve de marché, avec bilans séparés par devise et par bien. H engage et avance le trajet. E applique un départ ou une arrivée à partir du reçu H lié à l’identité, à la destination et au trajet. La reprise locale permet de continuer le trajet avec la progression de H et le transit de E conservés. Une arrivée change la présence. La résidence reste l’état du registre E et l’appartenance institutionnelle exige son propre contrat.

| Consommateur du DAG | Interface et prémisse aval |
| --- | --- |
| `P11-ENGINE-02` | `reserve_order`, reçu H d’arrivée, versions de G et de F. Lier la livraison et son règlement, et exercer les circuits de formation dans leur propre lot. |
| `EXP-01` | Agenda et droit versionnés. Fournir l’UID de l’action d’instance et la règle sourcée d’attribution et d’égalité pour une vacance disputée. |
| `EXP-02` | Créneau et mandat versionnés. Fournir l’autorité A, le droit, la durée et la loi de réévaluation. |
| `EXP-03` | Dates d’effet et de réception du mandat et occurrences versionnées. Lier l’autorité et la juridiction du second acte via ses autres prérequis. |
| `EXP-04` | Transit de référence, reçu H daté et présence E. L’activation exige encore l’engagement H réel, le propriétaire d’instance, la reprise cible et la règle et le mandat d’établissement. |
| `EXP-05` | Pour la branche conditionnelle `RUN_OWNER_PORT_CONTRAST`, réutiliser les versions et les refus sur le port choisi. Conserver les arcs documentaires ouverts. |
| `EXP-07` | Utiliser l’état détaillé et ses bilans pour définir le contraste d’intervention et la comparaison des représentations. |
| `EXP-09A` | Lier l’autorité de l’agenda au `SocialWorld` dans le profil cible et réunir les autres prérequis. |
| `IMP-01` | Le journal P08 fournit une référence locale. Déterminer le backend et les conditions du profil cible avant déploiement. |

## Vérification

Depuis la racine du dépôt, disposer des commits indiqués dans [sources.json](sources.json). Les références de preuve peuvent être récupérées par SHA indépendamment des branches d’implémentation.

```sh
python -B audit/implementation/P11-ENGINE-01/verify_inputs.py
python -B audit/evidence/lh-run-P11-v1-2026-12-21/scripts/verify_g5.py --package audit/evidence/lh-run-P11-v1-2026-12-21
sha256sum -c audit/implementation/P11-ENGINE-01/manifest.sha256
python -B -m unittest discover -s tests -v
```

Définir `P11_PORT_EVIDENCE` avec un chemin neuf pour régénérer les témoins bruts. Le test de concurrence enregistre les deux issues et le bilan indépendamment de l’ordre des écrivains.
