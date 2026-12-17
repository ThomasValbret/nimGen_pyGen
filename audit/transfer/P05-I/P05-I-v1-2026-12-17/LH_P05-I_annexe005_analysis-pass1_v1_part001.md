# Lost Humanity — P04 (§7) : agrégation, raffinement, initialisation et neutralité à l’observation

## Cadre probatoire, mandat et état réel des entrées

La présente passe est une **analyse de recherche uniquement**. Aucun artefact de livraison n’est produit, aucune expérience locale n’est rejouée, aucun registre n’est modifié et aucune décision n’est ratifiée ici. Le dossier importé a été lu directement depuis `LH_P04_inputs_2026-12-16.zip`. Le mandat exact de `programme_autonome.md` pour P04 est : **« P04 — Représentation multiscalaire, initialisation, neutralité (Q8/Q10/Q15) »**. Il impose de conserver les acquis déjà établis, de ne rouvrir que les lacunes et changements d’interface, et d’évaluer simultanément la validité comme **simulation causale** et comme **monde de jeu habitable**. Source documentaire primaire de cette passe : `LH_P04_inputs/programme_autonome.md`, § P04 ; cadrage de transfert : `LH_P04_inputs/LH_P04_research_input.md`.

Les entrées réellement disponibles établissent un socle suffisamment riche pour raisonner sur l’architecture, mais pas pour certifier la production. G2 v2 est épinglé sur `94fd654febe73f0c54c094fbd17e37aec80f8662` et contient **3 632 items candidats, 234 mécanismes/contrats candidats et 12 587 arêtes de dépendance** ; ces nombres décrivent le registre structurel, non un modèle final ni un quota de variables. Le raccord G1R/P03-R disponible est `G1R/handoff/P04.json`, SHA-256 local `ced10a…`, issu du commit `6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa`. Il qualifie les principes comme décidés mais laisse l’implémentation et la production ouvertes. Source : `input_manifest.json` et `G1R/handoff/P04.json`.

Le handoff P04 impose explicitement deux blocs **KEEP** : les routes de représentation et frontières de P04 avec profils restant au statut R ; et les ancres, résidus disjoints, sémantiques `project/lift/transfer`, événements pendants versionnés et hazard résiduel. Les adaptations imposées sont la conversion du temps historique `tick/phase` vers `tick/microstep/phase`, la conservation du profil RNG historique avec codec strict seulement pour les nouvelles branches, et l’ajout de l’état antérieur/intervalle de validité avec transfert exact de propriété. Les seuls RETEST exigés concernent les frontières temporelles, tout nouveau profil RNG, le round-trip snapshot avec événements/hazard et l’absence d’effet passif ; **R2 n’est à rejouer que si politique ou représentation change**. Les points OPEN restent l’archive brute P04 originale, les seuils R2 et les bindings par instance. Source primaire : `G1R/handoff/P04.json`.

Les preuves P04/P04x doivent être séparées selon leur niveau épistémique. Le rapport P04 antérieur rapporte notamment **15/15 invariants synthétiques**, une préassignation implicite donnant **0/1 000 UID modifiés** sous inversion d’ordre de lecture, un témoin de génération progressive par RNG global donnant **722/1 000 UID modifiés**, des écarts moyens d’attaque SIR jouet de **0,01115 à n=1 000** et **0,00239 à n=10 000** sur dix graines, et des stress démographiques 100/200 ans terminant avec comptes entiers non négatifs. Ces résultats sont **rapportés**, pas reproduits ici, et le SIR n’est pas une validation épidémiologique. Source : `reports/Représentation multiscalaire.md`.

P04x rapporte une reconstruction ultérieure : **119/119 contrôles**, 15 expériences, 14 sections déterministes rejouées avec 14 égalités. Mais `delivery_receipt.json` précise explicitement que c’est **une nouvelle reconstruction, pas un rejeu byte-for-byte de l’archive originale**, que R0/R1 y sont des fixtures, que **R2 et D3 restent ouverts**, que C5–C10 ne sont pas tous des implémentations dynamiques complètes, que le raccord G2 est structurel et non un binding d’instance, et qu’aucune donnée contemporaine officielle n’y a été ingérée. L’archive de reconstruction de SHA-256 rapporté `6690eb…` n’est pas présente dans le paquet ; le reçu seul n’est pas une preuve brute. Source : `P04x/delivery_receipt.json`.

La préparation déclare également absents les contrats G1R complets, le registre de décision complet, la matrice scheduler, l’overlay temporel, le diff P04, les routes P04 finales (`representation_routes.jsonl`, `boundary_routes.jsonl`, profils, reçu de routage), l’archive brute P04, l’archive brute P04x originale et le corpus complet E1–E12/Q1–Q14. Par conséquent, **aucun UID, port, seuil, autorité ou résultat absent ne sera reconstruit par supposition**. E1–E12 sont respectés via les invariants explicitement préservés dans le socle et les contrats présents ; leur texte complet ne peut pas être invoqué comme s’il avait été lu. Source : `missing_inputs.md`.

Cette limitation ne bloque pas le cœur scientifique de P04 : l’analyse des conditions d’agrégation, des raffinements, de la génération latente, de l’initialisation et de la neutralité observationnelle peut être menée indépendamment, tandis que les décisions de binding d’instance, les seuils et la certification R2/D3 restent ouvertes.

## Agrégation : la bonne question est la suffisance causale, pas la compacité

Le point central du mandat est que l’agrégation n’est pas valide parce qu’elle préserve une moyenne, une population totale ou quelques marges ; elle est valide dans un **domaine d’usage déclaré** si les distinctions supprimées ne changent pas les observables, transitions ou effets d’intervention qui comptent dans ce domaine. La théorie classique de la lumpability fournit le cas exact pour les chaînes de Markov : une partition lumpable permet de calculer exactement certaines quantités transitoires et stationnaires à partir de la chaîne agrégée ; Buchholz traite aussi la near-lumpability et les bornes d’erreur lorsque l’équivalence n’est plus exacte. citeturn525418search0 Pour les chaînes de Markov en temps continu, Ball et Yeo donnent des conditions nécessaires et suffisantes de strong lumpability, montrant que la marginalisation ne conserve pas automatiquement la dynamique markovienne. citeturn525418search1

Pour Lost Humanity, la lumpability markovienne est donc **un test spécialisé**, pas la définition générale de la validité multiscalaire. La simulation comporte des identités persistantes, engagements, calendriers, événements futurs, hazards, réseaux et états de connaissance ; elle n’est pas réductible en général à une chaîne homogène sur quelques totaux. La formulation plus générale doit être interventionnelle : deux représentations doivent donner des effets compatibles pour la classe d’interventions autorisées. Les transformations causales exactes de Rubenstein et al. formalisent précisément la cohérence micro–macro comme accord sur les effets des interventions ; elles montrent pourquoi la définition de l’intervention fait partie du contrat d’abstraction. citeturn525418search3

Une règle candidate robuste est donc :

\[
\mathcal R \text{ admissible pour }(\mathcal O,\mathcal I)
\quad\Longleftrightarrow\quad
d\!\left[
P_{\rm micro}(O\mid do(I)),
P_{\mathcal R}(O\mid do(I))
\right]\le \varepsilon_{O,I}
\]

pour les observables \(O\) et interventions \(I\) déclarés, avec \(\varepsilon=0\) pour les invariants durs et un budget préenregistré pour les approximations. Cette formulation évite deux erreurs symétriques : exiger une égalité complète d’états après une projection volontairement lossy, ou accepter une représentation uniquement parce qu’elle reproduit les statistiques descriptives de départ. Les travaux sur abstraction causale soutiennent précisément l’exigence d’accord interventionnel entre niveaux. citeturn525418search3

Le contre-exemple déjà acquis dans P04 doit être **KEEP**, non répété. Trois populations peuvent avoir exactement les mêmes marges sur deux attributs et pourtant produire des effets interventionnels différents si leur structure jointe diffère ; le rapport P04 obtient, dans son cas synthétique, 100, 50 et 0 événements évités selon les corrélations, alors qu’une reconstruction indépendante des marges produit une erreur de ±50 dans les cas extrêmes. Ce résultat suffit à réfuter **les cohortes marginales seules comme représentation générale**. Source : `reports/Représentation multiscalaire.md`. Il est également conforme à la littérature sur synthèse de populations : Beckman, Baggerly et McKay utilisent justement des microdonnées et l’IPF pour reconstruire des **distributions conjointes** compatibles avec des totaux de recensement, et valident leurs populations synthétiques sur des distributions conjointes. citeturn230346search0

### Comparaison des familles de représentation

La **microsimulation intégrale** C1 est la référence conceptuelle la plus simple : chaque individu, relation et engagement peut avoir une identité propre. Elle est forte pour les interactions non linéaires, réseaux, événements rares, historiques et interventions ciblées ; son coût et sa mémoire croissent toutefois avec le nombre d’entités. L’intérêt de P04 n’est donc pas de la réfuter, mais d’identifier où elle est réellement nécessaire.

Les **cohortes marginales** C2 sont insuffisantes en général, pour la raison déjà démontrée. Elles restent admissibles pour des mécanismes dont les taux dépendent réellement des seules marges retenues et dont cette suffisance est testée. Les **cohortes conjointes/stratifiées** C3 sont beaucoup plus prometteuses : elles conservent explicitement les dimensions dont dépendent transitions et interventions, mais sont exposées à l’explosion combinatoire. Elles doivent donc être construites **par mécanisme et par dépendances**, pas comme produit cartésien universel.

La **fermeture de moments** C4 est utile pour des processus à grands effectifs lorsque quelques moments capturent la dynamique, mais ne doit jamais devenir une règle générale. Schnoerr, Sanguinetti et Grima montrent qu’en dehors de domaines de validité, des fermetures peuvent prédire des oscillations qualitativement fausses, des variances négatives ou des états stationnaires artificiels ; ils recommandent de comparer systématiquement plusieurs ordres de fermeture. citeturn525418search2 Pour P04, cela conduit à traiter toute closure comme **R/A locale avec domaine déclaré**, jamais comme une équivalence structurelle globale.

Les **agents dormants** C5 conservent une identité individuelle tout en omettant une grande partie du calcul lorsqu’un individu n’est pas causalement actif. Ils sont attractifs pour le jeu, parce qu’un personnage peut exister sans être entièrement simulé à chaque tick ; leur difficulté est de définir ce qui doit continuer d’évoluer pendant la dormance — vieillissement, engagements, exposition, dettes, filiation, événements pendants, hazard — et ce qui peut être différé sans biais.

La **préassignation latente implicite** C6 conserve un monde latent déterministe par identité/contraintes, tandis que la **réalisation progressive conditionnelle** C7 matérialise les détails à la demande. Le test P04 n’invalide pas C7 : il invalide seulement une implémentation où les tirages utilisent un flux RNG global dépendant de l’ordre de visite. Les générateurs aléatoires à compteur montrent qu’un nombre pseudo-aléatoire peut être adressé par une clé et un compteur indépendamment d’un état séquentiel global ; cette propriété est précisément adaptée à un adressage par UID, variable, époque et contexte. citeturn230346search1

Les options C8 **résolution par mécanisme** et C9 **hybride multiniveau** restent les candidats centraux. Elles permettent qu’un même monde soit micro pour une succession contestée, une dette, une relation, une épidémie locale ou un personnage incarné, mais agrégé pour une population éloignée lorsque les statistiques nécessaires sont suffisantes. Les méthodes multifidélité offrent une analogie importante : des modèles moins chers peuvent contribuer efficacement à l’estimation quand leur relation au modèle de haute fidélité est quantifiée ; elles ne justifient pas, à elles seules, de transférer l’autorité sémantique à l’approximation. citeturn230346search2

Enfin, les **super-individus/particules pondérées** C10 constituent une solution intermédiaire réelle : Scheffer et al. associent à chaque individu simulé un poids représentant plusieurs individus réels, ce qui permet de passer progressivement d’une représentation individuelle à une représentation de cohorte. citeturn230346search3 Pour Lost Humanity, cette technique est compatible avec les populations non nommées, mais **pas avec la fusion naïve des personnes ancrées** : un personnage référencé, un débiteur, un héritier ou le porteur d’un savoir particulier doit rester récupérable comme identité singulière si une intervention peut le cibler.

La conclusion contradictoire est donc plus précise que « l’hybride gagne » : **aucune représentation unique n’est justifiée globalement**. Le principe le mieux étayé est de choisir la résolution **par mécanisme, autorité, intervention possible et invariant**, avec une représentation individuelle minimale pour les objets irréductiblement identitaires et des résidus agrégés disjoints pour le reste.

## Raffinement, transferts conservatifs et mondes latents

Le raffinement n’est pas une création libre de réalité. Il doit réaliser un état plus détaillé **conditionnellement à ce qui est déjà engagé**. Si un agrégat possède un effectif, une structure d’âge, des stocks, des dettes, des expositions et des événements pendants, le lift doit produire un micro-état compatible avec toutes ces contraintes sans modifier rétroactivement le passé. Cette exigence découle à la fois du mandat P04 et du KEEP G1R : ancres, résidus disjoints, `project/lift/transfer`, événements pendants et hazard versionné doivent être conservés.

Une interface candidate minimale est :

\[
z=P_m(x),\qquad
x'=L_m(z,C,K),\qquad
(z',a')=T_{m\to n}(z,a,C)
\]

où \(P_m\) est la projection pour le mécanisme \(m\), \(L_m\) le raffinement sous contraintes engagées \(C\) et clé déterministe \(K\), et \(T\) le transfert atomique d’autorité entre résolutions. Un lift n’a pas à reconstruire l’ancien micro-état exact si celui-ci n’a jamais existé, mais il doit respecter les **faits engagés, sommes conservées, identités ancrées, références, événements et distributions conditionnelles contractuelles**. Cette distinction est cruciale pour ne pas confondre réversibilité physique et cohérence sémantique.

La conservation doit être **typée**, pas seulement numérique. Une somme d’argent, une masse, une population ou un stock énergétique peuvent exiger une conservation arithmétique ; une dette exige aussi créancier, débiteur, échéance et droits ; un savoir-faire n’est pas conservé par simple somme, car il peut être copié sans être détruit chez la source ; une croyance peut changer sans modifier le fait correspondant. Les items G2 présents reflètent cette variété : `p02:46286c80ded5d04c` (`individu.dettes_contractees`), `p02:6f54603ec0bad4e5` (`foyer_equipage.dettes_collectives`), `p02:b67d5379947ca4dd` (`polity_colonie.contrats_de_dette`), le mécanisme dette `p02:d4359c7a55df0a6a`, le mécanisme succession `p02:d42b8c7a55d69ab5`, `p02:45842fe921dd450c` (`espece.detenteurs_de_savoir_faire`), et les stocks de savoir `p02:b553668bed7cf470`, `p02:f23457082d462eaa`, `p02:e92b9608280d2489`. Source : `candidate_items.jsonl` et `mechanism_contracts_candidates.jsonl`.

L’âge et la population illustrent la même distinction. `p02:9645707be1f5c415` (`individu.date_naissance_historique`) est une ancre historique protégée ; `p02:78b6d55cd2279ccc` (`âge`) est un item candidat dépendant du temps ; `p02:2813716d3286b4c7` (`population_mondiale`) et `p02:c09cbede74187709` (`stock_population_structure_age`) peuvent servir de représentations agrégées. Un changement de résolution ne doit donc pas fabriquer une date de naissance incompatible seulement pour reproduire une tranche d’âge : l’ancre historique prime pour les personnes déjà individualisées. Source : G2 v2 importé.

Le même raisonnement vaut pour les réseaux. `p02:c1453940760f2716` (`commun.graphe_de_contact`) et `p02:58eaaadb58070c8e` (`individu.exposition_infectieuse_cumulee[agent]`) montrent qu’une représentation uniquement par prévalence ou nombre infecté perd potentiellement l’information de voisinage qui gouverne la propagation ou l’effet d’une intervention ciblée. La règle n’est pas « toujours conserver le graphe entier », mais « conserver ou approximer les statistiques de réseau dont le mécanisme dépend, et déclencher un raffinement lorsqu’une action exige une structure plus fine ».

### Préassignation implicite contre génération progressive

Deux modèles restent scientifiquement admissibles.

Dans le modèle **latent préassigné**, une variable encore invisible possède déjà une valeur fonctionnelle :

\[
X_{i,v,e}=F(K,\mathrm{UID}_i,v,e,\mathrm{digest}(C)).
\]

Cette forme évite qu’une consultation antérieure d’un autre individu consomme « son » hasard. Les RNG à compteur rendent techniquement plausible une génération déterministe adressée indépendamment de l’ordre d’exécution. citeturn230346search1 Elle convient particulièrement aux attributs qui doivent paraître comme ayant toujours existé lorsque le joueur les découvre.

Dans la **génération progressive conditionnelle**, la valeur n’est pas nécessairement fixée avant d’être nécessaire, mais elle doit être tirée selon la loi conditionnelle compatible avec les informations déjà engagées. Cette option économise mémoire et calcul et peut convenir à des détails véritablement non engagés. Elle devient incorrecte si la requête passive elle-même modifie la distribution future, si l’ordre de visite sélectionne les tirages, ou si deux vues d’un même monde matérialisent des vérités incompatibles.

La décision discriminante n’est donc **pas C6 contre C7**, mais **adressage sémantique et conditionnement canonique contre consommation séquentielle dépendante du parcours**. Le résultat P04 de 722/1 000 constitue déjà une contre-preuve suffisante contre cette dernière stratégie et ne doit pas être rejoué sans modification d’interface.

### Hazard, échéances et événements pendants

G1R impose explicitement de préserver le hazard résiduel et les événements pendants. Une promotion ou démotion de résolution ne doit donc ni « recommencer la loterie » d’un événement déjà en cours, ni décaler silencieusement une échéance. Le scheduler candidat G2 `p02:7742bd8a81a4b49d` et les ports historiques associés aux échéances rendent ce point structurellement explicite. Pour une transition stochastique en cours, le transfert doit emporter au minimum l’information nécessaire à poursuivre le même processus conditionnel — par exemple hazard cumulé, seuil/résidu ou représentation équivalente selon le contrat ratifié — plutôt que rerandomiser à partir du nouvel état. Source : handoff G1R et G2 v2.

## Initialisation contemporaine : reconstruire un monde compatible, pas inventer des biographies

Le mandat exige une initialisation **datée**, ascendante, descendante ou mixte, à partir de données contemporaines. La difficulté scientifique n’est pas seulement de reproduire des totaux : il faut articuler des sources de niveaux, années, définitions et couvertures différentes, puis produire une population synthétique sans transformer des statistiques agrégées en affirmations sur des personnes réelles.

L’approche **bottom-up** part d’unités ou de microdonnées synthétiques/échantillonnées puis ajuste l’ensemble. Son avantage est de préserver naturellement des structures conjointes présentes dans les données sources ; son risque est la mauvaise représentativité locale, les poids extrêmes et les lacunes sur les combinaisons rares. L’approche **top-down** part des contraintes agrégées et génère des individus compatibles ; elle peut satisfaire exactement des marges mais inventer de mauvaises dépendances internes. Le résultat P04x X13 illustre déjà ce problème dans un cas synthétique : la stratégie top-down y satisfait les marges mais perd fortement la corrélation, tandis qu’une approche mixte utilisant une information jointe oracle est parfaite dans ce jouet. Ce résultat est probant contre « marges exactes ⇒ population correcte », mais **ne prouve pas** qu’une méthode mixte spécifique gagne sur données réelles, car elle utilisait la structure jointe vraie. Source : `reports/P04x Recherche contradictoire.md`.

La littérature historique de synthèse de populations va dans le même sens : Beckman et al. combinent tables agrégées, microdonnées et IPF pour estimer des distributions conjointes, puis échantillonnent des ménages compatibles. citeturn230346search0 La stratégie proposée pour Lost Humanity est donc **mixte par défaut comme hypothèse de recherche** : contraintes officielles pour les marges et stocks, données micro ou modèles conjoints pour les dépendances, optimisation/échantillonnage contraint pour l’entier et les zéros structurels, puis validation séparée des marges, corrélations, queues, réseaux et effets d’intervention.

Une fonction candidate d’initialisation est :

\[
x_0=\operatorname{Init}
(D_{\rm agg},D_{\rm micro},C_{\rm structural},t_0,\mathcal L)
\]

avec \(t_0\) explicite, \(\mathcal L\) décrivant provenance/licence/champ, et une sortie accompagnée d’écarts par contrainte plutôt que d’un simple « réussi ». Les contraintes incompatibles doivent produire **infeasible/partial**, pas être résolues silencieusement par altération.

### Sources contemporaines et transportabilité

Les Nations unies fournissent dans World Population Prospects 2024 des estimations démographiques officielles pour 237 pays ou zones, fondées notamment sur 1 910 recensements et 3 189 enquêtes représentatives, avec des séries par âge et projections jusqu’en 2100. citeturn176466search0 Ces données conviennent comme contrainte démographique macro et comme scénario de comparaison ; elles ne fournissent pas, à elles seules, une population individuelle contemporaine complète ni les relations sociales, contrats, patrimoines ou réseaux nécessaires à Lost Humanity.

Pour la France métropolitaine, l’Insee a publié le 15 octobre 2026 les données carroyées du recensement 2023 à 1 km, avec près de 400 000 carreaux et 15 variables, dont âge, sexe, lieu de naissance et mobilité résidentielle. citeturn176466search1 La documentation précise que certaines cellules sensibles sont imputées pour la confidentialité ; l’imputation est signalée dans les données. citeturn176466search2 Eurostat diffuse de son côté la grille du recensement européen 2021 à 1 km², avec variables harmonisées d’âge, sexe, emploi et origine/résidence. citeturn176466search3 Ces sources constituent de bons **ancrages agrégés**, pas une permission de reconstruire des personnes réelles.

La provenance juridique doit faire partie du contrat d’initialisation. L’Insee place, sauf indication contraire, ses informations publiques sous Licence Ouverte 2.0 et demande notamment attribution, date de mise à jour lorsqu’elle est connue, et respect du sens des données. citeturn248388search0 Eurostat autorise en principe la réutilisation de ses données statistiques avec attribution, tout en signalant des exceptions et droits tiers à contrôler au niveau du jeu concerné. citeturn248388search6 La Banque mondiale utilise CC BY 4.0 par défaut pour ses propres jeux de données ouverts, mais ses microdonnées ont souvent des licences de recherche plus restrictives et interdisent notamment la ré-identification. citeturn176466search5turn176466search6

Il faut donc maintenir une distinction stricte entre **donnée agrégée réelle**, **microdonnée autorisée**, **personne synthétique** et **avatar fictionnel de jeu**. Une moyenne de revenu, un taux de maladie ou une distribution de croyances ne donne jamais licence pour attribuer à une personne réelle une biographie, une psychologie ou un état privé non observé. Cette règle est à la fois méthodologique et indispensable pour que la simulation puisse servir de monde de jeu sans transformer une population réelle en biographies inventées.

La **transportabilité** doit aussi être explicite. Un paramètre estimé dans un pays, une année ou une population n’est pas automatiquement valide ailleurs. La théorie de Bareinboim et Pearl formalise précisément le problème : transporter un effet causal exige de déclarer les mécanismes supposés invariants et ceux qui changent entre population source et cible ; certains transports sont identifiables, d’autres non. citeturn724496search0 Pour P04, cela implique qu’une fonction provenant d’une étude historique ou étrangère doit porter au minimum son domaine source, son domaine cible, les covariables de recalibration et son statut de transport — plutôt que devenir une « loi universelle » du moteur.

Le prolongement à 100–200 ans doit enfin distinguer **initialisation**, **projection** et **exécution endogène**. Les projections démographiques officielles de l’ONU jusqu’en 2100 fournissent des scénarios externes et des distributions plausibles, mais elles ne doivent pas être injectées comme futur imposé si Lost Humanity prétend faire évoluer causalement son monde sous les décisions prises dans la simulation. citeturn176466search0 Elles servent mieux comme référence de calibration, scénario contrefactuel ou enveloppe de plausibilité.

## Neutralité à l’observation et distinction lecture–intervention

Q15 exige une séparation nette entre **connaître le monde** et **agir sur le monde**. Une observation passive doit être une opération pure relativement à l’état causal :

\[
Q_o(s,v)\to y
\]

avec, idéalement,

\[
s'=s
\]

pour l’état causal, le scheduler, le RNG causal et les engagements. La fonction peut mettre à jour un cache purement dérivé si ce cache n’influence jamais les transitions futures ; sinon le cache fait partie de l’état causal et doit être soumis aux mêmes règles de déterminisme.

À l’inverse, une observation active — enquête, diagnostic, surveillance, espionnage, mesure invasive, publication d’un rapport, inspection, interrogatoire — peut changer ressources, croyances, comportements, exposition ou calendrier. Elle doit alors être modélisée comme une vraie transition :

\[
A_o(s,u,K)\to(s',e,\mathrm{obs})
\]

avec coût, acteur, accès, délai, événement et éventuelles conséquences. L’abstraction causale rend cette différence fondamentale : un `do(X=x)` n’est pas une simple lecture de \(X\), et la cohérence entre niveaux doit être jugée sur des interventions bien spécifiées. citeturn525418search3

G2 fournit déjà des points d’ancrage exacts pour cette séparation. `p02:82ebeee0068e4859` (`commun.observations_disponibles[agent]`) et `p02:90ec362101dcb42f` (`individu.observations_disponibles`) sont des candidats de vue/accès ; `p02:af7f0ad9872919ae` (`commun.croyances[agent,proposition]`) porte un état cognitif ; le mécanisme M10 `p02:d435977a55df01eb` est « Observer, diagnostiquer et réviser une croyance ». Les interfaces spécialisées historiques relient aussi surveillance et observabilité à M10/M31. Source : G2 v2 `candidate_items.jsonl` et `mechanism_contracts_candidates.jsonl`.

La règle proposée est donc : **une vue passive peut révéler un fait déjà déterminé ou une distribution autorisée, mais ne doit pas décider quel futur aura lieu**. Cette règle interdit le classique « monde quantique de jeu » où entrer dans une ville fait tirer sa population d’une manière qui aurait été différente si le joueur avait visité une autre ville auparavant. Elle n’interdit pas la génération paresseuse ; elle exige que la matérialisation soit une représentation d’un monde conditionnellement cohérent, non une intervention cachée.

Les tests discriminants doivent inclure au minimum : permutation des requêtes passives, nombre de requêtes, ordre de visite de régions, vues simultanées de plusieurs jeux/clients, sauvegarde/reprise avant et après une lecture, raffinement avant/après une lecture, et lecture d’un objet qui sera ensuite ciblé par une action. À contexte causal identique, ces permutations doivent laisser invariants les événements futurs, les RNG causaux, les échéances, les hazards et les faits engagés, sauf lorsqu’une opération est explicitement classée comme intervention.

Cette séparation est également importante pour le **jeu**. Le joueur peut être limité par information locale, brouillage, secret ou coût d’enquête sans que le moteur doive ignorer la vérité causale ; l’état « le monde est ainsi », l’état « cet agent croit que le monde est ainsi » et l’état « cette information est accessible à cet agent » doivent rester distincts. Cela permet simultanément fog of war, mensonge, erreur de diagnostic, espionnage et audit déterministe, sans faire de l’interface utilisateur une source d’événements physiques.

## Fonctions candidates, raccord G2/G1R et critères de choix

Le registre G2 ne doit pas être interprété comme des ports déjà ratifiés. `M40_port_spec.json` contient **40 contrats de ports candidats**, de statut `R_PORT_CONTRACT_CANDIDATE`; il précise qu’une écriture proposée à travers un mécanisme est une proposition vers le propriétaire autoritaire, non une mutation directe, et que les ports peuvent être optionnels selon l’instance ou le scope. Source : `G2_snapshot/audit/P02/v2/M40_port_spec.json`. Le binding concret demeure donc OPEN.

La fonction de sélection de résolution doit respecter cette autorité :

\[
r^*=\arg\min_{r\in\mathcal R} C_r
\]

sous contraintes :

\[
I_{\rm dur}(r)=0,\qquad
E_{O,I}(r)\le B_{O,I},\qquad
L_r\le L_{\max},
\]

où \(I_{\rm dur}\) compte les violations d’invariants durs, \(E\) l’erreur pour les observables/interventions contractuels, \(B\) le budget d’erreur, \(C\) le coût calcul/mémoire et \(L\) la latence de simulation ou de jeu. **Le budget doit être déclaré avant le test qui décide l’admission**, faute de quoi un seuil choisi après observation transforme le test en justification post hoc.

Les critères préalables proposés sont les suivants.

| Dimension | Condition de promotion vers une représentation plus compacte | Motif de refus / déclencheur de raffinement |
|---|---|---|
| Identité | aucune intervention ne cible une identité supprimée, ou ancre séparée | UID nommé/référencé, joueur, héritier, créancier, porteur de savoir |
| Conservations | projection/transfer exacts sur bilans typés | écart de population, matière, stock, comptabilité, droits |
| Temps | échéances et ordres de phase préservés | changement de date, microstep ou ordre causal |
| Stochastique | loi conditionnelle et hazard résiduel préservés | redraw, consommation RNG liée au parcours |
| Intervention | erreur sous budget pour la classe d’actions | effet causal dépendant d’une corrélation perdue |
| Réseau | statistique de réseau démontrée suffisante | ciblage local, contagion, coalition, chemin |
| Événement rare | risque/tail explicitement conservé | agrégation qui efface une transition rare décisive |
| Jeu | coût/latence compatibles et raffinement stable | pop-in causal, changement de personnage après consultation |

Cette table donne une raison de conserver l’architecture par mécanisme plutôt qu’une granularité globale : les seuils admissibles diffèrent entre une démographie distante, un stock énergétique, une dette, un réseau d’infection, une succession et une interaction de joueur.

### Réseaux, événements rares et multifidélité

Les événements rares exigent un traitement particulier : une approximation peut être excellente sur la moyenne et catastrophique sur les queues. Les méthodes de weighted ensemble ont précisément été conçues pour échantillonner efficacement des événements rares en représentant et scindant des paquets probabilistes ; des travaux ultérieurs établissent l’exactitude statistique de cette famille pour une large classe de processus stochastiques. citeturn467930search0turn467930search3 Pour Lost Humanity, cela recommande ces méthodes comme **outils de validation/estimation de risque**, pas comme remplacement automatique de l’état canonique du monde.

De même, la multifidélité est utile pour comparer ou accélérer des évaluations, mais une approximation corrélée avec le modèle de référence n’obtient pas automatiquement le droit de devenir autorité causale. Les méthodes multifidélité exploitent explicitement différences de coût et de fidélité entre modèles ; leur efficacité dépend précisément de la relation quantitative entre niveaux. citeturn230346search2 Le moteur doit donc séparer **fidelity for estimation** et **authority for state**.

### UIDs pertinents effectivement retrouvés

Sans prétendre à l’exhaustivité du routage P04 absent, le paquet permet de relier l’analyse à plusieurs candidats G2 exacts : `p02:2813716d3286b4c7` population mondiale ; `p02:e2ac73cc1a8e96a4` population par habitat/cohorte ; `p02:c09cbede74187709` stock de structure d’âge ; `p02:c1453940760f2716` graphe de contact ; `p02:58eaaadb58070c8e` exposition infectieuse cumulée ; `p02:d51686138d7fae0e` position individuelle protégée ; `p02:9645707be1f5c415` date de naissance historique ; `p02:40dea0adb9bb4887` engagements calendaires ; `p02:123aac4728377ecb` procédure de succession ; `p02:7cf1cf86ad0de31f` héritage des engagements ; et les items d’observation/croyance cités plus haut. Source : G2 v2 importé.

Ces identifiants ne doivent **pas** être transformés en autorité ou port d’instance par inférence. Le statut des ports M40 reste candidat, le handoff P04 demande explicitement les bindings d’instance et autorités concrètes comme OPEN, et les routes P04 complètes ne sont pas dans le paquet. C’est un blocage local pour la compilation d’un `representation_profiles.json` final, pas pour la conclusion scientifique.

## Programme expérimental discriminant sans répétition des preuves acquises

Le mandat demande de ne pas rejouer ce qui est déjà probant. Les 15 invariants P04, le contre-exemple de marges conjointes, la contre-preuve du RNG global dépendant de l’ordre, les stress démographiques jouets et la reconstruction P04x R0/R1 doivent donc être **KEEP** tant que leur contrat pertinent n’a pas changé. L’effort futur doit viser les inconnues R2/D3, les bindings d’instance et les mécanismes dont les interfaces ont changé.

Un premier bloc doit tester la **suffisance interventionnelle par famille de mécanismes**. Pour chaque représentation candidate, construire des paires de micro-états ayant la même projection mais différant sur une variable supprimée ; appliquer ensuite une batterie d’interventions admissibles. Si une intervention produit une différence causale non couverte par le budget, la projection est insuffisante. Cette approche est une traduction opérationnelle de la cohérence d’intervention entre niveaux. citeturn525418search3 Le résultat doit être « domaine admissible », pas « représentation correcte en général ».

Le deuxième bloc doit tester **exact/near lumpability** uniquement lorsque le sous-modèle est effectivement markovien avec une partition bien définie. Pour les cas exacts, vérifier l’égalité des taux de transition sortants vers chaque bloc agrégé ; pour les cas approchés, mesurer des bornes d’erreur sur les observables plutôt que d’appeler l’agrégation « exacte ». La littérature de lumpability autorise précisément cette distinction entre agrégation exacte et near-lumpability. citeturn525418search0turn525418search1

Le troisième bloc concerne les **moments et distributions conjointes**. Comparer C2/C3/C4 sur des mécanismes où interaction, variance, corrélation ou queue influencent le résultat : contagion, pénurie, mortalité conditionnelle, mobilité, dette/défaut. Une closure n’est admise que si plusieurs ordres et une référence micro concordent dans le domaine déclaré ; des sorties non physiques ou une divergence entre ordres doivent forcer le raffinement. Cette précaution est directement motivée par les domaines de validité limités des fermetures de moments. citeturn525418search2

Le quatrième bloc doit cibler **rareté et réseau**. Construire des situations où la moyenne est identique mais où diffèrent le clustering, la distribution des degrés, la présence d’un pont ou l’existence d’un individu critique ; tester épidémie, diffusion d’information, coalition et rupture logistique. Pour les événements rares, comparer la brute force à un estimateur spécialisé de type splitting/weighted ensemble, non pour changer le monde simulé mais pour vérifier que la représentation compacte ne supprime pas les queues décisives. Les méthodes de splitting consacrent davantage d’effort aux trajectoires proches d’un événement rare et permettent d’estimer des probabilités qui seraient mal résolues par Monte-Carlo naïf. citeturn467930search4turn467930search5

Le cinquième bloc doit porter sur **raffinement/déraffinement et continuité causale** : micro→agrégé→micro autour d’une échéance ; même séquence autour d’un hazard partiellement consommé ; succession avec deux prétendants ; dette avant/après restructuration ; savoir copié puis détenteur décédé ; population divisée/fusionnée ; personnage nommé extrait d’un résidu ; sauvegarde entre les étapes. Les invariants durs sont l’absence de double propriété, la persistance des engagements, le maintien des échéances/hazards, le caractère disjoint du résidu et la conservation des faits engagés. Ce bloc correspond exactement aux RETEST du handoff G1R et ne doit être lancé que sur les interfaces modifiées.

Le sixième bloc est **neutralité passive multi-vue** : mêmes graines et état de départ, mais permutations de requêtes, visites, caméras, joueurs et niveaux de zoom. Les hashes de l’état causal, du scheduler, des événements pendants et des clés RNG doivent rester équivalents après normalisation des caches purement dérivés. Toute divergence doit être classée soit bug de neutralité, soit opération mal classée qui doit devenir une intervention explicite. Le test P04 du RNG global n’a besoin d’être repris que pour une nouvelle implémentation.

Le septième bloc doit évaluer **initialisation réelle**. Contrairement à P04x, il devra réellement ingérer un petit périmètre légalement exploitable — par exemple une zone française avec recensement carroyé Insee, données Eurostat harmonisées et démographie ONU — puis préenregistrer les métriques : écarts de marges, distributions conjointes observables, zéros structurels, corrélations, queues, conservation spatiale, stabilité sous seed et cohérence d’interventions de contrôle. Les sources officielles actuelles fournissent effectivement les contraintes démographiques/spatiales nécessaires à une première campagne datée. citeturn176466search0turn176466search1turn176466search3

Pour la **transportabilité**, une expérience séparée doit délibérément déplacer une fonction entre deux sous-populations dont certains mécanismes diffèrent, puis comparer : transport direct, recalibration, modèle hiérarchique et refus de transport. La question n’est pas de trouver une méthode universelle, mais d’identifier quelles hypothèses d’invariance sont nécessaires. Les méthodes formelles de transportabilité montrent précisément que certaines différences autorisent une formule de transport et d’autres rendent l’effet non identifiable à partir des informations disponibles. citeturn724496search0

R0/R1/R2 et D1/D2/D3 doivent rester **orthogonaux**. Une fixture déterministe R0/R1 ne vaut pas validation empirique D3 ; une preuve documentaire D1 ne dit rien de la fidélité en exécution ; une campagne R2 sur une représentation ne ratifie pas automatiquement tous les bindings d’instance. Cette séparation est déjà requise par G1R et réaffirmée explicitement dans `P04x/delivery_receipt.json`.

## Conclusions et décisions proposées

La décision structurante proposée est **D-proposée, non ratifiée** : **la résolution doit être contractuelle, par mécanisme et par classe d’intervention ; aucune granularité globale unique n’est justifiée**. Les identités ancrées, faits engagés, contrats, références, événements pendants, hazards et dépendances causales nécessaires doivent rester explicitement préservables ; l’agrégation est permise uniquement lorsque la projection est suffisante pour les observables/interventions déclarés ou lorsqu’une erreur bornée et budgétée est acceptée. La lumpability exacte est le meilleur cas formel pour certains sous-modèles, mais ne doit pas être sur-généralisée. citeturn525418search0turn525418search1turn525418search3 **Réfutation :** un mécanisme réellement universellement représentable à une seule échelle avec les mêmes garanties sur toutes les interventions pertinentes rendrait inutile cette règle ; aucune pièce présente ne l’établit.

**D-proposée, non ratifiée : une observation passive est sémantiquement pure.** Elle ne doit ni avancer le scheduler, ni consommer le hasard causal, ni créer un fait, ni choisir un futur, ni changer le hazard. Une observation ayant un effet réel devient une intervention explicite avec acteur, délai, coût et conséquences. Cette séparation est cohérente avec la distinction causale entre observation et intervention. citeturn525418search3 **Réfutation :** uniquement si le contrat du jeu définit explicitement toute observation comme acte physique ; dans ce cas, elle n’est plus « passive ».

**D-proposée, non ratifiée : un raffinement ne peut pas rerandomiser ce qui est déjà engagé.** La matérialisation doit être conditionnelle aux ancres, stocks, relations, événements et hazards existants. Les tirages non engagés peuvent être différés, mais leur réalisation ne doit pas dépendre de l’ordre arbitraire des lectures. Les RNG à compteur offrent une technique adaptée à cet adressage sémantique. citeturn230346search1 **Réfutation :** une nouvelle implémentation progressive peut parfaitement être admissible si elle démontre cette invariance ; le résultat 722/1 000 ne réfute donc pas C7 en soi.

**D-proposée, non ratifiée : les cohortes marginales seules sont insuffisantes comme représentation générale.** Le contre-exemple P04 déjà acquis établit qu’elles peuvent préserver toutes les marges utilisées et pourtant changer fortement l’effet d’une intervention ; la synthèse de populations moderne cherche justement à conserver des distributions conjointes compatibles avec les marges. citeturn230346search0 **Réfutation :** un mécanisme particulier peut néanmoins être prouvé indépendant des corrélations supprimées, auquel cas une cohorte marginale reste licite dans ce domaine.

**R : architecture C8/C9, hybride par mécanisme avec ancres individuelles et résidus agrégés disjoints.** C3, C5, C6/C7 et C10 sont des briques, non des concurrents exclusifs. Les super-individus sont une technique légitime pour réduire le coût d’une population simulée, mais ne dispensent pas de conserver séparément les entités identitaires lorsque leurs différences sont causalement pertinentes. citeturn230346search3 La multifidélité peut soutenir estimation et validation, mais ne confère pas automatiquement l’autorité d’état à un modèle approximatif. citeturn230346search2 **Passage vers D :** démontrer une politique de sélection et transfert sur familles de mécanismes avec invariants durs, budgets préenregistrés et campagnes R2.

**R : initialisation mixte.** Contraintes officielles pour les totaux et structures observées, structures conjointes provenant de données adaptées ou modèles explicitement transportés, puis synthèse conditionnelle sous zéros structurels et intégralité. Les sources ONU, Insee et Eurostat permettent actuellement de bâtir un cas d’étude contemporain daté ; leurs champs et licences doivent être conservés comme métadonnées de provenance. citeturn176466search0turn176466search1turn176466search3turn248388search0turn248388search6 **Passage vers D :** une campagne réelle doit établir la qualité des marges, jointes, queues et interventions, pas seulement la convergence de l’algorithme.

**R : latent préassigné et génération progressive conditionnelle restent tous deux admissibles.** C6 possède un avantage simple de stabilité ; C7 peut être plus parcimonieux. Le choix doit être fait par type de variable : identité et attributs censés « avoir toujours été vrais » favorisent souvent une préassignation stable ; détails réellement non engagés peuvent être réalisés progressivement. **Passage vers D :** invariance complète sous ordre de consultation, multi-vue, sauvegarde/reprise et raffinements croisés.

**A : moment closure uniquement par domaine de validité.** Elle peut réduire fortement le coût mais doit être comparée à plusieurs ordres et à une référence, car elle peut devenir qualitativement fausse hors domaine. citeturn525418search2 Aucun mécanisme P04 ne doit recevoir un profil de closure générique sans ce test.

**A : weighted/super-individual et rare-event methods comme instruments spécialisés.** Les particules pondérées peuvent réduire la population représentée ; les méthodes de weighted ensemble/splitting peuvent rendre mesurables des queues rares. citeturn230346search3turn467930search0turn467930search4 Elles ne doivent toutefois pas être confondues avec une licence à modifier les probabilités du monde canonique : leur pondération doit rester une technique de représentation/estimation explicitement contractée.

**A / OPEN : seuils R2, budgets d’erreur, hystérésis de promotion/démotion, bindings par instance et autorités concrètes.** Les fichiers disponibles ne permettent pas de les fixer sans invention. Le handoff G1R les marque explicitement ouverts. Les ports M40 sont candidats, pas ratifiés. Toute valeur numérique aujourd’hui serait arbitraire.

**A / OPEN : validation empirique D3 et jouabilité réelle.** Ni les fixtures P04, ni la reconstruction P04x, ni les benchmarks de transformation Python ne constituent une validation empirique du monde réel ou une preuve de jouabilité. Le reçu P04x le dit explicitement. La prochaine preuve utile n’est donc pas une autre démonstration de fixtures R0/R1, mais une campagne **R2 sur les représentations modifiées**, puis une initialisation contemporaine limitée avec validation externe et, séparément, une campagne de performance/jouabilité.

**KEEP final :** routes et profils P04 déjà valides, ancres, résidus disjoints, project/lift/transfer, événements pendants et hazard, RNG historique, échéances, ordre temporel, résultats probants P04/P04x dans leur périmètre. **ADAPTER :** temps canonique, intervalle de validité/état antérieur, codec RNG uniquement sur nouvelle branche. **RETEST :** uniquement frontières modifiées, nouveaux RNG, snapshot/hazard/passivité, et R2 lorsque la politique de représentation change. **OPEN :** archive brute P04, preuves brutes P04x complètes, seuils, budgets, bindings d’instance, autorités concrètes, initialisation contemporaine réelle, transportabilité empirique et validation D3. Cette séparation est directement celle du handoff G1R et des limites documentaires du paquet importé ; aucune ratification supplémentaire n’est créée dans cette passe.