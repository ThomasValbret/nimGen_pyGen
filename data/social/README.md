# Données sociales primaires exécutables — INSEE Analyses 73

## Livré et contrôlé

Les données proviennent de **Hicham Abbas et Michaël Sicsic, « Une nouvelle mesure de la mobilité intergénérationnelle des revenus en France », Insee Analyses n° 73, publié le 18 mai 2022**. La source statistique est l'Échantillon démographique permanent 2019, Insee–DGFiP–Cnaf–Cnav–CCMSA.

- [Publication et tableaux HTML](https://www.insee.fr/fr/statistiques/6441712)
- [Classeur officiel effectivement téléchargé](https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx)
- [Publication PDF ouverte pour les méthodes](https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.pdf)

Le classeur exact est conservé dans `ia73_official.xlsx`. Son SHA-256 est `f01129027970e024aa04530607be5cd0b16392882ef305e2c46a4b026e5dc435`. Les **222 cellules numériques** des quatre figures extraites du HTML ont été comparées au classeur : toutes concordent. Les lignes brutes HTML sont conservées dans `source_tables_insee_ia73.json` ; les deux scripts permettent de régénérer les exports et contrôles sans réseau.

Ces relations sont **observationnelles**. Elles peuvent contraindre une initialisation ou servir de cibles de calibration descriptive. Elles ne constituent pas des effets causaux de changer le revenu parental, le diplôme, la situation familiale ou la région.

## Fichiers directement utilisables

| Fichier CSV | Lignes | Contenu et unité | Usage de calibration |
|---|---:|---|---|
| `insee_ia73_complement1_rank_by_parent_ventile.csv` | 20 | Moyenne et quantiles du rang de revenu de l'enfant, par ventile parental ; rang sur l'échelle 0–100 | **Entrée recommandée pour une première relation conditionnelle** : moyenne au dixième, quantiles 10 %, 20 %, 25 %, 50 %, 75 %, 80 %, 90 % |
| `insee_ia73_complement2_rank_by_parent_centile.csv` | 100 | Même structure par centile parental, pour des cohortes regroupées | Variante plus détaillée ; bruit d'échantillonnage non quantifié par cellule dans cette publication |
| `insee_ia73_fig1_income_rank_by_parent_ventile.csv` | 20 | Moyenne arrondie à l'entier et trois quartiles par ventile parental | Reproduction de la figure HTML ; n'est pas un échantillon indépendant du complément 1 |
| `insee_ia73_fig2_income_mobility_quintiles.csv` | 25 | Probabilité du quintile de l'enfant conditionnelle au quintile parental, pourcentages bruts et conversion en probabilité | Matrice catégorielle ; le contexte parental Q4 est signalé et ne doit pas être échantillonné sans transformation explicite |
| `insee_ia73_fig3_adjusted_relative_risks.csv` | 35 | Risques relatifs ajustés, sans dimension, et IC à 95 % ; huit variables de contexte | Cibles associatives relatives ; insuffisant pour un modèle de probabilités absolues |
| `insee_ia73_fig4_upward_mobility_by_region.csv` | 13 | Probabilité conditionnelle régionale de passer de parents Q1 à enfant Q5 ; pourcentage et probabilité | Douze contextes observés ; Corse conservée comme valeur manquante |
| `insee_ia73_complement3_mobility_by_social_context.csv` | 36 | Indicateurs de mobilité par catégorie sociale observée, dont une ligne d'ensemble | Contraintes descriptives séparées selon sexe, revenus du capital, logement, mobilité, migration, diplôme, profession et structure familiale |
| `insee_ia73_complement4_mobility_by_region.csv` | 12 | Plusieurs indicateurs par région de 2010 | Contraintes descriptives régionales ; ne pas moyenner sans poids de population adéquats |

Chaque CSV donne la provenance par URL, figure ou feuille et ligne/cellules. `extraction_line` désigne une ligne de la restitution HTML de l'outil ; les identifiants stables de la source sont le numéro de figure et le libellé original de ligne. Pour les compléments, `source_cells` identifie directement la plage du classeur.

### Relation conditionnelle directement ajustable

Le complément 1 fournit, pour chacun des vingt ventiles parentaux, des observations de :

\[
E[R_{enfant,2018}\mid V_{parent,2010}=v,\;\text{champ de l'étude}]
\]

et sept quantiles conditionnels de ce même rang. Les colonnes sont `parent_income_ventile`, `child_income_mean_rank`, puis `child_income_q10_rank`, `child_income_q20_rank`, `child_income_q25_rank`, `child_income_median_rank`, `child_income_q75_rank`, `child_income_q80_rank`, `child_income_q90_rank`, suivies du champ temporel et de la provenance.

Une fonction de moyenne conditionnelle peut être ajustée sur les vingt contextes ; une famille de distributions peut être contrainte par les quantiles. Le choix de famille, de lissage, de régularisation, de partition de validation et de pondération constitue une **convention de modèle à déclarer**, pas une mesure apportée par la source. Les quantiles et la moyenne ne déterminent pas une distribution unique. Un milieu de ventile construit pour représenter l'axe parental n'est pas une moyenne de rang parental mesurée dans chaque cellule.

La figure 2 offre une autre relation, discrète, avec cinq contextes parentaux et cinq issues. La figure 4 fournit une probabilité binaire conditionnelle à la région de 2010 et au quintile parental inférieur. Les résumés sociaux du complément 3 sont des conditionnements séparés, non une table jointe de tous les attributs.

## Champs et définitions indispensables

Les figures 1 et 2 ainsi que le complément 1 concernent les **personnes nées en 1990**. Les figures 3 et 4 et les compléments 2 à 4 concernent les personnes **nées de 1989 à 1992**. Tous couvrent la France métropolitaine, les enfants rattachés fiscalement à leurs parents en 2010, 2011 ou 2012 et des revenus individuels positifs ou nuls en 2018.

Le rang de l'enfant utilise le revenu individuel net imposable de 2018 ; le rang parental porte sur 2010. Ce n'est pas une distribution du revenu disponible des ménages ni une distribution en euros. Les revenus de classement comprennent les revenus d'activité, allocations chômage et pensions. Les revenus parentaux sont la moyenne des revenus individuels des deux parents pour les parents mariés ou pacsés imposés ensemble ; sinon, le revenu du parent de rattachement. Les rangs sont relatifs aux générations de référence définies dans l'étude.

La mobilité ascendante standard est le passage du cinquième inférieur parental au cinquième supérieur de l'enfant. La mobilité ascendante **élargie**, utilisée comme résultat dans la figure 3, relie les 40 % inférieurs parentaux aux 40 % supérieurs des enfants. Ces deux résultats ne doivent pas être confondus.

Le titre « rapport de chance » de la figure 3 peut induire en erreur. La section Méthodes décrit une régression de Poisson modifiée avec variance robuste : les nombres sont des **risques relatifs**, et non des odds ratios. Les catégories de référence égales à 1 et leurs bornes égales à 1 sont une normalisation du modèle. La publication ne livre ni intercept, ni probabilité de référence ajustée, ni matrice de covariance permettant de reconstruire entièrement ce modèle.

Dans les compléments 3 et 4, `expected_child_rank_if_parent_rank25` correspond au rang moyen prédit pour des parents au 25e centième. Malgré le libellé de mobilité absolue dans le classeur, ce nombre est un **rang prévu**, pas une probabilité de transition. `rank_rank_slope` est une pente estimée ; les cinq premières mesures de ces exports sont des pourcentages. Le classeur actuel signale une correction du 5 octobre 2023 : la colonne F signifie « Différent cinquième », et non « Même cinquième ».

## Anomalie contrôlée et traitement explicite

Le quintile parental Q4 de la figure 2 totalise **99,6 %**. Le classeur officiel contient exactement les mêmes valeurs que le HTML, en feuille `Figure 2`, cellules `E6:E10` : **14,8 ; 18,5 ; 20,1 ; 23,1 ; 23,1**. Le problème n'est donc pas une erreur de transcription de notre extraction.

Le CSV conserve ces cinq valeurs. `quality_status` signale le défaut de somme ; `ready_for_categorical_sampling` vaut `false` pour ce contexte. Une éventuelle projection sur le simplexe, normalisation ou autre réparation doit être enregistrée dans un produit dérivé, avec sa règle et sa déviation. Elle ne modifie pas les données sources et n'est pas présentée comme une correction empirique identifiée.

Les marques `///` de la figure d'origine désignent des combinaisons de déplacement/quintile impossibles. Elles ne sont pas des observations manquantes dans la matrice parent/enfant complète. À l'inverse, « données insuffisantes » pour la Corse est un vrai manque de mesure, conservé vide et accompagné de sa raison.

## Incertitude et limites

Les figures 1, 2 et 4 et les tableaux complémentaires ne fournissent pas, dans ces cellules, d'intervalle de confiance, d'erreur standard ou de taille d'échantillon. Aucune incertitude chiffrée n'a été fabriquée. Les tailles globales de l'étude ne peuvent pas être substituées à l'effectif de chaque cellule. La précision publiée est une précision d'affichage, pas une précision statistique.

Les IC de la figure 3 décrivent l'incertitude d'un modèle ajusté donné, sans résoudre la confusion causale ni l'incertitude de transport à une autre population. Les probabilités de catégories du complément 3 sont non ajustées : elles ne fournissent pas le niveau de base manquant du modèle ajusté. Une même personne peut appartenir à plusieurs de ces catégories ; multiplier leurs probabilités ne constitue pas un modèle joint défendable.

Ces données décrivent des cohortes historiques. Une projection vers 2030 ou sur plusieurs générations requiert d'autres données ou des hypothèses explicites ; aucun changement de politique n'a ici un effet causal chiffré identifié.

## Reproduction locale

```bash
python /workspace/scratch/e831bf22a892/automation_work/evidence_social/extract_insee_ia73.py
python /workspace/scratch/e831bf22a892/automation_work/evidence_social/extract_insee_workbook.py
```

Le premier script utilise uniquement la bibliothèque standard Python et l'extraction HTML archivée. Le second utilise `openpyxl` et le classeur officiel archivé. Les rapports `validation_insee_ia73.json` et `validation_workbook_insee_ia73.json` documentent les contrôles effectivement exécutés ; `metadata_insee_ia73.json` explicite définitions, provenance et limites.
