# Atelier de relations — exécution réelle

16 sorties ajustées séparément ; 6 équations publiées exécutées ; 4 tables conditionnelles compilées.

## Ajustements sur valeurs publiées

Les contextes d’apprentissage, de sélection et de test sont séparés. Les métriques décrivent des contextes retenus hors ajustement dans une même source, sans validation externe ni identification causale.

| Sortie | Forme choisie | MAE de test | RMSE de test | Contextes test |
| --- | --- | ---: | ---: | ---: |
| insee1990_q10 | hinges | 0.671398 | 1.04964 | 4 |
| insee1990_q20 | hinges | 1.39769 | 1.75852 | 4 |
| insee1990_q25 | hinges | 1.29715 | 1.38989 | 4 |
| insee1990_median | hinges | 4.58596 | 4.94244 | 4 |
| insee1990_q75 | hinges | 0.626179 | 0.725045 | 4 |
| insee1990_q80 | hinges | 0.731532 | 0.918902 | 4 |
| insee1990_q90 | hinges | 1.03184 | 1.32532 | 4 |
| insee1990_mean | linear | 0.999096 | 1.30375 | 4 |
| insee1989_1992_q10 | hinges | 1.29739 | 1.68917 | 20 |
| insee1989_1992_q20 | hinges | 1.2646 | 1.5918 | 20 |
| insee1989_1992_q25 | hinges | 1.06182 | 1.31847 | 20 |
| insee1989_1992_median | hinges | 1.8274 | 2.0827 | 20 |
| insee1989_1992_q75 | hinges | 1.18616 | 1.46343 | 20 |
| insee1989_1992_q80 | hinges | 1.09599 | 1.49352 | 20 |
| insee1989_1992_q90 | linear | 1.33013 | 1.79604 | 20 |
| insee1989_1992_mean | hinges | 0.909891 | 1.05861 | 20 |

## Équations de métabolisme basal

Six régressions sources sont évaluées sur 32 moyennes mesurées publiées séparément. MAE = 0.257366 MJ/j ; RMSE = 0.337986 MJ/j.
L’absence de recouvrement des sujets avec les données ayant servi aux équations n’est pas établie. Ces chiffres ne constituent pas une validation clinique individuelle indépendante.

## Cohérence et portée

- La colonne parentale Q4 de la matrice INSEE totalise 99,6 %. La projection proportionnelle/KL est explicite et les valeurs brutes sont conservées.
- La Corse est manquante dans la table régionale : aucun zéro ni remplacement automatique.
- Les quantiles sont ajustés sortie par sortie avec les sorties précédentes gelées. Leur ordre est contrôlé sur tout le domaine des fonctions par morceaux exportées.
- L’interpolation entre quantiles est un choix de génération conditionnelle ; les quantiles publiés ne déterminent pas une distribution unique.
- Les résultats INSEE servent à l’initialisation ou aux cibles de calibration, pas à une loi causale parent riche → futur adulte riche.
- Le raccord de jeu individuel possède une campagne distincte dans results/game. Les équations et modèles de ce lot empirique ne constituent pas une calibration causale complète des 158 items.

## Transitions tabagiques compilées

PATH : 27 contextes à quatre issues au suivi et 18 probabilités de rechute avec IC sont compilés. Il s’agit d’états à l’entretien suivant, sur environ un an, pas de hazards continus ni d’effets causaux de prix. Les marges de contexte ne sont pas multipliées pour inventer une loi jointe.
Les effectifs non pondérés sont conservés sans servir à une vraisemblance binomiale des estimations pondérées. Les populations initiales des deux études demeurent distinctes.

## Catalogue et prochaines relations

Consulter catalogue_status.json et la file de blocages : absence de données, ports d’exécution et fonctions non spécifiées sont distingués. Une fonction inconnue n’est jamais remplacée par zéro.

## Sources

- INSEE Analyses 73 : https://www.insee.fr/fr/statistiques/6441712
- Classeur primaire : https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx
- FAO/WHO/UNU 2004, tables 5.2 et 5.10 : https://www.fao.org/4/y5686e/y5686e00.pdf

- Kasza et al., PATH : https://pmc.ncbi.nlm.nih.gov/articles/PMC6266124/
- Edwards et al., PATH : https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/
