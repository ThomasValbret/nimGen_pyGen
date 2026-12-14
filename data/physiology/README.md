# Physiologie : données calculables pour le calibrateur hors simulation

- `fao2004_bmr_adult_coefficients.csv` : six régressions adultes publiées, avec coefficients en MJ/j et kcal/j, effectifs et SEE. Aucun coefficient ajusté ou inventé ici.
- `fao2004_table5_10_grouped_measurements.csv` : 32 lignes de moyennes mesurées publiées (BMR, dépense totale, masse, PAL), par sexe, classe d’âge et catégorie de BMI. Ce ne sont pas 32 individus.
- `fao2004_relations.json` : unités, domaines, conventions de routage, nature des relations et sources.
- `adversarial_cases.json` : propositions de cas de test. Non exécutées contre le calibrateur.

## Source primaire

FAO/WHO/UNU, *Human energy requirements*, 2004. Table 5.2 : équations de Schofield (1985), page imprimée 37 / page PDF 44. Table 5.10 : mesures groupées aux États-Unis, page imprimée 48 / page PDF 55, sources Roberts et Dallal (2001) et Institute of Medicine (2002).

https://www.fao.org/4/y5686e/y5686e07.htm

https://www.fao.org/4/y5686e/y5686e00.pdf

## Utilisation immédiate

Prendre une colonne énergétique canonique (proposition : MJ/j). Pour chaque strate adulte, `BMR = slope * mass_kg + intercept`. Les nombres des sources sont conservés comme chaînes décimales dans le JSON. La partition informatique [18,30), [30,60), [60,+infini) est explicitée ; les seuils de classes ne constituent pas une loi biologique de discontinuité.

Les coefficients du tableau 5.2 sont des relations empiriques prédictives, pas des lois de conservation. Des points générés à partir de ces équations servent à vérifier leur reproduction numérique, pas à démontrer leur validité empirique. Le tableau 5.10 fournit des résultats mesurés distincts de cette génération, mais l’indépendance des sujets avec les études ayant servi à Schofield n’a pas été établie ici. Les variances individuelles et la précision des moyennes ne sont pas disponibles.

Les coefficients et mesures MJ/kcal sont arrondis séparément. Ne pas imposer leur égalité exacte après conversion. De même, le produit des moyennes BMR et PAL n’est pas nécessairement la moyenne de la dépense totale. Ne pas transformer cet écart en violation d’une conservation.

Cette extraction n’autorise pas une prédiction médicale individuelle précise. L’usage immédiat est la vérification d’un outil et une base empirique explicitement limitée pour le modèle de jeu.
