# Décisions et qualification P08 v1

Date 2026-12-18. Instructions 0.0.6. Porte scientifique PARTIAL. La campagne établit des faits de fonctionnement sur les profils techniques qu’elle a exercés. Les paramètres du monde et les fonctions P05 restent épinglés.

## KEEP

- G2 v2 à 94fd654f et ses 158 fiches protégées. Identités, rôles, lacunes et preuves valides conservés.
- G1R à 6cffe91b. P01-D01/D02, décisions de portée P01 et P03R-D01 à D05. Horloge et RNG de référence, autorité, commit, observation et transfert gardent leurs domaines.
- P04-V2-D01 et D02, profils et résultats P04x dans leur portée. R2 reste lié à la classe d’intervention et au domaine.
- P05-J-D01 à D05 dans le banc épinglé à 22e45f18. Pas de nouvelle autorité d’instance de production. Les révisions et preuves des lots sources restent distinctes.

## P08-V1-D01 — Frontière durable du profil de référence SQLite

Statut D. Mode LOGICAL_DELEGATION. Portée limitée au profil expérimenté SQLite local et aux appels de frontière rejoués. Chaque engagement durable doit produire un préfixe complet lié à l’état et prendre en compte, dans la même transaction, les écritures et notices qu’il a créées. Une version périmée ou une réutilisation conflictuelle de l’occurrence est refusée. L’identité de la même occurrence rend le retry idempotent. Les pannes et le rejeu sont vérifiables avec un lecteur neuf. Cette décision qualifie l’exigence d’admission et la preuve du profil de référence. Plusieurs backends et stratégies de checkpoint peuvent la satisfaire.

Justification simulation. Préserver le compte, la progression et le mandat qui autorisent l’effet. Justification jeu. Éviter qu’un rétablissement fasse disparaître une action engagée, change son résultat ou l’exécute deux fois. Révision si un contre-exemple dans la même matrice invalide le préfixe ou si un nouveau modèle d’I/O élargit la surface de panne. Voir les traces et le reçu canonique dans evidence/raw/run-02.

## P08-V1-D02 — Garde des faits et de leur réception à la compaction

Statut D. Mode LOGICAL_DELEGATION. Portée limitée à la compaction de checkpoints et au rappel de la pièce de procédure du banc. Préserver les engagements et la date de réception autorisée tout le long de la compaction. La lecture d’acteur ne change pas la tête causale. Le profil de référence est admis pour ce cas après contrôle de coupure, lecture et détection de corruption. L’alternative qui garde seulement l’état final perd au moins l’accès à une pièce datée dès qu’elle en supprime le contexte. Ce test n’admet aucune suppression de segment causal ni aucune politique de rétention de production. Une enquête portant sur plusieurs branches ou des parents froids exige un test propre.

Justification simulation. La provenance de la réception n’est pas assimilable à la date du fait normatif. Justification jeu. La chronologie du savoir conservée explique quand une décision devient accessible. Révision sur preuve de perte d’audience, d’identité ou de lien causal dans le test correspondant.

## Recommandations et ouvertures

- R. Maintenir les snapshots complets comme oracle et les deltas comme variante. Sur la plus grande forme, le profil delta indexé réduit l’occupation mesurée de 2 691 072 à 421 888 octets, augmente le CPU médian de 473 à 915 ms environ et allonge la reprise de 3,01 à 20,28 ms au point de coupure testé. Le snapshot complet n’exerce aucun delta à ce point, le profil delta en rejoue sept. Une décision de déploiement dépend d’un objectif et du coût des écritures.
- R. Tester un journal de deltas produits à la frontière métier, avec vérification par l’oracle d’état. Le harnais calcule actuellement son diff depuis deux états complets. La part de ce coût doit être mesurée avant tout choix de structure de production.
- R. L’index réduit le coût des requêtes à audience sélective face au balayage sur les fixtures testées. Mesurer coût d’entretien, charge réelle et lecture froide.
- A. Taille du checkpoint et fréquence, format et compression, p99, budgets machine, sélection SoA/ECS, GPU, langues et backends de production. Les mesures denses de noyau ne classent pas la trajectoire complète.
- A. RNG Nim/GCC natif debug et release confirmé sur 10 006 cas par configuration et le hash brut de P03-b2.2. Clang indisponible sur l’hôte et ARM non exercé. L’encodage d’adresses, les distributions et D3 intégré restent ouverts.
- A. Distribution, partitionnement de production, charges six couches, R2 général, sauvegarde sous panne d’hôte ou panne électrique, test de jeu humain et acte complet d’enquête tardive. Aucune refonte de catalogue ni calibration de sortie P05 engagée, les preuves restent dans leurs lots.
