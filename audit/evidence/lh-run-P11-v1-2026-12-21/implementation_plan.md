# Lost Humanity — plan d’implémentation G5 v1

## Incréments jouables

**V0 — Frontière commune.** Poser l’enveloppe de commande et le point de commit. Sur une réservation ordinaire, vérifier identités, créneau, mandat, version, idempotence, refus, bilan et notification. Garder les références fines et les vecteurs historiques.

**V1 — Individu, foyer et îlot reliés à la ville.** Une journée relie emploi, logement, repas, repos, garde, soins et loisirs à des services versionnés. Une fermeture de canal ou un avis tardif oblige à réorganiser trajet et agenda. Le choix reste imputable et les conséquences apparaissent dans la vue du joueur.

**V2 — Services et institutions.** Lier transfert et arrivée, succession, remplacement de service, procédure et notification dans la même chronologie. Exercer des mandats d’établissement ou de juridiction. Mesurer séparément la résilience, le coût d’attention et l’incidence des choix.

**V3 — Trajectoires longues.** Ajouter démographie, transmission du savoir, formation, recherche, adoption, pertes de capacité et contraintes écologiques. Préparer l’initialisation contemporaine datée avec données agrégées sourcées et personnes synthétiques. Comparer les trajectoires usuelles, rares et censurées sur 100 et 200 ans. Une prise d’espèce demande un sujet mandaté et un porteur de conséquences.

## Interfaces et parallélisation

Le DAG versionné fixe les tâches, les UID, les interfaces, les preuves, les destinations Git et les prérequis. Les familles D, F/H/E, G/C et I/B/P06 peuvent travailler en parallèle après la frontière de contrat. La composition exige les mêmes identités, unités et versions aux jonctions. Les vues et actions consomment les contrats engagés. Les lois sont communes à toutes les prises.

Réemployer `worldfit/game_core.py`, `worldfit/social_life.py`, `worldfit/kernels.py`, les vecteurs G1R et les fonctions exactes P05-J dans leurs domaines. Comparer les options de stockage P08 à l’oracle snapshot sur les frontières effectivement exercées. La transposition native se décide par profil après mesure et rejeu l’unité par unité.

Les travaux `EXP-05` et `SEL-01` bornent les promotions de liens, fusions, dérivations et exclusions concernés. `EXP-01` à `EXP-04`, `EXP-06`, `EXP-07`, `EXP-09A` et les deux META portent des liaisons précises. `EXP-08` qualifie la portabilité après disponibilité d’une frontière native. `EXP-09B` qualifie l’expérience humaine. `IMP-01` et `IMP-02` portent respectivement le déploiement et le monde intégré.

Le premier lot `P11-ENGINE-00` est directement lançable via `implementation/launch_codex.py`. Sa recette de lancement et ses conditions d’acceptation figurent dans `implementation/P11-ENGINE-00.md`. [Mandat §14](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3)

~~~sh
python3 implementation/launch_codex.py \
  --receipt /chemin/vers/publication_receipt.json \
  --workspace /chemin/vers/P11-ENGINE-00-neuf
~~~
