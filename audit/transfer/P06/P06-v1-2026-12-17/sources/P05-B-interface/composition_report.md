# P05-B v1 — Composition et non-régression

| Contrôle | Résultat | Portée |
|---|---:|---|
| Domaines des sorties P05-B dans la représentation reconstruite P04x | 32/32 exacts | UID, type, couche, identifiant source et domaine |
| Occurrences P05-B dans les ports P04 v2 | 97/97 | Triplets mécanisme / rôle / UID, dont 19 projections |
| Lectures et écritures P05-B dans la reconstruction P04x | 78/78 | 48 lectures et 30 écritures, au niveau schéma |
| Entrées d'adaptateur G1R | 72 ouvertes | Les contrats font toujours état d'une adaptation substantielle et n'établissent aucune autorité d'instance |
| Non-régression v1 reprise sur G2 épinglé | 21/21 | Reçu identique à la livraison v1, sur kernels et fixtures |
| Nouvelle grille d'actualisation | 3 × 133 valeurs | Probabilités, monotonie, somme à 1 et garde synthétique distinct |
| Rejeu de l'ajustement | 3/3 fichiers identiques | Même pile Python/Numpy/SciPy |

Le rapprochement de ports est documentaire. P04 v2 conserve les 19 projections au niveau schéma. La reconstruction P04x expose les lectures et écritures utilisées ici. Les tests G1R d'instance, d'exécution, de raffinement R2 et de D3 restent ouverts. La nouvelle source d'essais n'apporte aucun champ d'autorité, aucune liaison transfrontière et aucun témoin d'une action de joueur. Les reçus des autres lots restent cantonnés à leur propre portée. [Entrées et résultats détaillés](tests/upstream_checks.json) · [Non-régression](tests/historical_delta.json) · [Fixture](fixtures/composition_fixtures.json) · [Rejeu](tests/replay.json)
