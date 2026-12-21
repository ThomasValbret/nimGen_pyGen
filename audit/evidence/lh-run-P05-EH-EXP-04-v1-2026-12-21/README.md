# LOST HUMANITY — Complément discriminant EXP-04 v1

Propriétaire du complément P05-E/H, avec P05-G comme propriétaire métier de la frontière des droits et mandats. Le registre G4 publié inscrit « P05-E/H et G » pour EXP-04.

Le contrôle documentaire a vérifié la publication P10 via l’orchestrateur, puis a rapproché la ligne EXP-04, le registre d’ouvertures, la matrice et le relais P11. Les 27 entrées de la publication ont été relues avec le reçu P10. Les deux preuves nommées par la ligne ont la taille et l’empreinte attendues. `input_lock.json` indique les SHA de commit et de blob, les chemins et les empreintes des pièces consultées. `evidence/EXP-04.source.csv` conserve l’en-tête et la ligne Git à l’octet près.

| UID P10 | Objet G2 | Ancrage |
| --- | --- | --- |
| `p02:1b9cf62c958846ab` | `individu.itineraire_engage` | `H.dispatch`, protégé |
| `p02:d51686138d7fae0e` | `individu.position` | `H.advance` et `E.present`, protégé |
| `p02:fb958233a4dcb932` | `extension.registre_localisation_garde[objet]` | `H.dispatch` et `H.advance` |
| `p02:979224b8110e7840` | `commun.membres[collectif]` | Ancrage `E.present`, appartenance institutionnelle distincte |
| `p02:515ebedd4362d532` | `commun.residents[territoire]` | Projection M21 depuis des sources canoniques |

M04 (`p02:d4320d7a55dbe196`) couvre départ réservé, progression et arrivée physique. M21 (`p02:d42b867a55d69083`) couvre départ, accueil et établissement. L’établissement peut proposer une mise à jour distincte du graphe de résidence `p02:22614700755ab164`, qui figure au contrat M21 sans être un sixième UID de la ligne EXP-04. `G.right` est une dépendance métier de P05-J, rattachée aux droits `p02:88e84635d2192ff1` et mandats `p02:ae008fee71b920e4`.

## Preuves historiques

- `evidence/p09/population.json` contient le transit de `r1` au tick 1, sa présence en S et sa résidence en N au tick 3, puis l’établissement en S au tick 4. Les deux résidus de résidence valent zéro. Les événements d’entrée, de départ, d’arrivée et d’établissement proviennent du banc E.
- `evidence/p05j/P09.json` donne les ports du banc `P05-J.reference.v1`. Les ancrages et les autorités ouvertes sont extraits dans `evidence/contract_extracts.json`.
- `evidence/p05h/transport_trace.json` conserve les trajectoires H du banc de transport. Les effets de fermeture et de réouverture relèvent de ce banc et de ses unités.
- Les bruts E dans `evidence/p05e/` conservent les refus, dont l’arrivée sans trajet et l’établissement invalide, les reçus de frontière et l’échec initial `historical_stock_balance` (75/76). Le reçu ultérieur indique 76/76 et `PASS_FIXTURE_ONLY`. Ces contrôles sont historiques.

## Exécution et vérification

Le reçu de porte enregistre la décision de prévol. Aucun bras EXP-04 n’a démarré. Les dates, clés et versions propres à l’instance attendent les pièces P1 à P4 décrites dans la décision. Le fichier `preregistration.json` fixe les critères de rejet à appliquer avant l’exécution éventuelle. Aucun nouveau résultat brut, incident d’essai, travail de recherche ou playtest n’a été produit.

Pour vérifier l’origine des copies, comparer leur SHA-256 et taille aux références d’`input_lock.json`, puis relire les blobs avec `git show COMMIT:CHEMIN`. Pour vérifier l’ensemble après dépôt, lancer `python -B lh.py verify-publication CHEMIN_DU_REÇU` depuis l’orchestrateur épinglé à `7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab`. Le reçu GitHub est publié à côté du paquet, dans `audit/orchestrator-receipts/P05-EH-EXP-04-v1-2026-12-21/` sur la branche dédiée.
