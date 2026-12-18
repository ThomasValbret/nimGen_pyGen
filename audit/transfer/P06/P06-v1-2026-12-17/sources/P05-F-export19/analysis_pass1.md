# Lost Humanity — P05-F — Économie, production et propriété — Analyse passe 1 — v1 — 2026-12-18

## État documentaire, statut de recherche et périmètre probatoire

**Statut de l’entrée : `INPUTS_PARTIAL — NOT_READY_FOR_RESEARCH`.** Le critère demandé pour `READY_FOR_RESEARCH` n’est pas satisfait : dans la session de recherche présente, les quatre payloads principaux `LH_P05-F_research_input_v1.md`, `LH_P05-F_input_manifest_v1.json`, `LH_P05-F_input_lock_v1.json` et `LH_P05-F_missing_inputs_v1.md` ne sont pas directement ouverts ni présents parmi les fichiers effectivement accessibles. L’index HTML et le script de récupération existent, mais ils ne constituent pas leurs payloads et n’ont pas été utilisés comme substituts. Le programme lui-même rappelle qu’une préparation `PREPARED / INPUTS_UNVERIFIED` ne devient `READY_FOR_RESEARCH` qu’après ouverture réelle des entrées critiques dans la session de recherche. fileciteturn0file15

Cette absence interdit de certifier l’exhaustivité du dossier P05-F, son verrou global, ses éventuels manques explicitement qualifiés et l’intégrité des 84 fichiers annoncés. Elle n’interdit pas les sous-travaux indépendants, car plusieurs annexes substantielles sont effectivement lisibles : le socle commun et le mandat §8, le reçu G2 v2, le KEEP G1/G1R transmis, le routage P04, l’analyse P04 v2, le reçu P04x, une tranche du registre d’identités G2, une tranche du catalogue historique, les contrats P05-G nécessaires aux droits/obligations, et le catalogue de provenance documentaire. Le catalogue documentaire lie notamment les sources à BASE `9307df90…`, G2 `94fd654f…`, G1R `6cffe91b…`, P04 v1 `2e7a104…`, P04 v2 et P04x `d3c89f7…`, avec empreintes SHA-256 et blobs Git pour les pièces cataloguées. fileciteturn0file14

Le mandat effectivement lu fixe P05-F à **« Économie, production, marchés, monnaie, dette, droits de propriété »** et impose, pour la passe 1, une analyse intégrale mais sans création d’artefacts, sans simulation ni ajustement de production. Il demande de partir du périmètre G2 filtré par UID, rôle causal, mécanisme et port, de préserver les fonctions déjà correctes, de préférer les définitions et bilans exacts aux modèles ajustés lorsque c’est possible, de comparer plusieurs formes pour les relations non exactes, et de distinguer causalité, association, proxy, convention et inconnue. fileciteturn0file15

Le socle commun impose simultanément la finalité **simulation** et la finalité **jeu** : l’économie ne peut donc être une couche décorative de nombres. Une fonction économique doit préserver les autorités d’état, les identités, les bilans, les dépendances inter-couches, le temps et les faits engagés, tout en produisant des contraintes, choix, informations et conséquences jouables. Il interdit aussi de promouvoir une fixture, un fit statistique ou une association au rang de causalité réelle. fileciteturn0file15

G2 v2 reste explicitement un registre candidat à fermeture sémantique partielle : 3 632 candidats, 234 mécanismes, 12 587 arêtes, 158 fiches historiques protégées et 3 183 lacunes ouvertes ; les autorités par instance, plusieurs bindings spécialisés et l’équivalence sémantique restent partiellement ouverts, et le reçu exclut toute prétention de causalité runtime ou de sélection finale. fileciteturn0file17 P04 est lui aussi `PARTIAL` : ses routes structurales sont déterministes, mais la propriété par instance, `project/lift`, R2 et certains bindings restent ouverts. fileciteturn0file19 La reconstruction P04x a bien rapporté 119/119 contrôles dans son propre périmètre, mais il s’agit d’une nouvelle reconstruction et non du rejeu de l’archive originale ; R2 et D3 y demeurent ouverts. fileciteturn0file11

Il en résulte une limite importante : **les conclusions ci-dessous portent sur les relations économiques démontrables ou analysables à partir des interfaces réellement ouvertes, et non sur une fermeture complète de P05-F.** Aucun UID, port ou propriétaire absent n’est reconstruit par analogie. L’annexe P04 déjà existante est préservée plutôt que refaite : elle fournit notamment les règles de conservation typée, de multirésolution et de continuité des engagements, mais elle reste une analyse P04 et non un rapport P05-F antérieur. fileciteturn0file12

## Socle économique visible et séparation des autorités

La tranche G2 effectivement ouverte suffit à montrer qu’une partie substantielle du modèle économique est déjà structurée autour de la distinction **état canonique / relation / vue**, et cette distinction doit être KEEP. Parmi les identités effectivement retrouvées figurent `commun.ecritures_comptables` (`p02:1cec65d9d4198051`), `commun.budget_liquide[compte,devise]` (`p02:9ae39f1d252496e9`), `commun.positions_creditrices[contrat]` (`p02:b3114a6095b38227`), `commun.positions_debitrices[contrat]` (`p02:52cbee2b1644bece`), `commun.actifs_materiels[proprietaire]` (`p02:2e1b1e844e430ff5`), `commun.inventaire_physique[bien,lieu]` (`p02:e93b5540afe68eb5`), `commun.titres_exclusifs[objet,droit]` (`p02:3281e504fb0a8002`), `commun.droits_reconnus` (`p02:88e84635d2192ff1`), `commun.droits_revendiques` (`p02:42763faf33f51759`), `commun.ayants_droit[droit,objet]` (`p02:0467fe83cb1fa4f5`) et `commun.droits_de_reservation` (`p02:857640227b71bc34`). fileciteturn0file9

La même tranche expose les interfaces de production et de circulation `commun.capacite_de_production[procede]` (`p02:cf2549895aa627f0`), `commun.flux_entrant[bien,frontiere]` (`p02:8b9fe5cbb80118f6`), `commun.flux_sortant[bien,frontiere]` (`p02:fd5fb6eba5be7415`), `commun.flux_transforme[procede]` (`p02:f61adeb936f9d801`), `commun.graphe_de_dependance` (`p02:c285e76095967d83`) et `commun.graphe_de_substitution` (`p02:82c370c223e9c9bb`). Elle contient aussi `commun.stock_en_transit[bien,convoi]` et `commun.stock_immobilise[bien,engagement]`, explicitement qualifiés comme des **vues des mêmes biens**, et non comme des stocks supplémentaires. fileciteturn0file9 Cette non-duplication est fondamentale : réserver ou transporter un bien ne doit jamais le recopier dans un second stock autoritatif.

Au niveau des acteurs, on retrouve `individu.dettes_contractees` (`p02:46286c80ded5d04c`), `individu.solde_compte[devise]` (`p02:b20e369d27257b89`), `foyer_equipage.dettes_collectives` (`p02:6f54603ec0bad4e5`), `foyer_equipage.service_dette[contrat]` (`p02:873430f82b704879`), `foyer_equipage.solde_compte_collectif[devise]` (`p02:68b5154f1f00293e`) et `polity_colonie.contrats_de_dette` (`p02:b67d5379947ca4dd`). La même source contient `polity_colonie.unites_de_compte`, `comptes_de_reglement`, `liquidite_reglement`, `acceptation_devise`, `exposition_change` et `taux_change[marche,devise_source,devise_cible]`. fileciteturn0file9 Ces identités montrent qu’un modèle monétaire multicouche est prévu, mais la tranche ouverte ne suffit pas à ratifier leur fonction substantive ou leurs propriétaires par instance.

Le catalogue historique fournit une autre contrainte KEEP : les 158 fiches individuelles ne sont pas une page blanche. Il comporte 63 fiches exécutables sur ports fournis, 95 fiches encore incomplètes, et ses fixtures ne prouvent ni incidence causale, ni adéquation empirique, ni fermeture physique du monde. fileciteturn0file10 Pour P05-F, cela implique que `solde_compte`, droits, obligations ou budgets déjà définis comme projections ne doivent pas être transformés en stocks autonomes simplement pour simplifier le gameplay.

L’interface P05-G réellement ouverte renforce ce point. `individu.droits_acces[objet]`, UID `p02:02e799cb9d0b0862`, est déjà un contrat exécutable de requête relationnelle : il filtre des tables typées de droits, titres et règles selon la personne, l’objet, le temps et les conditions ; il n’invente ni extension de périmètre, ni coercition, ni résolution silencieuse d’un conflit d’autorité. `individu.obligations`, UID `p02:6a29f149feb0dcca`, est également une projection de registres explicites plutôt qu’un état mental ou un score. fileciteturn0file13 **P05-F doit consommer ces contrats comme ports institutionnels et ne pas réimplémenter le droit.**

Cette séparation conduit à cinq catégories épistémiques qui doivent rester distinctes :

| Catégorie | Exemple P05-F | Statut scientifique |
|---|---|---|
| Relation comptable exacte | somme d’écritures, actif/passif, solde d’un compte | définition/identité une fois le périmètre fixé |
| Bilan physique | stock précédent + transferts + transformation | conservation ou comptabilité matérielle |
| Loi constitutive | production selon intrants, capacité, technologie | dépend du procédé ; parfois physique, parfois paramétrique |
| Modèle ajusté | élasticité de demande, productivité, risque de défaut | empirique et conditionnel à données/hypothèses |
| Convention de simulation | mécanisme de marché, règle de rationnement, cadence des enchères | choix de conception, même s’il s’inspire d’institutions réelles |

Cette taxonomie est conforme au mandat §8, qui demande expressément de ne pas « apprendre une somme » et de séparer exact, mesuré, ajusté, plausible, convention et non identifié. fileciteturn0file15

## Production, stocks et transformations

La base la plus robuste pour la production n’est pas une unique « fonction de production de l’économie », mais un **réseau de procédés typés**. Une transition élémentaire peut être écrite, pour un procédé \(p\),

\[
\mathbf{x}_{t+\Delta t}
=
\mathbf{x}_t
-
\mathbf{A}_p q_p
+
\mathbf{B}_p q_p
+
\mathbf{u}_p
-
\mathbf{v}_p ,
\]

où \(\mathbf{A}_p\) décrit les intrants consommés, \(\mathbf{B}_p\) les produits/coproduits, \(q_p\) l’intensité exécutée, et \(\mathbf{u}_p,\mathbf{v}_p\) les transferts externes réellement enregistrés. Il s’agit d’une **convention de bilan structurante**, non d’une loi empirique universelle : les coefficients ne sont exacts que lorsqu’ils proviennent d’une recette physique ou d’un contrat de procédé explicitement défini. Cette forme épouse directement les items G2 de flux entrant, sortant, transformé, inventaire, dépendance et substitution déjà visibles. fileciteturn0file9

Le cas de coefficients fixes correspond à la tradition input-output de Leontief : l’article fondateur de 1936 traite explicitement les relations quantitatives entre productions et consommations intermédiaires de secteurs. citeturn988872search6 Pour un procédé concret de jeu — produire une pièce avec une machine, une quantité de matière, du temps qualifié et de l’énergie — une contrainte de type

\[
q_p \le
\min_i\frac{x_i}{a_{ip}},
\qquad
q_p \le \bar q_p(\text{capital, état, travail, énergie})
\]

est une très bonne forme candidate lorsqu’un intrant essentiel ne peut pas être substitué librement. Elle produit des pénuries intelligibles et des arbitrages ludiques : sécuriser une pièce critique, affecter du travail, réparer un actif ou choisir un procédé de remplacement.

Elle ne doit cependant pas être universalisée. Arrow, Chenery, Minhas et Solow ont introduit la famille CES précisément parce que la substituabilité entre capital et travail varie et que les hypothèses extrêmes de coefficients fixes ou d’élasticité unitaire sont trop restrictives pour de nombreux usages. citeturn427915search6 Une forme CES,

\[
Q=A\left[\alpha K^\rho +(1-\alpha)L^\rho\right]^{1/\rho},
\]

peut donc être utile pour une représentation agrégée d’un secteur ou d’une population distante, mais \(A,\alpha,\rho\) deviennent alors des **paramètres ajustés**, non des constantes naturelles.

La Cobb-Douglas historique,

\[
Q=A K^\alpha L^\beta,
\]

a été proposée dans un contexte d’étude empirique de la relation entre production, travail et capital manufacturier. citeturn427915search2turn427915search7 Elle est simple, stable numériquement et parfois commode pour une approximation distante, mais elle est trop pauvre comme règle physique générale du monde : elle ignore les intrants matériels discrets, les recettes, les compatibilités, les pannes, les files, les seuils et le fait qu’un zéro d’un intrant indispensable peut rendre un procédé impossible.

Même l’estimation d’une fonction de production à partir de données de firmes pose des difficultés d’identification. Ackerberg, Caves et Frazer montrent que des estimateurs classiques de fonctions de production peuvent souffrir de problèmes de dépendance fonctionnelle ; Gandhi, Navarro et Rivers montrent, pour la production brute, que l’identification non paramétrique demande des conditions supplémentaires ou une stratégie exploitant explicitement les conditions de premier ordre. citeturn988872search0turn988872search4 **Un bon ajustement de \(Q\) sur \(K,L,M\) ne suffit donc pas à établir que ces coefficients sont des causes structurelles utilisables sous intervention.**

La critique s’étend au niveau macro. Solow lui-même signale les difficultés conceptuelles de l’agrégation d’une fonction de production et présente son agrégat comme un instrument utile sous hypothèses, pas comme une description mécanique détaillée de l’économie. citeturn988872search9 P04 renforce cette prudence côté architecture : une agrégation n’est admissible que dans un domaine où elle préserve les observables et interventions pertinents ; une dette individuelle, un actif nommé ou un engagement ne peuvent être dissous dans une moyenne si une action peut les cibler. fileciteturn0file12

**P — preuve robuste.** La production détaillée doit préserver les quantités matérielles et la non-duplication des stocks ; les interfaces G2 existantes sont déjà structurées pour ce bilan. fileciteturn0file9

**R — recommandation.** Pour les procédés au niveau individuel/foyer/installation, retenir prioritairement des recettes et capacités explicites, éventuellement piecewise, avec graphes de dépendance et substitution. Réserver CES/Cobb-Douglas aux niveaux agrégés où leur erreur est contrôlée et où aucune identité ou pénurie essentielle n’est supprimée.

**A — ouvert.** Les coefficients de recettes, courbes de rendement, effets de maintenance, substituabilités et économies d’échelle restent à déterminer procédé par procédé. La tranche documentaire ouverte ne permet pas d’attribuer ces paramètres à des UID spécifiques sans invention.

## Marchés, prix et allocation

Un **marché** ne doit pas être confondu avec une loi « prix = équilibre ». Il faut distinguer au minimum l’ensemble des ordres/offres, le mécanisme de rencontre, la règle d’éligibilité, l’allocation obtenue, le paiement/règlement, puis les vues statistiques de prix. Les observations \((p,q)\) issues d’un marché ne permettent pas, à elles seules, d’identifier simultanément une courbe d’offre et une courbe de demande : le problème de simultanéité était déjà explicite chez Haavelmo, qui montre qu’un point d’intersection observé ne révèle pas en général les pentes des deux relations. citeturn803867search49turn803867search47

Cela interdit une pratique fréquente en simulation : ajuster indépendamment « demande = \(f(p)\) » et « offre = \(g(p)\) » sur les mêmes observations d’équilibre puis prétendre avoir deux lois causales. Sans variation exogène, instruments, restrictions ou microdonnées permettant de séparer les deux mécanismes, les élasticités restent partiellement ou non identifiées. citeturn803867search49

Trois familles de mécanismes sont scientifiquement et ludiquement distinctes.

La première est le **clearing agrégé** : on calcule un prix ou une quantité qui équilibre une offre et une demande dans une fenêtre. C’est économique en calcul et adapté à des régions éloignées, mais il supprime le carnet d’ordres, les files, les transactions refusées, la dispersion des prix et les coûts de liquidité. Il doit être étiqueté convention de représentation, non « vrai marché ».

La deuxième est l’**enchère double** ou un mécanisme discret d’ordres. Les expériences fondatrices de Vernon Smith montrent que des marchés expérimentaux à enchère peuvent converger vers les prédictions concurrentielles dans des conditions contrôlées, tout en étant explicitement des modèles expérimentaux de certains traits des marchés et non des reproductions exhaustives d’un échange réel. citeturn324886search3turn324886search9 Pour Lost Humanity, cette famille est particulièrement attractive pour les biens jouables : elle matérialise pénurie, priorité, délais, information locale et pouvoir de négociation.

La troisième est le **carnet d’ordres dynamique**. Des modèles comme celui de Cont, Stoikov et Talreja représentent les arrivées et annulations d’ordres en temps continu comme processus stochastiques. citeturn124339search0 C’est pertinent pour des places financières ou marchés très liquides, mais surdimensionné pour une économie quotidienne de village si le joueur n’observe jamais cette granularité. Glosten et Milgrom montrent par ailleurs comment l’asymétrie d’information peut produire un écart bid-ask dans un marché à spécialiste. citeturn124339search3turn124339search17 Ce mécanisme peut inspirer des coûts de liquidité/information, mais ne doit pas être généralisé à tous les échanges.

Le prix doit donc rester une **sortie du mécanisme de transaction ou une vue de ses résultats**, sauf lorsqu’un tarif est explicitement fixé par contrat ou institution. Il n’est ni une quantité conservée ni une propriété intrinsèque du bien. La valeur comptable d’un stock ne doit pas non plus devenir sa quantité physique : ESA 2010 distingue clairement les stocks/flux et leur valorisation monétaire, et précise que les prix de marché servent de référence de valorisation mais ne changent pas la nature de l’actif sous-jacent. citeturn652610search1

Les réservations constituent un raccord important entre marché et production. G2 possède déjà `droits_de_reservation`, `stock_immobilise` et des réservations au foyer/individu. fileciteturn0file9 La règle structurale doit être : une réservation **réduit la quantité libre à allouer**, mais n’ajoute pas de quantité à l’inventaire. Cela donne au jeu une mécanique riche — préemption, rationnement, engagements, rupture de contrat — sans violer le bilan.

Un mécanisme de marché crédible doit également séparer **allocation** et **règlement**. Une transaction conclue n’est pas nécessairement déjà livrée ni payée. Les comptes de règlement, les liquidités, les stocks en transit et les engagements donnent précisément les états nécessaires pour représenter ce délai sans téléportation économique. fileciteturn0file9

**P — preuve robuste.** Les courbes d’offre/demande structurelles ne sont pas identifiables à partir des seuls couples prix-quantité d’équilibre ; un mécanisme de clearing observable ne suffit pas à prouver leurs causes. citeturn803867search49

**R — recommandation.** Employer une hiérarchie de marchés : transaction/enchère explicite pour les marchés proches du joueur ou causalement importants ; clearing agrégé pour les marchés distants sous contrat de représentation P04 ; mécanismes d’ordre-book seulement lorsque liquidité, spread, vitesse et information sont réellement des variables du gameplay ou du mécanisme étudié.

**A — ouvert.** L’intervalle de clearing, les politiques de rationnement, frais, priorité, formation des attentes, information disponible et comportement des agents ne peuvent pas être fixés scientifiquement à partir des pièces présentes. Ce sont des paramètres de modèle ou de gameplay à éprouver, non des constantes empiriques universelles.

## Monnaie, dette et comptabilité

La comptabilité est le sous-domaine où le plus grand nombre de relations peuvent être **exactes par construction**. Les comptes nationaux modernes reposent sur une double entrée au niveau d’une unité et, entre unités, sur une logique de quadruple entrée ; le SNA 2025 maintient ce cadre comme standard international. citeturn652610search0turn652610search5 ESA 2010 formule de même qu’une transaction financière crée ou liquide simultanément un actif financier et sa dette correspondante, ou transfère la propriété de cet actif. citeturn652610search2

Cela s’aligne fortement avec G2 : `commun.ecritures_comptables` est la source canonique appropriée pour une histoire append-only, tandis que `budget_liquide`, `solde_compte`, `positions_creditrices` et `positions_debitrices` doivent être des projections cohérentes de ce registre et des contrats. fileciteturn0file9 Le catalogue historique impose déjà que les vues soient calculées depuis leurs sources canoniques plutôt que dotées d’une deuxième valeur indépendante. fileciteturn0file18

Une dette doit être modélisée au minimum comme une obligation adressée :

\[
D=
(\text{créancier},\text{débiteur},\text{principal},
\text{devise},\text{calendrier},\text{règle d’intérêt},
\text{conditions},\text{garanties},\text{statut},\text{version}),
\]

avec une position débitrice et une position créditrice **projetées depuis le même contrat**. P04 avait déjà conclu qu’une dette n’est pas conservée correctement par un simple montant agrégé : créancier, débiteur, échéance et droits associés sont sémantiquement nécessaires. fileciteturn0file12

L’accumulation d’intérêt peut être exacte **après** fixation du contrat. Par exemple,

\[
B_{t+\Delta t}=B_t(1+r\Delta t)
\]

pour un intérêt simple sur la période, ou une autre relation pour capitalisation, taux indexé ou échéancier amortissable. Mais la forme du contrat et la valeur de \(r\) ne sont pas des lois naturelles : elles viennent d’un accord, d’une institution ou d’un mécanisme de marché.

Le défaut doit être traité séparément du contrat. Un modèle structurel comme celui de Merton peut relier défaut et valeur des actifs sous des hypothèses fortes de finance d’entreprise et de diffusion de valeur ; il s’agit d’une théorie de tarification du risque de dette, pas d’une loi universelle applicable à un foyer, un village ou une colonie. citeturn124339search7turn124339search14 Pour Lost Humanity, l’insolvabilité comptable, l’illiquidité, le retard de paiement, la restructuration, l’abandon de créance et la faillite doivent rester des événements distincts tant qu’un contrat institutionnel ne les fusionne pas.

La **monnaie** exige une précaution supplémentaire : elle n’est pas un stock physique global conservé. Dans les économies bancaires modernes, l’octroi d’un prêt par une banque crée simultanément un actif de prêt et un dépôt au passif de la banque ; la Banque d’Angleterre souligne explicitement que le crédit bancaire constitue un mécanisme majeur de création de dépôts. citeturn427915search4turn427915search0 La BCE décrit également la dualité prêts/dépôts et le rôle des dépôts bancaires dans les agrégats monétaires. citeturn427915search5

Par conséquent, une économie Lost Humanity qui permettrait à des banques ou institutions monétaires d’émettre du crédit ne doit surtout pas programmer une « conservation de la masse monétaire » analogue à celle d’un matériau. Ce qui doit être conservé, ce sont les **identités de bilan et les contreparties** selon le périmètre comptable. Le volume de dépôts peut croître avec le crédit et diminuer lors de remboursements ou d’opérations qui détruisent ces passifs, sous les contraintes institutionnelles pertinentes. citeturn427915search4turn427915search1

Le même raisonnement distingue **liquidité** et **richesse**. Un acteur peut posséder des actifs mais manquer de moyens de règlement immédiats ; à l’inverse, un compte liquide n’est pas une mesure de patrimoine net. La présence séparée de `comptes_de_reglement`, `liquidite_reglement`, actifs, dettes et soldes dans G2 est donc sémantiquement justifiée. fileciteturn0file9

Les modèles bancaires doivent cependant rester optionnels et institutionnels. Diamond et Dybvig montrent, dans un modèle théorique particulier, comment des contrats de dépôt offrant de la liquidité peuvent admettre plusieurs équilibres dont une panique bancaire. citeturn124339search1 Ce résultat justifie la possibilité de mécanismes de liquidité et de ruée si le monde simulé possède ce type d’institution ; il ne justifie pas d’imposer une probabilité arbitraire de bank run à toute unité économique.

**P — preuve robuste.** Les écritures, actifs et passifs correspondants peuvent être contraints exactement ; une créance et une dette ne sont pas deux réalités indépendantes ; une monnaie de dépôt peut être créée par crédit et ne doit pas être traitée comme matière conservée. citeturn652610search2turn427915search4

**R — recommandation.** Faire du contrat et du ledger les sources d’autorité ; calculer soldes, budgets et positions comme vues ; représenter règlement, défaut, restructuration et annulation comme événements explicites ; ne jamais modifier un solde directement sans écriture correspondante.

**A — ouvert.** Les régimes monétaires, autorités d’émission, contraintes de crédit, règles de change, garantie des dépôts, taux et faillites doivent être attachés à des institutions/scénarios précis. La tranche documentaire accessible ne fournit pas les bindings par instance nécessaires pour les ratifier.

## Propriété, droits et composition entre couches

La « propriété » ne doit pas être réduite à un champ `owner_id`. La littérature institutionnelle distingue plusieurs faisceaux de droits. Schlager et Ostrom séparent notamment accès, prélèvement, gestion, exclusion et aliénation, et montrent que différents acteurs peuvent détenir des sous-ensembles différents de ces droits. citeturn324886search0turn324886search5 Hohfeld fournit une décomposition plus générale encore des relations juridiques en droit/devoir, privilège/non-droit, pouvoir/responsabilité et immunité/incapacité. citeturn324886search2

Cette littérature correspond remarquablement bien aux interfaces G2 déjà visibles : `titres_exclusifs`, `droits_reconnus`, `droits_revendiques`, `ayants_droit` et `droits_de_reservation` sont séparés ; P05-G fournit déjà un opérateur d’accès qui exige objet, personne, conditions et portée explicites. fileciteturn0file9 fileciteturn0file13 La bonne architecture est donc de **préserver cette pluralité**, non de la rabattre sur une propriété binaire.

Il faut au minimum distinguer :

| Relation | Sens dans le monde |
|---|---|
| titre / droit reconnu | relation normative enregistrée |
| revendication | prétention qui peut être contestée |
| garde / possession matérielle | qui contrôle physiquement l’objet maintenant |
| accès / usage | qui peut entrer, utiliser ou prélever |
| réservation | priorité ou immobilisation temporaire |
| exclusion | pouvoir d’interdire l’usage à d’autres |
| aliénation | pouvoir de transférer certains droits |
| propriété économique/statistique | convention de comptabilité économique, pas nécessairement titre juridique |

ESA 2010 distingue lui-même propriété juridique et propriété économique dans certains contrats, par exemple les locations financières. citeturn652610search1 Cette distinction est utile pour la simulation, mais elle ne doit pas écraser la sémantique juridique de P05-G : elle constitue une vue économique supplémentaire, correctement nommée et sourcée.

Un transfert de propriété ne doit donc pas ressembler à `asset.owner = buyer`. Une transition correcte a besoin d’un événement valide, d’une autorité compétente, du droit transférable, des conditions du contrat, de l’identité de l’objet, de la version antérieure et éventuellement d’un règlement et d’une remise physique distincts. L’interface P05-G déjà ouverte montre précisément cette philosophie event-sourced pour des statuts juridiques : seul un événement typé et émis par une autorité admissible peut modifier le registre, et la production de cet événement reste un processus séparé. fileciteturn0file13

Cette séparation est aussi cruciale pour les communs. La propriété communautaire n’est ni absence de droits ni propriété privée répliquée sur chaque membre : Schlager et Ostrom montrent que des régimes de ressources communes peuvent être caractérisés par des faisceaux organisés de droits. citeturn324886search0 Pour Lost Humanity, cela ouvre un gameplay non trivial : accès partagé mais exclusion collective, exploitation sous quotas, droits transmissibles ou non, conflits entre droit reconnu et contrôle physique, contestation d’un titre, saisie, usufruit, copropriété ou servitude.

La composition avec P04 impose ensuite une contrainte forte : une propriété, dette ou contrat qui cible une identité ne peut pas disparaître lors d’une agrégation. P04 recommande de conserver les entités « ancrées » et les engagements lorsqu’ils sont interventionnellement pertinents, et de n’agréger que des résidus disjoints dont la projection est suffisante pour l’usage. fileciteturn0file12 Un marché agrégé peut donc représenter dix mille consommateurs anonymes, mais il ne peut pas absorber silencieusement le débiteur d’un contrat suivi, l’héritier d’un actif, l’entreprise contrôlant une infrastructure ou le propriétaire d’un bien que le joueur peut saisir.

La composition avec P05-D doit rester symétrique : travail, revenu et consommation d’un foyer peuvent fournir des flux à P05-F, mais P05-F ne doit pas recréer les décisions psychologiques ou les relations de soin du foyer. De même, P05-G reste propriétaire de la validité normative et institutionnelle des droits ; P05-F peut calculer leurs conséquences économiques — disponibilité d’un actif, possibilité de le céder, loyer, collatéral — à partir des ports institutionnels. Le mandat §8 impose précisément ce principe de producteur unique et de ports partagés. fileciteturn0file15

**P — preuve robuste.** « Propriété » est structurellement un ensemble de relations adressées et non une quantité économique scalaire ; les interfaces G2/P05-G visibles sont compatibles avec cette approche. fileciteturn0file13 citeturn324886search0

**R — recommandation.** Représenter chaque droit significatif comme relation typée, versionnée et conditionnelle ; garder séparés titre, garde, accès, exclusion, aliénation et réservation ; faire des conséquences économiques des vues de ces relations.

**A — ouvert.** Le régime précis de propriété de chaque société/scénario, les juridictions, les mécanismes d’exécution et les coûts de contestation sont des choix institutionnels hors fermeture documentaire actuelle.

## Identifiabilité, données, expériences discriminantes et synthèse P/R/A

La source empirique interne la plus directement pertinente déjà ouverte est l’étude Insee sur la mobilité intergénérationnelle des revenus. Le dossier interne la qualifie correctement : ses sorties sont des rangs conditionnels et probabilités de catégories, non des soldes bancaires ni des effets causaux automatiques du revenu parental. Il précise qu’un rang ne peut être converti en montant sans distribution monétaire supplémentaire et qu’une catégorie de revenu ne doit pas être écrite directement dans `individu.solde_compte[devise]`. fileciteturn0file18 C’est un exemple utile de la discipline attendue pour tout P05-F : utiliser une statistique pour initialiser/calibrer la quantité qu’elle mesure, pas une variable économiquement voisine.

La licence de cette source était déclarée non vérifiée dans l’archive historique. Pour une future passe de production, la situation publique actuelle est plus claire : l’Insee indique que, sauf mention contraire, ses données, bases, publications et fichiers téléchargeables sont sous **Licence Ouverte 2.0**, avec attribution, date de mise à jour connue et obligation de ne pas dénaturer leur sens. citeturn774826search17 Cette vérification publique ne modifie pas rétroactivement la provenance de l’extraction locale ; elle fournit seulement une base pour une nouvelle acquisition correctement documentée.

Pour patrimoine, actifs, dettes et consommation des ménages, la HFCS de l’Eurosystème est une source particulièrement adaptée : elle collecte des informations de ménage sur finances et consommation, mais l’accès aux microdonnées est réservé à des usages de recherche et soumis à demande ; la documentation méthodologique avertit aussi de différences de collecte, couverture des ménages fortunés et comparabilité entre pays/vagues. citeturn774826search2turn774826search62 Elle ne doit donc pas être copiée dans un dépôt de jeu comme une donnée libre.

Pour agrégats sectoriels, prix, commerce et comptes, Eurostat autorise généralement la réutilisation de ses données statistiques avec attribution, sous réserve d’exceptions et de droits tiers ; le contenu éditorial appartenant à l’UE est en principe CC BY 4.0. citeturn774826search0 Le SNA 2025 et ESA 2010 fournissent en outre le cadre comptable de référence pour tester la cohérence des bilans, sans pour autant fournir une fonction comportementale aux agents. citeturn652610search0turn652610search1

Les tests utiles à la passe de production ne doivent pas répéter les preuves P04/P04x déjà valides. Le programme discriminant proposé, **sans exécution ici**, est le suivant :

| Expérience future | Hypothèses opposées | Mesures préenregistrées | Critère de réfutation |
|---|---|---|---|
| Bilan matériel d’un réseau productif | recettes explicites vs fonction agrégée | erreur de stock, pénuries, outputs, temps CPU | création/destruction inexpliquée ou divergence interventionnelle |
| Substitution productive | Leontief vs CES vs piecewise | erreur hors fit, réponses à pénurie, monotonie, extrapolation | forme violant zéro structurel, capacité ou données de validation |
| Marché | clearing agrégé vs double auction | prix, quantité, non-servis, dispersion, latence, coût CPU | agrégé change une intervention ou efface une contrainte de gameplay |
| Demande/offre | fit naïf vs modèle identifié | stabilité des élasticités hors contexte, interventions instrumentées | élasticité change sous simples rééquilibrages/endogénéité |
| Ledger | mutation directe de solde vs écritures | conservation des contreparties, replay, audit | un solde change sans événement comptable explicable |
| Crédit bancaire | monnaie fixe vs création dépôt-prêt | actifs/passifs, dépôts, réserves/règlement | incohérence de bilan ou conservation artificielle de monnaie |
| Dette | montant unique vs contrat adressé | dette créancier/débiteur, échéance, restructuration | désaccord entre vues ou perte d’obligation après agrégation |
| Propriété | owner scalaire vs faisceau de droits | résultats d’accès, exclusion, cession, garde | cas licite impossible à représenter ou droits contradictoires fusionnés |
| Multiscalaire | agrégation complète vs ancres P04 | contrats/droits/dettes après project/lift | disparition, duplication ou rerandomisation d’un engagement |

Ces expériences répondent au mandat §8 : comparer plusieurs formes, vérifier identifiabilité et extrapolation, faire des ablations/interventions et éliminer toute fonction qui colle aux données mais viole un contrat. fileciteturn0file15 Elles n’ont pas été exécutées dans cette passe.

La synthèse probatoire est donc la suivante.

| ID analytique | Statut | Conclusion de passe 1 | Condition de révision |
|---|---|---|---|
| **P-F-01** | P | Stocks matériels, transit et immobilisation ne doivent pas être dupliqués ; réservation/transit sont des vues des mêmes biens dans le périmètre visible. fileciteturn0file9 | décision G1R/G2 ultérieure explicitement contradictoire |
| **P-F-02** | P | Ledger, positions créditrices/débitrices et soldes doivent respecter des contreparties comptables ; les standards SNA/ESA fournissent un contrôle externe. citeturn652610search5turn652610search2 | changement de périmètre comptable, pas simple refactor |
| **P-F-03** | P | Un prêt bancaire peut créer un dépôt ; la masse monétaire ne doit pas être soumise à une conservation matérielle globale. citeturn427915search4 | scénario sans banque créatrice de dépôts |
| **P-F-04** | P | Prix/quantité d’équilibre seuls n’identifient pas simultanément offre et demande structurelles. citeturn803867search49 | intervention/instrument fournissant l’identification manquante |
| **P-F-05** | P | Les fonctions de production agrégées sont des modèles sous hypothèses, et leur estimation comporte des problèmes d’identification connus. citeturn988872search0turn988872search4 | données/processus permettant identification locale |
| **P-F-06** | P | Les droits de propriété sont décomposables en faisceaux de relations ; G2/P05-G dispose déjà d’interfaces compatibles. citeturn324886search0 fileciteturn0file13 | nouveau contrat ratifié réduisant explicitement un domaine borné |
| **R-F-01** | R | Utiliser recettes + capacités + bilans comme forme par défaut des procédés concrets ; CES/Cobb-Douglas seulement comme approximation bornée. | comparaison R2 montrant qu’une autre forme domine dans un domaine défini |
| **R-F-02** | R | Utiliser un marché explicite proche du joueur et un clearing agrégé seulement pour les zones où P04 établit sa suffisance. | benchmark causal/coût démontrant autre politique supérieure |
| **R-F-03** | R | Ledger/contrats comme sources d’autorité ; soldes, liquidité et positions comme vues ; pas de mutation directe d’un solde. | contradiction avec contrat G1R complet encore non ouvert |
| **R-F-04** | R | Propriété sous forme de droits typés ; séparation titre, garde, accès, réservation, exclusion et aliénation. | scénario volontairement simplifié avec preuve de non-perte causale |
| **R-F-05** | R | Préserver comme ancres toute dette, droit ou actif ciblable lors des changements de représentation P04. | test d’équivalence interventionnelle autorisant agrégation |
| **A-F-01** | A | Fonction et paramètres de production par procédé. | recettes/données/processus + validation hors fit |
| **A-F-02** | A | Politique de clearing, fréquence du marché, rationnement, attentes et comportement des agents. | objectifs ludiques et expériences comparatives |
| **A-F-03** | A | Régime bancaire, monétaire et de change par polity. | bindings P05-G, contrats G1R et scénario institutionnel |
| **A-F-04** | A | Modèle de défaut/faillite/restructuration. | définition institutionnelle + données appropriées |
| **A-F-05** | A | Bindings d’autorité par instance, seuils R2 et budgets d’erreur multiscalaire. | quatre fichiers principaux + G1R/handoffs complets effectivement ouverts |

La conclusion centrale est donc **bornée mais forte** : P05-F ne devrait pas être construit comme une macroéconomie monolithique dotée d’une poignée d’équations de production, offre, demande et richesse. Le socle déjà visible favorise au contraire une architecture de **bilans physiques + registres comptables + contrats adressés + mécanismes de transaction + droits typés**, sur lesquels des modèles empiriques ou conventions plus compressées peuvent être posés localement lorsque leur domaine et leur erreur sont explicites. Cette structure conserve les invariants de simulation tout en créant des leviers de jeu concrets : pénurie, investissement, production, crédit, insolvabilité, négociation, rationnement, propriété contestée, collatéral, liquidité et arbitrage.

La passe ne ratifie cependant aucun port nouveau, aucun seuil, aucun coefficient et aucun binding d’instance. **Le verrou documentaire global reste non attesté parce que les quatre fichiers principaux de transfert ne sont pas effectivement lisibles dans cette session.** Le résultat adéquat de cette passe est donc : **analyse scientifique indépendante exploitable sur les sous-périmètres documentés, mais `READY_FOR_RESEARCH` non déclaré et fermeture complète P05-F non revendiquée.**