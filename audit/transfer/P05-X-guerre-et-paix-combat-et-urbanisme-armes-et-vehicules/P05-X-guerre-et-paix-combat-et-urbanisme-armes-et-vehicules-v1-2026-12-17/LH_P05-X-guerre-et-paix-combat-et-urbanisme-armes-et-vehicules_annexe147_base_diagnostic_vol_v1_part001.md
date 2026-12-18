# Vol : cause identifiée, correction et comparaison exécutée

Date : 14 décembre 2026. Statut : correction du prototype de jeu, sans calibration de criminalité réelle.

## Diagnostic

Le choix `steal` recevait un bénéfice de survie égal au double du besoin corporel maximal et un bonus de confort fixe. Ce bénéfice ne dépendait ni de la quantité réellement prenable ni des réserves déjà détenues. Un personnage pouvait donc continuer à préférer prendre l'eau d'un voisin plutôt que boire l'eau qu'il avait déjà. La sélection de cible additionnait des millilitres d'eau et des kilojoules de nourriture : cette somme sans unité cohérente ne représentait pas l'utilité du bien recherché.

La clause normative `survival_emergency` atténuait la norme de propriété dès le simple seuil d'entrée de faim ou de soif. Elle nommait une urgence vitale mais utilisait le seuil du besoin ordinaire.

## Correction locale

L'acte est désormais une prise d'un bien précis chez une personne précise. Pour chaque candidat et chaque ressource, le moteur calcule la quantité obtenable à partir du stock localement visible, de la capacité physique, du débit de prise et de la place restante. Il calcule ensuite la fraction de la prochaine portion de consommation qui manque encore à l'acteur et que la prise pourrait couvrir. Le bénéfice de survie et le bénéfice de confort sont multipliés par cette fraction.

La cible est comparée selon cette utilité et les coûts relationnels persistants, sans additionner eau et nourriture. La ressource choisie fait partie du plan ; un changement de besoin pendant l'action ne transforme pas silencieusement un vol d'eau en vol de nourriture. La trace conserve stock détenu, stock visible, portion manquante, quantité attendue et quantité réellement obtenue.

L'exception à la norme utilise maintenant `critical_water_ml` et `critical_energy_kj`. Les poids, sanctions et forces des normes n'ont pas été rééquilibrés pour obtenir une fréquence désirée. Les coefficients déjà utilisés pour le gain du vol ont simplement été rendus explicites dans les paramètres.

## Comparaison exécutée

Trois graines, 40 personnes, 168 heures par monde, mêmes entrées vides et même état initial ; les trajectoires peuvent diverger après le changement du mécanisme.

| Graine | Décisions de vol avant | Après quantité utile seule | Après quantité utile et correction d'urgence | Transferts volés réussis avant | Réussis après correction complète |
|---|---:|---:|---:|---:|---:|
| village-a | 88 | 45 | 43 | 84 | 42 |
| village-b | 16 | 1 | 1 | 15 | 1 |
| village-c | 94 | 47 | 47 | 90 | 45 |
| Total | 198 | 93 | 91 | 189 | 88 |

Avant correction, 89 décisions de vol étaient prises alors que l'acteur possédait déjà au moins une portion entière du bien recherché. Après correction complète : aucune dans cette campagne. Toutes les décisions de vol restantes concernent ici un stock personnel nul du bien recherché. Cela décrit les scénarios exécutés ; ce n'est pas une loi imposée à toutes les configurations.

Les bilans de ressources sont contrôlés à chaque pas et sont équilibrés pour les trois trajectoires après correction. Tous les habitants de ces trois trajectoires restent vivants à l'horizon testé.

## Tests et modification explicite d'une fixture

Les 42 tests individuels passent : 35 préexistants et sept nouveaux contrats. La fixture préexistante `test_same_rule_reaches_costly_help_and_betrayal_by_persistent_weights` a été corrigée : une norme de propriété faible est désormais définie dans le contexte commun AVANT clonage, puis seuls les poids d'attachement et de devoir varient. Ses assertions de soin coûteux, de vol effectif et de persistance des poids sont conservées. L'ancienne fixture dépendait accidentellement du déclenchement prématuré de `survival_emergency` ; dire que tous les tests anciens sont inchangés serait faux.

Les sept nouveaux contrats vérifient :

1. Une réserve reçue fait passer le choix du vol à la consommation, à contexte autrement identique.
2. Une victime est sélectionnée pour le bien utile, pas pour une somme de quantités de dimensions différentes.
3. Une quantité insignifiante ne vaut pas une quantité utile.
4. Le bien visé reste le même jusqu'à l'exécution, malgré un changement ultérieur de besoin.
5. Un stock distant ne crée pas une occasion de vol locale.
6. La reprise d'un checkpoint conserve le plan et ses transferts.
7. Le besoin ordinaire ne désactive pas la norme ; le régime critique ouvre l'exception lorsqu'elle fait partie de cette norme.

Réexécutés contre les anciens modules, cinq de ces sept tests échouent sans erreur technique. Ils réfutent donc les défauts anciens au lieu de seulement refléter la nouvelle implémentation.

## Limites conservées

Le prototype suppose visibles les ressources portées par des personnes présentes au même endroit. Il ne simule pas encore l'inventaire dissimulé d'une poche, un cambriolage d'objet absent, la revente ou un objectif distinct d'accumulation. L'accès aux stocks distants n'est pas utilisé pour les décisions. Les vols restants ont des motifs dans le modèle, notamment un stock personnel vide et une mauvaise disponibilité perçue de la voie légale ; ils ne sont pas déclarés sociologiquement plausibles par ce seul audit.

Les détails avant, intermédiaires et après sont dans `comparison.json` et `intermediate_quantity_only.json`. Les tests sont dans `test_execution.txt`, et la réfutation de l'ancien modèle dans `old_model_rejected.json`.
