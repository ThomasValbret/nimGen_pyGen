# Sources et liaison des preuves au catalogue

[`evidence_bindings.json`](evidence_bindings.json) relie les groupes de modèles aux identifiants effectivement présents dans [`catalogue/registre_individu_arbitre.json`](catalogue/registre_individu_arbitre.json). Il documente des usages de preuves et des conditions d'intégration. Il ne branche pas le moteur, ne modifie pas les autorités du registre et ne transforme pas les associations publiées en relations causales.

| Groupe de modèles | Appui permis dans le catalogue | Portée exclue |
|---|---|---|
| `bmr_*` | Composante basale adulte de référence de `individu.puissance_metabolique`, après conversion d'unité | Métabolisme complet, état clinique individuel exact, création d'un second stock énergétique |
| `insee1990_*`, `insee1989_1992_*`, tables de quintiles et régions | Initialisation ou calibration des distributions du parcours revenu–ressources–foyer | Rang assimilé à un solde, revenu parental comme force déterminant le destin individuel, effet causal de politique |
| `path2018_cigarette_endpoint`, `path2020_cigarette_relapse_endpoint` | Cibles de `interface.etat_usage[personne,produit]` à un entretien de suivi, selon le protocole de la source | Mise à jour directe de l'habitude ou de l'adaptation pharmacologique, hazard instantané, effet causal de prix |

Les vues restent calculées depuis leurs sources canoniques. Un résultat statistique cible leur distribution ou apporte une composante prédictive ; il ne leur attribue pas une seconde valeur indépendante.

## FAO/WHO/UNU — composante basale adulte

**Référence.** FAO/WHO/UNU, *Human energy requirements*, publication 2004, consultation d'experts de 2001. Les régressions du tableau 5.2 renvoient à Schofield (1985).

- [Chapitre 5 officiel](https://www.fao.org/4/y5686e/y5686e07.htm).
- [PDF officiel](https://www.fao.org/4/y5686e/y5686e00.pdf).
- Coefficients : tableau 5.2, page imprimée 37, page PDF 44.
- Mesures de comparaison : tableau 5.10, page imprimée 48, page PDF 55 ; résultats groupés des États-Unis, avec références à Roberts et Dallal (2001) et Institute of Medicine (2002).

**Population et quantité.** Les équations extraites concernent des adultes, sous conditions basales, stratifiés selon les classes d'âge et les catégories de sexe de la publication. La masse est exprimée en kg ; la sortie canonique retenue par l'atelier est en MJ/j. La table de comparaison contient des moyennes de groupes de sexe, d'âge et de BMI, pas des observations individuelles nouvellement recueillies. L'indépendance des sujets avec les études ayant servi aux régressions n'a pas été établie.

**Conversion exacte vers la puissance.**

\[
P_{basal}[W]
=BMR[MJ/j]\frac{10^6\ J/MJ}{86400\ s/j}
=BMR[MJ/j]\frac{625}{54}.
\]

Le jour est ici l'unité conventionnelle de 86 400 secondes utilisée pour exprimer le débit énergétique. La fraction `625/54` est une conversion exacte d'unités ; elle n'ajoute pas un coefficient empirique. Le résultat apporte seulement une référence basale à `individu.puissance_metabolique`. L'effort, les autres composantes physiologiques et leur articulation avec le bilan thermique restent à modéliser. Une dépense déjà comprise dans un total ne doit pas être additionnée de nouveau.

**Fichiers locaux.** [`physiology/fao2004_bmr_adult_coefficients.csv`](physiology/fao2004_bmr_adult_coefficients.csv), [`physiology/fao2004_table5_10_grouped_measurements.csv`](physiology/fao2004_table5_10_grouped_measurements.csv), [`physiology/fao2004_relations.json`](physiology/fao2004_relations.json). Les coefficients MJ et kcal sont arrondis séparément dans la source. Les erreurs standards d'estimation ne définissent pas automatiquement un bruit individuel gaussien.

**Licence.** La licence ou les conditions spécifiques applicables à cette édition n'ont pas été vérifiées dans les pièces locales. L'accès public et l'attribution de la source ne suffisent pas à établir une licence ouverte particulière ; aucune licence de ce type n'est supposée ici.

## INSEE — distributions conditionnelles de revenus

**Référence.** Hicham Abbas et Michaël Sicsic, *Une nouvelle mesure de la mobilité intergénérationnelle des revenus en France*, **Insee Analyses n° 73, 18 mai 2022**. Source statistique : Insee–DGFiP–Cnaf–Cnav–CCMSA, Échantillon démographique permanent 2019.

- [Publication officielle et tableaux](https://www.insee.fr/fr/statistiques/6441712).
- [Classeur officiel](https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx), conservé dans [`social/ia73_official.xlsx`](social/ia73_official.xlsx).
- Ajustements de rang : feuilles `Tableau complémentaire 1` et `Tableau complémentaire 2`.
- Matrice de quintiles : `Figure 2` ; mobilité ascendante par région : `Figure 4`.
- Les comparaisons entre HTML et classeur sont consignées dans [`social/validation_workbook_insee_ia73.json`](social/validation_workbook_insee_ia73.json).

**Population et calendrier.** France métropolitaine ; personnes rattachées fiscalement à leurs parents en 2010, 2011 ou 2012, avec un revenu individuel positif ou nul en 2018. Le complément 1 et les figures 1–2 portent sur la cohorte née en 1990. Le complément 2 et les figures 3–4 regroupent les cohortes 1989–1992. Le revenu parental est mesuré en 2010 et celui des enfants en 2018 ; les contextes régionaux cités sont ceux de 2010.

**Quantités et liaison.** Les sorties ajustées sont des rangs conditionnels ou des probabilités de catégories de rang. Le revenu de classement est un revenu individuel net imposable selon la définition de l'étude, distinct du revenu disponible du foyer, du patrimoine et du solde bancaire. Les cibles peuvent éclairer `interface.revenus_par_source[personne,devise,periode]` et `interface.ressources_controlables[personne]`, après alignement de la population et du modèle de mesure. Le contexte parental appartient au parcours foyer–personne ; les liens de parenté ne constituent pas une preuve d'un transfert causal automatique de revenu ou de patrimoine.

Passer d'un rang à un montant exige une distribution monétaire appropriée à une population, une date et une devise. Cette distribution n'est pas identifiée par les seules courbes ajustées. `individu.solde_compte[devise]` reste une vue des écritures comptables et titres pertinents ; une catégorie de quintile ne s'y écrit pas directement.

**Corrections et limites.** Le total de 99,6 % de la colonne parentale Q4 est présent dans le HTML et dans le classeur, feuille `Figure 2`, cellules `E6:E10`. Les valeurs brutes sont conservées ; la normalisation des modèles exportés est une convention de cohérence explicite. La Corse reste manquante dans la table régionale. Les partitions de test de l'atelier sont des contextes retenus hors ajustement dans la même source, sans validation externe ni identification causale. Les moyennes et quantiles ne déterminent pas une distribution conditionnelle unique.

**Fichiers locaux.** Les CSV sont dans `social/`, accompagnés de [`social/README.md`](social/README.md), [`social/metadata_insee_ia73.json`](social/metadata_insee_ia73.json), du classeur, des scripts et des contrôles. La figure 3 archivée présente des risques relatifs ajustés, sans niveau de base permettant de reconstruire des probabilités absolues ; elle n'est pas utilisée comme une loi causale par les groupes liés ici.

**Licence.** Les conditions de réutilisation spécifiques n'ont pas été vérifiées dans l'extraction archivée. Aucune licence nommée n'est attribuée par supposition. Les auteurs, la publication, la date et les liens primaires sont conservés.

## PATH — états tabagiques au prochain entretien

### Kasza et al., 2018

**Référence.** Karin A. Kasza et al., *Correlates of Transitions in Tobacco Product Use by U.S. Adult Tobacco Users between 2013–2014 and 2014–2015: Findings from the PATH Study Wave 1 and Wave 2*, *International Journal of Environmental Research and Public Health*, publication **14 novembre 2018**, tableau 2. DOI : [10.3390/ijerph15112556](https://doi.org/10.3390/ijerph15112556).

- [Article primaire dans PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6266124/).
- [Distribution XML Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6266124/fullTextXML).
- XML archivé : [`tobacco/PMC6266124_source.xml`](tobacco/PMC6266124_source.xml), tableau d'identifiant `ijerph-15-02556-t002`.
- CSV utilisé : [`tobacco/path_kasza2018_table2_transitions.csv`](tobacco/path_kasza2018_table2_transitions.csv).

**Population et calendrier.** Adultes américains civils non institutionnalisés, de 18 ans ou plus à W1, fumeurs exclusifs de cigarettes à W1 et interrogés à W2. W1 a été recueillie du 12 septembre 2013 au 14 décembre 2014 ; W2 du 23 octobre 2014 au 30 octobre 2015. Le suivi est d'environ un an ; les durées individuelles ne sont pas fournies dans le tableau extrait.

**Mesure.** Quatre issues selon l'usage actuel de cigarette et d'ENDS au suivi, avec autres produits du tabac possibles. Les pourcentages sont pondérés par les poids longitudinaux W2, avec erreurs standards tenant compte du plan d'enquête. Les effectifs bruts sont conservés séparément ; leurs rapports ne remplacent pas les probabilités pondérées. Les strates de dépendance sont des quartiles du score spécifique à l'étude, sans conversion directe vers une variable d'habitude du jeu.

**Licence vérifiée.** Le bloc `permissions/license` du XML archivé contient explicitement **[Creative Commons Attribution 4.0 International — CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**, avec copyright des auteurs en 2018. La transformation réalisée ici est une extraction des cellules statistiques en CSV avec ajout de métadonnées et conversions pourcentage/probabilité ; les valeurs publiées et les signalements d'instabilité sont conservés.

### Edwards et al., 2020

**Référence.** Kathryn C. Edwards et al., *Correlates of tobacco product reuptake and relapse among youth and adults in the USA: findings from the PATH Study Waves 1–3 (2013–2016)*, *Tobacco Control*, **mai 2020**, 29, supplément 3, pages s216–s226, tableau 3. DOI : [10.1136/tobaccocontrol-2020-055660](https://doi.org/10.1136/tobaccocontrol-2020-055660).

- [Article primaire dans PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/).
- Lignes archivées : [`tobacco/source_edwards_table3_rows.json`](tobacco/source_edwards_table3_rows.json).
- CSV utilisé : [`tobacco/path_edwards2020_table3_cigarette_relapse.csv`](tobacco/path_edwards2020_table3_cigarette_relapse.csv).

**Population et calendrier.** L'extraction porte sur des adultes américains anciens fumeurs établis, sans usage de cigarette dans les 30 jours précédant la vague de départ. La rechute est un usage actuel quotidien ou certains jours à l'entretien suivant. Les paires W1→W2 et W2→W3 sont regroupées comme deux intervalles d'environ un an ; il ne s'agit pas d'un unique risque à deux ans. W3 a été recueillie du 19 octobre 2015 au 23 octobre 2016. Une personne peut contribuer plusieurs observations corrélées ; les estimations utilisent les poids longitudinaux W3.

**Mesure.** Les probabilités et IC sont extraits des colonnes de pourcentages, séparément des odds ratios ajustés. L'effectif affiché pour le modèle ajusté n'est pas un dénominateur disponible pour chaque cellule. Le temps depuis le dernier usage est un contexte utile ; son association à la rechute n'identifie pas, à elle seule, une dynamique pharmacologique ou un effet causal de faire attendre une personne.

**Licence.** La licence de réutilisation de la version archivée n'a pas été vérifiée. La présence d'un manuscrit dans PMC n'est pas traitée comme preuve d'une licence CC particulière.

### Liaison commune des cibles PATH

`interface.etat_usage[personne,produit]` peut être comparée aux états d'enquête lorsqu'un opérateur d'observation reconstitue le même protocole à partir de `extension.activites_executees[personne]`. Une probabilité d'état final ne précise ni chaque épisode d'usage ni la dose absorbée. Une personne peut avoir repris puis arrêté entre deux entretiens ; son état final ne révèle pas cette histoire complète.

Ces probabilités ne s'écrivent directement ni dans `individu.force_habitude[contexte,action]`, ni dans `extension.adaptation_pharmacologique[agent]`, ni dans le codage facultatif `vue_exemple.score_tabac`. Habitude, exposition, adaptation, quantité consommée et classification d'entretien restent distinctes. Les états initiaux des deux études diffèrent : leur raccordement en une chaîne exige une hypothèse explicite et une validation propre.

Les tables ne mesurent aucun effet causal du prix, d'une taxe ou d'une politique. Le transport des données américaines historiques vers la France, 2030 ou une autre société n'est pas établi par ces ajustements.

## Données synthétiques et résultats de test

Les fixtures du catalogue, les cas adversariaux, les témoins d'incidence et l'exemple multivarié du README vérifient des propriétés logicielles ou des contrats de modèle. Ils sont **exclus de la preuve empirique**. Des points calculés depuis une équation peuvent contrôler sa reproduction numérique, mais ne sont pas des observations indépendantes de cette équation.

Le [registre de liaisons](evidence_bindings.json) conserve explicitement ce partage. Les empreintes des données et les preuves d'exécution sont dans les manifestes, métadonnées et rapports locaux ; leur existence n'étend pas la population, la causalité ou la validité des sources au-delà de ce qui est indiqué ici.
