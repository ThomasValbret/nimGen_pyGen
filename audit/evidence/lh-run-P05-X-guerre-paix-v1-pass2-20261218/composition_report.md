# Composition et non-régression P05-X v1

La chaîne pilote compose des stocks fictifs, un parc civil observé, un minimum de capacités en série et une lecture du graphe d’accès. Elle conserve le stock et sépare la disponibilité du service de son accessibilité. Les tests de la passe 2 passent sur ces fixtures. L’intégration au runtime est ouverte.

| Intervention de fixture | Capacité de service | Temps du quartier A | Temps du quartier B |
| --- | ---: | ---: | ---: |
| Référence | 2 | 5 | Inaccessible |
| Réparation locale, stock 2 → 5 | 5 | 5 | Inaccessible |
| Dépendance de service indisponible | 0 | Inaccessible | Inaccessible |
| Parc sans disponibilité | 0 | Inaccessible | Inaccessible |
| Liaison fermée après réparation | 5 | Inaccessible | Inaccessible |

Les capacités ont la même unité fictive par période. Les temps utilisent une durée fictive. La capacité conservée après fermeture de la liaison décrit le service lui-même, tandis que le quartier perd son trajet. Les scénarios consomment chacun un snapshot distinct. La constitution d’une vue d’actifs refuse un doublon d’identité. Le routage est indépendant de l’ordre des arêtes. Les traces exactes sont dans `results/results.json`.

La vérification fait varier la confiance de 2 à 4 points à état antérieur égal. Une rupture explicitement donnée l’abaisse à 1. À vérification inchangée, un état antérieur plus élevé porte la sortie à 5. Ce sont des effets internes aux fonctions sur données synthétiques. Aucun effet de la capacité urbaine sur la durée réelle d’un accord n’a été estimé.

Les trois choix de jeu conservent leur état local. Les coûts en jetons n’écrivent ni la capacité ni le réseau. La possibilité d’agir dépend de la réserve de jetons et le résultat symbolique de médiation dépend du consentement de la fixture.

## Contrôles exécutés

- 7 tests du pilote et un rejeu identique octet pour octet exécutés par `lh.py run`.
- 135 tests de worldfit au commit `9307df9`, Python 3.12.14 avec NumPy 2.3.5 et SciPy 1.17.0, code parent isolé.
- 18 tests de l’orchestrateur au commit `7eca9bb` avec la déclaration locale du lot, dont le contrôle Nim avec Nim 2.2.6. Le pilote métier est en Python.
- Les rôles G2 et les autorités proposées sont relus sans promotion. Les composantes SCC restent candidates. Aucun coarsening/lifting, budget R2/D3, raccord RNG ou accord de propriété d’instance n’est certifié.

Les décisions locales D01–D03 concernent le décompte sans doublon, l’isolation du coût ludique et la distinction capacité–accessibilité. Les décisions G1R continuent de s’appliquer aux éventuels raccords futurs.
