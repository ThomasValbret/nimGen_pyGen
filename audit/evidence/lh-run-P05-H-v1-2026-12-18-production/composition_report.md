# P05-H — Composition et non-régression

Les deux campagnes finales ont utilisé le même commit de code, la même recette et les mêmes entrées. Les huit fichiers de résultats sont identiques octet pour octet. Les 13 tests de contrat de P05-H sont réussis. Les 135 tests historiques de worldfit sont réussis au commit BASE demandé. Le témoin indépendant en Nim 2.2.6 concorde avec Python sur les six sorties entières comparées, limitées au bilan énergie, au courant et à la dissipation résistive, à la masse totale et aux deux dates d’arrivée.

| Intervention ou contrôle | Conséquence vérifiée |
| --- | --- |
| Fermer la liaison après l’engagement | La garde et l’itinéraire persistent. La reprise produit une livraison au tick 4 contre 3, sans double perte ni nouveau débit énergétique. |
| Saturer puis libérer une capacité | La deuxième demande est refusée sous réservation puis acceptée après la livraison. |
| Retirer le droit, l’énergie ou la route | L’action est refusée avec un motif et l’état demeure identique. Un itinéraire sans lien avec le trajet engagé n’a aucun effet sur son délai. |
| Déplacer l’entretien du tick 0 au tick 3 | L’actif franchit le seuil de panne avant la réparation différée. Sans pièce, accès ou inspection, l’action est refusée. |
| Retirer l’alimentation ou l’accès routier indépendamment | Seul le service typé dépendant de l’entrée change. La présence d’eau et la capacité d’accès ne s’infèrent pas l’une de l’autre. |
| Composer trajet, pièce, entretien, service et construction | Avec la route, la livraison rend la pompe disponible après intervention et un logement devient habitable après construction. Sans route, l’envoi reste à l’origine et aucun logement additionnel n’apparaît. |
| Permuter les lectures de capacité et de masse | État, garde et obligations demeurent identiques. La référence est déterministe et ne consomme aucun tirage. |
| Calculer les vues d’habitation | Les ensembles reflètent service et occupation. Une occupation hors inventaire est refusée. |
| Tester la frontière distante | Une demande physique invalide reste sans déplacement et une conséquence distante ne peut être livrée avant le délai déclaré. |
| Vérifier le climat de fixture | Le budget thermique utilise le même échange entre couches, avec un résidu maximal inférieur à 1e-10. Le résidu du bilan carbone reste inférieur à 1e-10, puits inclus. |

Le journal initial conserve un échec du témoin de fermeture. Le scénario fermait la liaison pendant deux ticks alors que l’assertion en attendait un. Le calendrier du scénario a été aligné sur l’intervention déclarée et le test rejoué avec une nouvelle empreinte. Les résultats servent à qualifier les références expérimentales au sein de P05-H. Les documents P05-D/E/F fondent les frontières et leurs fonctions propriétaires ont été conservées.

Les capacités sont réservées sur l’ensemble de la route jusqu’à livraison dans la fixture. Ce choix borne le modèle de contention. Les décisions simultanées M03, le calendrier distribué et la mutation par clé versionnée restent à intégrer. Le couplage thermique résout le cas à deux couches et maintient son bilan. Le solveur nodal général, la pertinence des métriques d’erreur par instance, la promotion R2, les deux écritures M04/M21 et D3 restent ouverts. Les effets des choix sont des témoins dans les fixtures et ne constituent pas une évaluation humaine du jeu.
