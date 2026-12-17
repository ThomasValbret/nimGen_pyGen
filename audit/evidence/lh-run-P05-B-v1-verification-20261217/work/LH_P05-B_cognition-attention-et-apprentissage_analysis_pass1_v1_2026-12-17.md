# Lost Humanity — P05-B (§8) : cognition, attention, décision multicritère, apprentissage et habitudes

## Périmètre, pièces inspectées et blocages documentaires

Cette passe traite exclusivement le lot **P05-B**, c’est-à-dire les mécanismes individuels de cognition opérationnelle nécessaires à l’attention, au choix, à l’apprentissage et aux habitudes. Les autres lots ne sont abordés qu’à leurs interfaces nécessaires : fatigue/stress comme entrées de P05-A, valeurs sociales et affectives comme entrées de P05-C, contraintes matérielles et économiques comme entrées de P05-D/F, et actions jouables comme consommateurs futurs de P05-B. Aucun modèle social, économique, physiologique ou ludique complet n’est redéfini ici.

L’inspection matérielle des fichiers effectivement présents le 16 décembre 2026 donne un constat important. Le fichier demandé **`Lost_Humanity_programme_autonome_2026-12-16.md` n’est pas présent parmi les fichiers accessibles**, et aucun fichier ou membre d’archive dont le nom corresponde à `programme_autonome`, `P05`, `mandat`, `socle` ou `préparation` n’a été trouvé dans les archives disponibles. Le « dossier de préparation » spécifique à P05-B n’est donc pas identifiable comme pièce distincte. C’est un **blocage limité** : il interdit de prétendre avoir lu le mandat exact §8, d’inventer ses UID, ports, seuils, critères de porte ou décisions ratifiées, mais il n’empêche pas la recherche scientifique indépendante ni l’analyse des contrats effectivement observables.

Le document local `Comparer les architectures.txt` fournit néanmoins un cadrage documentaire cohérent : P05 doit reprendre les kernels et contrats existants, rechercher les formes mathématiques et données pertinentes, ajuster les relations **sortie par sortie hors simulation**, versionner les fonctions et ne pas confondre ajustement, causalité, validation empirique et jouabilité. Il subdivise explicitement P05 et assigne à **P05-B « Cognition, attention, apprentissage, habitudes et décision »**. Cette pièce est un cadrage documentaire, pas le programme autonome demandé.

Les pièces réellement inspectées se répartissent ainsi :

| Pièce | Niveau d’inspection dans cette passe | Ce qui peut être retenu |
|---|---|---|
| `G2_v2_nimGen_pyGen_94fd654.zip` | **preuve inspectée** : archive extraite, code, catalogues, tests et reçus lus | État G2 v2 au SHA demandé ; items P05-B, domaines, blocages, tests de neutralité/information/calibration |
| `P03_b2_preuves_Python_et_rapport_b1.zip` | **preuve inspectée** | Baseline Python et rapport P03-b1 présents |
| `P03_b2_4_preuves_locales.zip` | **preuve inspectée** | Reçus temporels et kernels ; statut explicitement PARTIAL |
| `P03_b2_2_preuves.zip` | **preuve disponible**, structure inspectée | RNG/replay et fichiers historiques présents ; pas de nouvelle étude probante exécutée |
| `Lost_Humanity_P00_preuves_2026-12-14.zip` | **preuve disponible**, archive recensée | Corpus volumineux ; pas de réexécution de P00 |
| `Lost_Humanity_P02_complement_historique_2026-12-15.zip` | **preuve disponible**, structure inspectée | Sorties historiques P02, registre candidat, dépendances |
| `P04x Recherche contradictoire.md` | **reçu documentaire inspecté** | Rapport contradictoire disponible ; ses liens vers un paquet de preuves non présent ne deviennent pas des preuves locales inspectées |
| P04, SHA `2e7a…`, `audit/P04/` | **non disponible comme paquet identifiable** | Aucun résultat P04 ne doit être inventé ni réputé vérifié |
| G1R/P03-R, SHA `6cffe9…`, `audit/P03_reconciliation/v1/` | **non disponible comme paquet identifiable** | Les invariants G1R exacts ne peuvent être déclarés inspectés |
| Programme autonome du 16 décembre | **manquant** | Mandat §8 exact et raccord canonique indisponibles |
| Dossier de préparation P05-B | **manquant/non identifiable** | Aucun UID ou arbitrage propre au dossier ne peut être restitué comme existant |

Une distinction est donc impérative : **G2 v2 et les sous-paquets P03 locaux constituent ici des preuves effectivement lues ; P04x est un reçu documentaire ; P04 et G1R/P03-R sont des références de provenance non inspectées**. Le rapport P04x indique lui-même que l’archive G2 qu’il avait utilisée référençait un G1 antérieur au SHA `0588e…`, tandis que le mandat actuel cite une réconciliation G1R/P03-R ultérieure au SHA `6cffe…`. Je ne transpose donc pas silencieusement l’ancien G1 en G1R.

Quelques propriétés présentes dans G2 v2 sont suffisamment explicites pour constituer des **KEEP** documentaires à ne pas casser : séparation des croyances et de l’état distant réel ; retard de réception de l’information avant mise à jour d’une croyance ; absence d’effet d’un état distant non observé sur une décision locale ; invariance mécanique au nom d’affichage ; gel des autres sorties lors d’un ajustement isolé d’une sortie ; détection de fuite entre groupes de calibration ; refus de l’extrapolation non déclarée ; rejouabilité à graine identique dans les tests présents ; état sans flottants binaires dans le sous-moteur testé. Ce sont des résultats du corpus local inspecté, et non une démonstration que l’ensemble du futur modèle cognitif satisfait G1R.

P03-b2.4 apporte une contrainte particulièrement pertinente : le graphe brut observé sur les 3 632 candidats contient des cycles, alors que le graphe **qualifié par rôle temporel** devient acyclique ; le reçu interdit explicitement de déduire une loi causale, un instant d’échantillonnage, une autorité ou un port runtime pour les adaptateurs encore ouverts. Pour P05-B, cela implique que les boucles naturelles « croyance → décision → expérience → apprentissage → croyance » doivent être des **récurrences temporelles explicites**, non des dépendances instantanées circulaires.

## État scientifique du problème et architecture cognitive minimale

Le résultat le plus robuste de la littérature n’est pas l’existence d’une unique « fonction de décision humaine ». Les familles de phénomènes demandées par P05-B correspondent à des processus distincts : acquisition d’information, représentation subjective, valuation multicritère, choix stochastique, accumulation temporelle d’évidence, apprentissage par erreur de prédiction, planification, contrôle habituel, consolidation/oubli et allocation de ressources cognitives. Des modèles qui fusionnent tout cela dans un score unique sont généralement sous-identifiés et deviennent difficiles à réfuter.

Pour les décisions rapides entre alternatives bien définies, le **diffusion decision model** sépare au minimum vitesse d’accumulation d’information, seuil de décision, biais initial et temps non décisionnel. Il explique conjointement choix et distribution des temps de réponse et fournit justement des manipulations discriminantes : difficulté perceptive → drift, consigne vitesse/précision → seuil, asymétrie préalable → biais. citeturn809914search2turn809914search3 Il ne doit cependant pas devenir le moteur universel de toute décision : sa forme canonique vise d’abord les choix binaires à évidence séquentielle, et ses paramètres deviennent difficiles à identifier dans des régimes très peu erronés ou mal informatifs. citeturn705069search2turn705069search5

Pour les décisions multicritères discrètes, une base plus adaptée est une **valuation par attributs suivie d’une règle de choix probabiliste**, plutôt qu’un score déterministe arbitraire. Les modèles de random utility/conditional logit donnent une représentation simple, composable et calibrable, mais héritent de propriétés de substitution fortes ; des familles dynamiques comme MDFT ou des accumulateurs multi-alternatives peuvent mieux représenter effets de contexte, attention séquentielle et temps de décision. Une comparaison expérimentale directe de modèles utilitaires, heuristiques et dynamiques montre précisément qu’ils peuvent être départagés à partir du triplet choix–temps de réponse–process tracing, et pas seulement par la proportion finale de choix. citeturn771002search8

Lorsque risque et pertes/gains subjectifs importent, **l’utilité espérée linéaire dans les probabilités ne suffit pas comme modèle descriptif universel**. La théorie des perspectives introduit référence, asymétrie gains/pertes et poids décisionnels non identiques aux probabilités objectives ; sa version cumulative étend le traitement à plusieurs issues et sépare les pondérations des gains et pertes. citeturn927599search0turn927599search6 Pour Lost Humanity, cela justifie de conserver séparément **conséquences objectives**, **croyances sur leurs probabilités** et **transformation subjective de leur valeur**. Cela concorde directement avec le contrat G2 déjà visible selon lequel `actualisation_percue` ne doit pas substituer « le vrai futur du moteur » au futur perçu par l’agent.

L’attention doit elle aussi rester distincte de la « capacité cognitive générale ». Des expériences humaines montrent qu’une charge de mémoire de travail plus forte augmente l’interférence de distracteurs, et que la disponibilité de l’attention dépend de la durée pendant laquelle des opérations concurrentes la capturent. citeturn504492search6turn504492search7 L’attentional blink fournit en outre un exemple de limitation transitoire : après traitement d’une première cible, la détection d’une seconde est temporairement dégradée dans une fenêtre temporelle donnée. citeturn504492search3 À une autre échelle, le cadre de **rational inattention** représente l’information comme coûteuse et l’allocation d’attention comme un compromis entre valeur attendue de l’information et capacité de traitement ; il est utile comme modèle agrégé, mais il s’agit d’une abstraction normative/réduite et non d’une description neurocognitive exhaustive. citeturn555038search7turn555038search8

Pour l’apprentissage, une erreur de prédiction fournit une primitive locale beaucoup plus défendable qu’un « gain d’expérience » arbitraire :

\[
\delta_t = r_t - \hat r_t,\qquad
V_{t+1}=V_t+\alpha_t\,\delta_t .
\]

Cette famille recouvre Rescorla–Wagner et de nombreux algorithmes de reinforcement learning. Le point essentiel pour P05-B n’est pas d’imposer cette équation à toute connaissance, mais d’utiliser une **mise à jour spécifique au type d’état appris**, avec feedback et contexte explicités. Les travaux expérimentaux modernes continuent de distinguer apprentissage par erreur de prédiction, attention associative et mécanismes concurrents. citeturn809914search4turn809914search5

Pour les habitudes, la dichotomie naïve « décision consciente contre automatisme » est insuffisante. Les paradigmes de dévaluation du résultat distinguent un contrôle **goal-directed**, sensible à la valeur actuelle de l’issue et à la contingence action–issue, d’un contrôle plus **habituel**, lié aux associations contexte–réponse. citeturn555038search0turn555038search2 Les habitudes ne sont pas nécessairement permanentes ni simplement « fortes » ; elles sont souvent fortement contextuelles. citeturn555038search1turn555038search3 Les modèles computationnels modernes proposent soit une arbitration entre contrôleurs model-based et model-free selon leur incertitude, soit une continuité où une planification limitée en profondeur termine son calcul sur des valeurs apprises. La pression temporelle réduit alors la profondeur de planification. citeturn809914search0turn555038search6 Cela correspond remarquablement bien à l’existence conjointe, dans G2, de `force_habitude[contexte,action]`, `attention_disponible`, `cout_changement_intention`, des poids persistants et d’un compteur d’évaluations de décision : ces variables ne devraient pas être comprimées en une seule « volonté ».

## Fonctions candidates et contrats mathématiques proposés

La proposition centrale est une **composition modulaire**, dont chaque fonction a une sortie observable ou latente clairement définie, des unités propres et une méthode de calibration hors simulation. Les équations ci-dessous sont des **candidates R**, non des décisions ratifiées et non des seuils du projet.

| Fonction candidate | Forme mathématique | Domaine / unité | Dépendances minimales | Intérêt | Limite principale |
|---|---|---|---|---|---|
| Attention disponible | \(A_t=\max(0,B_t-\sum_j \ell_{j,t})\), ou allocation contrainte \(\sum_j a_{j,t}\le B_t\) | temps ou budget cognitif par intervalle | tâches concurrentes, fatigue/stress via ports externes | Compatible avec `attention_disponible : Q>=0[temps d'attention]` | \(B_t\) n’est pas observable directement |
| Sélection attentionnelle | \(a^*=\arg\max_a [VOI(a)-C(a)]\), éventuellement information mutuelle contrainte | information ou coût subjectif | croyances, enjeux, coût d’attention | Capturer priorité plutôt qu’exposition brute | rational inattention est normative, pas une loi psychologique universelle citeturn555038search8 |
| Valeur multicritère | \(U_i=\sum_k w_k\,g_k(x_{ik})\) | unité de décision interne déclarée | conséquences perçues, poids persistants | Simple, auditable, composable | compensabilité entre critères parfois fausse |
| Valeur non compensatoire | règles lexicographiques, veto, élimination par aspects | ordinal / booléen | critères prioritaires | utile pour interdits, devoirs, contraintes | discontinuités, calibration plus difficile |
| Risque subjectif | \(V=\sum_j \pi(p_j)v(x_j-r)\) | valeur subjective | croyances probabilistes, référence | gains/pertes, faible probabilité | paramètres sensibles au domaine ; pas universel citeturn927599search6 |
| Actualisation temporelle | exponentielle \(Ae^{-kD}\), hyperbolique \(A/(1+kD)\), hyperboloïde | valeur subjective | délai perçu, bénéficiaire, issue | alternatives directement falsifiables | plusieurs formes peuvent ajuster les mêmes données citeturn771002search1turn771002search6 |
| Choix discret | \(P(i)=e^{\beta U_i}/\sum_j e^{\beta U_j}\) | probabilité | utilités perçues | sépare valuation et stochasticité | IIA dans sa forme logit simple |
| Accumulation d’évidence | \(dx=v\,dt+\sigma dW_t\), choix au franchissement d’un seuil | évidence ; temps | signaux, biais, seuil | choix + RT ; speed–accuracy trade-off | surtout décisions comparatives bien structurées citeturn809914search2 |
| Mise à jour de valeur | \(Q_{t+1}=Q_t+\alpha\delta_t\) | même unité que Q | action, contexte, feedback | apprentissage local interprétable | \(\alpha\) et bruit de choix peuvent être confondus citeturn705069search0 |
| Compétence | courbe saturante / puissance / état latent avec exercice et oubli | \([0,1]\) latent + mesure séparée | pratique, feedback, intervalle | respecte séparation compétence/performance de G2 | une loi unique ne couvre pas toutes les compétences |
| Rétention | décroissance paramétrée + renforcement espacé | probabilité de rappel/performance | dernière exposition, spacing | données hors simulation directement disponibles | spacing optimal dépend de l’horizon de rétention citeturn504492search2 |
| Force d’habitude | \(H_{c,a,t+1}=H_{c,a,t}+\alpha_h(f_t-H_{c,a,t})\), contextuelle | \([0,1]\) interne ou valeur action | contexte, répétition, issue | opérateur minimal testable | répétition seule ne prouve pas l’habitude |
| Arbitration | \(\omega_t=\sigma(\eta_0+\eta_1\Delta \text{uncertitude}+\eta_2 A_t+\dots)\), \(Q=\omega Q_{MB}+(1-\omega)Q_{MF}\) | \([0,1]\) | incertitudes, ressources | continuum habitudes/planification | modèle latent et identifiable seulement avec tâches discriminantes citeturn809914search0 |
| Profondeur de planification | \(k^*=\arg\max_k[\text{gain attendu}(k)-C_{\text{cog}}(k)]\) | nombre d’étapes | temps, attention, modèle du monde | bon pont simulation/jeu | coût cognitif non directement observable citeturn555038search6 |

La **recommandation R-P05B-1** est de ne pas créer une fonction monolithique `decision_score(person, action)`. Une décision devrait être produite par une chaîne explicite :

\[
\text{monde engagé}
\rightarrow
\text{information reçue}
\rightarrow
\text{croyances}
\rightarrow
\text{conséquences perçues}
\rightarrow
\text{valuation}
\rightarrow
\text{allocation cognitive / accumulation}
\rightarrow
\text{choix}
\rightarrow
\text{issue observée}
\rightarrow
\text{apprentissage}.
\]

Cette chaîne préserve le KEEP G2 « un état distant non observé ne modifie pas les scores locaux » et évite une fuite de vérité omnisciente dans le comportement des agents.

La **recommandation R-P05B-2** est de traiter les poids tels que `poids_survie`, `poids_confort`, `poids_autonomie`, `poids_devoir`, `poids_equite`, `poids_identite`, etc. comme des **paramètres persistants de valuation**, pas comme des utilités finales. Leur domaine G2 actuel — importances non négatives avec poids normalisés dérivés — est cohérent avec une agrégation multicritère. En revanche, G2 marque encore leur règle d’apprentissage comme manquante. P05-B doit donc rechercher séparément la stabilité interindividuelle de ces poids et leur éventuelle plasticité ; aucun \(\alpha\) commun ne doit être inventé.

La **recommandation R-P05B-3** est de maintenir trois objets différents pour la temporalité : valeur objective future dans le monde, croyance de l’agent sur ce futur, et fonction d’actualisation de cette croyance. Les données humaines montrent des inversions de préférence incompatibles avec une actualisation exponentielle unique et fournissent des cas où plusieurs variantes hyperboliques sont empiriquement proches. citeturn771002search1turn771002search3turn771002search6 L’arbitrage exponentiel/hyperbolique/hyperboloïde doit donc être empirique et éventuellement dépendant du domaine.

La **recommandation R-P05B-4** est que `force_habitude[contexte,action]` ne soit jamais définie simplement comme « nombre de répétitions normalisé ». L’habitude doit avoir un **test opératoire** : une action est d’autant plus sous contrôle habituel que son choix reste lié au contexte malgré une modification expérimentale de la valeur de son résultat ou de la contingence action–résultat. C’est précisément le rôle des expériences de dévaluation et de dégradation de contingence. citeturn555038search0turn555038search2

La **recommandation R-P05B-5** est de représenter `attention_disponible` dans une unité temporelle ou budgétaire réelle et de conserver séparément un éventuel score latent de facilité/difficulté. Le domaine G2 `Q>=0[temps d'attention]` est plus testable qu’un score adimensionnel arbitraire. Les expériences de partage temporel de la mémoire de travail fournissent précisément une relation entre durée d’occupation attentionnelle et dégradation du maintien concurrent. citeturn504492search7

## Calibration hors simulation, données et identifiabilité

P05 impose explicitement une calibration **sortie par sortie hors simulation**. Cette stratégie est scientifiquement forte à condition de ne pas confondre « ajuster chaque fonction séparément » avec « supposer leurs paramètres indépendants ». Le modèle local G2 possède déjà un test `one_output_fit_leaves_all_other_outputs_frozen`, qui doit être préservé comme KEEP architectural : une recette de calibration d’une sortie ne doit pas réentraîner implicitement les autres. En revanche, un test ultérieur de composition doit réévaluer les dépendances croisées.

Pour `attention_disponible`, les données pertinentes sont des tâches dual-task ou de mémoire de travail avec durée de traitement contrôlée, temps de réponse et taux d’erreur. Le modèle de partage temporel prédit que l’interférence dépend de la proportion de temps pendant laquelle une tâche concurrente capture l’attention. citeturn504492search7 Pour la sélection attentionnelle perceptive, des paradigmes de distracteurs et attentional blink permettent de distinguer capacité soutenue, goulot transitoire et contrôle exécutif. citeturn504492search3turn504492search6

Pour la décision multicritère, **le seul choix final est insuffisant** pour identifier correctement valuation, attention et bruit. Il faut si possible combiner choix répétés, temps de réponse, manipulations d’attributs et, lorsque disponible, ordre d’inspection ou eye-tracking. Des comparaisons directes entre random utility, heuristiques et modèles d’accumulation montrent que les données de processus apportent précisément la discrimination qui manque aux proportions de choix seules. citeturn771002search8

Pour les modèles RL, il existe un problème documenté de récupération des paramètres : différents couples « taux d’apprentissage / bruit de choix » peuvent produire des comportements très proches. L’utilisation conjointe des choix et temps de réponse améliore la récupération du taux d’apprentissage, tandis que des priors ne compensent pas nécessairement un plan expérimental pauvre en information. citeturn705069search0turn705069search1 Une condition de passage future doit donc comprendre **parameter recovery** et **model recovery** sur données synthétiques générées avec des paramètres connus ; cette pratique est standard dans le workflow de modélisation cognitive. citeturn705069search3

Pour les DDM et autres accumulateurs, les mêmes précautions s’appliquent. Des simulations montrent des difficultés d’identification particulièrement fortes avec très peu d’erreurs, et les méthodes d’estimation ne sont pas interchangeables. citeturn705069search2turn705069search7 Il serait donc incorrect d’inférer une « prudence » psychologique à partir d’un seuil DDM sans récupération démontrée sous le protocole exact utilisé par Lost Humanity.

Pour l’apprentissage de compétences, il faut séparer **état latent de compétence** et **mesure de performance** — distinction déjà présente dans le domaine G2 de `competence_effective[competence]`. L’espacement de la pratique a des effets qui dépendent de l’horizon auquel la rétention est testée ; une étude de grande ampleur avec plus de 1 350 participants trouve une interaction forte entre intervalle entre sessions et délai final de test. citeturn504492search2 Une fonction de compétence de Lost Humanity ne doit donc pas coder une constante universelle de « rendement de l’apprentissage » sans horizon, nature de tâche et mesure.

La calibration proposée doit enregistrer, pour chaque sortie P05-B, **variable mesurée**, unité, protocole, population, horizon temporel, fonction candidate, paramètres, incertitude, domaine d’interpolation, transformations, split train/validation/test, dépendances gelées, éventuels regroupements par sujet, et résultat des tests de récupération. G2 contient déjà des garde-fous contre la fuite de groupe, l’observation copiée et l’extrapolation ; ils sont à conserver.

L’identifiabilité structurelle impose également de ne pas ajuster simultanément un trop grand nombre de latents comportementalement équivalents. Par exemple, une baisse du taux de choix d’une action pourrait être expliquée par une préférence plus faible, une croyance de succès plus faible, un discount temporel plus fort, une fatigue accrue, un coût d’effort plus élevé, un seuil de décision différent ou une habitude concurrente. Sans intervention qui affecte sélectivement l’un de ces mécanismes, attribuer l’effet à l’un d’eux serait une **interprétation non identifiée**, pas une découverte causale.

## Expériences discriminantes préproposées

Ces expériences appartiennent à la passe 2 et **ne sont pas exécutées ici**. Elles sont proposées avec un résultat attendu conditionnel et un critère de réfutation qualitatif ; aucun seuil numérique d’acceptation n’est inventé.

| Expérience | Modèles opposés | Manipulation | Observable discriminant | Réfutation préproposée |
|---|---|---|---|---|
| Vitesse–précision | score statique vs accumulateur | consigne rapidité/précision à stimulus identique | distribution RT + erreurs | réfuter un DDM paramétré si la manipulation censée agir sur le seuil exige systématiquement des changements incohérents de drift ou échoue en prédiction hors échantillon |
| Charge attentionnelle | budget attentionnel vs préférence modifiée | seconde tâche contrôlée | choix, RT, mémoire | réfuter le budget partagé si une charge temporelle croissante n’affecte pas les sorties prévues alors que les contrôles confirment l’engagement de la tâche citeturn504492search7 |
| Dévaluation du résultat | habituel vs goal-directed | dévaluer une issue après apprentissage | choix en extinction | un état qualifié d’« habitude » est réfuté comme tel s’il reste pleinement et immédiatement sensible à la dévaluation dans le protocole correspondant citeturn555038search0turn555038search2 |
| Dégradation de contingence | S–R vs action–outcome | rendre le résultat indépendant de l’action | réponse | départage habitude et contrôle causal de l’action |
| Changement de contexte | habitude contextuelle vs disposition globale | transférer dans un contexte inédit | récupération de la réponse | réfuter une représentation d’habitude purement globale si l’effet dépend fortement du contexte citeturn555038search3 |
| Temps de planification | MB/MF fixe vs profondeur adaptative | pression temporelle | signatures de planification | réfuter profondeur adaptative si la pression temporelle ne modifie pas la dépendance aux transitions malgré contrôle de la compréhension citeturn555038search6 |
| Récompense revalorisée | valeur mise en cache vs modèle prospectif | changer valeur d’une issue sans nouvelle expérience de transition | choix immédiat | test direct de flexibilité model-based |
| Apprentissage de contingence | taux constant vs taux adaptatif | changer volatilité de l’environnement | vitesse de révision | sélectionner par prédiction prospective, pas seulement likelihood in-sample |
| Actualisation | exponentielle vs hyperbolique/hyperboloïde | décaler simultanément les deux échéances | points d’indifférence et inversions | réfuter exponentielle si inversions systématiques persistent sous contrôles ; départager hyperboliques par validation externe citeturn771002search1turn771002search6 |
| Risque | EU vs prospect/cumulative prospect | gains/pertes, probabilités faibles/fortes | choix | chercher le motif croisé des attitudes au risque plutôt qu’un seul coefficient de risque citeturn927599search6 |
| Multicritère compensatoire | somme pondérée vs règle de veto/lexicographique | créer un attribut extrêmement défavorable compensé par d’autres | taux de choix | un veto stable réfute une somme additive simple |
| Information privée | vérité du moteur vs croyance | modifier un état distant non observable | choix local | **doit rester invariant** tant qu’aucun signal n’est reçu ; KEEP G2 |
| Réception retardée | mise à jour instantanée vs information causale | varier délai du canal | instant de révision | toute révision avant réception viole le KEEP G2 |
| Apprentissage espacé | gain par nombre d’essais vs modèle temps-dépendant | même pratique, spacing différent | rétention différée | un simple compteur d’essais est réfuté si les trajectoires divergent avec le spacing citeturn504492search2 |
| Récupération de paramètres | modèle identifiable vs sloppy | données synthétiques à paramètres connus | corrélation/biais de récupération | refuser d’interpréter un paramètre dont la récupération échoue sous le plan d’observation prévu citeturn705069search0turn705069search1 |

Une expérience supplémentaire est essentielle au **double contexte simulation/jeu** : exécuter la même situation physique et informationnelle avec trois politiques de contrôle — agent autonome, action incarnée du joueur, politique scriptée équivalente — et vérifier que les transitions du monde utilisent la même loi. La différence doit porter sur **qui choisit l’action**, pas sur la physique, la cognition de fond ou les probabilités cachées. Cela conserve la neutralité ludique visible dans le socle documentaire, sans présumer que la formulation G1R exacte a été inspectée.

De même, l’ouverture d’une interface d’observation ou d’une fiche de personnage ne doit pas produire de nouvelles informations dans l’état cognitif de l’agent. Cette exigence découle à la fois du KEEP G2 sur les croyances et du principe documentaire de neutralité à l’observation. Les expériences doivent donc distinguer très strictement **observation par le moteur/auteur**, **perception par l’agent** et **visualisation par le joueur**.

## Composition avec G2, P03 et le jeu

La composition temporelle proposée doit respecter la séparation déjà apportée par P03 entre état antérieur, vues au même instant, durée d’intervalle, taux versionnés et adaptateurs de transition. Une boucle d’apprentissage correcte prend typiquement la forme :

\[
S_t
\rightarrow O_t
\rightarrow B_t
\rightarrow C_t
\rightarrow A_t
\rightarrow S_{t+1}
\rightarrow O_{t+1}
\rightarrow B_{t+1},
\]

où \(S\) est l’état engagé du monde, \(O\) l’observation réellement reçue, \(B\) les croyances, \(C\) le choix et \(A\) l’action engagée. La dépendance \(B_{t+1}\leftarrow B_t\) est une récurrence temporelle ; elle ne doit pas être transformée en cycle algébrique instantané. Cette discipline est directement compatible avec le résultat P03-b2.4 selon lequel la qualification des rôles temporels élimine les SCC du graphe traité.

Les items G2 les plus directement concernés et effectivement inspectés sont `attention_disponible`, `vitesse_apprentissage[competence]`, `competence_effective[competence]`, `force_habitude[contexte,action]`, `actions_connues`, `actions_physiquement_faisables`, `actualisation_percue[delai,beneficiaire]`, `cout_changement_intention`, `projets_personnels`, `seuil_confiance_action[acte]`, `seuil_refus[acte]`, `confiance[personne,domaine]`, les poids persistants de décision, les préférences d’activité/sensorielles et `compteur_evaluations_decision`. Plusieurs d’entre eux sont explicitement **BLOCKED** dans G2 parce que leur règle constitutive, leur modèle mental, leur fonction d’appraisal, leur mise à jour d’apprentissage ou leur définition opérationnelle manque. C’est exactement le type de blocage que P05-B doit résoudre ; ce ne sont pas des erreurs à supprimer artificiellement.

En particulier, le reçu P03-b2.4 classe `force_habitude`, `competence_effective`, `confiance`, les préférences et de nombreux poids parmi les cibles bloquées. **KEEP signifie ici préserver le blocage tant qu’une loi justifiée n’a pas été sélectionnée**, plutôt que lui attribuer une formule commode. La recherche présente fournit des familles candidates et les expériences capables de les discriminer, mais pas encore la preuve permettant de convertir tous ces états en EXECUTABLE_CONTRACT.

Pour le jeu, la recommandation est que l’on puisse exposer des conséquences cognitivement lisibles sans révéler directement les latents numériques. Une personne peut être décrite comme hésitante, familière avec une routine ou concentrée sans que l’interface affiche nécessairement \(\beta=3.71\), \(H=0.63\) ou un seuil DDM. Inversement, l’ergonomie ne doit pas introduire une seconde loi cognitive « spéciale joueur ». La même valuation et les mêmes conséquences doivent être disponibles aux actions autonomes et incarnées, sous réserve de différences légitimes d’information, de mandat et de contrôle.

La jouabilité introduit cependant une contrainte scientifique réelle : des agents parfaitement optimisateurs avec accès à toute l’information seraient à la fois peu plausibles et susceptibles de rendre le jeu illisible. Les limitations d’attention, la planification bornée, le bruit de décision, les habitudes contextuelles et les croyances locales fournissent des mécanismes scientifiquement défendables pour produire des comportements imparfaits sans recourir à un « facteur d’erreur » arbitraire. Le cadre de planification limitée et de recours aux valeurs mises en cache fournit précisément une manière de faire varier complexité et temps de décision sans changer les lois du monde. citeturn555038search6

## Décisions proposées, arbitrages ouverts et limites

**Preuves P.** Le corpus local établit l’existence d’un registre G2 v2 riche en états cognitifs, mais laisse précisément ouvertes les lois de nombreuses variables P05-B. Il établit aussi des KEEP utiles : causalité de l’information reçue, absence d’omniscience locale, stabilité mécanique face aux noms cosmétiques, calibration d’une sortie sans réentraînement silencieux des autres, garde-fous contre fuites de données et extrapolation, et qualification temporelle explicite de nombreuses dépendances. Le programme autonome §8, G1R/P03-R et les preuves complètes P04 ne sont pas inspectables dans les pièces présentes, donc aucune décision spécifique à ces documents n’est attribuée fictivement.

**R-P05B-1 — recommander** une architecture composée plutôt qu’un score cognitif universel : information → croyance → valuation → choix → expérience → apprentissage. **R-P05B-2 — recommander** une séparation stricte entre monde objectif, croyance, valeur subjective et politique de choix. **R-P05B-3 — recommander** un noyau multicritère combinant fonctions de critères + agrégation explicitement déclarée + stochasticité de choix, avec variantes non compensatoires lorsque les données le justifient. **R-P05B-4 — recommander** de réserver DDM/accumulateurs aux décisions pour lesquelles le temps d’accumulation et la distribution des RT sont réellement observables, plutôt que d’en faire une ontologie générale. **R-P05B-5 — recommander** un apprentissage par fonctions spécifiques au mécanisme, pas un taux global universel ; utiliser prediction error pour les valeurs apprises lorsqu’il est discriminé par les données. **R-P05B-6 — recommander** un contrôle habituel contextuel opposable expérimentalement au contrôle goal-directed, plutôt qu’un compteur de répétitions. **R-P05B-7 — recommander** d’utiliser `attention_disponible` comme ressource temporelle/budgétaire, avec coût d’allocation distinct de la valeur des actions. **R-P05B-8 — recommander** parameter recovery, model recovery et prédiction hors échantillon comme conditions de promotion d’un candidat vers une fonction calibrée ; l’ajustement in-sample seul n’est pas probant. Les difficultés d’identifiabilité des modèles RL et d’accumulation rendent cette exigence particulièrement importante. citeturn705069search0turn705069search2turn705069search3

**A-P05B-1 — arbitrage ouvert :** agrégation additive pondérée seule, modèle non compensatoire, ou architecture hybride selon familles de décisions. **A-P05B-2 :** logit simple, probit, accumulateur multi-alternatives ou modèle dynamique d’attention pour le choix ; la littérature montre qu’ils doivent être départagés avec RT/process tracing et non uniquement avec les choix. citeturn771002search8 **A-P05B-3 :** actualisation exponentielle, hyperbolique ou hyperboloïde, potentiellement variable selon type de résultat ; aucune n’est ratifiée ici. citeturn771002search1turn771002search6 **A-P05B-4 :** arbitration explicite model-based/model-free versus planification de profondeur variable ; les deux ont une base scientifique et des prédictions discriminables. citeturn809914search0turn555038search6 **A-P05B-5 :** granularité des contextes d’habitude ; trop large, elle efface la spécificité contextuelle, trop fine, elle empêche la généralisation. **A-P05B-6 :** définition d’une monnaie commune lorsque des coûts hétérogènes sont agrégés ; G2 signale déjà ce problème pour `cout_changement_intention`. **A-P05B-7 :** paramètres globaux de population, hiérarchiques par groupe ou individuels ; ce choix dépendra du volume de données et de la récupérabilité.

Aucune valeur numérique de taux d’apprentissage, bruit de choix, aversion aux pertes, discount, seuil de décision, durée d’attention, vitesse d’oubli ou force d’habitude n’est proposée comme seuil canonique. Les sources scientifiques donnent des familles, des ordres de phénomènes et des protocoles ; elles ne justifient pas de copier des paramètres d’une tâche expérimentale dans une simulation de vie générale.

La principale limite documentaire est le **programme autonome manquant**, qui empêche de vérifier le texte exact du §8 et les éventuelles obligations supplémentaires du socle commun. La seconde est l’absence de **G1R/P03-R au SHA cité**, qui interdit d’annoncer une conformité G1R complète. La troisième est que **P04x n’est ici qu’un reçu documentaire** et que les preuves P04 complètes ne sont pas disponibles ; toute interface détaillée avec représentation multiscalaire reste donc conditionnelle. Ces blocages ne remettent pas en cause les conclusions scientifiques du lot, mais ils empêchent leur transformation en décisions contractuelles ratifiées.

Le résultat de la passe 1 est ainsi un espace de candidats substantiellement réduit : **croyances locales et causalement informées ; attention limitée et allouable ; valuation multicritère distincte du choix ; choix probabiliste ou par accumulation selon le type de tâche ; apprentissage par mécanismes spécifiques avec erreur de prédiction lorsque pertinente ; habitudes contextuelles distinguées du contrôle orienté vers le but ; planification bornée par ressources ; calibration hors simulation avec récupération de paramètres et expériences de réfutation.** L’étape suivante, hors périmètre de cette réponse, serait de confronter ces candidats aux données et aux contrats exacts du programme dès que les pièces manquantes sont disponibles, puis seulement d’exécuter les expériences discriminantes de passe 2.