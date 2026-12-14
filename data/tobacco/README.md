# Cibles longitudinales de transitions tabagiques — PATH

## Livrable exécuté

Deux articles primaires ont été lus et leurs valeurs publiées extraites en CSV. Le script `extract_path_targets.py` a été exécuté ; les contrôles de domaines, de sommes et d'intervalles sont conservés dans `validation_path_targets.json`. Les fichiers sources sont archivés à côté du script ; aucune microdonnée individuelle n'a été récupérée.

| Fichier | Lignes | Contenu |
|---|---:|---|
| `path_kasza2018_table2_transitions.csv` | 108 | 27 contextes, chacun décliné en quatre issues tabagiques au suivi, avec effectifs bruts, pourcentages pondérés et erreurs standards |
| `path_kasza2018_cigarette_nonuse_derived.csv` | 27 | Résultat dérivé : les deux issues sans cigarette sont additionnées ; aucune erreur standard de leur somme n'est inventée |
| `path_edwards2020_table3_cigarette_relapse.csv` | 18 | Probabilités de rechute cigarette et IC à 95 %, selon l'ancienneté de l'arrêt ou d'autres contextes distincts |

Les métadonnées détaillées figurent dans `metadata_path_targets.json`.

## Source 1 — passage du tabagisme exclusif à quatre issues

[Kasza et al., 2018, *Correlates of Transitions in Tobacco Product Use by U.S. Adult Tobacco Users between 2013–2014 and 2014–2015*](https://pmc.ncbi.nlm.nih.gov/articles/PMC6266124/), tableau 2. DOI : [10.3390/ijerph15112556](https://doi.org/10.3390/ijerph15112556). Publication le 14 novembre 2018. L'article XML a été téléchargé depuis la [distribution publique Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6266124/fullTextXML) et est conservé dans `PMC6266124_source.xml`.

La population de ce tableau est constituée d'adultes américains de 18 ans ou plus, fumeurs actuels exclusifs de cigarettes à la vague 1, également interrogés à la vague 2. L'effectif total non pondéré est de **4 893**. Le statut actuel cigarette exige au moins 100 cigarettes au cours de la vie et un usage quotidien ou certains jours au moment de l'entretien.

Les quatre issues de suivi sont définies par la cigarette et l'ENDS : cigarette sans ENDS, cigarette avec ENDS, ENDS sans cigarette, ni cigarette ni ENDS. **Les autres produits du tabac sont libres au suivi**. « Ni cigarette ni ENDS » ne signifie donc pas « aucun tabac ». De même, la première issue n'est pas nécessairement un tabagisme exclusif de tout autre produit au suivi.

Les fenêtres de collecte sont du 12 septembre 2013 au 14 décembre 2014 pour W1, et du 23 octobre 2014 au 30 octobre 2015 pour W2. Le suivi individuel est d'environ un an ; les dates individuelles ne figurent pas dans le tableau.

L'extraction comporte les contextes d'âge, sexe, orientation sexuelle, race/ethnicité, éducation, pauvreté, quartile de dépendance et fréquence quotidienne ou occasionnelle, plus la ligne globale. Ce sont des **stratifications distinctes**, non une table jointe de tous ces attributs.

### Pondération et incertitude

Les pourcentages utilisent les poids longitudinaux W2. Les erreurs standards tiennent compte du plan d'enquête par réplication équilibrée avec ajustement de Fay. Les effectifs `unweighted_event_n` sont les dénombrements bruts des issues ; `unweighted_context_n_derived` est leur somme pour le même contexte. **Le rapport de ces effectifs ne remplace pas le pourcentage pondéré publié.** Il ne faut pas traiter l'effectif brut comme le nombre d'essais indépendants d'une vraisemblance binomiale appliquée à ce pourcentage pondéré.

Les erreurs standards sont conservées en points de pourcentage et converties en unité de probabilité par division par 100. Les dix cellules signalées instables par le fond gris du tableau source restent signalées. La covariance entre issues n'est pas fournie. Une somme de probabilités de catégories peut être calculée, mais son erreur standard ne se déduit pas de l'addition des erreurs standards ni d'une indépendance présumée.

Certaines sommes publiées diffèrent légèrement de 100 % du fait de leur précision d'affichage. Aucune normalisation n'a été appliquée dans les données brutes. Toute projection vers une distribution de simulation doit produire un résultat dérivé, accompagné de sa transformation.

## Source 2 — rechute selon l'ancienneté de l'arrêt

[Edwards et al., 2020, *Correlates of tobacco product reuptake and relapse among youth and adults in the USA: findings from the PATH Study Waves 1–3 (2013–2016)*](https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/), tableau 3. DOI : [10.1136/tobaccocontrol-2020-055660](https://doi.org/10.1136/tobaccocontrol-2020-055660). Publication en mai 2020. Les lignes utilisées sont archivées dans `source_edwards_table3_rows.json`.

L'état initial exige un tabagisme antérieur établi, aucun usage de cigarette dans les 30 jours précédents et aucun usage actuel quotidien ou certains jours. L'issue de rechute est un usage actuel quotidien ou certains jours à l'entretien suivant. L'absence d'usage initial est définie **pour la cigarette** : d'autres produits peuvent être utilisés.

Les estimations regroupent W1→W2 et W2→W3, **deux intervalles d'environ un an**, et non un seul risque sur deux ans. Une personne peut contribuer deux observations corrélées. Les poids longitudinaux W3 « all-wave » sont utilisés ; la modélisation des associations utilise des équations d'estimation généralisées pour tenir compte des observations répétées.

| Temps écoulé depuis la dernière cigarette au départ | Rechute à l'entretien suivant | IC à 95 % |
|---|---:|---:|
| Plus de 30 jours, jusqu'à un an | 25,7 % | 22,9–28,8 % |
| Plus d'un an, jusqu'à deux ans | 8,5 % | 6,5–11,0 % |
| Plus de deux ans | 1,6 % | 1,2–2,0 % |

Ces probabilités constituent des cibles directes pour une dépendance à la durée depuis l'arrêt. Elles ne démontrent pas un effet causal de cette durée, indépendante de la sélection des personnes qui restent abstinentes.

L'extraction conserve aussi la ligne globale et les contextes d'âge, sexe, éducation et revenu du ménage. Les colonnes extraites sont les **pourcentages de transition et leurs IC**, pas les odds ratios ajustés figurant à côté. Le tableau n'indique pas d'effectif par cellule. Son effectif de 7 032 observations concerne le modèle ajusté des odds ratios de rechute cigarette ; il n'a donc pas été recopié comme dénominateur de chaque probabilité.

## Ce que ces tables identifient — et leurs limites

Les résultats sont des probabilités longitudinales **d'état observé à l'entretien suivant**. Ils ne sont ni des prévalences transversales, ni des hazards instantanés, ni des taux par personne-année. Une personne peut rechuter puis arrêter de nouveau entre deux entretiens sans être classée en rechute à l'entretien final. Une absence d'usage final ne prouve pas une abstinence continue pendant l'intervalle.

Kasza fournit des issues depuis un seul état initial — le tabagisme exclusif — et Edwards utilise une autre population initiale. Ces tables ne forment pas ensemble une matrice complète de transition validée. Les raccorder, imposer la stationnarité, obtenir un noyau journalier ou utiliser une chaîne de Markov en temps continu exige des hypothèses supplémentaires explicites. Une unique matrice de probabilités à un an ne détermine pas automatiquement un générateur continu admissible et unique.

L'usage immédiatement défendable est de contraindre séparément les probabilités conditionnelles correspondant aux définitions observées, puis d'évaluer le modèle sur les mêmes états et horizons. Les contextes sociaux décrivent des sous-populations qui se recouvrent ; multiplier leurs probabilités ne constitue pas un modèle conjoint.

**Aucun effet causal de prix, de fiscalité, de politique ou d'intervention sur la dépendance n'a été extrait.** Ces travaux observationnels américains de 2013–2016 ne justifient pas un transport automatique vers la France, 2030 ou des siècles simulés.

## Reproduction

```bash
python /workspace/scratch/e831bf22a892/automation_work/evidence_tobacco/extract_path_targets.py
```

Le script dépend uniquement de la bibliothèque standard Python et des deux sources archivées. Il régénère les trois CSV, les métadonnées et le rapport de contrôle sans réseau.
