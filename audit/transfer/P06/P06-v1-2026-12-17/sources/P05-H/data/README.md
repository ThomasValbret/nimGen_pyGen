# Observations NOAA utilisées pour M24

Le CSV contient les réponses originales du service NOAA NCEI Daily Summaries pour Central Park, Los Angeles International Airport et San Francisco International Airport, du 1er janvier 2010 au 31 décembre 2024. Les champs sont TMAX, TMIN et leurs attributs. La requête demande des degrés Celsius. Le fichier NOAA_stations.txt reprend les trois lignes du catalogue GHCN-D et NOAA_GHCND_readme.txt documente les unités historiques et indicateurs du produit.

- [Requête NOAA NCEI](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728%2CUSW00023174%2CUSW00023234&startDate=2010-01-01&endDate=2024-12-31&dataTypes=TMAX%2CTMIN&includeAttributes=true&units=metric&format=csv)
- [Produit GHCN-D et références](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily)
- [Conditions de réutilisation NOAA](https://www.noaa.gov/disclaimer)

La source fédérale NOAA est attribuée et les observations publiques de ces stations américaines sont conservées dans le dépôt privé autorisé. L’ajustement porte sur la demi-somme des extrêmes journaliers, proxy de station. Les trois séries suivent le même protocole de filtrage. Vingt et une paires sont incomplètes et trois portent un indicateur de qualité qui exclut la ligne. Au total, 16 413 journées-stations sont utilisées. Les bornes de partition sont inscrites dans fixtures/campaign.json. Les prédictions brutes par jour, modèle et partition accompagnent le dépôt.

Les paramètres des autres modèles proviennent uniquement des profils et cibles synthétiques de la campagne. Les textes et annexes de projet sont conservés dans le dépôt GitHub privé désigné par Quentin.
