# Ville procédurale : prototype de développement

État : générateur initial et réseau de déplacements vérifiés localement ; simulation sociale et économique intégrée non validée.

## Exécution

Depuis la racine du dépôt, sur cette branche :

```sh
python -m unittest discover -s tests -p test_town_life.py -v
python -m worldfit town --seed town-a --population 166 --days 30 --output results/town/town-a
```

Le mode town réutilise SocialWorld/GameWorld et n'impose aucune intervention initiale du joueur. Les 166 personnes sont générées à neuf. Le démonstrateur historique à six personnes est conservé sans le forcer dans la ville.

Les exports comprennent les états initial et final, le livre, les événements JSONL, les bâtiments, les positions échantillonnées toutes les deux heures, une carte ASCII et un résumé.

## Architecture

- town_rules.py : génération déterministe des foyers, métiers, biens, propriétés, services et réseau viaire ; catalogue de 11 types d'objets à propriétés et affordances ; fonctions partagées de déplacement et de valorisation.
- town_life.py : extension du monde social, comptes séparés, travail, soins, école, achats, loyers, crédits, entretien, invitations et activités, déplacements. Les goûts, besoins, moyens, relations et circonstances déterminent les possibilités évaluées. Les actions ne sont pas un scénario attribué à des personnages nommés.
- Les prix, salaires et paramètres initiaux sont des conventions de jeu, non des estimations statistiques. Les prêts sont financés sur une réserve finie. Le foncier est simplifié, les logements collectifs ne confèrent pas à eux seuls des droits familiaux, et les réparations sont encore limitées. Les armes sont des objets abstraits réglementés (stockage/exposition), sans combat ni balistique. Toutes les affordances déclarées ne sont pas encore des actions implémentées.

## Contrôle effectué

Source exacte du générateur : blob 7549e0ab01ffed18e8fbb3608210b2aa890721f1.
Trois graines ont donné chacune 166 habitants, respectivement 50/51/56 foyers et 78/79/85 bâtiments. La répétition du même tirage donne le même état initial ; les graines différentes donnent des états différents. Les partitions de population, les postes occupés, le foncier initial et 19 550 parcours ordonnés entre bâtiments ont été contrôlés. Les parcours restent sur le réseau de rues, sont continus et ont les bonnes extrémités. Ce contrôle ne prouve pas l'exécution dynamique des trajectoires individuelles.

Trois exécutions GitHub Actions ont échoué sans journal récupérable (49227271955, 49227620223, 49228264207). Le dépôt privé ne peut pas être cloné depuis l'environnement de calcul local. Les tests intégrés et la simulation de 30 jours restent donc à exécuter avec accès au dépôt. Aucune statistique sur les vols, amitiés, faillites, expulsions ou achats réellement survenus n'est validée.
