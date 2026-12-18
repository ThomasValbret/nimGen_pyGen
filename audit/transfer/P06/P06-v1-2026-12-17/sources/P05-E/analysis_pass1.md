# Lost Humanity — P05-E (§8) : démographie, reproduction, migration et épidémiologie

## Cadre documentaire, périmètre et éléments conservés

La présente passe reste strictement limitée à **P05-E**. La démographie, la reproduction, la migration et l'épidémiologie sont traitées comme un même sous-système parce qu'elles partagent les mêmes individus, populations, lieux, calendriers et mécanismes de changement de composition, mais les domaines voisins — économie, soin, infrastructures, droit, génétique, comportement — ne sont utilisés que comme **interfaces causales**. Aucun arbitrage n'est ici ratifié et aucun fichier, registre ou dépôt n'a été modifié.

La pièce annoncée `Lost_Humanity_programme_autonome_2026-12-16.md` n'est pas présente parmi les fichiers effectivement accessibles dans `/mnt/data`. Le dossier de transfert déclaré incomplet à l'étape 0 n'est pas apparu non plus. Ce manque empêche donc de prétendre à une qualification exhaustive de tous les UID et ports de P05-E, mais il ne bloque pas la recherche scientifique ni l'exploitation des pièces réellement disponibles. Le mandat détaillé fourni dans la requête est suffisamment précis pour encadrer cette passe.

Le socle G2 v2 est, lui, réellement disponible sous la forme de l'archive correspondant au SHA annoncé `94fd654febe73f0c54c094fbd17e37aec80f8662`. Son README indique 3 632 candidats, 234 mécanismes candidats et 12 587 arêtes, et précise explicitement que G2 reste `PARTIAL`, que les contrats M01–M40 sont propositionnels et qu'une proposition de producteur n'est pas une autorité ratifiée. [Archive G2 v2 importée](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip)

Dans ce socle, les éléments suivants sont vérifiables et doivent être **KEEP**, sans en changer le sens : `M04 — Acheminement` (`p02:d4320d7a55dbe196`), `M08 — Contagion, immunité et évolution du pathogène` (`p02:d432197a55dbf5fa`), `M20 — Concevoir, naître, grandir, vieillir et mourir` (`p02:d42b857a55d68ed0`) et `M40 — Hériter, varier et modifier la composition biologique d’une population` (`p02:d43f897a55e73ea6`). Sont également vérifiables les vues `commun.naissances[cohorte,fenetre]` (`p02:3dccb7251be509dd`), `commun.deces[cohorte,fenetre]` (`p02:da61bcd0bcc46503`), `espece.population_par_habitat_et_cohorte` (`p02:e2ac73cc1a8e96a4`) et les états `individu.etat_gestation` (`p02:32c4273c85d96186`), `individu.charge_pathogene[agent_variant]` (`p02:cf91af37c067f4f2`) et `individu.exposition_infectieuse_cumulee[agent]` (`p02:58eaaadb58070c8e`). Dans G2, les trois premières quantités collectives sont explicitement des **vues**, alors que gestation, charge pathogène et exposition infectieuse sont portées par l'individu : cette séparation est cohérente avec le principe d'une autorité unique par sortie.

Le contrat candidat M20 est particulièrement structurant : il lit notamment capacité reproductive, consentement, état de gestation, intégrité organique et obligations de soin ; il écrit l'état de gestation, le développement, la parentalité et la filiation ; il projette naissances, décès et population par habitat/cohorte. Son test candidat rappelle qu'une naissance ou un développement ne doit pas être réduit à un simple tirage de cohorte. M08 place de même l'autorité biologique chez le porteur et le milieu de contact, avec lecture du graphe et de l'intensité des contacts, de la charge pathogène, de la mémoire immunitaire et des protections. M04 possède déjà les notions de départ, transit, arrivée et perte, avec position et itinéraire engagés comme écritures candidates. Ces contrats sont donc un socle à **raffiner**, pas à remplacer. [Archive G2 v2 importée](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip)

Les expériences P04/P04x déjà exécutées sont également à **KEEP**. Elles ont déjà montré, sur leurs systèmes synthétiques et uniquement dans cette portée, qu'une représentation par seules marges peut perdre les dépendances nécessaires à une intervention ; qu'une distribution de degrés ne suffit pas à préserver une propagation SIR lorsque la topologie change ; que population, UID et autorité doivent être conservés lors des changements de résolution ; et qu'une observation passive ne doit pas consommer le hasard causal. Elles ne constituent pas une validation empirique de P05-E et ne doivent donc ni être refaites ni surinterprétées. [Rapport P04x importé](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md)

La conclusion d'architecture qui en découle est déjà forte : pour P05-E, les **quantités exactes** doivent rester des bilans ou projections exactes du registre autoritatif, tandis que les probabilités de conception, décès, déplacement ou transmission peuvent être des fonctions ajustées. Cette séparation est aussi celle du cohort-component démographique : l'identité comptable fondamentale est population suivante = survivants + naissances + entrées − sorties, tandis que les taux utilisés comme entrées peuvent être estimés. Les Nations unies utilisent précisément une méthode cohort-component par âge et sexe pour leurs projections officielles, avec hypothèses séparées de fertilité, mortalité et migration. citeturn880341search6turn880341search7

## Démographie et bilan de population

### Relation constitutive proposée

L'état démographique autoritatif ne devrait pas être une courbe de population ajustée directement. Il devrait être le **résultat exact du registre des individus et des événements démographiques** à la résolution où les identités existent, ou d'un registre conservatif de cohortes lorsqu'une résolution agrégée a momentanément autorité. Pour tout territoire ou habitat \(r\), classe \(c\) et intervalle \([t,t+\Delta t]\), le bilan de base est :

\[
N_{r,c}(t+\Delta t)
=
N_{r,c}(t)
+
B_{r,c}
-
D_{r,c}
+
I_{r,c}
-
O_{r,c}
+
T_{r,c},
\]

où \(T\) représente les transitions entre classes démographiques internes, et doit sommer à zéro sur l'ensemble des classes concernées. Ce n'est pas une hypothèse statistique mais un bilan. C'est exactement le principe structurel des méthodes cohort-component utilisées dans les projections démographiques modernes. citeturn880341search6turn880341search4

**Décision proposée : R, non ratifiée.** `espece.population_par_habitat_et_cohorte`, `commun.naissances` et `commun.deces` restent des **vues dérivées**, conformément à G2. Aucune fonction statistique ne doit écrire directement ces trois sorties si les événements source sont disponibles.

Cette décision a une conséquence importante pour le double contexte simulation/jeu. Dans le monde simulé, le joueur peut provoquer ou empêcher des **conditions causales** — accès aux soins, mobilité, logement, contraception, quarantaine, etc. — mais ne devrait pas disposer d'une commande « population +5 % » qui contourne les mécanismes. Dans l'interface ludique, au contraire, une projection « population dans dix ans » est légitime comme vue calculée, même si cette vue utilise un modèle probabiliste. Cela préserve la distinction entre action incarnée et information d'aide à la décision.

### Mortalité

Pour la mortalité, trois familles sont pertinentes.

Une première forme est un **hazard individuel ou par classe**, par exemple

\[
h_D(t\mid x)=h_0(a,t)\exp(\beta^\top x),
\]

où l'âge \(a\), l'état physiologique, l'infection, les blessures et l'accès aux soins peuvent modifier le risque. Cette forme est adaptée lorsque P05-E doit réagir causalement à des états individuels ou à des interventions.

Une deuxième forme est une **table de survie ou une probabilité discrète âge-sexe**, appropriée lorsque seules les structures démographiques sont nécessaires et que les causes fines ne sont pas simulées. Le Human Mortality Database produit précisément des taux de mortalité et tables de survie harmonisés à partir des décès et expositions, tandis que la base OMS contient les décès enregistrés par âge, sexe et cause. citeturn539127search16turn539127search3

Une troisième forme est un **modèle de risques concurrents**, nécessaire dès que la simulation distingue plusieurs causes causalement actives. Dans ce cas, additionner des probabilités finales indépendantes serait incorrect : on doit composer les hazards cause-spécifiques et tirer l'événement gagnant dans le calendrier causal.

**Décision proposée : R.** Utiliser un hazard comme représentation interne des décès causalement sensibles ; dériver les tables de mortalité comme vues/paramètres lorsque la cause détaillée n'est pas pertinente. Ne pas ajuster une fonction de mortalité commune à toutes les causes et tous les lieux.

Les données OMS exigent cependant une qualification de qualité : la base publiée contient les statistiques transmises par les systèmes nationaux d'état civil, et le portail n'affiche que les séries atteignant au moins 65 % de complétude ; la couverture et la qualité de codage des causes varient. citeturn539127search1turn539127search17 Le HMD fournit une meilleure homogénéité méthodologique pour les pays couverts, mais son périmètre géographique est beaucoup plus restreint. citeturn539127search14turn539127search16

Il serait donc méthodologiquement incorrect de calibrer un unique modèle « mortalité humaine universelle » puis de lui attribuer une portée causale mondiale. Le statut scientifique doit rester **mesuré/ajusté pour une population et une période**, puis **plausible** seulement lors de la transposition.

## Reproduction et filiation

### Séparer capacité biologique, comportement et événement

Le point central est de ne pas identifier `individu.capacite_reproductive` à une probabilité de naissance. Une naissance est le résultat d'une chaîne comprenant au minimum possibilité biologique, exposition reproductive, contraception éventuelle, conception, maintien de la grossesse et arrivée à terme. Les études prospectives de temps jusqu'à grossesse modélisent effectivement la **fecundability**, c'est-à-dire une probabilité de conception conditionnelle au cycle et à la population étudiée, et montrent qu'elle varie avec des caractéristiques individuelles et temporelles. citeturn678910search1turn678910search2

Cela conduit à une factorisation fonctionnelle candidate :

\[
P(\text{naissance})
=
P(\text{exposition reproductive})
\times
P(\text{conception}\mid\text{exposition})
\times
P(\text{survie gestationnelle}\mid\text{conception})
\times
P(\text{naissance vivante}\mid\text{gestation}),
\]

mais cette écriture est une **décomposition de mécanismes**, pas une hypothèse d'indépendance entre les facteurs. Les composantes peuvent partager des parents et de la mémoire.

Une fonction candidate de conception par cycle est :

\[
p_C = 1-\exp[-\lambda_C(a,\text{cycle},\text{santé},\text{partenaire},\text{contraception},\ldots)\Delta t].
\]

L'intérêt d'un hazard est de conserver correctement la temporalité et le changement de risque au cours du temps. Les modèles démographiques d'historique événementiel font précisément varier le risque de naissance avec l'âge, la parité et des covariables fixes ou temporelles, puis simulent les trajectoires individuelles avant d'en dériver les indicateurs agrégés. citeturn642809search2turn642809search3

Une alternative est une **équation d'état reproductive mécaniste**, avec états « non exposé / exposé / gestation / postpartum / stérilité », pertinente si le jeu doit faire émerger délai jusqu'à conception, grossesse et espacement des naissances. Les travaux récents de modélisation individuelle montrent qu'un modèle mécaniste relativement simple du processus reproductif peut être ajusté à des taux de fécondité par âge, tout en rappelant que des agrégats ne permettent pas d'identifier arbitrairement toute la microstructure. citeturn642809search4turn642809search10

Une troisième forme est un modèle purement **âge-parité** utilisant des taux spécifiques. Le Human Fertility Database fournit précisément des taux par âge, cohorte et, lorsque disponibles, ordre de naissance, ainsi que ratios de progression de parité et tables de fécondité. citeturn539127search10turn539127search6 Cette forme est excellente comme cible de calibration démographique, mais beaucoup moins satisfaisante comme mécanisme causal si des interventions du jeu modifient contraception, accès aux soins ou conditions biologiques.

**Décision proposée : R.** Conserver M20 et `individu.etat_gestation` comme mécanisme/état causal ; modéliser la conception et les transitions gestationnelles par hazards ou événements temporisés ; utiliser les taux âge-parité comme contraintes de calibration et de validation, non comme cause autonome.

### Mort fœtale, fausse couche et mémoire

Le risque de perte gestationnelle ne doit pas être remplacé par une constante universelle. De grandes données de registre montrent notamment une dépendance très forte à l'âge maternel et à l'histoire obstétricale. citeturn678910search6 Cela justifie que la gestation possède une **mémoire minimale** : âge gestationnel, histoire reproductive pertinente et états de santé nécessaires au mécanisme.

Cette mémoire ne justifie pas pour autant d'introduire tous les antécédents disponibles comme causes. Les associations observées dans les cohortes sont souvent conditionnelles au recrutement, à la définition de grossesse et à la mesure des pertes précoces. Il faut donc distinguer une variable utilisée pour prédire d'une variable causale réellement manipulable.

### Filiation et création d'identité

G2 impose déjà qu'une nouvelle personne reçoive un nouvel UID à la naissance et que la filiation ne soit pas déduite par simple appartenance. C'est une décision à conserver. Elle est particulièrement importante pour l'hérédité, les obligations de soin et la succession : un événement de naissance doit produire **une identité**, **des relations de filiation** et **un événement démographique**, pas seulement incrémenter un compteur.

M40 peut ensuite exploiter cette filiation pour l'hérédité. P05-E ne doit pas refaire le lot génétique ; il lui suffit de garantir que naissance, filiation et changement de composition démographique soient transmis aux interfaces appropriées.

### Conséquence ludique

Le modèle doit permettre que des trajectoires démographiques émergent d'interactions entre santé, coût temporel, intention, contraception, mortalité et conditions sociales, sans transformer le jeu en optimisation mécanique du « nombre d'enfants ». Les leviers du joueur doivent agir sur des conditions ou des institutions lorsqu'ils sont causalement plausibles. La fécondité agrégée est alors un résultat émergent et une information de planification.

## Migration et mobilité résidentielle

### Trois niveaux à ne pas confondre

P05-E doit distinguer :

1. **décision ou propension à partir** ;
2. **choix d'une destination** ;
3. **déplacement physique et arrivée**.

Le troisième niveau appartient déjà en partie à M04. Une intention de migration ne doit donc pas déplacer instantanément `individu.position`. Le départ, le transit et l'arrivée doivent rester des événements distincts, ce qui permet de représenter capacité des routes, fermeture des corridors, pertes de contact, retours et délais. Cette séparation est également nécessaire pour l'épidémiologie : une personne en transit possède des contacts différents d'une personne déjà résidente.

### Formes candidates

Une première famille est le **modèle gravitaire** :

\[
F_{ij}
=
K
\frac{P_i^\alpha P_j^\beta}{f(d_{ij})},
\]

simple, compact et souvent performant empiriquement. Son principal défaut pour Lost Humanity est qu'il prédit des flux mais ne représente pas naturellement les motifs, les contraintes individuelles ni les choix discrets.

Une deuxième famille est le **modèle de radiation**, dans lequel les flux dépendent des opportunités présentes entre origine et destination. Le modèle original a été proposé comme modèle sans paramètre ajusté à partir de la distribution de population et reproduit plusieurs types de mobilité. citeturn642809search0 Il n'est néanmoins pas universel : des comparaisons empiriques montrent que le modèle gravitaire peut mieux fonctionner selon l'échelle, et le radiation original peut sous-estimer des déplacements longs ou des flux liés aux grandes villes. citeturn642809search7turn642809search8

Une troisième famille est le **choix discret individuel** :

\[
P(i\rightarrow j)
=
\frac{\exp(U_{ij})}{\sum_k\exp(U_{ik})},
\]

avec utilité dépendant par exemple du coût de trajet, de la sécurité, des revenus attendus, du logement, des proches ou des droits d'entrée. Des études de migrations réelles utilisent précisément des modèles conditionnels de choix de destination et montrent que proximité des proches, économie et hétérogénéité des préférences peuvent modifier les destinations. citeturn475203search0turn475203search1

Enfin, une quatrième famille sépare **intensité du flux** et **assortativité des destinations** ; des travaux récents montrent qu'une diaspora existante peut améliorer la prédiction de destinations de migrants, ce qui illustre l'intérêt de conserver les relations sociales plutôt que la seule distance. citeturn475203search5

**Décision proposée : R.** Pour une migration causalement jouable, préférer un modèle en deux étages : hazard de départ + choix discret de destination, puis confier l'exécution physique à M04. Gravity/radiation restent de bons modèles de référence et de validation agrégée, mais ne doivent pas être l'autorité de la position individuelle.

### États, parents et frontières

Le **hazard de départ** peut dépendre de parents vérifiables tels que situation locale, liens familiaux, logement, emploi ou sécurité si ces mécanismes existent réellement dans le monde simulé. Le **choix de destination** dépend de l'ensemble des destinations admissibles et des informations accessibles à l'agent, et non nécessairement de l'état omniscient du monde.

Le modèle doit aussi distinguer migration durable, déplacement temporaire, navette et fuite forcée. Les données de stock migratoire des Nations unies ne sont pas des trajectoires individuelles ni des flux complets : l'édition 2024 fournit principalement des effectifs par origine/destination et sexe, et précise que toutes les dimensions ne sont pas disponibles au même millésime. citeturn539127search0turn539127search58 Les utiliser directement pour calibrer un hazard individuel serait donc une erreur d'identifiabilité.

**Décision proposée : A / OPEN** pour le modèle empirique de départ, car le jeu de données cible et la géographie de Lost Humanity ne sont pas encore fixés dans les pièces accessibles.

### Conséquence ludique

Cette architecture permet des conséquences intéressantes sans scripts artificiels : saturation d'un refuge, déplacement en chaîne, séparation familiale, migration de retour, corridor fermé, fuite épidémique ou recolonisation. Mais le choix final doit rester conditionné par ce que l'agent peut réellement savoir et faire. Un modèle qui utilise comme entrée « la meilleure destination réelle » créerait une omniscience non justifiée.

## Épidémiologie et propagation infectieuse

### KEEP du résultat P04x

Le contre-exemple P04x sur deux graphes de même degré mais de propagation radicalement différente ne doit pas être rejoué. Il établit déjà, dans sa portée synthétique, qu'une distribution de degrés n'est pas une statistique suffisante pour un mécanisme de contagion donné. Cette conclusion est cohérente avec la littérature analytique : clustering, structure de ménage, hétérogénéité des degrés et structure multilayer peuvent modifier seuil, vitesse, taille finale et efficacité des interventions. citeturn516994search0turn516994search1turn516994search7

La conséquence P05-E est nette : une vue agrégée de type « nombre moyen de contacts » peut être utile, mais ne peut pas être utilisée comme représentation causale générale.

### Noyau candidat

Le M08 existant fournit une base très cohérente : contacts, intensité de contact, charge pathogène, mémoire immunitaire et protection comme entrées ; exposition cumulée, charge, immunité et contamination de lots comme écritures ; clairance et production pathogène comme projections.

Le mécanisme de transmission peut être formulé comme un hazard :

\[
\lambda_i(t)
=
\sum_{j\in \mathcal N_i(t)}
w_{ij}(t)
\,\beta_{v}
\,g[L_j(t)]
\,s_i(t)
+
\lambda_i^{env}(t),
\]

où \(w_{ij}\) représente l'intensité du contact, \(L_j\) l'infectiosité liée à la charge de l'émetteur, \(s_i\) la susceptibilité et \(\lambda^{env}\) une voie environnementale explicitement séparée lorsqu'elle existe.

Cette relation respecte l'idée de M08 selon laquelle une infection provient d'un contact ou milieu causal, pas d'une simple lecture de statistiques. Elle permet aussi de conserver l'identité de l'exposition et de l'agent pathogène.

Pour l'évolution interne, une chaîne `susceptible → exposé → infectieux → récupéré` peut constituer une projection grossière, mais les délais ne devraient pas nécessairement être exponentiels. La théorie des intervalles de génération montre que le calendrier de transmission et les distributions d'intervalle observées dépendent de la dynamique de l'épidémie ; une équation de renouvellement est une représentation agrégée utile, mais elle ne remplace pas automatiquement l'histoire individuelle. citeturn516994search6

**Décision proposée : R.** M08 reste l'autorité mécaniste candidate ; les compartiments S/E/I/R sont des **projections ou régimes réduits** lorsqu'ils sont suffisants, pas l'état canonique universel de tous les agents.

### Réseaux, ménages et couches de contact

Lorsque les ménages, lieux de travail, écoles ou espaces communautaires existent comme objets, leur structure ne devrait pas être écrasée dans un seul coefficient \(\beta\). Les modèles de réseau avec ménage montrent que cette structure peut modifier substantiellement la propagation et les interventions. citeturn516994search1turn516994search3 Des modèles multilayer obtiennent également des trajectoires différentes d'un SIR homogène pour une même population, précisément parce que les couches portent des structures de contact distinctes. citeturn516994search7

**Décision proposée : R.** Au minimum, conserver une séparation entre contacts de foyer, contacts réguliers structurés et contacts transitoires/spatiaux lorsque ces couches ont des interventions différentes.

Cela ne signifie pas qu'il faut matérialiser tous les liens à tout instant. Conformément à P04/P04x, une représentation agrégée peut être utilisée lorsque les statistiques suffisantes du mécanisme sont démontrées. Un foyer actif ou un foyer contenant un infectieux rare peut être matérialisé finement, tandis qu'une grande population stable peut utiliser une approximation agrégée avec budget d'erreur R2 explicite.

### Identifiabilité

Les modèles épidémiques peuvent être structurellement identifiables tout en étant pratiquement non identifiables à partir de données limitées. Dans un SEIR classique, par exemple, des ensembles de paramètres peuvent produire des trajectoires précoces très similaires avant le pic. citeturn516994search8 Les modèles de réseau ajoutent encore des paramètres de structure et de transmission, dont l'identifiabilité dépend des observables disponibles. citeturn516994search9

Il faut donc refuser un ajustement global « tous paramètres à la fois » sur une seule courbe d'incidence. P05-E doit plutôt calibrer séparément ce qui est réellement observé : distributions temporelles, taux d'attaque par ménage, incidence par âge, séroprévalence, structure des contacts, etc., puis tester le modèle sur des observables non utilisées pour l'ajustement.

**Décision proposée : R.** Chaque paramètre épidémiologique doit porter une provenance et un statut `mesuré`, `ajusté`, `plausible`, `convention`, `non identifié` ou `bloqué`. Aucun coefficient ne devient causal simplement parce qu'il améliore une courbe globale.

## Comparaison des architectures et décisions à instruire

La comparaison contradictoire conduit à une architecture **hybride événementielle et multirésolution**, non à un modèle unique.

| Sous-système | Formes comparées | Proposition P05-E | Statut de preuve |
|---|---|---|---|
| Population | bilan exact ; cohort-component ; courbe ajustée | **Bilan exact + projections cohort-component** | Exact pour le bilan ; empirique pour les taux |
| Mortalité | table âge-sexe ; hazard ; risques concurrents | **Hazard / risques concurrents lorsque causal ; table comme réduction** | Mesuré/ajusté selon source |
| Reproduction | ASFR ; hazard âge-parité ; mécanisme cycle/gestation | **Hazards événementiels + état gestation + validation sur ASFR/parité** | Ajusté + mécanisme plausible |
| Migration | gravity ; radiation ; choix discret | **Hazard de départ + choix discret + M04 pour transit** | Ajusté ; OPEN pour coefficients |
| Epidémie | SIR homogène ; réseau ; renouvellement ; ABM | **M08 réseau/multicouche, réduction SIR/renewal seulement si suffisante** | Mécanisme candidat |
| Vues démographiques | modèle prédictif autonome ; agrégat exact | **Filtre/bilan exact quand possible** | Exact |
| Hérédité | taux de population ; filiation individuelle | **Interface M20→M40 par naissance/filiation** | KEEP G2 |

Le point commun de ces décisions est que **l'événement et l'identité sont autoritatifs, les agrégats sont principalement des projections**. Cette structure est compatible avec les invariants de conservation déjà testés dans P04x et avec les contrats candidats M04/M08/M20/M40.

Elle évite quatre erreurs concurrentes : traiter les marges démographiques comme une population complète ; assimiler la fertilité observée à une loi biologique ; transformer un flux de migration en téléportation ; et confondre incidence épidémique agrégée avec mécanisme de transmission.

Pour la simulation, cette architecture offre une causalité exploitable et des changements de résolution sûrs. Pour le jeu, elle permet au contraire d'exposer des indicateurs simples — croissance, dépendance démographique, taux d'attaque, migration nette — sans que ces indicateurs deviennent des boutons magiques du monde.

## Expériences discriminantes et validation avant ratification

Les expériences ci-dessous sont celles qui apporteraient une information nouvelle. Les expériences P04/P04x de conservation de population, marges/corrélations, topologie SIR à même degré et neutralité d'observation sont **KEEP et ne doivent pas être répétées**.

**Reproduction.** Comparer sur les mêmes données trois formes : taux âge-sexe seul, hazard âge-parité, et modèle état/cycle/gestation. Ajuster chacune sur une période ou cohorte, puis valider hors échantillon sur distribution de l'âge à la naissance, progression de parité, intervalles inter-naissances et nombre final d'enfants. Le modèle le plus complexe n'est retenu que s'il améliore des observables non utilisées à l'ajustement. Les données HFD permettent précisément des validations par âge, cohorte et ordre de naissance. citeturn539127search10turn539127search61

Une ablation importante consiste à retirer la parité du hazard. Si la prédiction hors échantillon des transitions d'ordre de naissance se dégrade fortement, la parité est structurellement utile ; sinon elle peut rester une vue plutôt qu'un parent causal.

**Mortalité.** Comparer table âge-sexe, hazard individuel et risques concurrents sur des périodes de validation distinctes. La métrique ne doit pas être seulement le nombre total de morts : il faut comparer survie par âge, distribution des âges au décès et, si les causes sont modélisées, mortalité cause-spécifique. Les écarts de couverture de la base OMS imposent des partitions par pays et qualité de système, pas un simple mélange global. citeturn539127search3turn539127search17

**Migration.** Comparer gravity, radiation et choix discret sur les mêmes matrices origine-destination et avec des partitions géographiques/temporaires. Évaluer erreur de flux, distribution des distances, destinations rares et extrapolation vers des zones non observées. La littérature montre déjà que le classement gravity/radiation dépend de l'échelle, ce qui rend une validation multi-échelle indispensable. citeturn642809search7turn475203search7 Une seconde expérience doit couper les liens sociaux/diaspora du modèle de choix : si les destinations changent fortement alors que les totaux restent corrects, les relations sociales doivent être conservées pour les conséquences ludiques. citeturn475203search5

**Épidémiologie.** Puisque le contre-exemple « même degré, topologie différente » est déjà acquis, l'expérience suivante doit tester une question différente : même incidence agrégée de départ, mais structure de foyer différente. Ajuster les modèles sur la phase initiale puis comparer l'effet d'une intervention ciblée sur ménages, d'une intervention uniforme et d'une restriction de mobilité. Les modèles de réseau/ménages prédisent précisément que la structure peut changer les effets d'intervention. citeturn516994search1turn516994search2

Une seconde expérience doit comparer un modèle M08 détaillé et sa réduction S/E/I/R en faisant varier population, prévalence et taille des groupes. La réduction est acceptable uniquement dans les régimes où les observables importantes — extinction, pic, taille finale, charge sur le soin — restent dans un budget R2 préenregistré.

**Couplage migration–épidémie.** Cette expérience est particulièrement discriminante pour P05-E : fixer exactement le même nombre de migrants mais modifier leur calendrier, leurs destinations et leurs liens de contact. Si les trajectoires épidémiques divergent, alors « migration nette » n'est pas une statistique suffisante du couplage. Cela constitue une prédiction scientifique de l'architecture, pas un résultat déjà établi.

**Couplage reproduction–mortalité–migration.** Le test de cohérence exact doit vérifier après chaque événement :

\[
\Delta N
=
B-D+I-O,
\]

à transitions internes annulées. Cette propriété ne nécessite aucun refit et doit être un invariant R1. Les taux et choix de modèles n'ont pas le droit de casser ce bilan.

**Validation causale.** Pour toute variable supposée cause, une ablation ou intervention doit être distinguée d'une simple corrélation. Les coefficients issus de données observationnelles de fertilité ou migration ne doivent pas être interprétés comme effets d'une politique sans dessin causal ou expérience appropriée. Cette précaution est particulièrement importante pour les modèles de comportements reproductifs et migratoires, où de nombreuses covariables sont endogènes.

### Décisions proposées à transmettre à l'arbitrage

La proposition centrale est de **conserver M04, M08, M20 et M40**, avec leurs UID vérifiés, et de ne pas créer une seconde autorité P05-E concurrente.

La population, les naissances, décès et agrégats par habitat/cohorte doivent rester des **sorties dérivées exactes** dès que leurs événements sources sont connus. Proposition : **R, non ratifiée**.

La reproduction doit être représentée comme une chaîne événementielle séparant capacité, exposition reproductive, conception, gestation et naissance, avec hazards ajustés et état de gestation autoritatif. Proposition : **R, non ratifiée**.

La mortalité doit être un hazard ou un ensemble de risques concurrents lorsqu'elle dépend d'états simulés ; les tables âge-sexe restent une réduction légitime pour les contextes où les causes détaillées ne sont pas requises. Proposition : **R, non ratifiée**.

La migration doit distinguer intention de partir, destination et déplacement physique. Le modèle candidat privilégié est hazard de départ + choix discret de destination, M04 restant l'autorité du transit et de la position. Les coefficients restent **OPEN/A** faute de corpus empirique cible arrêté.

L'épidémiologie doit conserver les états individuels de M08 et la structure de contact pertinente aux interventions. SIR/SEIR et équations de renouvellement sont des réductions acceptables uniquement après démonstration de suffisance pour les observables concernées. Proposition : **R, non ratifiée**. Les travaux analytiques et empiriques sur les réseaux confirment que ménage, clustering et multilayer peuvent changer les trajectoires et les interventions. citeturn516994search0turn516994search1turn516994search7

Les calibrations doivent être **sortie par sortie**, avec données d'ajustement et validation séparées, partitions temporelles et géographiques, incertitude propagée et paramètres non identifiables explicitement marqués. Les modèles épidémiques montrent concrètement qu'une bonne adéquation de trajectoire ne garantit pas l'identifiabilité des paramètres. citeturn516994search8turn516994search9

Enfin, les preuves P04/P04x sur conservation, représentations marginales, topologie épidémique et neutralité d'observation restent **KEEP dans leur portée exacte**. Elles justifient des contraintes architecturales, mais ne doivent pas être requalifiées en validation empirique de la démographie humaine, de la migration ou des maladies réelles. [Rapport P04x importé](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md)