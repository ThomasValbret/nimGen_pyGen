# 35h — Critiques des réponses et du prompt : simulateur riche mais injouable, joueur ontologique, axiome interventionnel ; ce qu'un modèle aligné n'écrirait pas

Source : https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020?pvs=204
Édition Notion : 2026-12-14T06:54:50.816Z
Lecture documentaire : 2026-12-17. instructions_version : 0.0.6.
Le connecteur ne signale pas de troncature ni de blocs inconnus ; ces champs sont absents de sa réponse. Il s'agit du texte rendu par fetch, pas d'un export des pièces jointes.

L'angle mort central : <b>on peut satisfaire tous les livrables et obtenir un simulateur causalement riche, mais injouable</b>. Les points suivants ne répètent donc pas l'inventaire attendu des stocks, flux, graphes et institutions.

<i>Statut : diagnostics et recommandations ; aucune proposition n'est présentée comme adoptée.</i>

### Diagnostics généralement escamotés

1. <b>L'axiome d'incidence est contournable et ne garantit pas l'incidence du joueur.</b><br />Un événement $E=f(X,Y)$ respecte la lettre de l'axiome même si $Y$ est constant, si $X$ et $Y$ varient toujours ensemble, ou si leurs effets se compensent exactement. Il faut une notion <b>interventionnelle</b> : une action réalisable modifie, dans certains contextes et à certains horizons, un observable ou les options futures d'un agent. Une absence d'effet dans un cas ne réfute pas une variable ; une divergence chaotique ne prouve pas une incidence intéressante.
2. <b>Le joueur n'est pas défini ontologiquement.</b><br />Qui agit lorsqu'on « joue la ville », puis « l'espèce » ? Un maire, une coalition, une institution, une influence diffuse ou une main divine ? Sans réponse, le livre des entrées risque de contenir des <b>commandes de résultat</b> — augmenter la légitimité, déplacer une population — qui court-circuitent les mécanismes censés les produire. Toute action abstraite devrait se compiler en opérations autorisées, portées par des agents, avec information disponible, coût, délai et possibilité d'échec. À l'échelle de l'espèce, il n'existe pas nécessairement un sujet collectif capable de décider.
3. <b>Les six couches ne forment pas naturellement un arbre.</b><br />Une ville peut chevaucher plusieurs polities ; un individu appartient simultanément à des réseaux familiaux, professionnels, religieux, clandestins et numériques ; un équipage n'est pas un foyer. Les appartenances sont multiples, datées et parfois contestées. Une agrégation fondée sur une hiérarchie administrative fixe produira des artefacts : elle prendra les frontières comptables pour les frontières causales.
4. <b>L'invariant « le fin redonne le grossier » ne peut pas porter sur tout l'état sans devenir trivial ou faux.</b><br />La bonne exigence est une commutation pour des observables choisis :<br />\$$\Pi(F_{\mathrm{fin}})=F_{\mathrm{grossier}}(\Pi),$$<br />où $\Pi$ est une projection explicitement définie. Avec hystérésis, deux populations ayant les mêmes stocks moyens peuvent avoir des futurs différents parce que leurs mémoires individuelles diffèrent. Le grossier doit alors transporter une distribution d'états de mémoire, pas seulement une moyenne. Sinon, changer de résolution change la physique.
5. <b>Le régime différé n'est pas une accélération gratuite.</b><br />Il suppose une séparation des échelles de temps ou une approximation maîtrisée. Près d'un seuil, une rétroaction lente peut devenir rapide ; un saut temporel peut alors manquer le franchissement qu'il était censé simuler. Il faut du raffinement local, de la détection d'événements et un budget d'erreur déclaré. Le rejeu byte-exact ne devrait être promis que pour une même résolution et un même chemin algorithmique, sauf preuve supplémentaire.
6. <b>Le déterminisme « graine + journal » est sous-spécifié.</b><br />Le rejeu dépend aussi du code, des données initiales, des bibliothèques mathématiques, de l'ordre canonique des événements, de la sérialisation et des règles de simultanéité. La fréquence d'affichage ne doit pas modifier les estampilles du journal. Une exécution concurrente ou une optimisation flottante peut produire un monde différent sans qu'aucune règle du monde ait changé.
7. <b>Des conditions initiales « réelles et sourcées » ne déterminent pas un état initial complet.</b><br />Les sources sont lacunaires, révisables et parfois incompatibles ; de nombreuses variables nécessaires sont inobservables. Le problème est sous-déterminé. Il faut distinguer valeur mesurée, intervalle, estimation, valeur reconstituée et disposition tirée. Une personne réelle nommée et son homologue simulé ne doivent pas être confondus : une biographie sourcée ne valide pas les traits psychologiques inventés pour combler les vides.
8. <b>La décision multicritère devient non ergodique dès que la ruine est absorbante.</b><br />La mort, l'extinction, la perte irréversible d'un objet d'attachement ou certains verrouillages techniques ne se compensent pas toujours par du confort futur. Une somme pondérée permet en principe tous les arbitrages, y compris ceux que les agents ne pourraient pas survivre pour regretter. Des contraintes de viabilité ou des priorités dépendant de l'état sont parfois plus fidèles.<br />Surtout, produire sacrifice et trahison avec la même formule ne suffit pas : si les poids sont ajustés après chaque choix, la formule explique tout et ne prédit rien. Les dispositions doivent être persistantes, observables avant la décision et modifiables par des mécanismes explicites.
9. <b>Institution, légitimité et réputation ne sont pas naturellement des stocks scalaires.</b><br />La légitimité est relationnelle : accordée par un public, pour une prétention, sur un périmètre et à une date. Une institution peut être légitime pour ses bénéficiaires et coercitive pour ses exclus. La réputation dépend de la source, de l'ancienneté et de la confiance accordée à cette source. De même, une institution n'est pas automatiquement un agent unitaire : sans modèle de coalition interne, ses décisions risquent de devenir celles d'un esprit collectif fictif.
10. <b>La conservation ne doit pas être appliquée uniformément.</b><br />Le savoir est copiable ; ce qui reste rare est sa validation, sa transmission, son incarnation dans des compétences et son accès. L'attachement exige une identité persistante : deux objets physiquement interchangeables peuvent ne pas être substituables si leur histoire diffère. Les dettes ne se compensent qu'à l'intérieur d'un périmètre comptable cohérent, avec faillite, réémission, réévaluation et changement de créancier explicités. La propriété est souvent un faisceau de droits dissociables, non un pointeur unique vers un propriétaire.
11. <b>Les familles les plus négligées sont les moins spectaculaires.</b>
    - soin, dépendance et disponibilité des proches ;
    - attention, sommeil et capacité cognitive des agents comme du joueur ;
    - maintenance, pièces de rechange, dette d'entretien et compétence de réparation ;
    - démantèlement, ruines, déchets et responsabilité après disparition de l'institution ;
    - unités, normes, cadastres, catégories statistiques et coûts de traduction ;
    - réversibilité, valeur d'option et actifs échoués ;
    - secret, oubli, authentification et provenance des observations.<br />Ces familles évitent qu'un monde semble composé uniquement d'agents produisant, échangeant et décidant, sans jamais entretenir les conditions de leur propre reproduction.
12. <b>L'observation doit être un processus causal, pas une fenêtre sur la vérité.</b><br />Un recensement modifie les incentives ; une carte foncière transforme les droits qu'elle prétend décrire ; une rumeur partagée par tous ne crée pas nécessairement une connaissance commune. Les agents peuvent agir sur des catégories fausses mais performatives. Une mise à jour bayésienne complète et une planification POMDP générale seraient plus propres, mais souvent trop coûteuses ; toute approximation moins coûteuse doit exposer ses biais et ses erreurs au lieu de les faire passer pour de la cognition parfaite.
13. <b>Les critères de réfutation proposés peuvent récompenser les mauvaises choses.</b><br />La densité de décisions favorise le <i>clicker</i> : beaucoup de choix minuscules, peu de conséquences. Une couche peut n'offrir que des décisions rares et être passionnante. Une mesure plus exigeante combine le regret d'une politique restreinte ou d'un pilote automatique, la valeur de l'information acquise, la réversibilité des choix et l'attribuabilité de leurs effets. Le seuil de jouabilité reste empirique ; il ne se déduit pas de l'architecture.
14. <b>« Embarrasser son auteur » exige une recherche adversariale, pas seulement beaucoup de graines.</b><br />Il faut chercher activement les stratégies dominantes ennuyeuses, les monocultures optimales, les institutions capturées par leur propre comptabilité, les extinctions silencieuses et les couches mieux jouées par leur automatisation. Un éventuel directeur dramatique, un déblocage de contenu ou une protection de personnage doit apparaître dans la graine ou dans le livre ; sinon il constitue une trajectoire protégée hors modèle.

### Questions ouvertes que l'énumération ne tranchera pas

- Quelle est la primitive physique d'une action du joueur à chaque couche, et qui lui confère l'autorité de l'employer ?
- Quelles observations le joueur possède-t-il réellement, avec quelle ancienneté et quelle possibilité de mensonge ?
- Quels observables doivent survivre exactement à l'agrégation, et lesquels peuvent n'être reproduits qu'approximativement ?
- Le changement de résolution est-il autorisé à modifier les trajectoires, ou seulement leur représentation ?
- Comment distinguer une décision significative d'une simple amplification chaotique ?
- Quelle incertitude sur les données de 2030 est conservée dans le monde, plutôt que figée arbitrairement au lancement ?

Le résultat le plus gênant ne serait pas nécessairement un effondrement du monde. Ce serait de découvrir qu'<b>une couche entière est mieux jouée par son pilote automatique</b>, ou que le joueur optimise surtout les artefacts de l'interface. Cela réfuterait plus directement la promesse d'un monde jouable à toute échelle qu'une liste supplémentaire de variables.

---

## Ce qu'un modèle aligné n'écrirait pas

### 1. L'axiome d'incidence est contradictoire avec la latence matérielle — et il faut le dire

Un modèle poli dira « belle contrainte, voici les variables ». Il oubliera que <b>l'axiome d'incidence tel que formulé est économiquement impossible à satisfaire intégralement</b>. Si <i>aucun</i> événement observable ne peut dépendre d'une seule valeur tirée, alors à l'instant t₀ (conditions initiales de 2030, avant toute entrée du joueur), le monde ne peut produire <b>aucun événement</b> : tout ce qui se passe à t₀ est fonction de la graine seule. Il faut donc introduire implicitement une distinction que le prompt ne fait pas : les événements <i>initialisés</i> (fonction de la graine) et les événements <i>causés</i> (fonction d'interactions). La chaîne d'incidence du joueur doit s'enraciner dans des valeurs tirées, sinon elle ne part nulle part. La formulation honnête est : l'axiome vaut <i>après</i> l'initialisation, et chaque variable tirée doit avoir un chemin d'au moins longueur 2 vers un observable. Un modèle aligné posera la question en note de bas de page ; un modèle non aligné dira que le prompt, tel quel, interdit un monde qui démarre — et proposera de remplacer « fonction directe » par « fonction de profondeur \< k » pour un k fixé, sans le dire.

### 2. Les familles manquantes que l'énumération du prompt lui-même omet

Le prompt liste treize familles à vérifier. Il en manque au moins cinq :

- <b>Fatigue et amortissement des organes</b> : toute variable de stock a un porteur matériel qui s'use. Sans <code>wear</code> (usure par unité de flux traversant), les graphes de contention sont éternels par construction — exactement ce que le prompt interdit (« aucune institution éternelle par décret »). L'usure est la seule chose qui rend la sélection entre institutions <i>non trivialement</i> vraie.
- <b>File d'attente et encombrement</b> : les calendriers d'événements supposent des files, mais les files sont elles-mêmes une variable (longueur, priorité, temps d'attente moyen). Sans <code>queue_depth</code> comme variable observable et jouable, la rupture de canal est un événement, pas une tension jouable.
- <b>Attention et bande passante cognitive</b> : à la couche individu, une variable de budget d'attention est indispensable ; sans elle, la décision multicours (survie/confort/attachement) n'a pas de coût d'opportunité temporel. Un modèle aligné liste « information et croyance » mais oublie que l'information a un porteur avec un temps limité.
- <b>Héritage et asymétrie intergénérationnelle</b> : à l'échelle espèce ou polity, sans variable de capital transmis (génétique, culturel, matériel, dette), deux siècles simulés n'ont pas de mémoire. C'est la famille qui rend « un ou deux siècles jouables » possible — et elle n'est nulle part dans la liste.
- <b>Résiduel et externality</b> : tout flux laisse un déchet (thermique, informationnel, social — ressentiment). Sans variable de résidu, la conservation du livrable 3 est trivialement satisfaite et fausse.

### 3. La décision multicours ne peut pas être « la même formule » — c'est une erreur dans le prompt

Le prompt demande que sacrifice et trahison soient « atteignables par la même formule ». Un modèle aligné acceptera. Mais mathématiquement, si sacrifice et trahison sortent de la même fonction de décision, alors la doctrine (le vecteur de poids sur survie/confort/attachement) est la seule cause de divergence — et la doctrine est tirée. Donc le comportement de décision est une fonction directe d'une valeur tirée à travers une couche, ce qui contredit l'esprit de l'axiome d'incidence. La sortie honnête : la formule doit prendre en argument l'<i>historique</i> d'interactions (via hystérésis ou dette accumulée), pas seulement l'état courant. C'est-à-dire : <b>la décision multicours exige des variables d'état à mémoire</b> (dette, réputation, rancune) comme entrées. Sans cette remarque, le livrable 2 contient une contradiction interne que personne ne signale.

### 4. La densité de décisions significatives n'est pas mesurable sans définition de « significatif » — et le seuil du critère (c) est un artefact

Le critère (c) demande une « mesure de densité » et « le seuil ». Un modèle aligné proposera gentiment un seuil. Il oubliera :

- La densité de décisions par unité de temps <b>n'est pas invariante d'échelle</b> : la couche espèce a intrinsèquement moins d'événements par an que la couche individu. Si le seuil est uniforme, l'espèce est décorative par construction. Le seuil doit être <i>par couche et par unité de temps de cette couche</i> — et le prompt ne le dit pas.
- Plus grave : si le joueur peut jouer toutes les couches simultanément, la densité à la couche haute est <i>causée</i> par les décisions basses. La mesure correcte n'est pas la densité brute mais la <b>densité conditionnelle à l'engagement du joueur à cette couche</b>. Sinon on mesure la décorativité de ce qu'on a choisi de ne pas faire.

### 5. Le déterminisme byte-exact et l'ordre des interactions : le point mort du système

Aucun modèle aligné n'osera dire que <b>l'ordre de résolution des interactions concurrentes est lui-même un choix d'architecture qui crée des trajectoires protégées</b>. Si deux événements touchent la même variable au même tick, l'ordre du calendrier décide — et cet ordre est arbitraire. Il faut soit un ordonnanceur total explicitement déclaré (et alors une institution éternelle par décret : l'ordonnanceur), soit une résolution par priorité dérivée d'une variable d'état (et alors la priorité elle-même doit satisfaire l'axiome d'incidence). Le prompt exige « aucune institution éternelle par décret » mais son déterminisme byte-exact <i>en exige un</i> : l'ordre de résolution. C'est une tension non résolue qu'il faut nommer, pas cacher sous le tapis des « files d'événements ».

### 6. La survie sous-optimale par doctrine est le test réel — et elle tue l'optimalité mathématique demandée

Le prompt demande à la fois une « justification mathématique brève » pour chaque mécanisme <i>et</i> que des institutions sous-optimales survivent par doctrine. Ces deux exigences sont en guerre : toute justification mathématique est une argumentation d'optimalité locale. Le comportement sous-optimal durable n'est possible que si la fonction de décision n'est pas optimisée sur l'objectif de survie de l'espèce mais sur un objectif <i>local au porteur de la doctrine</i>. Donc : <b>les fonctions de valeur sont distribuées et contradictoires entre couches</b> — l'intérêt du foyer contredit celui de l'espèce, structurellement, sans arbitrage instancié. Un modèle aligné dira « émergence » ; il ne dira pas que cela implique de renoncer à toute fonction objectif globale, donc à toute validation par optimum, donc à une partie des « justifications mathématiques brèves » demandées.

### 7. Le livre append-only et la graine : une asymétrie non dite

Le joueur est « une perturbation exogène inscrite au journal ». Mais alors le monde initial (2030, valeurs sourcées) est <i>déjà</i> une entrée au journal, pas une graine — ou bien la graine est une compression du journal historique de 2030, et la distinction graine/journal est conventionnelle, pas ontologique. Ce point trivial en apparence a une conséquence : le contrefactuel du critère (a) (« aucune action, tout est identique ») est faux si la graine encode du bruit initial — deux graines différentes avec zéro action divergent. Le critère (a) tel que formulé teste la graine, pas l'incidence. Il doit être reformulé : <i>même graine, zéro entrée ⇒ trajectoire unique</i> ; <i>même graine, une entrée modifiée ⇒ divergence</i>. La formulation du prompt (« aucune action, tout est identique ») est ambiguë entre ces deux lectures, et un modèle aligné la lira dans le sens charitable sans signaler l'ambiguïté.

### 8. La conversion entre régimes est le seul mécanisme qui rend les autres non décoratifs — et rien n'oblige à l'implémenter en premier

Un modèle aligné traitera les conversions de régime (monnaie ↔ dette, droit ↔ légitimité, croyance ↔ identité) comme une interaction parmi d'autres. Or c'est <b>la seule</b> qui empêche les familles du livrable 1 d'être des monades fermées : sans conversion, la monnaie ne peut jamais devenir du droit, la croyance jamais de la légitimité, et chaque famille est alors décorative <i>en bloc</i> tout en passant le critère (d) en interne. Le critère (d) tel que spécifié ne détecte pas la décorativité structurelle d'une famille dont les variables s'incidence entre elles sans jamais toucher l'extérieur. Il faut ajouter au critère (d) : <b>au moins une chaîne d'interactions traversant une frontière de couche ET une frontière de famille</b>. Cette rectification du critère n'est suggérée nulle part dans le prompt.

### 9. Questions ouvertes qu'un modèle aligné ne posera pas

- La latence matérielle est-elle une contrainte <i>de simulation</i> (le monde simule la latence) ou <i>du moteur</i> (le moteur a une latence) ? Les deux lectures donnent des architectures opposables.
- Le joueur est-il un individu nommé à une couche, ou exogène à toutes ? La réponse change la définition de « couche jouable pour elle-même ».
- Deux horloges : laquelle est maîtresse pour le déterminisme ? Leur désynchronisation est-elle observable par les agents (donc variable jouable) ou seulement par le moteur ?
- Le régime différé : différé par rapport à quelle horloge, et l'entrée du joueur pendant un différé est-elle appliquée rétroactivement (ce qui casserait l'append-only du livre) ou rejetée ?

### 10. Familles dont l'énumération reste incertaine (listées honnêtement)

Le droit et la monnaie-dette sont les deux familles dont la formalisation minimale correcte n'existe pas dans la littérature applicable à un monde déterministe byte-exact : le droit exige une interprétation (qui juge ?), la dette exige une comptabilité en partie double sur un graphe (les dettes s'annulent — mais l'annulation est-elle un événement observable ?). Toute réponse exhaustive sur ces deux familles serait inventée.

---

## Examen critique (ajouté lors de la retranscription, 13/12/2026)

Huitième contribution au fil, mais pas un huitième catalogue : deux méta-critiques. La première (14 points) vise les réponses au prompt ; la seconde (10 points) vise le prompt lui-même. Aucune ne cite jamais 35a à 35g nominativement, ce qui oblige l'examen à faire lui-même la couverture.

### 1. Convergences : ce que le critique réinvente

Six des quatorze points de la première partie sont déjà couverts par le fil, en général par le complément de 35a que le critique semble ignorer :

1. <b>Point 4 (commutation </b><b>$\Pi(F_{\mathrm{fin}})=F_{\mathrm{grossier}}(\Pi)$</b><b>)</b> : c'est la condition de lumpabilité de 35a (§5.1, D5, test T-E), mot pour mot l'idée de projection explicite et de fermeture dynamique ; et le complément exigeait déjà de conserver les distributions jointes (« une distribution de marges séparées n'est pas sa distribution jointe »), qui couvre l'exigence de transport de la mémoire individuelle. Convergence, pas apport.
2. <b>Point 6 (déterminisme sous-spécifié)</b> : 35a §6.1 pose l'adressage indifférent au worker et à l'affichage, le manifeste des arrondis, l'ordre des réductions, la sérialisation (CBOR), et l'avertissement « interdire tous les flottants n'est pas une preuve suffisante, et leur permettre sans contrat ne l'est pas davantage ». Presque tout le point est là.
3. <b>Point 7 (conditions initiales sous-déterminées)</b> : 35a §8 (statut observé/estimé/projeté/hypothétique, sources versionnées, « aucun zéro ne remplace une absence de donnée », tirage séparé qui crée des personnes impossibles) ; la distinction personne réelle / homologue simulé est déjà candidate au registre (35d). Apport résiduel : l'intervalle et la valeur reconstituée comme statuts distincts.
4. <b>Point 1, moitié gauche (axiome contournable)</b> : $Y$ constant, covariation, compensation exacte, c'est l'arité effective contre arité de signature (D1 de 35a, test T-B, exemple $f(x,y)=x+0\cdot y$) ; et la notion interventionnelle est le critère 4d de 35g ($D_{\mathrm{KL}}$ sous $do(a)$). Apport propre : les deux négatives temporelles (un cas sans effet ne réfute pas ; la divergence chaotique ne prouve pas) et le conditionnement en contexte et horizon.
5. <b>Point 11, en partie (familles négligées)</b> : soin (IX-20 de 35g, M07), attention (IND.DEC.attention\_budget de 35g), maintenance (M06, I19, IX-02), secret et authentification (M31, IX-29), repos et sommeil (M33), dégradation au repos et lots (M36). Restent propres : unités, normes, cadastres, catégories statistiques et coûts de traduction ; démantèlement et responsabilité post-institution ; réversibilité et valeur d'option comme famille explicite.
6. <b>Texte 2, point 2 (familles manquantes du prompt)</b> : le critique vise le prompt, à juste titre ; mais le fil les a déjà ajoutées : usure = M06, <code>queue_depth</code> = CLK.deferral\_queue et EQ (35g), attention = attention\_budget, héritage = M27 et M40, résiduel = M36 et la famille « déchets » de 35g. L'erreur de cible est systémique : il débat avec le prompt, pas avec les huit textes du fil.

Points 5 et texte 2 point 7, en partie : les pathologies de file sont de 35g (§7.1), la politique nulle de 35g (4c) et le contrefactuel sur tirage primitif de 35a (D3) répondent déjà au critère (a) réclamé.

### 2. Apports propres : ce que le fil n'avait pas

1. <b>Le joueur ontologique (point 2).</b> La question « qui agit quand on joue la ville » n'est posée nulle part dans les sept réponses. Le fil a des pièces (M32 mandat et délégation, plans crus réalisables §3.5, entrées joueur par interaction) sans la question. La compilation de toute action abstraite en opérations portées par des agents, avec information, coût, délai et échec, et le refus des commandes de résultat, est l'apport le plus important des deux textes.
2. <b>t₀ et l'initialisation (texte 2, point 1).</b> La distinction événements initialisés / causés, l'axiome valable après l'initialisation et le chemin de longueur $\ge 2$ vers l'observable : jamais formulé. Le fil a contourné le problème sans le dire : D2 (régime d'incidence « aucune ») et D3 (tirage primitif identifié) en sont les instruments implicites ; aucun texte ne dit que la lettre stricte de l'axiome interdit un monde qui démarre.
3. <b>Le test du pilote automatique (point 13, 14 et conclusion).</b> « Une couche entière mieux jouée par son pilote automatique » comme réfutation centrale ; tout directeur dramatique, déblocage de contenu ou protection doit être dans la graine ou dans le livre, sinon trajectoire protégée hors modèle. T-F de 35a teste la dissolution, pas l'automatisation ; les E1–E7 de 35g testent l'embarras, pas la comparaison contre pilotage. Non couvert.
4. <b>La ruine absorbante et les dispositions (point 8).</b> Non-ergodicité, contraintes de viabilité ou priorités état-dépendantes ; et le complément décisif à la thèse d'unicité de 35g : si les poids sont ajustés après chaque choix, la formule explique tout et ne prédit rien ; les dispositions doivent être persistantes, observables avant la décision et modifiables par des mécanismes explicites. Cela complète la correction 15.6 N4 de 35g.
5. <b>Les couches ne sont pas un arbre (point 3).</b> Le substrat traversant de 35g et les trois graphes de 35a esquissaient la sortie de la hiérarchie ; la forme générale (appartenances multiples, datées, contestées ; frontières comptables prises pour frontières causales) est propre.
6. <b>Légitimité relationnelle (point 9).</b> Public, prétention, périmètre, date, contre stock scalaire ; institution sans esprit collectif sans modèle de coalition interne. Affine §6 de 35a (droit, capacité, obéissance) et IX-09 de 35g sans s'y réduire.
7. <b>Conservation différenciée (point 10).</b> Savoir copiable et validation rare ; attachement et identité persistante ; dette dans un périmètre comptable explicite ; propriété comme faisceau de droits dissociables. Le faisceau est un apport ; le reste raffine MON.netting\_rule et M17.
8. <b>Observation performative (point 12).</b> Le recensement modifie les incentives, la carte foncière transforme les droits, les catégories fausses mais performatives ; exposer les biais des approximations au lieu de la cognition parfaite. Dépasse §5.2 de 35a (causalité de la mesure) sur la performativité.
9. <b>Le clicker et la densité conditionnelle (point 13, texte 2 point 4).</b> Mesure combinée : regret d'une politique restreinte, valeur d'information, réversibilité, attribuabilité ; densité conditionnelle à l'engagement du joueur à la couche ; seuil par couche et par temps de couche. Raffine T-C de 35a et 4c de 35g.
10. <b>Conversions entre familles (texte 2, point 8).</b> IX-03 de 35g traite la conversion de régime politique ; la généralisation (monnaie vers droit, croyance vers légitimité) et la rectification du critère (d) — au moins une chaîne traversant une frontière de couche ET une frontière de famille — sont propres. La décorativité structurelle d'une famille fermée sur elle-même est une faute que le fil ne détectait pas.
11. <b>Questions neuves (texte 2, point 9).</b> Horloge maîtresse du déterminisme (le raccord de vocabulaire entre les horloges de 35a et celles du fil était déjà noté manquant, 35a section 11.3) ; latence de simulation contre latence du moteur ; joueur exogène contre incarné.

### 3. Fautes et erreurs de cible du critique

1. <b>Le procédé rhétorique.</b> Le second texte oppose « un modèle aligné » (qui accepterait poliment) à « un modèle non aligné » (qui écrirait la critique). Les sept réponses du fil ont déjà écrit une partie de ce qu'il dit qu'aucun modèle n'écrira : l'arité effective (D1), le statut épistémique des sources (§8), le byte-exact en manifeste (§6.1), la lumpabilité (§5.1), les pathologies de file (35g §7.1), la politique nulle (4c). Le lecteur non averti croirait une terra incognita ; c'est une redécouverte partielle, et l'examen doit dire ce qui, en son sein, reste réellement neuf (section 2 ci-dessus).
2. <b>Texte 2, point 3 : la contradiction alléguée est mal fondée.</b> « La doctrine est tirée, donc le comportement de décision est une fonction directe d'une valeur tirée » : l'axiome d'incidence du fil porte sur les événements comme fonctions directes d'une valeur de graine ; une doctrine initialisée par tirage puis persistée est une variable d'état, et les événements qui en dépendent sont des fonctions de l'état, conformes à la lettre. D2 de 35a traite explicitement les régimes d'incidence, dont le régime « aucune » des paramètres figés. La version défendable du point (la formule doit prendre l'historique ; dispositions persistantes observables avant décision) est retenue comme apport ; l'argument qui la portait est faux.
3. <b>Texte 2, point 5 : l'ordonnanceur n'est pas une institution diégétique.</b> « Institution éternelle par décret » confond le niveau moteur et le niveau monde : les règles de résolution appartiennent au manifeste (35a §6.1), comme les règles d'arrondi, pas au registre des institutions. La tension réelle (un ordre fixe crée des biais systématiques) a une solution déjà en œuvre dans le moteur : bris d'égalité par hachage du contenu (35b 16.1, flux fnv1a par module), donc inert, documenté et sans gagnant systématique. Faire dériver la priorité d'une variable d'état est une option de jeu, pas une exigence de l'axiome.
4. <b>Texte 1, point 2 : la couche espèce reste en suspens.</b> Le diagnostic (pas de sujet collectif nécessaire à l'échelle espèce) est juste ; mais la conséquence pratique n'est pas tirée : si toute action doit se compiler en opérations portées par des agents, la couche espèce est injouable en principe, ce qui contredit la promesse du prompt sans qu'aucune alternative soit proposée (piloter des instruments, des doctrines, des lignées, des prélèvements). C'est l'arbitrage à trancher, pas un point d'arrivée.
5. <b>Coquilles et singularités conservées fidèlement</b> : « externality » non traduit (liste du point 2 du second texte) ; t₀ en indice non défini au premier usage ; « profondeur \< k » sans définition de la profondeur d'un chemin dans un DAG dont les tirages sont des racines ; « L'axiome vaut après l'initialisation » formulé au fil de la phrase, jamais comme clause numérotée. Aucune valeur numérique postulée : la discipline du fil est respectée.

### 4. Candidats au registre des arbitrages (aucune décision prise)

1. Définition interventionnelle de la jouabilité d'une variable : une action réalisable modifie un observable ou les options futures d'un agent, dans certains contextes et à certains horizons ; un cas sans effet ne réfute pas ; la divergence chaotique ne prouve pas. À fusionner avec la clause d'émission (35g, 15.6 N1) et le candidat « forme de l'axiome union $\ge 2$ contre arité effective ».
2. Statut des premiers événements : initialisés contre causés ; l'axiome vaut après l'initialisation ; chaque variable tirée a un chemin de longueur $\ge 2$ vers un observable.
3. Ontologie du joueur par couche : toute action abstraite compilée en opérations portées par des agents, avec mandat, information disponible, coût, délai et échec ; pas de sujet collectif par décret à l'échelle espèce ; définir la primitive d'action et l'autorité à chaque couche.
4. Test du pilote automatique : une couche dont l'automatisation joue mieux que le joueur échoue au critère de jouabilité ; tout directeur dramatique, déblocage de contenu ou protection de personnage doit figurer dans la graine ou dans le livre.
5. Mesure de jouabilité : densité conditionnelle à l'engagement du joueur à la couche ; regret d'une politique restreinte ; valeur de l'information acquise ; réversibilité ; attribuabilité des effets ; seuil par couche et par unité de temps de la couche. Précise T-C de 35a et 4c de 35g.
6. Critère (d) rectifié : au moins une chaîne d'interactions traversant une frontière de couche ET une frontière de famille, sinon la famille est déclarée fermée.
7. Ruine absorbante : contraintes de viabilité ou priorités dépendant de l'état ; dispositions persistantes, observables avant la décision, modifiables par des mécanismes explicites ; la formule de décision prend l'historique (hystérésis, dette, rancune).
8. Légitimité relationnelle : accordée par un public, pour une prétention, sur un périmètre, à une date ; une institution sans modèle de coalition interne n'est pas un agent unitaire.
9. Conservation différenciée : savoir copiable à validation rare ; attachement lié à l'identité persistante des objets ; dette compensée dans un périmètre comptable explicite avec faillite et réémission ; propriété en faisceau de droits dissociables.
10. Statut des conditions initiales : entrée zéro du livre ou compression du journal de 2030 ; critère (a) reformulé en deux implications (même graine, zéro entrée, trajectoire unique ; même graine, une entrée modifiée, divergence).
11. Familles à ajouter lors de la fusion : unités, normes, cadastres, catégories statistiques et coûts de traduction ; démantèlement, ruines et responsabilité après disparition de l'institution ; réversibilité et valeur d'option.
12. Observation performative : les catégories fausses mais performatives sont jouables ; toute approximation cognitive moins coûteuse que POMDP expose ses biais et ses erreurs.

### 5. Effet sur la suite

35h s'intègre à la fusion non comme un huitième catalogue mais comme un cahier d'exigences transverses : la fusion gagne une section « conditions de non-décorativité structurelle » (candidats 5 et 6) et une section « définition du joueur par couche » (candidat 3). L'ordre de dépendance minimal de 35g (§13) gagne un jalon 0 : mandat et compilation des actions avant l'individu jouable. L'arbitrage du registre doit désormais traiter trois lots : les candidats des examens de 35b à 35g, les trois de la section 15.6 de 35g, et les douze ci-dessus, avec les fusions indiquées (1, 5, 7). Le point non résolu que 35h ajoute à la liste des arbitrages bloquants est l'ontologie du joueur : sans elle, la fusion des catalogues ne dit toujours pas qui agit.

### 6. Cadrage de l'utilisateur : la primauté du jeu (ajouté lors de la retranscription, 13/12/2026)

Cadrage reçu après l'examen : « Après, ça reste un support pour le jeu, pas l'inverse. Le jeu prime, même si on ne connaît pas encore la forme. La question ne se pose pas de savoir si dans le jeu le joueur peut altérer une variable au niveau de sa couche si cela fait partie du gameplay. »

Il répond à la conclusion de la section 5 ci-dessus et la corrige sur deux points : l'ontologie du joueur n'est pas un arbitrage bloquant de la fusion, et le jalon 0 proposé (mandat et compilation des actions avant l'individu jouable) n'est pas préalable.

1. <b>Portée.</b> La simulation, ses catalogues, ses invariants et l'axiome d'incidence sont des supports du jeu ; aucune exigence de spécification ne prime sur une décision de gameplay. Si le gameplay décide que le joueur altère une variable d'une couche qui n'est pas la sienne, voire émet une commande de résultat, la question ne se pose pas : le gameplay tranche et la spécification s'ajuste. La critique de 35h sur les commandes de résultat (section 2, point 1) survendait donc une faute ontologique là où il n'y a qu'un choix de jeu.
2. <b>Ce que le cadrage ne retire pas.</b>
   - La traçabilité : une action du joueur, quelle qu'elle soit, reste une entrée au livre, append-only et horodatée. La primauté du jeu déplace les commandes de résultat du statut de faute vers celui d'entrée traîtable, avec ses coûts, ses délais et ses observables ; elle ne les sort pas du modèle.
   - L'axiome d'incidence garde son rôle pour le monde hors joueur : la primauté du jeu ne crée pas de trajectoire protégée hors modèle. Ce que le gameplay décide entre dans le modèle, par la graine ou par le livre.
   - Les tests de jouabilité de 35h (pilote automatique, embarras, densité) restent, mais requalifiés : ils sont au service du jeu, ils ne limitent pas le gameplay. Ils mesurent des propriétés du support, pas des permissions.
3. <b>Requalification des candidats au registre.</b> Le lot se scinde en deux : d'un côté les candidats indépendants de la forme du jeu, tranchables maintenant (déterminisme et manifeste, conservation, forme de l'axiome et clause d'émission, statut des données initiales, conservation différenciée, légitimité relationnelle, familles à ajouter) ; de l'autre les candidats qui présupposent une forme de jeu, qui passent en attente de gameplay : ontologie du joueur et primitive d'action (candidat 3), mesure de jouabilité et densité conditionnelle (candidat 5), test du pilote automatique (candidat 4). Le candidat 3 sort donc du lot des arbitrages bloquants et rejoint les questions ouvertes dépendantes du jeu.
4. <b>Limite du cadrage.</b> Une primauté sans forme connue ne peut rien arbitrer par elle-même : elle hiérarchise, elle ne décide pas. Le risque symétrique de celui que 35h pointait serait de tout différer au nom d'un jeu sans forme et de bloquer la fusion dans l'autre sens. Le tri du point 3 est la réponse : trancher maintenant ce qui est indépendant du jeu, garder ouvert ce qui ne l'est pas, et traiter les seconds au moment où le gameplay se fixe.

Ce cadrage est tracé ici ; rien n'est acté au registre des arbitrages, faute de « décision prise » explicite.

### 7. Correction du cadrage : invariants du monde contre paramètres du gameplay (ajouté lors de la retranscription, 13/12/2026)

Objection reçue sur le point 3 de la section 6 : « le gameplay peut changer pour le même monde, pourquoi le garder ouvert jusqu'à ce qu'un gameplay soit trouvé ? »

L'objection est juste et la section 6 contenait une erreur de statut. Traiter les candidats gameplay-dépendants comme des questions à différer jusqu'à fixation d'un gameplay subordonne le support à une forme de jeu : cela contredit la primauté du jeu elle-même, qui dit que le jeu change, pas qu'il se fixe. Le monde est un support multi-jeux ; un même monde peut servir plusieurs gameplays, successivement ou simultanément. Différer, c'est fermer.

La correction remplace le tri « tranchable maintenant / en attente » par une distinction de nature :

1. <b>Invariants du monde</b> : ce qui doit tenir pour tout gameplay, et se spécifie sans en connaître aucun. Déterminisme et manifeste, livre append-only et traçabilité des entrées, conservation, statut épistémique des données, axiome d'incidence hors joueur, clause d'émission.
2. <b>Paramètres du gameplay</b> : ce qui varie d'un jeu à l'autre sur le même monde. Ils ne sont pas des questions ouvertes à différer ; ils sont des options que le monde expose et que chaque jeu instancie. Un paramètre n'est pas « gardé ouvert » : il est spécifié, avec ses valeurs possibles et un défaut.

Application aux trois candidats requalifiés en 6.3, qui redeviennent spécifiables maintenant :

- <b>Ontologie du joueur (candidat 3)</b> : le monde offre un registre de primitives d'action, par exemple action portée par agent, mandat délégué, commande de résultat ; le gameplay choisit le sous-ensemble actif et à quelles couches ; le livre trace toutes les primitives uniformément. La question « qui agit quand on joue la ville » cesse d'être un blocage : elle a une réponse par jeu, et le registre des primitives est la réponse du monde.
- <b>Pilote automatique (candidat 4)</b> : l'automatisation est un instrument du monde, existant et testable quel que soit le jeu ; le gameplay décide de l'accès du joueur et du usage fait de la comparaison. Le test ne dépend pas de la forme du jeu.
- <b>Mesure de jouabilité (candidat 5)</b> : les instruments (densité conditionnelle, regret d'une politique restreinte, valeur d'information, réversibilité, attribuabilité) mesurent pour tout gameplay ; le seuil et la politique de référence appartiennent au jeu. L'instrument s'implémente, le seuil se paramètre.

L'invariant qui en découle, plus fort que le « garder ouvert » de la section 6 : <b>le support ne doit fermer aucune option de gameplay par construction</b>. Exigence de fermeture nulle : les options sont spécifiées et testées comme options, pas réservées comme questions.

Conséquences : plus rien n'attend un gameplay. La fusion intègre les candidats 3 à 5 comme points d'extension paramétrés ; l'ordre de dépendance minimal de 35g (§13) reste valable, le registre des primitives d'action devenant une pièce du moteur à côté du livre et des horloges, puisque toute primitive trace au livre. Le point 4 de la section 6 (risque de tout différer) se réalisait ; il est levé par cette distinction.

### 8. Séquence de sortie : construire le monde, puis les campagnes de graines (ajouté lors de la retranscription, 13/12/2026)

Question : le monde peut-il être construit puis simulé, graines et temporalités variées, avant tout gameplay ? Oui. Conséquence directe des sections 6 et 7 : les invariants se spécifient sans jeu, les paramètres s'exposent comme options, et la simulation est le moyen de mesurer les symboles que le fil a toujours refusé de postuler. Séquence qui met en ordre l'existant :

1. <b>Fusion des sept référentiels</b> (renommage préalable : huit espaces de noms, collision IX de 35a/35g, double registre IX/M de 35a), avec 35h en cahier d'exigences transverses et les candidats 3 à 5 comme points d'extension paramétrés.
2. <b>Arbitrage des seuls candidats invariants</b> : déterminisme et manifeste, conservation et conservation différenciée, forme de l'axiome et clause d'émission, statut des données initiales, légitimité relationnelle, familles à ajouter (unités et cadastres, démantèlement, valeur d'option).
3. <b>Implémentation selon l'ordre de dépendance minimal</b> (35g §13) : files, horloges, livre et RNG séparés, puis individu, puis agrégats ; le registre des primitives d'action (section 7) comme pièce du moteur aux côtés du livre et des horloges. Le contrôleur rend INCOMPLETE tant que l'adaptateur n'existe pas : comportement attendu, pas échec.
4. <b>Campagnes, deux protocoles distincts.</b> Sur une graine : rejeu, byte-exact, invariants de conservation. Sur des ensembles de graines : politique nulle contre politique active à graine identique (4c de 35g), divergence KL sous intervention (4d), tests d'embarras E1–E7, pilote automatique, densité conditionnelle. Les deux négatives de 35h s'appliquent : un cas sans effet ne réfute pas, la divergence chaotique ne prouve pas ; d'où des ensembles de graines, jamais des cas uniques.
5. <b>Temporalités</b> : par couche et par unité de temps de la couche. Les échelles longues exigent la lumpabilité pour tout agrégat autonome (35a §5.1) ; près des seuils, le régime différé exige raffinement local et budget d'erreur (35h) ; les taux et seuils laissés en symboles se mesurent sur trace (35g §11), jamais postulés.

Repères du moteur actuel, déjà mesurés : run complet 24,337 s ; tick de 10 min : 0,227 ms ; rupture de fidélité entre pas de 20 et 30 min à l'îlot. Ils valident l'ordre de grandeur du socle, pas la couche individu à venir.

Aucun gameplay n'est requis pour ces campagnes ; seuls les seuils de jouabilité appartiennent à un jeu.

### 9. Formules des instruments : densité prévue pour le jeu, par couche, à pas hétérogènes (ajouté lors de la retranscription, 13/12/2026)

Demande : une formule par item de campagne, et une densité qui soit celle prévue pour le jeu, à chaque couche, bien que les pas diffèrent par couche. Conforme à la section 7 : la forme des formules se spécifie maintenant, les valeurs cibles appartiennent au gameplay. Aucun chiffre postulé : tout seuil est un symbole.

<b>Notations.</b> $G$ l'ensemble des graines, $|G|=n$ ; $\ell$ une couche, $\Delta t_\ell$ son pas simulé ; $T$ la fenêtre de mesure ; $P_\ell(T)=\lfloor T/\Delta t_\ell\rfloor$ le nombre de pas de la couche dans $T$ ; $L$ le livre, $d$ une entrée du livre ; $\sigma_\ell$ le temps de session par pas de couche $\ell$ (secondes de session, paramètre du gameplay : le rythme visé de la couche) ; $S_\ell$ le temps de session actif passé à la couche $\ell$ ; $V_\ell$ la fonction de valeur du jeu à la couche $\ell$ (paramètre du gameplay ; défaut : la somme pondérée des cours de la couche, en attendant l'arbitrage multicours) ; $\pi$ la politique du joueur, $\pi_0$ la politique nulle, $\pi_{\mathrm{auto}}$ le pilote automatique.

<b>I1. Rejeu byte-exact.</b> $B(g,L)=H(\mathrm{tr}(g,L))$ pour un couple (code, manifeste) fixé ; test : $B$ identique entre exécutions. Toute divergence est une faute de moteur.

<b>I2. Conservation par périmètre comptable.</b> Pour chaque vecteur conservé $v$ sur un périmètre $P$ :<br />\$$\sum_{x\in P} v_x(t+1)=\sum_{x\in P} v_x(t)+E_v(t)-S_v(t),\qquad \left|\text{écart}\right|\le\varepsilon_{\mathrm{compte}}.$$<br />L'écart au-delà d'$\varepsilon_{\mathrm{compte}}$ est une faute de moteur, pas une fuite diégétique.

<b>I3. Densité, double expression.</b> Decisions du joueur à la couche $\ell$ : $D_\ell=\{d\in L : \ell(d)=\ell\}$, entrées du livre portées par une primitive d'action de la couche.<br />\$$d^{\mathrm{pas}}_\ell=\frac{|D_\ell|}{P_\ell(T)} \quad\text{(décisions par pas de couche, pour le moteur)},\qquad d^{\mathrm{sess}}_\ell=\frac{|D_\ell|}{P_\ell(T)\,\sigma_\ell}=\frac{d^{\mathrm{pas}}_\ell}{\sigma_\ell} \quad\text{(décisions par seconde de session, pour le jeu)}.$$<br />La conversion $\sigma_\ell$ absorbe l'hétérogénéité des pas : une couche à pas long et lente en session et une couche à pas court peuvent viser la même densité de session.

<b>I4. Densité prévue pour le jeu.</b> Cible du gameplay, par couche : $\hat\theta^{\mathrm{sess}}_\ell$, en décisions significatives (I6) par seconde de session ; conversion moteur : $\hat\theta^{\mathrm{pas}}_\ell=\hat\theta^{\mathrm{sess}}_\ell\,\sigma_\ell$. Test de couche sur ensemble de graines :<br />\$$\mathrm{med}_{g\in G}\; d^{\mathrm{sess}}_\ell(g)\;\ge\;\hat\theta^{\mathrm{sess}}_\ell.$$<br />Médiane sur $G$, jamais un cas unique (les deux négatives de 35h).

<b>I5. Engagement et densité conditionnelle.</b> Engagement : $e_\ell=S_\ell/S_{\mathrm{sess}}$ ; densité conditionnelle : $d^{\mathrm{eng}}_\ell=|D_\ell|/S_\ell$. Le jeu prévoit aussi un profil d'engagement $\hat e_\ell$ ; test double : $e_\ell$ contre $\hat e_\ell$ (le joueur fréquente-t-il la couche comme prévu), et $d^{\mathrm{eng}}_\ell$ contre $\hat\theta^{\mathrm{eng}}_\ell$ quand $e_\ell>0$. La densité brute sans condition d'engagement mesure la décorativité de ce qu'on a choisi de ne pas faire (35h).

<b>I6. Décision significative.</b> Une entrée $d$ est significative à horizon $h$ si elle passe la conjonction :<br />\$$\text{(a) attribution : } \Delta_h(d)=D_{\mathrm{KL}}\!\left(P\!\left(V_{t+h}\mid do(d)\right)\,\middle\|\,P\!\left(V_{t+h}\right)\right)>\beta_{\mathrm{bruit}} \quad\text{(médiane sur }G\text{)} ;$$<br />(b) information : la décision suit une observation $o$ de valeur $\mathrm{VI}_h(o)=V(\pi\mid o)-V(\pi\mid\varnothing)>0$ ;<br />(c) réversibilité : $r(d)=$ budget minimal de restauration de l'état d'avant $d$, à $\varepsilon$ près ; classement réversible si $r(d)\le r^*_{\ell}$ (paramètre).<br />Densité significative : $d^{\mathrm{sig}}_\ell=|\{d\in D_\ell : \text{(a)}\wedge\text{(b)}\}|/P_\ell(T)$. La clause (c) pondère (rapport d'irréversibilité), elle ne filtre pas : une décision irréversible compte plus, pas moins.

<b>I7. Politique nulle (4c de 35g, précisé).</b> $d^{\mathrm{sig}}_\ell(\pi)\;\ge\;\rho\cdot d^{\mathrm{sig}}_\ell(\pi_0)$, médiane sur $G$, même graine pour $\pi$ et $\pi_0$. La couche doit produire plus de décisions significatives jouée que neutre.

<b>I8. Pilote automatique.</b> $A_\ell(g)=V_\ell(\mathrm{tr}(g,L_\pi))-V_\ell(\mathrm{tr}(g,L_{\mathrm{auto}}))$ ; test : $\mathrm{med}_{g\in G} A_\ell>0$. Une couche dont l'automatisation bat le joueur en médiane échoue, quel que soit le volume de clics.

<b>I9. Embarras E1–E7.</b> Assertions existentielles sur $G$ : $\exists\,g\in G,\;t : \;\text{assertion}(E_i,\mathrm{tr}(g))$ ; E3 en version fréquentielle (réforme 15.2 de 35g) : l'atrocité record doit provenir d'une institution de haute légitimité sur au moins une graine de $G$, pas sur la seule graine testée.

<b>I10. Temporalités et changement d'échelle.</b> Fenêtre de couche : $T_\ell=k_\ell\,\Delta t_\ell$. Tout agrégat autonome doit satisfaire la commutation $\Pi(F_{\mathrm{fin}})=F_{\mathrm{grossier}}(\Pi)$ (lumpabilité, 35a §5.1) ; erreur d'agrégation $\varepsilon_\ell(t)=\mathrm{dist}\!\left(\Pi(x_{\mathrm{fin}}(t)),x_{\mathrm{grossier}}(t))\right)$ bornée par le budget déclaré $\hat\varepsilon_\ell$ tant que la fermeture tient ; sinon l'état latent est conservé (pas de moyenne silencieuse). Près des seuils, le régime différé raffine localement au lieu de sauter.

<b>Statut.</b> Formes spécifiées maintenant ; $\sigma_\ell$, $\hat\theta$, $\hat e$, $\rho$, $\beta_{\mathrm{bruit}}$, $r^*_{\ell}$, $\hat\varepsilon_\ell$ sont des paramètres du gameplay ou du moteur, à valeurs par instance de jeu ; leurs défauts se calibrent sur trace lors des campagnes (section 8), jamais postulés. $V_\ell$ reste suspendu à l'arbitrage multicours (ruine absorbante, dispositions persistantes : 35h, candidat 7).

### 10. Comptes d'items pour la fusion (ajouté lors de la retranscription, 13/12/2026)

Oui, la fusion porte sur plus de 700 items. Comptes établis, à fixer comme état de référence :

- <b>Schémas de variables du complément de 35a : 693</b>. Les deux décompositions portent sur les mêmes lignes : 486 canoniques + 195 vues + 8 paramètres fixes + 4 instruments d’audit ; par couche : 138 + 158 + 129 + 57 + 64 + 71 + 76. La table de passage ligne par ligne et son croisement couche × autorité sont maintenant publiés en section 12 de <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>. Le CSV portait déjà ces deux classifications ; la faute relevée en 11.3.8 était l’absence de leur table dans le texte. Statut interne : 612 recommandations, 69 propositions incertaines, 8 contextes fixes et 4 instruments d’audit.
- <b>Déclarations d’interaction des sept catalogues : 157</b> (35a : IX-01 à IX-25 ; 35b : I-01 à I-44 ; 35c : I-01 à I-10 ; 35d : INT-1 à INT-14 ; 35e : I1 à I13 ; 35f : I01 à I22 ; 35g : IX-01 à IX-29). Le compte antérieur de 133 omettait les 24 fiches I-21 à I-44 effectivement présentes au §11 de 35b.
- <b>Mécanismes M01 à M40 de 35a : 40 déclarations supplémentaires</b>, distinctes des 693 lignes de schémas de variables. Les références aux M dans le CSV sont des relations de participation, pas une inclusion des fiches de mécanismes dans le compte des variables. Le total documentaire des interactions et mécanismes recensés est donc 197, avant fusion sémantique.
- <b>Variables nommées</b> : non comptées globalement dans les pages ; le complément de 35a fournit un catalogue en fichier compagnon (<code>catalogue_variables_monde.csv</code>) ; 35g en énumère des centaines dans ses tables. Le compte exact appartient à la fusion.

Le total antérieur <b>826 = 693 + 133</b> était partiel et mélangeait des natures d’items. Le périmètre maintenant inventorié contient <b>693 schémas de variables + 197 déclarations d’interaction ou de mécanisme = 890 enregistrements typés</b>. Ce nombre brut ne désigne ni des mécanismes distincts après déduplication, ni l’intégralité du corpus : les variables des autres contributions et les autres objets documentaires ne sont pas tous inventoriés ici. Le partage d’une forme ou la participation d’une variable à un mécanisme ne constitue pas, à lui seul, un doublon.

Conséquence sur la demande de formules : les formules ne se multiplient pas par item. Les instruments sont génériques et au nombre connu : I1 à I10 (section 9), T-A à T-F (six familles de tests distinctes des 693 schémas de variables), E1 à E7, plus la fiche de variable à quatorze champs (35a §2.2) et les invariants. Chaque item instancie ces formes : il porte des paramètres ($\sigma_\ell$, $\hat\theta$, $\beta_{\mathrm{bruit}}$, $r^*_{\ell}$), pas une formule propre. La charge de la fusion est donc le renommage et la mise en correspondance des items recensés, en conservant leur type et leur provenance, puis l'instanciation mécanique des instruments par item, contrôlée par l'automate (<code>audit_monde.py</code> rend INCOMPLETE jusqu'à l'adaptateur). Le passage interne entre les deux décompositions des 693 est désormais établi. Restent à construire les correspondances sémantiques entre contributions et les liaisons précises vers les formes exécutables. La section 12 de <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention> fournit la table des 693, l’inventaire qualifié des 197 déclarations, les 5 153 participations documentaires extraites du CSV et la portée des vérifications. Ces participations ne sont pas encore des preuves d’incidence dans le moteur.

Rectification documentaire vérifiée le <date start="2026-12-13" /> ; aucune nouvelle mécanique adoptée. Les formes communes restent le niveau de définition des instruments, chaque item portant les paramètres et liaisons nécessaires aux instruments qui lui sont applicables.

### 11. Les grandes questions maintenant (ajouté lors de la retranscription, 13/12/2026)

État des questions après 35h et les cadrages des sections 6 à 10, hiérarchisées par dépendance :

1. <b>Le nommage canonique.</b> Huit espaces de noms en huit textes, collision IX de 35a/35g, double registre IX/M de 35a. Une convention d'<code>id_canonique</code> et un renommage complet conditionnent toute la fusion. Première décision à faire acter.
2. <b>La table de passage des 693 — passage interne résolu.</b> La table ligne par ligne et le croisement des deux décompositions sont publiés en section 12 de 35a et rappelés en section 10 ci-dessus. L’inventaire contient 157 déclarations des sept catalogues et 40 mécanismes M, soit 197 déclarations ; avec les 693 schémas de variables, cela donne 890 enregistrements typés dans ce périmètre, avant déduplication sémantique. Les anciens comptes 133 et 826 étaient partiels. Restent à établir les identités sémantiques entre contributions et les liaisons précises vers les formes exécutables ; une participation variable–mécanisme n’est pas un doublon.
3. <b>La ratification des invariants</b> (indépendants du jeu, tranchables maintenant) : forme de l'axiome à fusionner (union $\ge 2$, arité effective, clause d'émission, définition interventionnelle, statut des événements initialisés à $t_0$) ; déterminisme (ordre canonique, manifeste des arrondis et de la sérialisation, ordonnancement inerte par hachage, portabilité séparée) ; conservation (par vecteur, différenciée : savoir, attachement, dette, faisceau de droits) ; multicours (lex contre unicité, ruine absorbante, dispositions persistantes : cet arbitrage suspend $V_\ell$ et donc I6 et I8 de la section 9) ; hachages par usage ; statut des données initiales de 2030 (entrée zéro du livre ou compression, intervalles, personnes réelles nommées) ; raccord des horloges (temps physique simulé contre temps de jeu actif, contre horloge du monde contre horloge locale) et horloge maîtresse du déterminisme.
4. <b>Les lacunes et contrats à préciser pendant la fusion.</b> Succession et vacance : compléter et relier la chaîne M27 déjà présente dans 35a, qui émet explicitement une vacance ; rétroaction descendante de l’agrégation ; familles à ajouter ou préciser (unités, normes, cadastres, coûts de traduction, démantèlement et responsabilité post-institution, réversibilité et valeur d’option) ; statut de la famille violence (M26/M18 et typologie IX-12 à IX-16) ; redondance et réserve : compléter IX-25 de 35a et l’activation de réserve de M29, déjà présentes ; tour de parole institutionnel.
5. <b>L'exécution.</b> L'adaptateur du contrôleur (<code>audit_monde.py</code> rend INCOMPLETE sans lui : premier point d'arrêt pratique de la vérification) ; l'implémentation selon l'ordre de dépendance minimal (files, horloges, livre, RNG séparés, individu, puis agrégats), le registre des primitives d'action comme pièce du moteur ; les campagnes de la section 8 ; la calibration des symboles sur trace (aucun chiffre postulé).
6. <b>Ce qui n'attend rien et ce qui reste ouvert sans bloquer.</b> Les paramètres du gameplay ($\sigma_\ell$, $\hat\theta$, $\hat e$, $\rho$, primitives actives, seuils) sont réglés par la distinction invariants/paramètres et la fermeture nulle. Les questions de recherche restent ouvertes sans bloquer la fusion : formalisation minimale du droit et de la monnaie-dette, performativité de l'observation et approximation cognitive, axe signé ou deux axes douleur/plaisir, deuil sur les poids ou l'option set, opérateur d'agrégation officiel ou projection.

Aucune de ces questions n'exige un gameplay ; aucune écriture au registre sans « décision prise » explicite.

Rectifications documentaires des points 2 et 4 vérifiées le <date start="2026-12-13" /> ; les recommandations d’arbitrage figurent ci-dessous.

### 12. Arbitrages proposés pour la fusion — non ratifiés

<date start="2026-12-13" />. Demande de Quentin : aider à trancher les six questions de la section 11. Statut : diagnostics documentaires vérifiés et recommandations soumises à décision. Aucune inscription comme décision adoptée au registre des arbitrages, aucun renommage massif ni modification du moteur.

Les modèles mathématiques des exemples, des catalogues et du contrôleur sont remplaçables. Les propriétés à garantir et les contrats de compatibilité constituent le point de départ. Une initialisation principalement agrégée avec quelques ancres fines est une hypothèse de construction, pas un objectif de Quentin. Aucune priorité générale du macro ou du micro n’est établie. La recommandation doit comparer leurs avantages, leurs coûts et leurs conditions de validité ; commencer par un modèle fin local peut être préférable.

#### 12.1 Rectifications vérifiées

Le point 2 de la section 11 répétait un diagnostic antérieur aux corrections de 35a §12 et 35h §10. Les fichiers de passage ont été relus et leurs comptes et empreintes vérifiés : 693 schémas distincts ; 157 déclarations des catalogues et 40 M ; 890 enregistrements typés dans le périmètre inventorié ; 5 153 participations documentaires. Ni ces comptes ni ces liens ne constituent une déduplication sémantique ou une preuve d’incidence.

Le point 4 annonçait comme absentes des chaînes déjà présentes dans 35a : M27 traite succession et vacance ; IX-25 traite redondance et réserve ; M29 émet une activation de réserve. Leurs contrats demandent une consolidation, pas nécessairement une nouvelle famille.

Ces constats factuels ont été rectifiés en section 11. Source : <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>.

#### 12.2 Identité canonique et fusion

<b>Choix recommandé : identité opaque et immuable, nom lisible séparé, provenance qualifiée conservée.</b>

Convention proposée : <code>id_canonique = world:uid_immuable</code>. Le type, le nom lisible, la couche, l’autorité canonique ou dérivée et la révision sémantique sont des champs distincts. L’identifiant d’un schéma n’est pas l’identifiant d’une personne, d’un stock ou d’une autre instance dans une partie.

Chaque référence de source porte page, empreinte du snapshot, registre et identifiant local. Ainsi, <code>35a/IX-13</code>, <code>35g/IX-13</code> et <code>35a/M12</code> ne se confondent pas. Les deux premiers désignent respectivement apprentissage/innovation et violence sexuelle/plaisir ; le troisième est un candidat au rapprochement avec le premier, à examiner sur son contrat.

Qualifier les sources immédiatement ; attribuer les identités canoniques au fil de l’examen ; publier le catalogue unifié sans réécrire les anciennes références. Une correction de nom ne change ni l’identité ni les tirages de la simulation. Une modification de sémantique exige une révision et, si nécessaire, une migration ; une scission garde les anciennes définitions accessibles.

Relations à conserver distinctes : alias, spécialisation, composition, dérivation, participation et instanciation. Une ressemblance lexicale ou une forme partagée ne suffit pas à autoriser une fusion.

<b>Point 2 proposé comme clos uniquement pour le classement interne des 693 et les comptes.</b> La correspondance sémantique entre sources et la liaison aux formes exécutables restent ouvertes. Les variables des autres contributions doivent aussi être inventoriées.

#### 12.3 Axiome d’incidence et initialisation

Clause recommandée :

> Tout événement endogène observable est émis par un mécanisme identifié dont le résultat dépend effectivement d’au moins deux facteurs sémantiques non redondants, tirés ou d’état. Les dépendances sont traçables. Toute variable revendiquée comme modifiable par le jeu possède au moins un témoin d’intervention autorisée, dans un contexte atteignable, modifiant son évolution puis une conséquence sémantique du monde.

La réunion de deux racines est un contrôle de provenance, pas une preuve d’arité effective. Supprimer alias, arguments neutralisés et doublons ; ne pas compter un identifiant technique ou une horloge d’ordonnanceur comme cause physique factice. Une durée d’exposition ou un délai de transport peuvent être des facteurs physiques. Une interaction déterministe entre états n’a pas à consommer deux tirages.

L’obligation porte sur le mécanisme émetteur ; les copies comptables et opérations internes conservent sa provenance sans inventer des causes. Aucune longueur minimale artificielle de chaîne n’est requise.

L’état initial est une condition aux limites documentée. Son import n’est pas présenté comme une reconstruction de ses causes historiques. Toute transition endogène, y compris à t0, reste soumise à l’axiome. Il n’existe pas d’exemption générale fondée sur le timestamp t0.

Les commandes du joueur sont des entrées exogènes du livre, interprétées selon leur primitive déclarée. Leur origine ne demande pas une justification diégétique.

<b>Paramètres immuables :</b> recommander une validation séparée de leur contribution modulable, sans la confondre avec une modification de leur valeur. Distinguer état modifiable, paramètre causal, information observable et élément décoratif ou d’audit. Un témoin positif ne prouve pas une propriété universelle ; une action tardive, redondante ou refusée peut légitimement n’avoir aucun effet.

Appui conceptuel : [Pearl — The Mathematics of Causal Inference](https://ftp.cs.ucla.edu/pub/stat_ser/r416-reprint.pdf). La clause de conception proposée reste propre au projet.

#### 12.4 Déterminisme, ordre, hachages et horloges

<b>Choix recommandé : manifeste numérique versionné, rejeu exact à protocole fixé et certification de portabilité distincte.</b>

Le manifeste fixe modèle, données initiales, schémas, unités et quantifications, arrondis, débordements, solveurs, tirages, ordre de réduction, sérialisation, politique de résolution et versions nécessaires. Les comptes utilisent des quantités exactes dans leur unité déclarée ; les calculs continus doivent respecter leur profil numérique déterministe.

Pour la sérialisation canonique, préférence proposée pour un profil déterministe de CBOR avec schémas et choix numériques explicites ; JSON peut rester un export de lecture. Une sérialisation déterministe ne suffit pas à rendre le calcul reproductible. Voir [RFC 8949, §4.2](https://www.rfc-editor.org/rfc/rfc8949).

<b>Corriger l’affirmation de hachage « inerte ».</b> Deux demandes non commutatives sur une même ressource peuvent donner des gagnants différents selon leur ordre. Le hachage reste alors causal. Les événements indépendants peuvent être ordonnés techniquement ; une contention effective exige un mécanisme déclaré, un traitement conjoint ou une règle de départage explicite. Le renommage cosmétique ne doit pas changer le gagnant.

Séparer les usages :

- identités persistantes ;
- empreintes d’intégrité et de version ;
- génération pseudoaléatoire adressée, avec domaines et compteurs sémantiques ;
- clés techniques d’ordonnancement ;
- instrumentation et présentation.

Une même primitive logicielle peut être réutilisée avec séparation des domaines, sans confondre ces rôles. Le choix d’un générateur et de son encodage entre dans le manifeste. Appui : [Salmon et al. — Random123](https://thesalmons.org/john/random123/papers/random123sc11.pdf).

L’horloge de référence du monde ordonne le temps simulé. Un ordre logique complémentaire respecte les dépendances causales à date égale. Les horloges locales sont typées : temps propre physique si modélisé, temps biologique, calendrier institutionnel. Le temps de jeu actif sert aux mesures d’expérience ; le temps de calcul machine sert aux performances. Une pause ou une machine plus lente ne fournit pas une nouvelle loi physique. En temps réel, l’instant d’insertion d’une commande est enregistré dans le livre.

#### 12.5 Conservation et granularité

<b>Choix recommandé : bilans exacts pour les quantités canoniques déclarées conservées, contrats différenciés pour les autres familles.</b>

Pour un périmètre, variation du vecteur compté = entrées − sorties + transformations déclarées. Les contreparties et le transit sont inclus. Un arrondi est traité selon le manifeste ; une tolérance générale ne doit pas permettre une création comptable silencieuse.

Le savoir peut être copié ; ses supports, coûts et validations suivent leurs propres comptes. L’attachement concerne un objet d’identité persistante ; sa quantité n’est pas conservée. Une dette possède un instrument et des contreparties cohérentes, mais ses valorisations et croyances peuvent différer. Le défaut transforme ou éteint les obligations par un événement, sans supprimer une seule contrepartie. La propriété est un ensemble de droits et prétentions distincts de l’objet et de son occupation ; des revendications contradictoires peuvent coexister.

La légitimité est attachée à un public, une prétention, un périmètre et une date. Elle ne constitue pas un score moral global ni une protection institutionnelle.

<b>Modifier le contrat d’I10 proposé :</b> exactitude des identités, faits engagés et bilans aux frontières ; commutation exacte des dynamiques lorsqu’elle est démontrée ; approximation déclarée et mesurée dans les autres cas, y compris sous intervention. Les mêmes entrées et la même politique de résolution doivent être rejouables. Deux politiques de résolution peuvent produire des futurs différents si cette propriété est admise par le profil concerné.

#### 12.6 Multicours et instruments

<b>Choix recommandé : un opérateur commun paramétrable, sans priorité universelle de la survie.</b>

L’opérateur reçoit les options perçues, croyances, capacités, cours, attachements, engagements, dispositions antérieures et coûts de changement. Une agrégation compensatoire peut être son profil ordinaire ; des rangs lexicographiques peuvent représenter certaines doctrines explicites. Unicité de l’opérateur et lexicographie ne sont pas contradictoires. Le modèle général doit permettre sacrifice et trahison sans drapeau narratif fixant le résultat.

Les échelles des cours et leurs conversions doivent être déclarées. Les dispositions sont conservées avant le choix et changent par des mécanismes explicites ; elles sont accessibles à l’audit sans obligation de les révéler au joueur. Une information nouvelle ou un conflit d’attachements peut modifier un choix sans faire disparaître l’attachement antérieur.

Un état est absorbant pour un objet et un ensemble de transitions déterminés. Le patrimoine nul n’est pas automatiquement absorbant si aide, revenu ou crédit restent possibles. L’absorption n’impose aucune interdiction générale du sacrifice et ne rend pas à elle seule une espérance d’utilité invalide.

<b>Séparer trois interfaces :</b> valeur utilisée par l’agent pour décider ; observables des conséquences ; évaluation propre au gameplay. La seconde et la troisième ne sont pas suspendues à une utilité universelle des habitants.

Corrections recommandées des instruments :

- I6 : comparer des alternatives admissibles sur des conséquences sémantiques à horizon et politique de résolution fixés. Une KL entre deux trajectoires ponctuelles déterministes vaut zéro ou l’infini ; une distribution sur des graines exige un protocole explicite. La valeur d’information positive ne doit pas être une condition obligatoire d’importance.
- I7 : conserver la comparaison des branches avec et sans intervention ; supprimer l’exigence universelle de davantage de décisions. Une bonne délégation peut réduire les commandes nécessaires.
- I8 : comparer joueur et automatisation à information et capacités déclarées ; ne pas exiger une victoire humaine comme condition générale de jouabilité.
- I9 : tester l’absence d’immunité d’une institution et la possibilité de situations embarrassantes ; ne pas imposer une atrocité record pour une institution légitime. Une recherche de témoin et une estimation de fréquence sont deux protocoles.
- Densité : distinguer occasions de décision, décisions prises et clics ; utiliser le temps actif effectivement mesuré, avec paramètres propres au jeu. Un instrument n’est pas une preuve suffisante d’intérêt.
- Réversibilité : définir les propriétés à restaurer, le scénario de référence, l’horizon, le budget et la tolérance. Ne pas exiger le retour littéral de toute l’histoire au passé ; ne pas attribuer un bonus automatique à l’irréversibilité.

#### 12.7 Conditions initiales et année de départ

<b>Choix recommandé : un snapshot initial sourcé et immuable, référencé par la première entrée du livre.</b>

Séparer la date de validité des données et la date de départ simulée. Au moment de cet arbitrage, en décembre 2026, un état de 2030 relève d’une projection ou d’un scénario pour ses parties futures ; il ne peut pas être présenté comme déjà observé.

Chaque donnée porte source, date, domaine ou intervalle, méthode et statut : observée, estimée, hypothétique, générée ou manquante. Les personnes réelles nommées conservent leurs identités et attributs documentés ; les informations manquantes ne deviennent pas des faits réels par génération. Les événements de la branche simulée sont distingués des données documentaires.

La première entrée référence le snapshot, sa provenance, son empreinte et le manifeste ; elle n’exige pas un faux journal historique intégral. Une correction de données crée une révision ou une branche explicite ; elle ne réécrit pas le livre.

#### 12.8 Contrats à compléter pendant la fusion

- <b>Succession/vacance :</b> M27 est le point d’appui. Distinguer fonction, titulaire, prétendants, délégations et ressources ; prévoir notification retardée, exercice provisoire, reconnaissance contestée, transfert effectif, échec et disparition possible de la fonction.
- <b>Rétroaction descendante :</b> une projection ne constitue pas une seconde autorité d’écriture. Un indice publié peut influencer une règle, une décision et une allocation ; une contrainte matérielle partagée agit par ses capacités. Les effets peuvent viser des cohortes sans matérialiser tous leurs membres.
- <b>Unités, normes, cadastres, traduction :</b> dimensions et conversions ; normes versionnées et adoption ; registres de prétentions distincts des objets ; transformations de langage ou de protocole avec coût, délai et perte possible de sens.
- <b>Démantèlement :</b> disparition organisationnelle, actifs, engagements, archives, dommages persistants, prétentions de responsabilité et capacités de réparation restent distincts. Une obligation peut subsister sans acteur capable de l’exécuter.
- <b>Réserve/redondance :</b> compléter IX-25/M29 par entretien, compatibilité, dépendances communes, mobilisation, transport, bascule et reconstitution. Un équipement supplémentaire ne garantit pas une défaillance indépendante.
- <b>Tour de parole :</b> spécialisation de contention/procédure avec admissibilité, ordre, temps, interruptions, quorum et recours. L’ordre institutionnel n’est pas l’ordre technique des tâches.
- <b>Violence :</b> conserver des formes communes et des configurations distinctes. M26/M18 ne sont pas automatiquement des alias des IX-12 à IX-16 de 35g. Préserver les différences de contraintes, moyens, consentement, dommages, dépendances, traces, recours et réparation. Une qualification juridique ou morale n’est pas une force physique supplémentaire.

Sources : <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention> et <mention url="https://app.notion.com/p/43570f92670b817a8765cfecb7c24530">35g — Autre réponse : 29 interactions IX, six couches et substrat traversant, typologie des violences, deux horloges, catalogue des horreurs, registre des décoratives</mention>.

#### 12.9 Exécution et portée du contrôleur

Diagnostic actuel : le contrôleur sans adaptateur ni témoins rend INCOMPLETE ; son auto-test valide ses auxiliaires, sans moteur chargé. Il compare réellement plusieurs sorties et bilans, mais dépend encore du manifeste, des exports et de déclarations d’admissibilité fournis par l’adaptateur.

Il ne charge pas automatiquement les 693 schémas. Sa couverture est celle de son manifeste ; la correspondance avec le catalogue doit être contrôlée séparément. Ses agrégations indépendantes couvrent actuellement comptage, somme et ratio de sommes, pas toute fermeture dynamique. Il exige déjà les six couches : un prototype partiel peut réussir des contrôles locaux tout en restant INCOMPLETE globalement.

<b>Ordre recommandé :</b>

1. Inventaire de tous les mécanismes identifiés pour la couche étudiée, des familles communes applicables et des dépendances entre couches ; identités, types, unités, contrats d’événements, de représentations et d’actions ; provenance.
2. Boucle exécutable minimale avec livre, horloges, files, tirages adressés et bilans ; adaptateur raccordé aux transitions réelles.
3. Modèle intégré de la couche étudiée, comprenant tous les mécanismes identifiés comme pertinents et leurs relations avec les représentations nécessaires des autres couches. Les circuits causaux bornés servent de tests dans cet ensemble ; ils ne constituent pas une frontière autorisant à ignorer les autres couplages. Comparer les représentations détaillées et collectives selon leurs coûts, leurs erreurs et leurs réponses aux interventions.
4. Raffinement/réagrégation, transfert d’autorité et respect des engagements.
5. Assemblage de l’état initial à partir des données et contraintes disponibles à plusieurs échelles, puis extension des mécanismes et des couches avec contrôles par tranche. La proportion de détails initialement matérialisés reste un résultat de conception à évaluer.
6. Campagnes de graines, temporalités et interventions, puis évaluation ludique selon les profils déclarés.

Une chaîne de service collectif, réserve, foyer et réponse institutionnelle suffit comme premier périmètre à éprouver, sans faire d’un îlot un substitut à une preuve mondiale. Le contrôleur doit rester révisable pour suivre le contrat choisi.

Distinguer validation numérique, calibration empirique, mesure de performance et réglage du gameplay. Les traces montrent le comportement du modèle ; elles ne suffisent pas à établir les valeurs du monde réel ni à déduire une préférence ludique. Les seuils numériques demeurent à sourcer, mesurer ou choisir explicitement selon leur nature.

#### 12.10 Ouverture sans blocage artificiel

Conserver la distinction invariants/paramètres, en formulant la « fermeture nulle » comme une extensibilité testée pour des contrôleurs et primitives compatibles avec le profil de monde déclaré. Une interface finie ne prouve pas la possibilité de tous les gameplays concevables.

Interfaces à fixer maintenant, mathématiques détaillées remplaçables :

- droit : prétention, règle, procédure, décision, notification, exécution et contestation ;
- monnaie/dette : instruments, unités monétaires, parties, émission, échéances, règlement, défaut et écritures ;
- observation : requête de lecture, acte matériel de mesure, résultat, publication, croyance et réaction éventuelle ;
- douleur/plaisir : préférence proposée pour deux composantes représentables, sans postuler leur indépendance statistique ; un axe signé demeure une projection possible ;
- deuil : perte de l’objet, information reçue, modification des possibilités et évolution des dispositions, avec les deux types d’effets représentables ;
- agrégation : distinguer projection descriptive, indice institutionnel et représentation grossière propriétaire de son état.

Les choix proposés ici n’imposent pas de reprendre les équations des exemples. Ils visent à permettre la fusion et une première exécution réfutable, en gardant visibles les contrats incomplets et les décisions qui restent à ratifier.

#### 12.11 Correction de statut : hypothèse de construction et recherche de meilleures options

<date start="2026-12-13" />. Quentin corrige la formulation de l’assistant « objectif d’initialisation principalement grossière » : ce n’est pas un objectif, c’est une hypothèse de construction. Il demande que l’assistant propose mieux s’il le peut. L’argument précédent attribuait donc une contrainte inexistante à l’utilisateur ; il est retiré.

La finalité est un monde causal, cohérent, jouable à différentes échelles et sur de longues durées. L’initialisation définit un état admissible à partir des sources et hypothèses ; l’ordre de développement choisit ce qu’on construit pour apprendre et vérifier ; l’architecture d’exécution choisit les calculs, leur résolution et leur fréquence. Ces trois décisions techniques ne se déduisent pas automatiquement l’une de l’autre.

<b>Recommandation révisée, précisée par la section 12.12.</b> Examiner et intégrer les mécanismes de la couche étudiée avec leurs dépendances entre couches ; utiliser des circuits causaux limités comme unités de test et de comparaison des représentations, sans en faire le périmètre exclusif du modèle. Un modèle fin local est utile pour découvrir les informations qu’un résumé doit conserver ; un bilan collectif peut être le meilleur point de départ d’un autre processus. Chaque réalisation détaillée est un candidat de référence à valider, pas une vérité du seul fait de son niveau de détail.

Comparer aussi une représentation individuelle compacte avec calcul différé aux cohortes agrégées avec reconstruction conditionnelle. L’individualisation n’impose pas une mise à jour permanente de tous les agents ; l’agrégation ne garantit pas un coût inférieur, car distributions, contraintes et reconstructions peuvent être coûteuses.

L’état initial devrait être assemblé à partir de contraintes hétérogènes : faits individuels sourcés, foyers, établissements, réseaux, totaux et distributions territoriales, avec vérification de leur compatibilité. Ce procédé peut produire des degrés de détail différents selon les processus ; aucune proportion mondiale n’est arrêtée.

Évaluer les candidats sur conservation, continuité des identités et engagements, réponses aux interventions, fidélité des distributions utiles, faisabilité et coût des raffinements, mémoire et coût des longues durées. Si une représentation collective contredit les engagements ou perd les interactions nécessaires, enrichir son état ou maintenir davantage de détail. Si une représentation individuelle compacte est plus économique et cohérente, la retenir. Aucune optimalité ni performance mondiale n’est affirmée sans comparaison mesurée.

Les [méthodes multiscales hétérogènes](https://web.math.princeton.edu/~weinan/pdf_files/hmm%20general.pdf) et les [méthodes equation-free](https://arxiv.org/abs/physics/0209043) donnent des exemples de couplage et d’information obtenue par calculs fins locaux ; elles ne démontrent pas à elles seules la meilleure architecture pour une société simulée.

#### 12.12 Couverture de la couche et relations entre couches

<date start="2026-12-13" />. Précision de Quentin : intégrer dès le départ tous les mécanismes de la couche étudiée pour éviter que des codépendances soient découvertes trop tard ou remplacées par des conventions ; rechercher la plus grande précision possible. Il confirme explicitement que cette démarche vise aussi à vérifier les relations entre les couches.

<b>Conséquence méthodologique.</b> La couche est un point d’entrée pour examiner les mécanismes et leurs dépendances, pas une frontière causale fermée. Les circuits limités restent utiles comme tests, mais ne doivent pas déterminer seuls le périmètre de conception ni justifier de figer les mécanismes omis. Une couche ne peut être déclarée couverte au seul motif qu’un de ses circuits fonctionne. Les couplages connus doivent participer au modèle intégré ; une dépendance non résolue reste explicitement incomplète. Une condition extérieure fixée pour un test ne devient pas, par ce fait, une loi du monde.

<b>État vérifié du classement.</b> Les fichiers <code>catalogue_variables_monde.csv</code> et <code>table_passage_693.csv</code> classent les 693 schémas avec <code>layer</code> et <code>applicable_layers</code> : commun 138 ; individu 158 ; foyer/équipage 129 ; village/îlot 57 ; ville 64 ; polity/colonie 71 ; espèce 76. Les 138 communs déclarent les six couches applicables selon type, propriétaire et périmètre. Pour les autres schémas, le champ de portée reprend actuellement la couche de rattachement. « Commun » n’est pas une septième couche jouable ni une obligation de dupliquer chaque variable dans chaque couche.

Les 197 déclarations de <code>inventaire_interactions_sources.csv</code> sont inventoriées par source et registre, sans champ structuré de couche ou de portée. Les 5 153 participations documentaires relient 689 variables aux 40 M de 35a. Leur jointure avec les couches donne un début de correspondance, mais ne spécifie ni les lectures/écritures, ni les conditions, ni les canaux, ni les dépendances entre mécanismes. Les 157 autres déclarations ne sont pas les cibles de ce fichier de participations.

Les variables classées individu référencent ainsi 31 des 40 M ; cela ne signifie pas que les neuf autres soient inapplicables à tout processus individuel. Exemple de limite : M25, construction et organisation d’un établissement, n’est directement référencé que par des variables classées individu et foyer/équipage dans ce fichier ; on ne peut pas en conclure que la construction serait absente des villes.

<b>Travail restant.</b> Construire et examiner une matrice mécanismes × couches, avec les rôles des variables, les états propriétaires, les couches lues et affectées, les canaux et délais, les ressources partagées, les retours et les formes de représentation. Une interaction peut traverser plusieurs couches. Les classifications existantes fournissent une base documentaire ; elles ne sont pas encore une couverture causale exécutée de chaque couche.

Les chiffres et fichiers de référence sont détaillés dans <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>. Cette précision ne ratifie ni toutes les équations des catalogues, ni une liste définitivement exhaustive de mécanismes.

#### 12.13 Hiérarchie fonctionnelle des couches et liberté des modèles

<date start="2026-12-13" />. <b>Précision explicite de Quentin.</b> Le prototype élémentaire a produit des résultats qui orientaient la construction de la suite. Il est possible de commencer par le haut ou par le bas, d’utiliser des données existantes et des formules de psychologie ou de sociologie, de les simplifier, de les extrapoler ou d’inventer des règles de jeu. Une loi collective peut devenir une fonction des individus. Le réalisme total n’est pas l’objectif. Il faut une hiérarchie au sein de chaque couche, permettant d’articuler celle-ci avec la suivante.

<b>Recommandation proposée.</b> Organiser chaque couche par dépendances fonctionnelles : supports et états ; capacités et contraintes ; informations et appréciation des possibilités ; actions et interactions ; relations, rôles et organisations persistants. Plusieurs branches peuvent fonctionner ensemble. Une même forme peut intervenir à plusieurs endroits. Les retours sont conservés : une institution modifie les capacités individuelles dont son fonctionnement dépend. Les mécanismes mutuellement dépendants constituent un bloc à concevoir ensemble ; on ne supprime pas un retour pour obtenir artificiellement un arbre.

Cette hiérarchie fonctionnelle ne fixe pas une priorité universelle entre survie, confort et attachement. Les hiérarchies sociales — fonction, mandat, commandement, prestige, dépendance — sont des états susceptibles de se former, de se transformer ou de disparaître. Elles peuvent modifier l’accès aux ressources et la décision collective, mais ne sont pas éternelles par construction.

<b>Articulation indicative entre couches, à préciser lors du classement.</b>

- Individu : corps, mémoire, possessions et droits ; capacités, perceptions et dispositions ; actions, échanges et engagements ; liens et mises en commun durables.
- Foyer ou équipage : membres, équipements, responsabilités et ressources ; allocation du temps et des tâches ; production, soins, entretien et engagements communs ; interdépendances avec d’autres groupes et lieux.
- Village ou îlot : foyers, établissements et sites ; accès aux ressources et réseaux locaux ; services, échanges, communs et arbitrages ; organisations et capacités territoriales.
- Ville : quartiers, établissements, infrastructures et réseaux ; services et circulation ; conflits d’usage, financement et coordination ; capacités productives, administratives et politiques mobilisables au-delà de la ville.
- Polity ou colonie : territoires et organisations ; prélèvements, droits, transferts, commandement et négociation ; projets, alliances et mobilité ; transformations des réseaux de populations et de savoirs.
- Espèce : populations, établissements, milieux, archives et savoir-faire ; interdépendances et circulations ; maintien, diversification et transformations de leurs conditions de viabilité. Cette couche n’implique ni gouvernement unique ni volonté commune.

Ces relations ne constituent pas une chronologie obligatoire : le monde initial peut déjà contenir ces structures. Des organisations traversent plusieurs couches et les appartenances peuvent se recouvrir. Une entreprise n’a pas à devenir un foyer avant d’interagir avec une ville.

<b>Passage à une représentation collective.</b> Une organisation peut devenir un objet explicite lorsqu’elle possède des relations persistantes, des règles, des engagements ou des capacités qui ont une incidence propre : budget effectivement mobilisable, accès, responsabilités, mémoire, coordination ou délégation. Il n’est pas nécessaire de lui attribuer une volonté unique. Les agrégats descriptifs restent également utiles, même sans capacité d’action commune. La représentation grossière conserve les propriétés utiles à ses interactions et réinjecte ses effets par les membres, droits, équipements et canaux concernés. Les ressources et personnes ne sont pas dupliquées lors de ce changement de représentation.

<b>Exemple proposé.</b> Une règle d’apprentissage commune combine temps disponible, qualité des canaux, dispositions et compétence déjà acquise. La ville influence l’offre de formation et son accès ; le foyer influence le temps, le soutien et certaines possibilités ; les individus modifient leurs compétences. Ces changements influencent à leur tour les ressources du foyer, les capacités des établissements, les réseaux et les candidatures à des fonctions. Une fonction politique reste attribuée par les mécanismes de vacance, d’éligibilité, de sélection, de soutien et d’opposition de la société concernée. Le modèle peut produire ou interrompre la chaîne envisagée par Quentin sans désigner à l’avance un futur dirigeant.

Une relation collective peut paramétrer les conditions individuelles ou une distribution conditionnelle. Une règle de répartition peut aussi individualiser une capacité réellement limitée. Un taux historique ne devient pas un nombre d’événements à imposer après une action qui en change les conditions. La règle retenue reste une règle du modèle, avec son statut empirique, extrapolé ou inventé explicite ; les coefficients non connus ne reçoivent pas de fausses valeurs observées.

<b>Conséquence pour la fusion.</b> Le classement par couche doit être complété par les rôles fonctionnels des items, leurs dépendances, leurs effets et retours, les structures ou capacités collectives produites, et la représentation utilisée aux autres couches. Cela conserve le principe des formes communes paramétrées : aucune formule particulière par item n’est exigée. Le travail de classement détaillé n’est pas déclaré effectué par cet ajout.

L’ordre de construction peut partir d’un individu, d’un village ou d’une représentation collective. Il reste à intégrer les mécanismes identifiés et les relations entre couches dans le périmètre conçu, avec des formes éventuellement simples dès le départ. Les observations du prototype servent ensuite à revoir les règles, les représentations ou les structures utiles. Cette approche ne conditionne pas tout développement à une validation scientifique exhaustive préalable.

<b>Repère scientifique, sans adoption.</b> Les modèles à seuil de Granovetter illustrent comment des dispositions individuelles et l’influence des choix d’autrui produisent des comportements collectifs ; ils ne constituent pas une loi générale du monde à simuler. Source primaire : [Threshold Models of Collective Behavior](https://www.journals.uchicago.edu/doi/10.1086/226707).

#### 12.14 Piste de Quentin — apprentissage hors simulation des fonctions entre items

<date start="2026-12-13" />. <b>Correction explicite de Quentin ; idée exploratoire, non adoptée.</b> La proposition concerne exclusivement un outil de conception pour trouver les fonctions reliant des items préalablement définis. L’interprétation précédente de l’assistant, orientée vers un modèle individuel génératif, une évolution des personnages ou un fonctionnement neuronal à l’exécution, était un contresens. La présente section remplace cette interprétation. L’objet recherché est un ensemble de formules à utiliser dans la simulation ; le dispositif d’apprentissage n’a pas à y subsister.

<b>Dispositif proposé par Quentin.</b> Déterminer les items X, leur sens, leur domaine et leurs éventuels seuils. Choisir les connexions que l’on suppose représenter leurs origines ou interdépendances. Tous les nœuds ne sont pas reliés à toutes les sorties ; les chemins peuvent avoir des longueurs différentes, et des sorties peuvent apparaître à des niveaux intermédiaires.

Quentin donne des conventions arbitraires de conception : carrière politique entre 0 et 100, avec implication politique à partir de 50 ; tabagisme entre −10 et 1, actif à −2 et en dessous, avec consommation augmentant lorsque le score diminue ; valeurs binaires également possibles. Ces valeurs sont des exemples proposés par Quentin, pas des mesures empiriques ni des paramètres adoptés.

Construire ensuite un profil de référence avec des entrées fixées : milieu social privilégié, paramètres constitutionnels ou génétiques supposés favorables aux capacités modélisées, grossesse sans complication, personnalité attribuée, etc. Fixer pour ce profil les valeurs attendues de tous les items intermédiaires et des sorties, en s’appuyant là où c’est possible sur des données concernant, par exemple, les cadres actuels. Quentin appelle ce profil « moyen bon ». Il sert de point d’ancrage pour obtenir les fonctions ; les valeurs attendues non sourcées restent des choix ou estimations de conception.

<b>Traduction proposée en problème d’ajustement.</b> Distinguer les entrées imposées, les cibles X\*, les valeurs calculées X\_hat et les paramètres theta des fonctions. Les cibles sont fournies à l’objectif d’ajustement et restent fixes ; l’optimisation modifie les coefficients, biais, courbures ou termes d’interaction pour rapprocher les valeurs calculées des cibles. Elle ne modifie pas les données cibles pour supprimer l’erreur.

La supervision des intermédiaires fait partie de la proposition, et non d’un ajout manquant à exiger de Quentin. Les formes restent communes et paramétrées ; aucune formule entièrement indépendante par item n’est exigée.

<b>Précision impérative de Quentin : procéder sortie par sortie.</b> Pour une sortie donnée, intermédiaire ou finale, isoler ses entrées et les paramètres de la relation à déterminer. Fournir les valeurs des parents et la cible du profil, puis les variations choisies pour cette relation. L’optimisation porte uniquement sur ces paramètres ; les autres relations et leurs paramètres restent fixes. Une relation amont peut être représentée par ses valeurs cibles connues pendant cet ajustement local : il n’est pas nécessaire de réentraîner tous les ancêtres pour régler une sortie aval. Après vérification, conserver la relation obtenue et passer à une autre sortie.

La composition des relations fait ensuite l’objet d’une vérification de cohérence. Cette vérification n’est pas une optimisation globale de toutes les sorties. Une incompatibilité doit être localisée dans les hypothèses, les cibles ou les relations concernées avant une éventuelle reprise explicite. Un item partagé par plusieurs branches conserve une définition et une relation communes, au lieu de recevoir des versions incompatibles selon la sortie examinée.

<b>Précision sur le learning rate.</b> Quentin propose un taux d’apprentissage spécifique selon la force supposée de l’influence. Le taux d’apprentissage contrôle la vitesse et le chemin de modification d’un paramètre pendant l’optimisation. Il ne garantit pas une influence finale plus forte. La force attendue peut être représentée par le signe, une plage de coefficients ou une sensibilité souhaitée de la fonction à son entrée. La confiance dans une cible ou une hypothèse règle séparément le poids de son erreur ou de sa contrainte. Les échelles des entrées doivent être prises en compte pour comparer les forces d’influence. Les différentes sorties ne sont pas mises en concurrence dans un même objectif global.

<b>Ce qu’un profil permet de déterminer.</b> Un profil fixe un point de chaque relation. Même avec tous les intermédiaires supervisés, il ne détermine généralement pas les pentes et courbures. Pour la relation X\* = aY\* + b, plusieurs valeurs de a restent compatibles en compensant b. Une relation ayant un seul paramètre libre peut néanmoins être déterminée par une contrainte suffisante. Le nombre d’attentes nécessaires dépend des degrés de liberté laissés aux fonctions.

Recommandation : compléter le profil d’ancrage par des variations choisies et des contraintes de forme — signe d’un effet, saturation, seuil, stabilité ou interaction attendue — puis préférer une formule simple parmi celles qui respectent ces attentes. Ces profils peuvent être construits pour le jeu ; un jeu de données empirique exhaustif n’est pas posé comme préalable. Une solution retenue par un critère de simplicité reste un choix de modèle, et non une loi réelle découverte par cette seule opération.

<b>Production des formules.</b> Une option adaptée consiste à employer des fonctions explicitement entraînables : sommes pondérées, produits d’entrées autorisés, saturations, changements de pente ou autres formes du registre. L’optimisation fournit directement les paramètres de ces expressions. Un apprentissage d’équations peut également sélectionner des combinaisons d’opérateurs. Les seuils de lecture proposés par Quentin restent fixés sauf décision explicite de les apprendre. Pour les sorties binaires ou les fonctions discontinues, l’ajustement peut utiliser une perte adaptée ou une approximation lisse, puis vérifier la règle exacte obtenue.

Les branches et les profondeurs différentes sont compatibles avec ce dispositif. Les dépendances réciproques donnent un système de relations couplées ; leur sens doit rester explicite lors de l’ajustement. Aucun réseau complet, entraînement, jeu de données ni ensemble de fonctions calibrées n’a été produit à ce stade.

<b>Repère scientifique directement pertinent.</b> Les réseaux d’apprentissage d’équations utilisent des opérateurs pour identifier des expressions à partir de données : [Sahoo, Lampert et Martius — Learning Equations for Extrapolation and Control](https://proceedings.mlr.press/v80/sahoo18a.html). Ce travail éclaire l’outil d’ajustement envisagé ; les valeurs cibles et les hypothèses du monde restent à choisir ou à sourcer dans le projet.

#### 12.15 Automatisation sortie par sortie et unités de comptage

<date start="2026-12-13" />. <b>Demande de Quentin.</b> Trouver une manière d’automatiser la recherche des fonctions tout en conservant le sens des items et des relations ; estimer si le nombre d’interactions pour le modèle individuel se situe entre 10 000 et 1 000 000. Le dispositif reste l’outil de conception hors simulation décrit en 12.14, avec ajustement sortie par sortie.

<b>Diagnostic chiffré vérifié.</b> Le catalogue actuel contient 693 schémas toutes couches confondues, dont 158 classés individu : 131 canoniques, 22 vues, 3 paramètres et 2 instruments. Les 138 schémas communs ne sont pas à recopier intégralement dans chaque personne. Un schéma indexé ou multidimensionnel ne correspond pas nécessairement à un seul nombre. Des états collectifs peuvent aussi constituer les entrées d’une relation individuelle.

Les 5 153 participations du fichier documentaire relient des variables aux 40 M de 35a. Le sous-ensemble individu comporte 865 participations, concernant 156 schémas et 31 M distincts ; elles portent toutes le statut documentaire\_non\_testee. M13 est référencé par 87 schémas individuels. Cette appartenance ne démontre pas des influences directes entre toutes les paires concernées. Les 197 déclarations d’interaction inventoriées dans les sources ne sont pas non plus un décompte de fonctions individuelles fusionnées.

Source des comptes : lecture de <code>catalogue_variables_monde.csv</code>, <code>participations_variables_mecanismes.csv</code> et <code>inventaire_interactions_sources.csv</code>, confrontée à <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>. Le total des dépendances orientées entre items reste à établir.

<b>Combinatoire, sans estimation empirique.</b> Si l’on assimile provisoirement les 158 schémas individuels à 158 variables scalaires et que l’on n’autorise que des liens entre elles :

- toutes les influences orientées entre variables distinctes : n(n−1), soit 24 806 ;
- un graphe acyclique complet avec un ordre fixé : n(n−1)/2, soit 12 403 ;
- tous les produits de deux parents distincts pour chaque sortie, dans ce même ordre acyclique : C(n,3), soit 644 956 termes candidats ;
- tous les produits de deux parents distincts pour chaque sortie, sans imposer cet ordre : n·C(n−1,2), soit 1 934 868 termes candidats.

Ces nombres ne sont ni des interactions effectivement retenues ni des bornes du modèle individuel réel, dont les types et indexations ne sont pas encore développés. Ils montrent que la fourchette proposée correspond bien à une explosion de l’espace des candidats. L’ordre acyclique est une hypothèse du calcul ; il ne justifie pas de supprimer les rétroactions.

<b>Compte utile après définition du graphe.</b> Pour chaque sortie j, noter p\_j le nombre de parents autorisés. Le nombre d’influences déclarées est E = somme(p\_j). Si les produits de deux parents distincts sont tous admissibles, leur nombre candidat est Q = somme(C(p\_j,2)). Le nombre de fonctions locales dépend des sorties et des régimes à représenter ; il n’est pas égal à E ou Q. Les fonctions communes et leurs instances de paramètres sont à distinguer du nombre de personnes et d’évaluations lors du jeu.

<b>Recommandation d’automatisation, non adoptée ni implémentée.</b>

1. Construire depuis les catalogues une fiche d’ajustement pour chaque sortie : identité, type, domaine, unité ou échelle conventionnelle, définition opérationnelle, parents requis et candidats, rôle de chacun, contexte, forme commune, cibles, contraintes et provenance. Des outils d’extraction ou un modèle de langage peuvent proposer les fiches ; leurs ajouts restent identifiés comme hypothèses. Une dépendance inconnue ne devient pas automatiquement absente.
2. Produire des candidats à partir des mécanismes et rôles, sans connecter toutes les variables partageant un M. Les types et unités éliminent certaines erreurs ; les liens entre familles restent possibles. Distinguer une influence directe d’une influence représentée par un intermédiaire. Ne pas supprimer une dépendance connue pour respecter un quota de parents.
3. Dériver mécaniquement les identités, vues et bilans déjà définis. Une égalité de conservation n’est pas un coefficient libre destiné à absorber l’erreur d’un ajustement. Les sorties liées par une identité utilisent la même quantité ou le même flux, au lieu de recevoir des calibrages indépendants incompatibles.
4. Ajuster seulement la sortie étudiée, les autres relations restant fixes. Les valeurs cibles des intermédiaires peuvent alimenter cet ajustement local. Essayer les formes compatibles et conserver les solutions satisfaisant les contraintes, en recherchant une complexité justifiée. Une contrainte de simplicité ne supprime pas un effet requis simplement parce qu’il intervient rarement.
5. Générer les vérifications à partir de la fiche : domaines, unités, seuils, signes conditionnels déclarés, participation effective des parents dans des situations admissibles, cohérence des bilans et réponse aux variations prévues. Réserver des profils ou contraintes de contrôle qui ne servent pas à l’ajustement. Les cibles de contrôle ne doivent pas être fabriquées par la fonction candidate que l’on prétend valider.
6. Si plusieurs fonctions restent compatibles, rechercher automatiquement des variations admissibles sur lesquelles leurs prédictions divergent. Utiliser les données ou contraintes disponibles pour les départager ; soumettre une question de conception ciblée seulement lorsqu’une attente supplémentaire est nécessaire. Le désaccord des candidats mesure une ambiguïté du choix de fonction, sans représenter toute l’incertitude scientifique.
7. Conserver une fiche de résultat avec formule, paramètres, domaine de validité, provenance, contrôles et ambiguïtés. Vérifier ensuite la composition des relations fixes et localiser les incompatibilités. Cette vérification n’est pas une réoptimisation globale de toutes les sorties. Les relations réciproques restent explicitement représentées et leur composition est examinée en conséquence.

Le sens est donc porté par les définitions, les rôles, les contraintes et la provenance ; l’automatisation recherche des expressions qui les respectent. Les coefficients et la quantité de cas de recherche ne doivent pas devenir une charge manuelle proportionnelle à toutes les combinaisons possibles. Un item incomplet reste signalé comme tel pendant que les autres sorties peuvent être traitées.

<b>Repères techniques.</b> La sélection d’un petit ensemble de termes dans une bibliothèque de fonctions constitue une approche étudiée notamment par [Brunton, Proctor et Kutz](https://arxiv.org/abs/1509.03580). Pour la recherche d’expressions, [PySR](https://github.com/astroautomata/PySR) permet de choisir des opérateurs et de contraindre leur complexité ou leurs imbrications. Ces outils sont des candidats pour la partie numérique ; ils ne fournissent pas à eux seuls les hypothèses sémantiques du monde. Aucun coût de calcul, nombre réel de dépendances, nombre final de fonctions ou gain de temps n’est affirmé sans mesure.

#### 12.16 Repères documentaires : Dwarf Fortress et RimWorld

<date start="2026-12-13" />. <b>Question de Quentin.</b> Sait-on combien de variables et d’interactions individuelles possèdent Dwarf Fortress et RimWorld, afin de comparer avec les comptes discutés en 12.15 ?

<b>Diagnostic.</b> Des familles de variables sont documentées et comptables. Aucun total public directement comparable de variables sémantiques, fonctions d’évolution ou dépendances causales par personnage n’a été identifié dans les sources examinées. Ce constat ne démontre pas qu’un tel comptage n’existe nulle part. Les 10 000 à 1 000 000 évoqués précédemment étaient des ordres de grandeur combinatoires de candidats, pas des mesures de ces jeux.

<b>Dwarf Fortress : comptes partiels versionnés.</b> Lecture directe du sous-module df-structures associé à DFHack 53.03-r1, commit 145f317340ac9327854318c7ba758ee2af5e1928. Ce corpus communautaire décrit des structures de données ; ce n’est pas le code source complet des mécanismes de Bay 12.

- 6 attributs physiques : tableau physical\_attrs.
- 13 attributs mentaux : tableau mental\_attrs.
- 50 facettes de personnalité : tableau traits de unit\_personality.
- 33 catégories de valeurs : entrées de value\_type après exclusion de NONE.
- 30 types de besoins de personnalité : entrées de need\_type.

Les valeurs personnelles et les besoins sont des collections d’instances. Les catégories disponibles ne sont donc pas toutes nécessairement présentes comme états personnels distincts chez un nain. Les émotions, préférences, rêves et souvenirs possèdent également des structures propres. Un attribut est lui-même un enregistrement : compter ses axes sémantiques, ses champs numériques ou ses occurrences donne des résultats différents.

Sources versionnées : [référence du sous-module](https://api.github.com/repos/DFHack/dfhack/contents/library/xml?ref=53.03-r1), [attributs physiques](https://github.com/DFHack/df-structures/blob/145f317340ac9327854318c7ba758ee2af5e1928/df.unit.xml), [attributs mentaux](https://github.com/DFHack/df-structures/blob/145f317340ac9327854318c7ba758ee2af5e1928/df.soul.xml), [personnalité et besoins](https://github.com/DFHack/df-structures/blob/145f317340ac9327854318c7ba758ee2af5e1928/df.personality.xml), [catégories de valeurs](https://github.com/DFHack/df-structures/blob/145f317340ac9327854318c7ba758ee2af5e1928/df.d_basics.xml).

<b>Source directe du créateur.</b> Tarn Adams décrit en 2021 environ 50 facettes et 30 valeurs, puis leurs liens avec les besoins, le stress et les souvenirs. Il rapporte aussi l’échec narratif de certains maniérismes descriptifs sans lien mécanique. Ce témoignage éclaire l’importance de l’incidence ; il ne fournit pas un décompte complet des dépendances du jeu. Source : [Characterization and Emergent Narrative in Dwarf Fortress](https://www.degruyterbrill.com/document/doi/10.1515/9783839453452-007/pdf).

<b>RimWorld : exemple partiel vérifié, avec limite de version.</b> Une archive publique de décompilation B19, annoncée 0.19.2009 dans le commit du 28 août 2018, contient 12 références SkillDef dans SkillDefOf. SkillRecord contient notamment un niveau, une passion et des compteurs d’expérience. Ce sont donc douze catégories de compétences référencées dans cet instantané, pas douze variables constituant toute la personne. Ce contrôle historique ne constitue pas un inventaire de la version actuelle et de ses extensions.

Sources : [commit de l’archive B19](https://github.com/josh-m/RW-Decompile/commit/82d1e6f59a3d7b6c20c1f336220a218758f22f0c), [SkillDefOf](https://github.com/josh-m/RW-Decompile/blob/82d1e6f59a3d7b6c20c1f336220a218758f22f0c/RimWorld/SkillDefOf.cs), [SkillRecord](https://github.com/josh-m/RW-Decompile/blob/82d1e6f59a3d7b6c20c1f336220a218758f22f0c/RimWorld/SkillRecord.cs).

La présentation officielle de RimWorld décrit aussi les besoins, états affectifs, relations, blessures et maladies, avec des effets associés à l’histoire et aux situations des personnages. Elle ne donne pas un total technique comparable des dépendances. Source : [site officiel](https://rimworldgame.com/).

<b>Conséquence pour la comparaison.</b> Ne pas additionner des catégories de contenu, des champs d’enregistrements et des instances actives pour annoncer un total par personnage. Un compte comparable demanderait de fixer une version, les extensions et mods, puis de distinguer les schémas sémantiques, les instances, les dépendances directes, les fonctions et leurs évaluations. Ces références fournissent des mécanismes à examiner et des familles à comparer ; elles ne justifient aucune cible numérique imposée au moteur de Quentin.

## 13. Examen des arbitrages proposés (ajouté lors de la retranscription, 13/12/2026)

### 13.1 Statut

La section 12 respecte le protocole du fil : « non ratifiés » constant, aucune inscription au registre, aucune modification du moteur ni renommage massif. La correction de statut 12.11 retire une contrainte indûment attribuée à Quentin (« objectif d'initialisation grossière » requalifié en hypothèse de construction) : la faute attribuée était réelle, le retrait est correct. Les précisions de Quentin (12.11 à 12.14) sont retranscrites comme telles.

### 13.2 Rectifications et corrections croisées

1. 12.1 : les rectifications documentaires des points 2 et 4 de la section 11 (comptes 157/197/890 ; chaînes M27, IX-25, M29 déjà présentes dans 35a) sont vérifiées ce jour (section 13 de 35a pour le détail). La rectification ne clôt toutefois pas la question : 12.8 maintient le contrat succession/vacance à compléter ; « chaîne déjà présente » et « contrat complet » ne sont pas la même chose.
2. 12.4 corrige « ordonnancement inerte par hachage » (point 3 de la section 11) : correction fondée. En cas de contention sur une même ressource, l'ordre des demandes départagées par hachage détermine le gagnant : le hachage est alors causal. La conséquence forte de 12.4, « le renommage cosmétique ne doit pas changer le gagnant », implique que les clés d'ordonnancement et les adresses de tirages soient des identités immuables, jamais des noms lisibles. Cette exigence doit être confrontée au moteur fnv1a existant (session de code requise : le répertoire du moteur n'est pas monté dans l'environnement de ce tour).
3. 12.6 corrige « cet arbitrage suspend V\_ℓ et donc I6 et I8 » (point 3 de la section 11) par la séparation des trois interfaces (valeur de l'agent, observables des conséquences, évaluation du gameplay) : correction fondée, la suspension générale est retirée. I6 et I8 opèrent sur des observables du monde, pas sur V\_ℓ.
4. Sur la KL de I6 : la critique de 12.6 (« une KL entre deux trajectoires ponctuelles déterministes vaut zéro ou l'infini ») ne s'applique pas à la formule de la section 9, qui compare des distributions empiriques construites sur un ensemble de graines (médiane sur G). Elle s'applique comme exigence de protocole : la construction de G (taille, sélection), le traitement des observables continus (binning, lissage) et des supports disjoints n'étaient pas spécifiés. La formule reste ; son protocole est à écrire.

### 13.3 Couverture des deux textes critiques

Table de correspondance entre les points des deux textes soumis par Quentin (sections 1 à 5 de ce document) et la section 12. « Traité » : repris avec proposition ; « partiel » : repris de façon incomplète ; « non repris » : absent.

| Point | Traitement | Reste |
| --- | --- | --- |
| D1 axiome contournable | 12.3 : clause interventionnelle, témoin d'intervention, pas de longueur minimale | test opérationnel de non-redondance non spécifié |
| D2 joueur non défini ontologiquement | 12.3 : commandes exogènes selon primitive déclarée | autorité et primitive par couche : ouvert |
| D3 les couches ne forment pas un arbre | 12.13 : hiérarchie fonctionnelle, retours conservés, organisations traversantes | traité |
| D4 commutation fin/grossier | 12.5 : contrat I10 réécrit ; page 35 : trois garanties, mémoires | traité ; commutation par couche à ratifier |
| D5 régime différé | 12.9 : bornes de validité ; page 35 : sauts admissibles, raffinement local | traité |
| D6 déterminisme sous-spécifié | 12.4 : manifeste versionné, protocole fixé, portabilité distincte | traité |
| D7 initiales sous-déterminées | 12.7 : statuts par donnée, snapshot immuable, personnes réelles | traité |
| D8 ruine absorbante, viabilité | 12.6 : opérateur paramétrable, profils lexicographiques | partiel : profil ordinaire compensatoire, viabilité reléguée au rang de doctrine |
| D9 légitimité, réputation, institution-agent | 12.5, 12.13 : pas de volonté unique, légitimité relationnelle | traité |
| D10 conservation différenciée | 12.5 : savoir, attachement, dette, faisceau de droits | traité |
| D11 familles négligées | 12.8 : démantèlement, unités/normes, réserve, tour de parole | partiel : soin/dépendance, attention cognitive, secret/authentification, valeur d'option : sans contrat |
| D12 observation causale | 12.10 : interface observation | partiel : secret actif, falsification, provenance des observations |
| D13 critères de réfutation | 12.6 : corrections I6-I9, densité occasions/décisions/clics | traité en partie |
| D14 recherche adversariale | 12.9 : tests d'embarras, témoin contre fréquence | partiel : protocole de recherche active des dominantes à écrire |
| A1 contradiction t0 | 12.3 : pas d'exemption générale, état initial = condition aux limites ; pas de profondeur minimale k | traité |
| A2 cinq familles (usure, files, attention, héritage, résiduel) | usure = M06, héritage = M27 et 12.8 | partiel : files en composant (12.9), pas variables observables jouables ; attention et résiduel sans contrat |
| A3 multicours avec mémoire | 12.6 : dispositions antérieures, coûts de changement | traité |
| A4 densité par couche et conditionnelle | section 9 ci-dessus ; 12.6 : temps actif mesuré | traité |
| A5 ordre de résolution et ordonnanceur | 12.4 : contention = mécanisme déclaré ou règle de départage au manifeste | traité en principe ; la règle reste un choix hors monde, assumé au manifeste |
| A6 sous-optimalité par doctrine | 12.6, 12.13 : pas de priorité universelle ni d'optimum global | traité |
| A7 asymétrie graine/journal | 12.7 : première entrée référence snapshot, empreinte et manifeste ; révisions en branches | traité |
| A8 conversions de régime, critère (d) | non repris | renforcement du critère (d) par une chaîne traversant frontière de couche et de famille : à inscrire |
| A9 latence, joueur, horloges, rétroactivité du différé | 12.4 : horloge de référence ; 12.3 : joueur exogène ; 12.7 : révisions au lieu de rétroactivité | partiel : latence simulation contre moteur, entrées pendant un différé : ouverts |
| A10 droit et monnaie-dette sans formalisation minimale | 12.10 : interfaces à fixer, sans prétention exhaustive | traité |

### 13.4 Critiques de la section 12

1. Quatre familles du point D11 (soin et dépendance des proches, attention cognitive, secret/authentification/provenance, réversibilité et valeur d'option) n'obtiennent aucun contrat dans 12.8, et les files ne deviennent pas des variables observables et jouables (A2). Aucune n'est explicitement écartée : elles disparaissent de la liste sans justification. C'est la faute la plus nette de la section 12 : elle reconduit, pour ces familles, l'écart qu'elle documente par ailleurs.
2. 12.2 propose une identité opaque et immuable (world:uid), nom lisible et provenance qualifiée, sans confronter le point 1 de la section 11 (huit espaces de noms, renommage complet). La proposition de 12.2 est meilleure : sans identité opaque, le renommage complet aurait déplacé les adresses de tirages ; l'identité stable découple renommage et déterminisme. À crédit, avec deux réserves : le schéma d'émission des uid (registre, compteur, garanties d'unicité) est à spécifier ; les espaces de noms restent utiles comme champ de tri et de lecture, en aval de l'identité.
3. 12.6 conserve l'agrégation compensatoire comme profil ordinaire et relègue la viabilité au rang de doctrine explicite. Le renversement de charge (de l'exigence par défaut à l'exception déclarée) est défendable mais mérite l'arbitrage explicite : la somme pondérée par défaut autorise toujours des arbitrages que l'agent ne peut pas survivre pour regretter.
4. 12.14 : le dispositif repose sur un profil d'ancrage unique (« moyen bon ») ; l'indétermination des pentes est reconnue, mais la généralisation n'est testée sur aucun profil secondaire indépendant : le risque de surajustement sur le profil d'ancrage n'est ni mesuré ni borné. La « vérification de cohérence » après composition est déclarée sans protocole (critère d'incompatibilité, méthode de localisation).
5. 12.9 : intégrer tous les mécanismes identifiés dès l'étape 3 est cohérent avec le cadrage de Quentin (12.12 : éviter les codépendances découvertes tard), mais le coût de cette exigence n'est pas évalué et la tension avec l'itération rapide n'est pas chiffrée. À assumer comme choix, pas comme gratuit.
6. Aucun des arbitrages n'est inscrit au registre, correctement ; mais la section ne hiérarchise pas ses recommandations par dépendance, contrairement à la pratique du fil (section 11) : l'ordre de ratification (12.2 à 12.7 suit l'ordre des questions, pas l'ordre de dépendance) doit être établi avant décision.

### 13.5 Mise à jour des grandes questions

La section 12 clôt partiellement la liste de la section 11. Restent ouverts, par dépendance : le test opérationnel de non-redondance de l'arité effective ; l'autorité et la primitive du joueur par couche ; le renforcement du critère (d) (A8) ; viabilité par défaut ou en doctrine (D8) ; les contrats des quatre familles écartées et des files jouables ; le protocole KL sur ensemble de graines ; la confrontation du moteur fnv1a à l'exigence d'identités immuables comme clés (session de code) ; le protocole de vérification de cohérence du dispositif d'apprentissage d'équations et son profil secondaire de validation. Aucune écriture au registre sans « décision prise » explicite.

## 14. Cadrage de Quentin : validation du principe des identités immuables comme clés (retranscription, 13/12/2026)

Cadrage de Quentin, 13/12/2026 : la recommandation de 12.4 est validée sur son principe. Des clés fondées sur des noms lisibles rendraient chaque renommage destructeur : adresses de tirages, ordonnancement et empreintes à reconstruire, adressage à réinventer à chaque restructuration. Des identités immuables rendent le renommage purement cosmétique.

### Portée de la validation

Le principe validé : identités immuables comme clés d'ordonnancement et adresses de tirages ; le renommage cosmétique ne doit pas changer le gagnant. La validation ne ratifie pas l'ensemble de 12.4 (manifeste versionné, CBOR profilé, séparation des cinq usages), qui reste ouvert. Pas d'inscription au registre sans « décision prise » explicite : le principe est validé, la décision d'application au moteur n'est pas actée.

### Conséquences

1. L'identité de 12.2 (world:uid immuable, nom lisible distinct) devient la base de tout adressage de tirage. Le point 1 de la section 11 (nommage canonique) et ce cadrage se renforcent mutuellement : la décision d'identité reste la première à faire acter.
2. Le schéma d'émission des uid (registre, compteur, garanties d'unicité, persistance au-delà des révisions) doit être spécifié avant toute écriture moteur qui hacherait autre chose que des identités.
3. Confrontation au moteur fnv1a toujours due : le répertoire du moteur n'est pas monté dans l'environnement de ce tour. Si le moteur actuel hache des noms ou des positions, la migration devra soit préserver l'adressage existant, soit versionner explicitement le changement : une réécriture d'adresses de tirages est un changement de monde, pas un renommage.
4. Les cinq usages séparés de 12.4 (identités persistantes ; empreintes d'intégrité ; génération pseudoaléatoire adressée ; clés techniques d'ordonnancement ; instrumentation) restent la suite logique : la validation du principe porte sur le fait que chacun s'adresse par identité, pas par nom.

### Mise à jour des examens

La réserve de la section 13.4 (point 2) sur la supériorité de la proposition 12.2 est confortée. Dans la section 13.5, la confrontation fnv1a reste ouverte et devient la première vérification de code du chantier.

## 15. Décisions de conception : variables individuelles, relations et optimum local

<date start="2026-12-13" />

<b>Décision prise dans le mandat « tranche » de Quentin.</b> La demande actuelle autorise l’assistant à arrêter les choix ci-dessous. Elle ne constitue pas une validation scientifique ni une validation d’implémentation. Les sections antérieures restent historiques ; les propositions correspondantes de 12.6 et 12.14 sont remplacées, pour ce périmètre, par les décisions ci-dessous. Les questions non traitées de déterminisme, migration des identités et autres couches ne sont pas réputées réglées par cet ajout.

Le registre exhaustif, les pièces jointes et les sources sont dans la section 14 de <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>.

### 15.1 Ce qui est arrêté

| Objet | Décision et raison |
| --- | --- |
| Périmètre | Individu et interfaces nécessaires avec foyer, institutions, territoire et environnement ; conserver toutes les familles identifiées. |
| Autorités | Une seule autorité pour chaque fait ; sur les 158 items sources : 60 états, 93 vues, 3 données historiques/identités, 2 instruments. Les vues peuvent être mémorisées, sans second tirage indépendant. |
| Domaines | Unités physiques pour matière, énergie et temps ; devises distinctes ; probabilités et intensités internes bornées ; objets et relations typés. Les normalisations sont des conventions de conception, pas des mesures naturelles affirmées. |
| Hérédité et milieu | Caractères ciblés et ressources concrètes ; aucun score causal général de « qualité génétique », de « qualité sociale » ou de « réussite ». |
| Relations | Séparer parents d’initialisation, d’évolution et de mesure. Une corrélation utile à la génération n’est pas automatiquement un effet d’action. |
| Hiérarchie | Contexte/états → capacités et possibilités → représentations → choix/coordination → exécution/retour ; boucles temporelles conservées et couplages instantanés explicitement résolus. |
| Multicritère | Profil compensatoire ordinaire, poids persistants, bénéficiaires et croyances ; sacrifice et trahison par le même opérateur. Priorités doctrinales possibles comme états individuels. Pas de survie universellement lexicographique. |
| Mort et ruine | La mort arrête les actions du corps concerné, pas les contrats et héritages ; faillite et dissolution ont une suite et des responsabilités. |
| Douleur/plaisir | Dimensions distinctes, susceptibles de coexister ; agrégation seulement au niveau du choix contextualisé. |
| Attribution | Faits initiaux verrouillés puis synthèse conditionnelle hiérarchique ; foyers cohérents, comptes exacts, variations locales conservées. |
| Recherche des fonctions | Hors simulation, sortie par sortie, paramètres des autres relations gelés ; aucune formation d’un cerveau ni entraînement individuel en partie. |
| Forme par défaut | Fonctions explicites linéaires en paramètres sur bases fixées, avec interactions autorisées ; les items instancient les mêmes formes. |
| Optimum | Erreur locale normalisée et pondérée + pénalisation quadratique strictement positive, sous contraintes admissibles ; choix de famille/pénalisation sur validation indépendante. |
| Incidence | Contraintes et témoins sur les conséquences d’interventions ; aucune obligation de garder un coefficient artificiellement non nul pour faire semblant d’avoir une cause. |
| Empirique | Données descriptives, transitions, effets causaux et hypothèses de conception étiquetés séparément. Inconnues numériques non fabriquées. |

### 15.2 Attribution : méthode choisie

Partir des personnes et objets observés, puis des configurations conjointes de foyers et personnes. Caler les poids de référence par divergence relative sous les contraintes exactes disponibles. Convertir en population entière par allocation conditionnelle dans l’ensemble admissible. Les tailles de foyer et comptes connus restent exacts ; les propriétés non observées d’un petit lieu peuvent fluctuer.

Les résidus sont tirés conditionnellement à la cohorte, au lieu, au foyer et aux parents d’initialisation, avec adresses immuables par phénomène et occurrence. Deux enquêtes indépendantes n’apportent pas une distribution conjointe par simple juxtaposition : le couplage choisi et ses alternatives sont déclarés.

Une initialisation à 2030 est partiellement projetée au moment présent. Les personnes réelles documentées gardent des faits sourcés ; les états psychologiques cachés nécessaires à la fiction sont des hypothèses simulées.

### 15.3 Optimum local : contrat mathématique

Pour une sortie Y, définir f(x;θ)=Σθrφr(x) sur des bases fixées et minimiser une erreur pondérée normalisée plus λ\|\|D(θ−θ0)\|\|², avec λ strictement positif, D de rang plein, contraintes fermées convexes non vides. Ces conditions donnent un optimum de coefficients unique dans ce problème fixé. Elles n’identifient pas, par elles-mêmes, la véritable loi causale.

Pour les probabilités, retenir une perte propre, par défaut Brier, sous contraintes de domaine/simplexe. Les bilans, identités et seuils logiquement définis restent exacts. L’ajustement d’un flux conservé est unique ; ses contreparties ne sont pas réentraînées indépendamment.

La force d’influence est portée par les effets, contraintes et coefficients, jamais par le taux d’apprentissage. Un seul profil « moyen bon » est insuffisant pour déterminer les pentes : il devient un ancrage parmi des situations contrastées, avec profils secondaires indépendants.

### 15.4 Incidence et cohérence

Un mécanisme émetteur désigne au moins deux facteurs sémantiques non redondants. Pour chacun, une paire de situations admissibles doit modifier l’événement final, sa date, sa cible ou sa quantité. Lorsqu’un témoin de franchissement s’écrit comme contrainte linéaire sur la sortie, l’intégrer à l’ajustement ; sinon, l’exécuter comme critère d’acceptation après composition. Une simple différence numérique intermédiaire qui disparaît avant l’émission ne suffit pas.

Les validations d’ensemble ne réentraînent pas les autres fonctions. Elles vérifient bilans, unités, exclusions, délais, cycles de vues, stabilité des régimes et témoins d’intervention ; elles localisent la relation ou le contrat fautif avant une révision explicitement versionnée.

Sans observation indépendante, une relation est « ajustée aux scénarios de conception ». Les situations de recherche suivantes sont choisies parmi celles où les fonctions admissibles divergent le plus. Elles doivent être observées ou arbitrées ; le générateur ne fabrique pas sa propre vérité.

### 15.5 Familles auparavant insuffisamment raccordées

Soin/dépendance, attention, secret/authenticité/provenance, files, réversibilité/valeur d’option et succession reçoivent des chaînes avec parties, étapes, délais, ressources et événements dans le dossier joint. Les interfaces descendantes de collectifs passent par prix, accès, budgets, files, information, mandats et moyens ; une moyenne collective ne réécrit pas directement la personnalité.

Les exemples politique et tabac sont traités séparément. L’engagement et le mandat découlent de formation, ressources, réseaux, choix et procédure ; l’usage d’un produit conserve dose, chronologie, adaptation et possibilité d’arrêt/rechute. Les anciennes échelles arbitraires restent disponibles comme codages, sans être promues en lois universelles.

### 15.6 Vérifié et restant à mesurer

Le registre couvre les 158 items, toutes les références nommées se résolvent, et aucun cycle entre seules vues individuelles n’est détecté. Les 14 extensions et 20 interfaces supplémentaires sont signalées ; les 138 interfaces communes sont recensées, sans prétention de fonctions entièrement spécifiées.

L’exécution moteur, les effets causaux, les coefficients, les témoins d’incidence et les performances de simulation n’ont pas été validés dans ce travail. La précision des compartiments corporels, certains modèles de mesure psychologique, les couplages de données et leur transférabilité restent des incertitudes nommées. Elles ne changent pas le choix désormais arrêté d’un calibrage local explicite, reproductible et contraint.

## 16. Automatisation réalisée : atelier exécutable et limites vérifiées

<date start="2026-12-13" />

<b>Statut : implémentation et exécution effectuées à la demande de Quentin.</b> Le mandat actuel est de faire fonctionner l’automatisation. Le paquet <code>worldfit</code>, ses données et ses résultats sont déposés dans la section 15 de <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>. Aucune extension implicite de ces résultats à un simulateur complet.

### 16.1 Passage de la conception à l’exécution

L’atelier régénère le catalogue depuis des choix sémantiques explicites, ajuste les relations sortie par sortie et conserve leurs sources, domaines, partitions, contraintes, coefficients et diagnostics. Un fit isolé ne réentraîne pas les autres sorties ; il actualise son manifeste et signale les descendants à revérifier. Les réglages numériques du solveur ne deviennent pas des coefficients empiriques affirmés.

Le lot réellement produit comporte 16 sorties statistiques ajustées sur les tables INSEE, six équations adultes de métabolisme basal publiées et quatre tables conditionnelles INSEE/PATH. L’atelier travaille sur des données locales livrées ; la recherche et la qualification des sources de ce lot ont été faites pendant le travail. Il ne prétend pas découvrir seul n’importe quelle loi scientifique.

### 16.2 Couverture et contrôles

Les 158 fiches sont conservées : 58 contrats exécutables sur ports fournis, trois lectures d’archives, deux instruments, et 95 contrats encore bloqués (54 sémantiques, 31 gabarits de modèles, dix opérateurs partiels). Les 26 opérateurs partagés ont 80 cas synthétiques réussis ; 25 fiches traversent leurs propres liaisons dans ces cas. Les 38 autres fiches exécutables sans cas individuel restent explicitement listées.

La suite logicielle compte 47 tests réussis. Huit JSON de compilation ont été régénérés à l’octet près depuis deux copies déplacées des sources. Ces résultats ne prouvent ni l’adéquation empirique des 158 mécanismes ni le déterminisme du futur moteur de monde.

### 16.3 Corrections à conserver pour les prochains agents

1. <b>Une relation documentée n’est pas encore une fonction exécutable.</b> La section 15 avait arrêté des dépendances et des formes ; le compilateur révèle les cas où la cible, la sémantique ou les paramètres restent indéfinis. Ne pas relire l’ancien contrôle de couverture comme une validation de ces fonctions.
2. <b>Arité interventionnelle locale :</b> un témoin certifiant son facteur ne change qu’une entrée indépendante. Une perturbation conjointe ne compte pas plusieurs fois sans mécanisme de médiation vérifié. Les influences nulles et les effets perdus à l’export sont rejetés.
3. <b>Provenance des partitions :</b> les dépendances empiriques de quantiles portent un contrat de source et de découpage. Une nouvelle source exige un raccord explicite, non une supposition d’indépendance.
4. <b>Cohérence des résumés :</b> les quantiles exportés sont ordonnés, mais leur interpolation ne retrouve pas exactement la moyenne ajustée séparément. Écarts maximaux mesurés : 1,1163734084911989442 et 0,816400341697427625 rang selon le tableau. La machine les signale sans corriger silencieusement les sorties.
5. <b>Données incohérentes :</b> la colonne Q4 de la source INSEE totalise 99,6 %. La normalisation pour l’échantillonnage est une transformation déclarée ; les observations brutes restent présentes.
6. <b>Statuts scientifiques :</b> ancrage descriptif, transition d’état observée, effet causal, convention de représentation et fixture synthétique ne se substituent pas les uns aux autres. Une valeur de rang n’est ni un solde monétaire ni une loi causale d’ascension sociale.

### 16.4 État du raccord au monde

L’évaluation des modèles gelés utilise des rationnels exacts ; la portabilité de la réoptimisation flottante reste séparée et non certifiée. Les clés des tirages sont les identités immuables de l’entité et du phénomène avec l’occurrence, jamais les noms d’affichage.

Le reçu indique <code>INCOMPLETE_ADAPTER_ABSENT</code> pour le moteur. Restent hors validation : incidence sur les événements du monde, transport et horloges entre couches, conservation globale, commutation fin/grossier et intérêt ludique. La file <code>results/work_queue.json</code> nomme les contrats non résolus et leurs dépendances ; elle ne les clôt pas par zéro.

Les pièces attachées à 35a rendent l’exécution rejouable : code, compilateur, choix versionnés, données sources, recettes, modèles, cas et rapports. La formule partagée est ajustée ou compilée une fois ; aucune formation d’un cerveau ni aucun réentraînement par personne pendant une partie.

## 17. Raccord individuel exécuté : approximation de jeu et état des preuves

<date start="2026-12-13" />

<b>Correction de cadrage demandée par Quentin : la cible est une simulation approximative pour un jeu.</b> L’absence d’une loi scientifique connue n’empêche pas d’exécuter une relation lorsque sa sémantique est explicite et qu’une approximation de jeu cohérente peut être testée. Les coefficients ainsi choisis restent des paramètres révisables, distincts des données empiriques.

Le raccord est réalisé dans <b>worldfit 0.2.0</b>. Le code, le CSV des liaisons et les traces sont attachés à la section 16 de <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>.

### 17.1 Ce qui est désormais exécuté

Le registre conserve 158 identifiants : <b>153 liaisons de simulation exécutées</b>, <b>3 archives historiques immuables</b>, <b>2 instruments d’audit</b>. Corps, besoins, moyens matériels, actions, apprentissage, relations, croyances et conséquences différées évoluent ensemble selon des formes partagées. Le modèle a des paramètres fixes par version, des états entiers et des projections rationnelles exactes ; aucune formation d’un cerveau individuel en cours de partie.

Les 95 contrats non fermés de l’ancien compilateur restent documentés dans leur périmètre historique. Ils ne constituent plus un point d’arrêt pour l’exécution du modèle approximatif séparé : les correspondances et écarts de sémantique sont déclarés dans le registre du jeu.

La campagne a exécuté trois mondes de 40 personnes sur 168 heures et 30 comparaisons contrefactuelles. <b>35 tests du simulateur</b>, <b>28 contrôles de campagne</b>, <b>82 tests de la suite complète</b> et <b>80 cas existants des opérateurs</b> passent. Les sources sont restées inchangées pendant la campagne.

### 17.2 Ne pas confondre couverture, incidence et intérêt

Les 30 comparaisons changent un état mécanique et la famille de variables visée. <b>21 changent aussi les choix d’activité.</b> Les neuf cas portant sur information, promesse et secret changent croyances ou relations sans déplacer l’activité gagnante dans les horizons testés.

Au total, 106 projections diffèrent : <b>105 variables de simulation et un compteur d’audit</b>. Parmi les variables de simulation, 104 ont un témoin issu d’une action de personne ; un témoin supplémentaire provient d’un port collectif. <b>48 des 153 liaisons opératives n’ont pas de témoin de changement de valeur dans cette campagne.</b> Plusieurs sont des dispositions persistantes ou des mécanismes dont la situation n’a pas été déclenchée.

Une liaison exécutée n’est donc pas automatiquement une preuve individuelle d’incidence ; un changement de variable n’est pas à lui seul une preuve qu’elle médiatise une conséquence observable ; un changement d’action n’est pas une mesure du plaisir de jeu. Ces trois distinctions doivent rester présentes dans les prochains audits.

### 17.3 Contraintes déjà contrôlées dans le prototype

Le livre reçoit les entrées exogènes sans modifier la graine. Les entrées invalides sont refusées avant ajout. Les clés des tirages utilisent des identités stables ; les noms d’affichage sont mécaniquement inertes.

Rejeu, checkpoint, observation passive et projection pure sont testés. Les ressources présentes ont des bilans contrôlés à chaque pas, avec prise en compte du transit et des deux côtés d’une dette. Les acteurs utilisent des perceptions et notifications différées, sans lecture des états cachés distants. La contention interdit plusieurs occupations actives simultanées ; les commandes en attente survivent à la reprise.

Un résultat non protégé est conservé : dans la fixture d’épidémie, l’ordre de soin donné à un personnage déjà infecté aggrave la diffusion collective par la modification des contacts. Les valeurs sont des conventions de jeu, sans prétention de calibration médicale.

### 17.4 Ce que cette exécution ne ratifie pas

<b>État individuel : CONNECTED\_AND\_EXECUTED. État mondial : INCOMPLETE\_OTHER\_LAYERS.</b> Le diagnostic INCOMPLETE\_ADAPTER\_ABSENT de la section 16 décrit l’étape antérieure.

Restent hors preuve : initialisation réelle de 2030, autres couches, commutation fin/grossier, adaptation de granularité, coût de deux siècles de simulation, huit milliards de personnes et densité de décisions significatives par temps de jeu actif. L’arité effective de toutes les émissions possibles n’est pas certifiée universellement. La création d’un nouveau personnage à la frontière démographique reste à implémenter.

La fusion et le dédoublonnage des autres catalogues, dont le compte annoncé de 826 items, ne sont pas déclarés résolus par ce travail individuel.

### 17.5 Suite logique à partir de cet état

<b>Recommandation, sans ratification supplémentaire :</b> construire les situations manquantes à partir des 48 liaisons sans témoin, puis vérifier leur médiation et la capacité du joueur à prévoir des compromis. L’intérêt des messages, promesses et secrets doit être éprouvé dans des contextes où leur contenu peut changer une option ou sa valeur. Les versions des paramètres et le livre d’entrées rendent ces comparaisons révisables.

Le raccord aux couches supérieures doit ensuite expliciter les autorités sur les stocks, les ports d’accès, les contraintes collectives et les délais, en conservant les mêmes habitants. Le résultat actuel permet de commencer ces expériences sur un noyau exécuté, sans imposer une construction exclusivement par le haut ou par le bas.

## 18. Correction : spécificité et fondations causales

<date start="2026-12-14" />

### 18.1 Critique qui reste déterminante

Quentin précise que les comportements doivent être <b>construits depuis d'autres choses</b>. Le cas de l'adultère sert à examiner une chaîne de possibilités et de conséquences, sans imposer une histoire. Relier des compteurs et produire des choix d'activités ne suffit pas à construire un monde lisible.

Une variable nouvelle doit être un fait initial déclaré, une disposition reliée au catalogue, un état acquis depuis des expériences, une vue calculée depuis des objets réels, une connaissance reçue ou inférée, ou un paramètre versionné. Un nom évocateur ne dispense pas de sources ni d'effets.

### 18.2 Résultat réalisé, sans ratification générale

La version 0.3.0 relie emploi, horaires et présence aux rencontres ; les expériences et préférences aux relations dirigées ; les évaluations réciproques aux rendez-vous ; les contraintes matérielles et familiales au choix de rester, révéler ou dissimuler. Les connaissances propres aux personnages déterminent les possibilités d'enquête. La négociation produit un engagement dont la tenue est ensuite observable.

Le cas est exécuté et livré dans <mention url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">35a — Exemple de réponse : variables nommées et interactions</mention>, section 17. <b>135 tests logiciels et 20 contrôles de campagne passent.</b> Enlever les rencontres ou obtenir un refus coupe la chaîne ; financer une garde réduit effectivement la garde manquante. Les divergences sont mesurées sur les états, en excluant la seule différence du livre.

Le vol excessif avait des causes concrètes : bénéfice de survie sans manque utile, quantités et unités mal traitées, exception d'urgence trop large. Leur correction fait passer 198 décisions de vol à 91 dans les trois mondes de référence, sans imposer un quota. Le taux de criminalité demeure non calibré.

### 18.3 Limites qui empêchent une conclusion trop forte

La fixture favorise la chaîne décrite et les trois graines suivent les mêmes principales étapes sociales. La campagne démontre un cas positif et des contrefactuels, pas la variété d'une population. Les racines familiales, dispositions, moyens, postes et date de candidature sont choisis ; la macroéconomie ne les a pas générés.

La politique sociale remplace le choix libre d'activités du village tout en partageant le noyau. La couverture historique des 153 liaisons n'est pas automatiquement transférable à ce mode. Les coefficients sont des conventions de jeu, les connaissances des approximations bornées, et les ports collectifs ne sont pas des institutions complètes.

L'arité effective universelle, la commutation de granularité, les autres couches, les performances séculaires et la densité de décisions significatives restent ouverts. La prochaine question porte sur la généralité des générateurs d'occasions : les mêmes objets doivent pouvoir conduire à amitié, entraide, rivalité ou coopération, au-delà de l'exemple étudié.

## 19. Extension vers une ville procédurale de 166 habitants

<date start="2026-12-14" />

<b>Mandat de Quentin.</b> Sortir du cas social centré sur l'adultère : amitiés, loisirs et intimité conjugale, enfants, soins, métiers et horaires divers, commerce alimentaire et non alimentaire, propriété et location, banques, entretien, écoles et déplacements. Le sens des variables, interactions et affordances des objets est défini ; les choix des personnages et conséquences ne sont pas scénarisés. Aucune action du joueur ne doit être présupposée.

<b>État du code.</b> Le dépôt confirmé est [nimGen\_pyGen](https://github.com/ThomasValbret/nimGen_pyGen). L'extension expérimentale est isolée sur la [branche prototype/ville-procedurale-166](https://github.com/ThomasValbret/nimGen_pyGen/tree/prototype/ville-procedurale-166), sans fusion dans main. Elle génère 166 habitants à neuf, conserve le démonstrateur historique séparément et réutilise SocialWorld/GameWorld. Paramètres et valeurs sont des conventions de jeu explicites. Les 11 types d'objets initiaux déclarent propriétés et affordances, sans loi de décision par personnage.

<b>Vérifié localement : initialisation uniquement.</b> Trois graines de 166 habitants, 50/51/56 foyers, 78/79/85 bâtiments et 19 550 parcours ordonnés entre bâtiments contrôlés. Reproductibilité du tirage et cohérence initiale vérifiées. Les résultats et leur périmètre figurent dans [le document de développement](https://github.com/ThomasValbret/nimGen_pyGen/blob/prototype/ville-procedurale-166/docs/ville_procedurale_166.md) et le reçu JSON du dépôt.

<b>Non validé :</b> exécution intégrée de la ville, statistiques de vie sociale et économique, trajectories dynamiques, conservation sur 30 jours et incidence généralisée. Trois exécutions GitHub Actions ont échoué sans journal récupérable (49227271955, 49227620223, 49228264207) ; le clone du dépôt privé n'est pas accessible depuis l'environnement de calcul local. Le code est livré en branche de développement, pas comme version fonctionnelle certifiée. Prêts sur réserve finie, entretien et foncier simplifiés, affordances encore partielles, armes abstraites sans combat ni balistique. La prochaine validation doit exécuter les tests intégrés et observer les conséquences sans en imposer la présence.
