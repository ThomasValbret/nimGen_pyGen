# Lost Humanity — P05-A, passe d’analyse contradictoire

## Périmètre, état des entrées et limites d’accès

Le lot examiné est strictement **P05-A : physiologie, métabolisme, besoins, organes, expositions et soins**. Je n’étends pas l’analyse à la cognition, aux relations sociales, à l’économie, aux institutions, aux technologies ni à l’épidémiologie de population, sauf lorsque l’un de ces domaines fournit une entrée nécessaire à une fonction physiologique. En particulier, la transmission interindividuelle, la démographie, la reproduction et les dynamiques épidémiques collectives restent à P05-E ; P05-A peut en revanche couvrir l’**exposition reçue**, la dose interne, une éventuelle dynamique intra-hôte et les conséquences physiologiques chez l’individu.

L’environnement de cette passe ne m’expose **aucun outil Notion/MCP**. Je n’ai donc pas pu exécuter `notion-get-enabled-skills`, ni effectuer les appels requis avec `instructions_version=0.0.6`, ni lire le guide opératoire par le connecteur prévu. Les deux pages Notion indiquées ne sont pas accessibles par le navigateur Web exposé ici. citeturn604913view0turn604913view1 Je n’ai effectué aucune écriture Notion. Ce défaut d’accès est un blocage documentaire réel : je peux exploiter les copies et exports joints au projet, mais je ne peux pas affirmer qu’ils reproduisent intégralement le §8 actuel du programme.

Le dépôt GitHub distant n’est pas joignable depuis le conteneur de travail, mais l’archive locale `G2_v2_nimGen_pyGen_94fd654.zip` contient bien un snapshot nommé d’après `94fd654febe73f0c54c094fbd17e37aec80f8662`, avec notamment `audit/P02/v2/`, `worldfit/fitter.py`, `worldfit/pipeline.py`, les 26 kernels et le registre des 158 fiches. Le snapshot local confirme **26 kernels**, **158 fiches individuelles** et **95 blocages**. Le registre individuel ventile notamment **15 fiches `PHYSIO`** et **3 fiches `EXPOSITION`** ; parmi les 95 blocages, 17 sont directement étiquetés `PHYSIO` ou `EXPOSITION`. Certains appartiennent toutefois clairement à P05-E plutôt qu’à P05-A, par exemple `capacite_reproductive`, `etat_gestation` et une partie de `developpement_effectif`.

Les preuves complètes P04x demandées ne sont pas présentes sous la forme de l’archive `Lost_Humanity_P04x_2026-12-15.zip` annoncée avec SHA-256 `f19d2e61…`; seule la restitution documentaire `P04x Recherche contradictoire.md` est accessible localement. Je traite donc P04x comme **rapport de preuve**, et non comme substitut aux preuves brutes manquantes. De même, les commits GitHub `6cffe91…`, `2e7a104…` et `d3c89f7…` n’ont pas pu être contrôlés contre le dépôt distant. Cela interdit toute affirmation de conformité byte-for-byte ou de ratification supplémentaire.

Le programme exporté dans `Comparer les architectures.txt` donne néanmoins le contrat opérationnel de P05 : reprendre les kernels, contrats incomplets, fonctions et recettes empiriques, déterminer quelles formes sont partageables ou spécialisées, effectuer l’apprentissage **hors simulation sortie par sortie**, et ne pas confondre ajustement, causalité, validation empirique et jouabilité. Ce même document subdivise P05-A précisément en « physiologie, métabolisme, organes, expositions et soins ». Les sorties demandées pour P05 sont un registre des fonctions, recettes de calibration, paramètres/provenance, validation, contrats incomplets et tests de composition ; cette passe n’en produit aucun artefact, conformément à la demande.

## Ce que le socle existant permet déjà de conserver

Le socle P01/P02/P03/P04/P04x impose des contraintes utiles qu’il serait incorrect de redécouvrir ou de remplacer arbitrairement. D’après les pièces locales, l’état engagé, l’identité, les obligations et les bilans ne doivent pas être altérés par une simple observation ; les boucles couplées ne doivent pas dépendre de l’ordre des colonnes ; les mécanismes doivent déclarer explicitement leurs lectures, écritures, unités, temporisations et provenance. P02 v2 reste explicitement **non ratifié** sur la sélection finale, mais ses identifiants et ports constituent une base de travail à préserver tant qu’aucune contradiction n’est démontrée.

P03 apporte un principe particulièrement important pour P05-A : les mécanismes continus, événements, seuils et hazards doivent pouvoir s’intégrer dans un moteur hybride/multirate, et le RNG causal doit être adressé plutôt que consommé par un flux global dépendant de l’ordre. Ce principe est cohérent avec les générateurs counter-based comme Philox/Threefry, conçus comme fonctions d’un compteur et d’une clé plutôt que comme flux séquentiels mutables. Les pièces P03/P04x indiquent en outre qu’un changement d’ordre d’observation ou de raffinage ne doit pas changer la trajectoire causale si aucun événement actif n’a eu lieu. Cette propriété doit donc rester un **contrat transversal** de toute fonction stochastique P05-A.

P04/P04x apportent un second contrat à conserver : la résolution doit être **subordonnée au mécanisme**, pas l’inverse. Les tests P04x rapportés réfutent les marges comme représentation universelle dès que corrélations, queues ou interventions importent. Pour P05-A, cela implique que des moyennes de poids, température, dose ou réserve ne suffisent pas automatiquement à remplacer les individus lorsque les effets sont non linéaires, seuilés ou hétérogènes. Une moyenne de dose n’implique pas une moyenne d’effet, et un état moyen d’organe ne préserve pas nécessairement la distribution des décompensations.

Le snapshot G2 possède déjà des primitives génériques utiles : `flow_integral`, `stock_balance`, `positive_relaxation`, `bounded_relaxation`, `hysteresis_binary`, `duration_since`, `interval_fraction`, `identity`, projections et transactions. Ces kernels doivent être **KEEP comme opérateurs génériques**, mais ne doivent pas être confondus avec des lois biologiques. `stock_balance` est légitime pour un bilan de masse ou d’énergie ; il ne fournit pas lui-même l’absorption digestive, la clairance rénale, la thermorégulation ou la réparation tissulaire. De même, `hysteresis_binary` peut implémenter une garde, mais le registre signale explicitement que `individu.regime_besoin[besoin]` possède plusieurs régimes et qu’un simple noyau binaire ne suffit pas.

Le cas BMR déjà incorporé est également à conserver, avec une restriction forte. Le dépôt contient les équations FAO/WHO/UNU 2004, des coefficients adultes et des mesures agrégées. Le rapport FAO définit notamment `PAL = TEE/BMR` et utilise `TEE = BMR × PAL` pour estimer les besoins moyens ; il précise toutefois que ces recommandations sont principalement destinées à des groupes et que les besoins individuels doivent idéalement reposer sur des mesures ou estimations individuelles de TEE/BMR et de l’activité. citeturn808626search0turn808626search1turn808626search9 Le fichier local `fao2004_relations.json` distingue correctement équation prédictive, identité algébrique et mesures de groupes. Cette distinction est un **KEEP méthodologique** important : l’équation BMR n’est ni une loi de conservation ni une validation clinique individuelle.

Enfin, `worldfit/fitter.py` est déjà un composant sérieux pour une certaine classe de problèmes : moindres carrés régularisés convexes, contraintes linéaires, test de faisabilité et vérification numérique KKT avant export. Il ne revendique ni causalité, ni sélection des parents, ni validation externe. Cette prudence est à conserver. En revanche, son domaine natif est **linéaire dans les coefficients**. Il ne suffit pas seul pour identifier des ODE non linéaires, des modèles PBPK, des hazards semi-Markov, des systèmes hybrides ou des paramètres non identifiables. Le principe « sortie par sortie hors simulation » doit donc être compris comme une architecture de calibration, pas comme l’obligation d’utiliser le même solveur pour toutes les sorties.

## Architecture fonctionnelle recommandée pour P05-A

La conclusion principale de l’analyse est qu’il ne faut pas chercher une « fonction physiologique universelle ». P05-A doit plutôt définir un petit ensemble de **formes de mécanismes compatibles** avec les contrats existants, puis affecter chaque sortie à la forme la plus simple qui demeure biologiquement et empiriquement défendable.

| Sous-système | Forme minimale défendable | Ce qu’il ne faut pas faire |
|---|---|---|
| Puissance métabolique / dépense | BMR prédictif + activité/thermogenèse explicites ; éventuellement modèle dynamique d’énergie | Confondre BMR, dépense totale et stock d’énergie |
| Réserves énergétiques / substrats | Bilans de stocks, éventuellement compartiments graisse/masse maigre | Faire de `kg` ou d’un score unique une énergie sans densité et fraction utilisable |
| Eau corporelle | Bilan entrée–pertes avec compartiments si besoin | Seuil de « soif » unique sans distinguer stock et signal |
| Sommeil / fatigue | Processus homéostatique + composante circadienne, éventuellement fatigue séparée | Cumuler seulement « heures manquantes » comme variable causale universelle |
| Température centrale | Modèle thermique réduit ou multi-compartiments selon exposition | Relaxation arbitraire sans bilan chaleur-production/pertes |
| Exposition chimique | Externe → dose absorbée → TK/PBPK → dose organe | Écrire directement « toxicité » depuis une concentration ambiante |
| Exposition radiative | Dose absorbée/tissulaire séparée des effets | Transformer toute dose en dommage immédiat linéaire |
| Exposition infectieuse | Contact/dose reçue puis modèle intra-hôte séparé | Confondre contact, dose, infection et transmission |
| Intégrité / capacité d’organe | État spécifique à l’organe + observables cliniques dérivées | Un score scalaire universel identique pour foie, rein, poumon, cerveau |
| Soins | Ressources/actes → exposition thérapeutique → effet, délai, risques | Ajouter directement « +x santé » après un acte |

### Métabolisme et réserves

Le modèle FAO présent dans le dépôt est approprié comme **estimateur de BMR**, mais la variable `individu.puissance_metabolique` exige davantage. La dépense énergétique totale doit séparer au minimum métabolisme de repos, activité et coûts thermiques/physiologiques, avec unités explicites. Pour des horizons longs, le stock énergétique ne peut pas être une simple intégrale `apports - BMR`: le poids corporel et la dépense changent avec la composition corporelle et l’adaptation. Le modèle dynamique de Hall et collègues montre précisément que la relation entre déséquilibre énergétique et poids est dynamique, dépend de l’adiposité et possède une constante de temps importante. citeturn236759search2

Pour Lost Humanity, deux niveaux sont raisonnables. Le niveau **jeu/simulation ordinaire** peut utiliser un bilan énergétique à deux compartiments ou un stock énergétique effectif calibré, à condition de conserver masse, énergie et unités distinctes. Le niveau **haute fidélité** peut utiliser des sous-modèles composition corporelle. Il est inutile de porter immédiatement la physiologie détaillée de tous les substrats si aucune décision ou exposition ne l’utilise. À l’inverse, le blocage local sur `reserve_energie_metabolique` est justifié : additionner des masses de substrats comme si elles étaient directement une énergie est dimensionnellement faux.

### Besoins, eau, sommeil et fatigue

Le registre actuel possède `besoin_actif[besoin]`, `regime_besoin[besoin]`, seuils entrée/sortie, durée dans le régime, eau corporelle, sommeil manquant et fatigue. La bonne composition n’est pas « une variable besoin → seuil → action », mais **stock/état physiologique → signal dérivé → régime avec hystérésis → décision**. Le signal de faim/soif/fatigue peut être une projection d’un état sous-jacent, pas nécessairement l’état lui-même.

Pour le sommeil, un simple accumulateur d’heures de dette peut être utile comme observable, mais il est insuffisant comme modèle général. Le modèle à deux processus de Borbély distingue un processus homéostatique lié au temps éveillé/endormi d’un processus circadien ; les travaux ultérieurs confirment que cette séparation demeure une structure conceptuelle importante. citeturn236759search0turn236759search1 La recommandation est donc d’utiliser au minimum une variable homéostatique de pression de sommeil, une phase circadienne ou une entrée circadienne externalisée, et de conserver `sommeil_manquant` comme vue ou compteur plutôt que comme unique autorité. Les recommandations cliniques de durée, par exemple au moins 7 h pour la plupart des adultes de 18 à 60 ans, sont des repères de population et non des seuils de défaillance individuels à coder directement. citeturn764981search8turn764981search0

### Température et exposition thermique

`temperature_centrale` ne devrait pas être mise à jour par une relaxation arbitraire vers `temperature_locale`. La thermorégulation humaine est historiquement modélisée par des bilans de chaleur distribués entre noyau, peau et compartiments, avec perfusion et sudation ; les modèles de Stolwijk constituent une référence historique de cette approche. citeturn236759search3turn236759search4 NIOSH traite également la température centrale comme une mesure physiologique distincte de la température orale ou auriculaire et documente les limites de chaque méthode. citeturn764981search9

Pour le jeu, un modèle réduit à deux nœuds « core/skin » ou même un bilan unique peut être suffisant si ses sorties sont validées sur les scénarios visés. Mais les entrées doivent inclure au moins production métabolique, environnement thermique, vêtements/protection et mécanismes de perte. Les seuils de danger ne doivent pas être importés comme constantes universelles sans spécification de population, durée, acclimatation et définition de l’issue.

### Expositions chimiques

Le triplet du dépôt `exposition_toxique_cumulee`, `absorption_toxique`, `charge_toxique` suggère déjà la séparation correcte, mais les blocages montrent que les relations constitutives manquent. L’EPA définit précisément la toxicocinétique comme la liaison entre exposition externe, absorption/distribution/métabolisme/excrétion et dose interne ; les modèles TK peuvent aller de compartiments empiriques simples à des modèles PBPK/PBTK représentant organes et débits sanguins par bilans de masse. citeturn764981search2 La recommandation est donc de ne jamais écrire directement `dommage_organe = f(exposition_ambiante)` lorsque l’absorption et la dose interne sont matériellement pertinentes.

Trois niveaux peuvent coexister : un compartiment unique pour substances simples et horizons courts ; deux ou trois compartiments pour absorption/élimination avec latence ; PBPK pour les substances dont la distribution par organe est cruciale. L’OCDE a publié un cadre spécifique de caractérisation, validation et reporting des modèles PBK, ce qui fournit une bonne grille de contrôle pour les cas détaillés. citeturn764981search4 Le niveau PBPK ne doit cependant être activé que lorsque les paramètres anatomiques, les coefficients de partition et la cinétique spécifique sont disponibles ; sinon, sa complexité augmente l’apparence de réalisme plus vite que l’identifiabilité.

### Radiation

Le registre possède déjà `exposition_radiative_cumulee`. Il faut distinguer **dose physique**, dose par tissu et conséquences biologiques. Les normes IAEA distinguent effets tissulaires/déterministes, qui apparaissent au-delà de seuils dépendant du tissu et deviennent plus sévères avec la dose, et risques stochastiques, traités différemment en radioprotection. citeturn764981search3turn764981search10 Cela interdit un unique modèle linéaire « dose cumulée → intégrité organe » pour toutes les échelles de dose et tous les effets.

Le mécanisme P05-A devrait donc conserver la dose reçue comme état mesuré dans l’unité appropriée, puis déléguer à des fonctions d’effet par tissu/type d’issue. La cancérogenèse à très long terme et les effets de population ne doivent pas être confondus avec une atteinte tissulaire aiguë. Aucune valeur seuil précise ne doit être ratifiée dans P05-A sans choix explicite de l’issue et de la référence normative.

### Organes, dommages et soins

L’item `integrite_organe[organe]` est probablement utile comme interface, mais **pas comme loi biologique universelle**. Les organes diffèrent par leur fonction mesurable, leurs réserves, leurs mécanismes de compensation et leur réversibilité. Les scores comme SOFA montrent qu’une description clinique multi-organes est possible, mais ils utilisent des observables différentes selon les systèmes et ont été conçus comme outils de description de dysfonction d’organe, non comme équations mécanistes générales. citeturn121214search0turn121214search2

La structure la plus défendable est donc : états causaux spécifiques par organe ou système → `capacite_fonctionnelle[organe]` dérivée → observables/score éventuels. Une « intégrité » normalisée peut rester une interface de haut niveau pour le gameplay, mais seulement si elle est explicitement une projection et non l’état physique unique.

Les soins doivent être modélisés comme une chaîne causale. Un acte de soin consomme du temps, des ressources et parfois un produit ; il peut modifier une exposition, une concentration ou un taux de transition avec retard. Pour les médicaments, la littérature PK/PD distingue précisément dose, concentration et effet, avec des modèles linéaires, Emax, sigmoid-Emax et réponses indirectes. citeturn121214search4 Dans Lost Humanity, « réaliser soin » ne devrait donc jamais être synonyme de « augmenter santé ». Même un modèle simplifié doit représenter au moins le **type d’intervention**, son délai, sa probabilité ou fonction d’effet, ses contre-effets éventuels et sa dépendance à l’état antérieur.

## Calibration hors simulation, identifiabilité et validation

Le principe utilisateur d’apprentissage **sortie par sortie hors simulation** est méthodologiquement solide à condition de distinguer quatre niveaux : identification de forme, estimation de paramètres, validation empirique et intégration causale. `worldfit/fitter.py` couvre seulement une partie du second niveau.

Le danger principal est l’**identifiabilité**. Un modèle dynamique peut reproduire les mêmes observations avec plusieurs combinaisons de paramètres. Les travaux de Raue et al. distinguent non-identifiabilité structurelle, causée par la structure du modèle et les sorties observées, et non-identifiabilité pratique, causée par la quantité et la qualité des données ; ils utilisent le profil de vraisemblance pour détecter ces cas et guider la réduction du modèle ou de nouvelles expériences. citeturn633677search0turn633677search1turn633677search3 Une optimisation réussie ne suffit donc pas à valider une fonction P05-A.

La procédure de calibration recommandée pour chaque sortie est la suivante, sans l’exécuter dans cette passe :

| Étape | Critère de passage |
|---|---|
| Définir sortie, unité, support et horizon | Aucun mélange de quantité, débit, probabilité ou score |
| Définir parents causaux candidats | Chaque parent varie sur un domaine admissible et possède un rôle explicite |
| Choisir famille mathématique minimale | La forme impose les invariants nécessaires sans degrés de liberté inutiles |
| Vérifier identifiabilité structurelle | Pas de paramètres redondants pour les sorties effectivement mesurées |
| Ajuster hors simulation | Split par provenance, pas seulement par lignes |
| Vérifier identifiabilité pratique | Intervalles ou profils compatibles avec la précision revendiquée |
| Validation indépendante | Source, population, époque ou protocole réellement distincts lorsque possible |
| Test causal/interventionnel | Changer un parent admissible produit l’effet attendu sans canal caché |
| Test de composition | Les bilans et invariants survivent au couplage avec les autres fonctions |
| Test de jeu | La sortie est lisible et utile sans altérer la causalité du simulateur |

Les recettes empiriques actuelles de `recipes/empirical` sont surtout des relations INSEE de mobilité sociale ; elles démontrent le **format** d’une recette versionnée, mais pas un contenu réutilisable directement pour P05-A. Le pipeline peut servir pour des relations statiques linéaires ou à bases/hinges. Pour une ODE, un PBPK, un modèle de sommeil ou un système thermique, il faut un autre moteur d’estimation, tout en conservant le même manifeste de provenance, les mêmes règles de split et le même protocole d’export.

Le fichier local `adversarial_cases.json` contient déjà de bons tests conceptuels à préserver : contradiction dure, conservation non remplacée par régression, fuite de lignée entre fit et validation, pseudo-validation à partir de la même formule, mutation des autres sorties, perte d’incidence après arrondi, violation entre points d’ancrage et alias dépendants. Ce sont des **KEEP** méthodologiques particulièrement pertinents pour P05-A.

La validation doit rester distincte de la jouabilité. Un modèle peut être très prédictif mais inutilisable comme jeu s’il requiert des milliers d’états opaques ; inversement un score jouable peut être agréable mais faux comme mécanisme causal. Pour P05-A, le bon compromis est une autorité physiologique relativement parcimonieuse, plus des vues simplifiées destinées au joueur. La vue peut être agrégée ; l’autorité causale ne doit pas être falsifiée pour produire cette vue.

## Données, provenance et licences

Les sources déjà disponibles ou facilement mobilisables ne se valent pas. FAO/WHO/UNU fournit des relations énergétiques utiles, mais son rapport 2004 est sous un régime de reproduction qui autorise l’usage éducatif/non commercial avec attribution et restreint la revente commerciale sans permission ; il ne faut donc pas supposer que tous les tableaux peuvent être redistribués sans examen de licence. citeturn808626search0 En revanche, USDA FoodData Central publie ses données sous **CC0 1.0**, ce qui en fait une source très favorable pour la composition nutritionnelle des aliments. citeturn808626search7turn808626search8

NHANES est très utile pour distributions anthropométriques, nutritionnelles et biomarqueurs, mais les fichiers publics de NCHS sont soumis à un accord d’utilisation qui limite notamment l’usage aux analyses et rapports statistiques et interdit les tentatives d’identification. citeturn808626search5turn808626search6 Il faut donc distinguer « accessible publiquement » de « libre de toute contrainte de réutilisation ».

Pour toxicologie et exposition chimique, l’EPA met à disposition les API et données CompTox comme ressources ouvertes, décrites comme libres de restrictions de copyright et accessibles pour usages commerciaux ou non commerciaux. citeturn559618search7turn559618search8 Pour les indicateurs sanitaires agrégés, les datasets WHO de `data.who.int` sont généralement sous CC BY 4.0 avec conditions additionnelles d’attribution, absence d’endossement et interdiction de dé-anonymisation. citeturn559618search4

Les données cliniques individuelles de soins intensifs peuvent aider à valider trajectoires d’organe ou effets de soins, mais MIMIC-IV est **restreint** : credentialing, formation et Data Use Agreement sont requis, et l’usage est encadré. citeturn559618search0turn559618search1turn559618search2 Cela en fait une source possible pour une campagne de recherche, mais pas une dépendance de distribution du jeu ni un corpus à intégrer au dépôt.

Le point important pour P05-A est donc de stocker séparément **licence de la publication**, **licence du dataset**, **droits de redistribution**, **population couverte**, **niveau d’observation**, **mesure directe ou dérivée**, et **lignée de transformation**. Une équation publiée, un tableau agrégé et un microdataset clinique ne doivent jamais recevoir le même statut de preuve.

## Décisions tranchables, recommandations, arbitrages ouverts et expériences nécessaires

Les décisions suivantes sont **logiquement tranchables maintenant**, sans ratifier à la place de Quentin : `flow_integral`, `stock_balance` et les kernels de projection/hystérésis doivent rester des primitives génériques, pas devenir des modèles physiologiques par défaut ; les bilans de masse/énergie doivent conserver leurs unités ; une exposition externe, une dose interne et un dommage doivent rester trois niveaux distincts ; `regime_besoin[besoin]` ne peut pas être universellement réduit à une hystérésis binaire ; `integrite_organe[organe]` ne peut pas être l’unique état causal commun à tous les organes ; l’équation FAO BMR doit rester une relation prédictive, pas une conservation ; un fit réussi dans `fitter.py` ne prouve ni causalité ni identifiabilité.

Les **recommandations fortes**, mais encore à ratifier, sont d’adopter une architecture physiologique composable fondée sur bilans + ODE/différences + événements/semi-Markov + gardes/hystérésis ; d’utiliser un modèle à deux processus pour sommeil/fatigue plutôt qu’une simple dette horaire ; d’utiliser une hiérarchie TK/PBPK pour les toxiques selon la finesse requise ; de représenter la thermorégulation par un bilan thermique au moins réduit ; et de séparer les états causaux d’organes des scores ou vues utilisées par le gameplay.

Les **arbitrages réellement ouverts** concernent la profondeur physiologique cible, le nombre de compartiments énergétiques et hydriques, le niveau de détail des organes, la liste exacte des besoins, le traitement de la douleur et de la conscience, la frontière entre P05-A et P05-E pour l’intra-hôte infectieux, le niveau de PBPK admissible, les populations de calibration, les budgets d’erreur et les seuils de promotion vers une représentation plus détaillée. Aucun de ces choix ne peut être déduit correctement des seules équations présentes.

Les expériences complémentaires nécessaires peuvent être définies sans encore les exécuter :

| Expérience | Hypothèse testée | Critère de réfutation |
|---|---|---|
| Énergie E-A | Un bilan réduit reproduit suffisamment les trajectoires d’intérêt | Échec sur poids/composition ou énergie malgré paramètres identifiables |
| Sommeil E-B | Deux processus sont suffisants pour fatigue et récupération du périmètre jeu | Incapacité à reproduire privation/récupération ou effets de phase observés |
| Thermique E-C | Modèle réduit core/skin suffit aux scénarios visés | Erreur systématique sous chaleur, froid ou effort au-delà du budget préenregistré |
| Toxicocinétique E-D | 1–2 compartiments suffisent pour un agent donné | Résidus structurés, mauvaise dose d’organe ou paramètres non transférables |
| Organes E-E | États organes spécifiques + vues communes composent sans incohérence | Un même score cache des trajectoires biologiquement incompatibles |
| Soins E-F | PK/PD ou transition retardée explique mieux les effets qu’un bonus instantané | Absence de gain hors échantillon ou paramètres non identifiables |
| Composition E-G | Les sous-modèles gardent bilans et causalité après couplage | Création/destruction de matière, ordre-dépendance ou oscillations numériques artificielles |
| Résolution E-H | Agrégation conserve les observables P05-A utiles | Queues, seuils ou effets d’intervention divergent du micro-oracle |
| Gameplay E-I | Les vues simplifiées restent décisionnelles sans écrire l’état | L’interface oblige à modifier la physiologie pour rester jouable |

Le critère de sélection ne devrait jamais être « le modèle le plus détaillé gagne ». Le bon modèle P05-A est le plus simple qui préserve les invariants, explique les sorties nécessaires, possède des paramètres suffisamment identifiables, survit à une validation indépendante et fournit une chaîne causale exploitable par le jeu.

Le principal blocage documentaire restant est donc **externe à la physiologie** : je n’ai pas pu lire le §8 canonique Notion ni les skills activées, ni vérifier les commits distants G1R/P03-R/P04/P04x, ni ouvrir le paquet de preuves P04x complet demandé. Je n’ai compensé aucun de ces manques en inventant des UID, seuils, décisions ratifiées ou preuves. Dans le périmètre accessible, la conclusion P05-A la plus robuste est de conserver les contrats et kernels génériques existants, de spécialiser les lois physiologiques par famille, et de soumettre chaque sortie à une chaîne explicite **forme → unités → provenance → identifiabilité → calibration → validation → composition → jouabilité**, sans jamais utiliser l’une de ces étapes comme substitut d’une autre.