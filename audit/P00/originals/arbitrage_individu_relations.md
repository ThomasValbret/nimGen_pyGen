# Couche individu : variables, relations, attribution et optimum local

Date : 13 décembre 2026.

## Statut et portée

Décisions de conception prises en réponse à la demande explicite de Quentin : « Tranche les valeurs nécessaire et leurs relations (si possibles via le réel) puis un mécanisme pour attribuer les valeurs et définir l'optimum des relations non défini par une loi connue ».

Le périmètre arrêté est la couche individu, avec les interfaces de foyer, territoire, institutions et environnement nécessaires à son fonctionnement. Les 158 identifiants individuels du catalogue sont tous réexaminés ; les ajouts et interfaces sont distingués des items déjà présents. Le nombre d'identifiants n'est ni un nombre de formules distinctes, ni un nombre de valeurs scalaires par personne, ni un coût d'exécution. Un état indexé par personne, objet, proposition ou compétence possède un nombre variable d'instances.

Le modèle retenu est un réseau de variables nommées, de relations explicites réutilisables et de transactions événementielles. L'apprentissage s'effectue hors partie, sortie par sortie, afin de choisir les paramètres des relations. Il n'est pas une simulation neuronale du cerveau, ni un entraînement de chaque personnage. Une fonction choisie peut être utile au jeu sans être une loi scientifiquement établie.

Ces décisions n'annoncent ni une implémentation du moteur, ni des coefficients déjà estimés, ni une validation empirique des relations proposées. Les contrôles réalisés sur les fichiers sont documentaires et structurels. Les anciennes propositions restent conservées comme historique.

## 1. Choix de représentation

### 1.1 Quatre rôles distincts

- **État canonique** : valeur ou enregistrement ayant une seule autorité d'écriture. Les transitions du monde le modifient.
- **Vue** : quantité, capacité, compteur ou jugement obtenu d'une autorité déjà existante. Une vue peut être mémorisée et mise à jour incrémentalement pour éviter un recalcul coûteux ; elle ne devient pas un deuxième fait indépendant.
- **Paramètre de modèle ou contexte historique** : définition, coefficient, identité ou donnée initiale versionnée. Les catégories sont distinguées dans les métadonnées : une identité n'est pas un coefficient psychologique.
- **Instrument** : mesure externe de vérification ou de coût du moteur, sans existence dans le monde simulé.

Les schémas individuels de croyance, réputation, droit, mandat et appartenance pointent vers les registres correspondants lorsque ceux-ci portent déjà l'autorité. Dette et créance référencent le même contrat. La garde matérielle, la propriété, le droit d'usage et l'accès effectif demeurent distincts.

### 1.2 Domaines retenus

Les grandeurs physiques conservent leurs unités : masse, quantité de matière, énergie, température, durée, distance, pression, débit. Le temps simulé physique sert à ordonner les événements ; les processus biologiques peuvent avoir une horloge propre explicitement raccordée. Les quantités comptables sont exprimées par devise, sans conversion implicite.

Les catégories sont des énumérations explicites ; les objets et personnes sont des identifiants immuables ; les relations et engagements sont des enregistrements datés ; les probabilités appartiennent à [0,1] ou à un simplexe. Les intensités de conception sans unité physique utilisent une échelle bornée [0,1], les préférences signées [-1,1], avec des ancrages de mesure déclarés. Cette normalisation est une convention de représentation, pas une mesure naturelle universelle. Une mesure réelle ordinale n'est pas automatiquement transformée en grandeur cardinale : son modèle de mesure doit justifier ou déclarer cette conversion.

Les taux ont une unité inverse de temps et un domaine non négatif. Les dispositions de pondération demeurent des états persistants non négatifs ; leurs poids normalisés de décision sont dérivés avec une somme strictement positive. Les échelles des conséquences sont fixées avant l'ajustement des poids, faute de quoi poids et échelles seraient indéterminés ensemble.

### 1.3 Variables générales exclues comme causes uniques

Ni `qualite_genetique`, ni `qualite_socioeconomique`, ni `reussite_globale` ne servent de cause générale. On conserve les caractères biologiques utiles à des mécanismes nommés, les ressources et droits séparés, puis les conséquences observables. Une mesure synthétique peut être une vue d'analyse ; elle ne remplace pas ses mécanismes.

Les professions, mandats et habitudes futurs ne sont pas attribués à la naissance. Pour un adulte présent à l'initialisation, son état actuel peut être reconstruit conditionnellement à son âge et au contexte observé ; cela ne signifie pas que son enfance a effectivement été simulée.

## 2. Familles de variables retenues

Le registre joint donne le traitement de chaque identifiant individuel. La table suivante expose le sens du modèle et ses relations principales.

| Famille | Variables ou enregistrements retenus | Relations directes principales |
| --- | --- | --- |
| Identité et histoire | identité immuable, naissance, filiation, origine, épisodes documentés | Ancrage des contraintes initiales et des tirages ; aucune identité ne provoque seule un événement. |
| Biologie et développement | caractères héréditaires ciblés, développement par fonction, variantes somatiques pertinentes | Filiation et profils parentaux, exposition, nutrition, temps biologique, soins ; aucun score de valeur générale. |
| Composition corporelle | quantités de substances par compartiment, énergie thermique, intégrité des organes | Ingestion, absorption, excrétion, transformation, effort, échanges thermiques, blessure et réparation. Eau, réserves et masses sont des projections cohérentes. |
| Infection et toxicité | charge par agent, réponse immunitaire, doses reçues, historique d'exposition | Contacts, concentration, durée, route, protection, susceptibilité, traitement ; transports et délais explicites. |
| Régulation | pression de sommeil, phase circadienne, fatigue, stress, douleur, conscience | Activités, lumière, repos, atteintes, récupération et événements perçus. Douleur et plaisir restent deux dimensions distinctes. |
| Capacités et besoins | capacités fonctionnelles, mobilité, attention disponible, besoins actifs, seuils et régimes | Calculés à partir du corps, des dispositifs, de l'activité et de l'histoire des franchissements. |
| Temps, soin et dépendance | calendrier engagé, durée des activités, aidants, bénéficiaires, demandes et files de soins | Une activité consomme les ressources réellement occupées ; un soin exige du temps, des moyens et un accès. |
| Formation et savoir-faire | apprentissages, compétences par domaine, gestes/procédures, certifications, pratique, oubli | Formation accessible, qualité, prérequis, attention, répétition, retour d'expérience et temps ; diplôme et compétence restent distincts. |
| Ressources et économie | objets gardés, droits, comptes, contrats, dettes, revenus par source, postes de travail | Production, rémunération, achat, transfert, héritage, remboursement et défaut ; chaque transfert possède ses contreparties. |
| Attachement | attachement et aversion par objet, deuil, confiance par relation et domaine | Expériences partagées, soins, promesses, conflits, pertes, mémoire et révision. L'objet peut être une personne, un lieu, un collectif ou une pratique. |
| Affects et dispositions | peur, colère, joie, culpabilité, honte, curiosité, ennui, autonomie et sécurité perçues ; préférences et plasticités | Réponses contextualisées, persistantes, modifiées par expériences reçues ; pas une nouvelle personnalité tirée à chaque décision. |
| Information | observations reçues, provenance, croyances, mémoire, dernière réception, secrets, preuves | Mesure, transmission, latence, langue, attention, confiance et dépendance entre sources. Vérité, preuve et croyance restent distinctes. |
| Identités et institutions | identités déclarées/attribuées, réputation par observateur, normes, appartenances, statut, obligations et mandats | Déclarations, reconnaissance, actes observés, transmission, règles de juridiction, procédure et moyens d'exécution. |
| Action et décision | actions connues, plans, options perçues, intention, projets, anticipations, poids de critères | Capacités et information bornent les options ; évaluations multicritères et engagements produisent les choix ; l'exécution peut ensuite échouer. |
| Graphes et circulation | contacts physiques/informationnels, position, routes, réservations, capacités, délais | Les personnes ne rencontrent, n'infectent ou n'informent que par des supports et canaux représentés. |
| Protection et coercition | menaces reçues, restrictions, consentements, moyens de protection, accès effectif | Un droit, une menace et la capacité physique de contraindre sont des états distincts ; les effets passent par acteurs et moyens. |
| Politique | intérêt par domaine, efficacité perçue, participation par forme, candidature, éligibilité, soutiens et mandat | Information, préférences, temps, ressources, réseaux, règles et décisions d'autres personnes ; pas un tirage « futur président ». |
| Usage de substances | produit, usage daté, dose, adaptation, manque, tentatives d'arrêt, rechute et exposition sociale | Accès, prix, ressources, occasions, habitudes, effets corporels, anticipation et arbitrage d'activité. |
| Réversibilité | engagements annulables, coût et délai d'annulation, effets irréversibles, options futures | La décision engage ou conserve des possibilités ; l'annulation agit sur les engagements et ressources réels. |
| Observables et audit | événements et résultats, compteurs causaux dérivés ; instruments de contre-factualité et de coût | Les premiers peuvent nourrir les agents s'ils les observent ; les seconds restent hors du monde. |

Les compétences, objets d'attachement, propositions, produits, organes et statuts sont des vocabulaires extensibles. Ils ne nécessitent pas une formule nouvelle chacun ; ils instancient les formes ci-dessous avec un domaine, des paramètres et des sources.

## 3. Hiérarchie fonctionnelle et boucles

La hiérarchie sert à organiser le calcul, pas à affirmer que le monde est un arbre sans rétroaction.

1. **Contexte et états persistants** : corps, histoire, relations, ressources, dispositions, institutions et environnement.
2. **Capacités et exposition aux possibilités** : accès matériel, routes, prix, files, outils, besoins, attention et informations effectivement reçues.
3. **Représentation de la situation** : croyances, options connues, conséquences anticipées, projets et appréciations.
4. **Choix et coordination** : décision, négociation, consentement, réservation, procédure institutionnelle et arbitrage de contention.
5. **Exécution et retour** : acte daté, transport, transfert, résultats, blessure ou soin, apprentissage, révision des relations et des institutions.

Le retour de l'étape 5 modifie les états à l'événement ou au temps suivant. Les dépendances instantanées couplées sont identifiées comme composantes connexes du graphe et reçoivent un solveur ou un protocole de transaction explicite. L'ordre des colonnes ne décide pas arbitrairement de leur issue.

Trois graphes sont séparés : **attribution initiale**, **évolution**, **mesure/observation**. Une association utilisée pour produire des situations initiales plausibles n'est pas automatiquement une flèche causale autorisant une action du joueur.

## 4. Formes partagées des relations

### 4.1 Bilans et transactions

Une quantité conservée suit `état suivant = état précédent + entrées − sorties + transformations compensées`. Pour des transferts, on peut écrire Δz = Bq, où B relie chaque flux à ses contreparties. Pour les transformations, un opérateur stœchiométrique porte les changements, sous les contraintes de conservation retenues. Les connaissances, jugements et attachements n'obéissent pas à une conservation de masse ; les créances et dettes sont les deux lectures du même contrat financier.

**Pourquoi cette forme :** une régression libre de deux soldes pourrait créer de la matière ou de l'argent. On ajuste le flux constitutif une seule fois ; les deux mises à jour en découlent.

### 4.2 Flux, capacité et contention

Une demande, une offre et une capacité bornent le flux réalisé. Plusieurs demandes sur la même ressource passent par le mécanisme de réservation/allocation du lieu ou de l'institution. La file, la priorité, la date d'arrivée et les moyens de modifier l'accès sont des états du monde.

**Pourquoi :** la disponibilité n'est pas une simple préférence. Deux personnes ne reçoivent pas chacune l'objet unique parce que leurs modèles individuels l'ont prédit. Un programme d'allocation globale peut améliorer l'efficacité mais coûte plus cher et ne décrit pas nécessairement les règles sociales du lieu.

### 4.3 Dynamique avec mémoire

Les processus de récupération, fatigue, apprentissage et adaptation emploient des dynamiques bornées avec état antérieur. Une relaxation vers une cible contextuelle est une forme de base ; les états nécessaires à l'hystérésis sont conservés. Une relation linéaire en ses paramètres peut contenir des bases non linéaires des entrées.

Pour une compétence normalisée, une forme de conception admissible est :

`variation = gain(pratique, qualité, prérequis, attention) × marge_d_apprentissage − oubli(intervalle, usage) × compétence`.

**Pourquoi :** cette forme distingue acquisition, saturation et perte sans inventer une équation pour chaque compétence. Elle reste une approximation à tester. Un modèle à plusieurs traces de mémoire ou à mécanismes spécialisés représente plus de phénomènes, au prix d'états et de paramètres supplémentaires.

### 4.4 Seuils et risques temporels

Une transition de régime possède sa condition d'entrée, sa condition de sortie, son état antérieur, sa durée de confirmation et sa réfractarité si elles sont nécessaires. Pour les phénomènes représentés par un risque, un taux conditionnel non négatif est intégré au temps ; le tirage résiduel intervient dans l'attente, pas comme destin indépendant du contexte. Dans le modèle de risque retenu, la probabilité avant une durée est `1 − exp(−risque_cumulé)`.

**Pourquoi :** un événement ne doit pas devenir plus fréquent simplement parce que le moteur a choisi des pas plus courts. Les risques concurrents partagent le même état et le même calendrier, pour ne pas produire des décès ou transitions incompatibles en double.

### 4.5 Information et croyance

Les messages ont un émetteur, un contenu, une provenance, un support, une route, des permissions, un coût de traduction éventuel et une réception. Les croyances ne lisent que les observations accessibles. Une mise à jour bayésienne est possible lorsqu'un modèle de vraisemblance est défini ; sinon on retient une approximation bornée explicitement calibrée. Plusieurs copies d'une source ne sont pas comptées comme preuves indépendantes.

**Pourquoi :** cela permet rumeur, secret, falsification, erreur et enquête sans que le moteur confonde l'accusation avec le fait. L'inférence probabiliste complète coûte davantage ; une représentation limitée aux propositions pertinentes reste possible, avec erreur déclarée.

### 4.6 Décision multicritère

Le profil de décision ordinaire est compensatoire, avec conséquences anticipées selon les croyances, bénéficiaires identifiés, poids persistants, coût du changement d'intention et horizon fini. Le même opérateur permet sacrifice et trahison. Aucune priorité universelle de survie n'est imposée au moteur.

La faisabilité physique est une contrainte ; la légalité, la survie anticipée et la fidélité sont des conséquences, engagements ou doctrines selon le contexte. Une action interdite peut rester matériellement possible et sanctionnable. Un acteur peut adopter une règle lexicographique ou un refus doctrinal : c'est un état de cet acteur, non une propriété de toutes les personnes.

La mort clôt les actions du corps concerné ; elle n'efface ni contrats, ni preuves, ni héritages. La faillite économique n'est pas, par décret, une impossibilité universelle de récupération. Le moteur ne cherche pas un optimum social global.

Les options futures figurent dans les trajectoires anticipées. Une valeur d'option explicite est admise comme approximation de cette anticipation ; elle ne s'ajoute pas une seconde fois à une valeur future déjà comptée.

### 4.7 Négociation, institutions et succession

Une négociation est un échange d'offres, de contre-offres, d'engagements et de refus par les mêmes opérateurs de décision, avec temps de transmission, ressources et périmètre. Une alliance exige des actes et obligations compatibles, pas seulement la similarité identitaire.

Une succession suit la chaîne : vacance ou contestation → candidats recevables ou prétendants de fait → informations et soutiens → procédure ou conflit → attribution → capacité réelle d'exercer → reconnaissance et recours. L'éligibilité juridique et la capacité de prendre le pouvoir restent distinctes. Le nom du vainqueur n'est jamais un tirage direct de graine.

## 5. Appui empirique retenu

| Source primaire | Usage dans le modèle | Limite conservée |
| --- | --- | --- |
| INSEE Histoire de vie et Patrimoine 2023–2024 | Actifs, dettes, transferts, histoire patrimoniale et configurations de foyers | Distribution et histoire observées, pas causalité universelle richesse → personnalité. |
| INSEE EDP, mobilité intergénérationnelle | Cibles de mobilité et de dispersion entre générations | Une matrice parent–enfant est un contrôle des résultats, pas un destin individuel. |
| OCDE PIAAC 2023 | Compétences, qualifications, pratiques, formation, emploi, contexte familial | Pratique déclarée et compétence évaluée ne sont pas la même mesure ; transports entre pays à vérifier. |
| INSEE Emploi du temps | Répartition d'activités, soins aux proches, travail domestique, trajets | Employer les données effectivement publiées ; ne pas assimiler une collecte annoncée à des résultats disponibles. |
| European Social Survey | Intérêt, confiance par institution, participation et contexte social | États et associations mesurés ; carrière politique complète et effets d'intervention non identifiés par ces seuls questionnaires. |
| NIH–FDA PATH | Initiation, usages par produit, arrêt, rechute, attitudes, exposition et santé | Relations longitudinales contextuelles, pas une loi universelle de l'addiction. |
| ONU World Population Prospects | Cohortes, natalité, mortalité et migrations comme contraintes/cibles démographiques | Les projections ne sont pas des faits futurs observés. |
| FAO/OMS/UNU, besoins énergétiques | Bilan énergétique, croissance, activité, gestation et lactation | Les besoins moyens ne sont pas une constante identique pour chaque individu et chaque jour. |

Chaque relation porte séparément : type de preuve, population, dates, unité, erreur de mesure, domaine de transfert, paramètres estimés et inconnus. Une source descriptive peut aider l'initialisation sans identifier l'effet d'une action. Une hypothèse de conception reste utilisable, avec cette étiquette.

En décembre 2026, un monde initial fixé à 2030 comprend nécessairement des projections ou hypothèses. Le snapshot doit distinguer observation datée, estimation, projection et invention. Pour les personnes réelles nommées, les faits documentés ne rendent pas leur psychologie privée connue ; les valeurs cachées simulées sont identifiées comme fiction de la partie.

## 6. Attribution des valeurs initiales

### 6.1 Conserver les faits avant de remplir les inconnues

Les personnes, foyers, lieux, institutions, objets et totaux connus sont verrouillés avec provenance. Les contributions de ces objets sont soustraites des comptes restant à remplir. Une donnée absente n'est pas un zéro.

L'initialisation utilise une structure hiérarchique conditionnelle : territoire et institutions, foyers et liens, personnes, trajectoires compatibles, états courants, puis vues. Cette hiérarchie est un procédé de génération ; les causalités dynamiques restent plus riches et réciproques.

### 6.2 Calage de situations conjointes

Le choix de base est le calage entropique de modèles de foyers observés conjointement. Pour des poids de référence strictement positifs w0 et des contraintes exactes Aw=b, choisir w non négatif qui minimise :

`Σh [wh log(wh / w0h) − wh + w0h]`.

Les cibles incertaines reçoivent un intervalle admissible ou une pénalité distincte, pas une fausse égalité exacte. IPF est un cas utile pour des marges de tables ; les contraintes mixtes foyer–personne demandent le problème général. Le critère modifie le moins possible la référence au sens retenu ; il ne découvre pas une dépendance absente des données.

### 6.3 Allocation entière

Les effectifs réalisés sont entiers. Le choix de conception est une allocation stochastique sous contraintes : nombres de foyers z admissibles, pondérés par `∏h wh^zh / zh!`, sous les comptes exacts. L'échantillonnage doit respecter le support admissible ; ses approximations éventuelles sont déclarées. Le conditionnement change en général les espérances : on ne promet pas E[z]=w.

Un village de quarante habitants a exactement quarante habitants si c'est un fait donné. Il ne doit pas reproduire exactement chaque moyenne nationale. Les distributions locales fluctuent selon composition et contexte ; les totaux nationaux éventuellement imposés s'obtiennent par répartition conjointe, pas par clones proportionnels du pays.

L'échantillonnage exact de nombreuses contraintes peut être coûteux. Un solveur entier vérifie la faisabilité ; des décompositions par territoire et par foyer réduisent le problème. Une approximation ne peut modifier silencieusement les comptes exacts.

### 6.4 Valeurs résiduelles et déterminisme

Pour une variable non observée, la règle générique est un tirage conditionnel :

`X[i,k] = quantile_conditionnel(U[i,k] | parents_initialisation, cohorte, lieu, foyer)`.

U est produit par une adresse comprenant les identités immuables, le phénomène, la version et l'occurrence. Un renommage cosmétique ne le change pas. Les paramètres structurels sont partagés ; les dispositions et résidus diffèrent selon les personnes. Un résidu peut alimenter une transition conditionnelle ; il ne peut être la cause unique d'un événement observable.

Si plusieurs enquêtes n'observent pas les mêmes variables conjointement, leur fusion porte une hypothèse de couplage explicite. Un couplage d'entropie maximale peut servir de référence, accompagné d'alternatives de sensibilité. Son indépendance éventuelle est une convention d'initialisation, pas une loi sociale.

La même règle peut servir à matérialiser un individu depuis un agrégat compatible, en conditionnant sur les faits déjà engagés. Aucun fait observé, compte, parenté ou contrat n'est retiré ou redessiné pour faciliter cette matérialisation.

## 7. Optimum des relations sans loi établie

### 7.1 Un problème par sortie

Pour une sortie Y, définir avant l'ajustement : domaine, unité, parents admis, rôle de l'état antérieur, délai, modèle de mesure, cibles observées, cas de conception, contraintes dures et jeux de validation indépendants. Pendant cet ajustement, les paramètres des autres relations sont gelés. Les valeurs d'entrée sont les observations ou valeurs intermédiaires cibles de la ligne d'apprentissage, et non une occasion de modifier les relations parentes.

Les bilans exacts, identités et règles logiques ne sont pas remplacés par des régressions. Lorsqu'un même flux met à jour deux stocks, la sortie à calibrer est ce flux ; les deux stocks restent liés par le bilan.

### 7.2 Famille de fonctions choisie

Le choix par défaut est une régression explicite linéaire en paramètres, sur des bases fixées : termes affines, fonctions linéaires par morceaux, indicatrices de catégories et produits de parents autorisés par un mécanisme. Les positions des ruptures sont fixées avant l'optimisation des coefficients. Les interactions ne sont ni toutes supprimées, ni toutes générées automatiquement.

`fY(x ; θ) = Σr θr φr(x)`.

Cette famille représente seuils, saturation approchée, rendements variables et interactions tout en gardant un problème local contrôlable. Une forme plus expressive n'est essayée que si les erreurs résiduelles ou les témoins d'intervention montrent une insuffisance précise.

L'apprentissage d'équations par réseau neuronal ou régression symbolique demeure un outil de proposition hors partie : une expression obtenue doit être exportée, typée, validée et figée. L'article de Sahoo, Lampert et Martius illustre cette démarche de recherche d'équations ; il ne fournit pas les lois psychologiques de ce projet.

### 7.3 Critère sélectionné

Pour une sortie continue, minimiser sur un ensemble admissible C :

`JY(θ) = Σs ws ((fY(xs;θ) − ys) / sY)^2 + λY ||D(θ − θ0)||²`.

- ys : observations ou cibles de conception explicitement étiquetées ; un point « moyen bon » est un ancrage parmi d'autres.
- ws : poids reflétant protocole, précision et confiance de la cible, pas la force causale supposée d'une entrée.
- sY : échelle de normalisation de la sortie.
- θ0 : référence simple déclarée, qui peut encoder une hypothèse choisie.
- D : normalisation des paramètres, de rang plein.
- λY : pénalisation strictement positive ; sa sélection et celle de la famille utilisent une validation indépendante, avec préférence pour la complexité moindre à qualité comparable selon la règle de sélection déclarée.

Avec un ensemble fermé, convexe, non vide et cette pénalisation, le problème possède un optimum global unique pour les paramètres de la famille fixée. La forme du réseau et les positions de toutes ses ruptures n'ont pas pour autant été optimisées globalement. L'unicité mathématique créée par la régularisation n'est pas l'identification de la vraie loi du monde.

Pour une sortie probabiliste binaire ou catégorielle, retenir une perte propre, par défaut la perte quadratique de Brier, avec contraintes de probabilité ou de simplexe. Une variable binaire définie par une règle exacte reste une règle exacte. Une loi temporelle exige des observations de transition et de durée, avec son protocole de censure, pas seulement des états photographiés.

Les bornes valables sur tout un domaine doivent être garanties par la construction de la base ou les contraintes mathématiques. Un test sur quelques points n'est pas une preuve globale. L'ajout d'un écrêtage non linéaire dans la fonction à optimiser ne conserve pas automatiquement les garanties convexes annoncées.

### 7.4 Incidence protégée

Chaque mécanisme émetteur désigne au moins deux facteurs sémantiques non redondants. Pour chaque facteur protégé, un témoin compare deux situations admissibles dans lesquelles sa modification change l'événement final : occurrence, moment, cible ou quantité. Deux noms d'une même réserve ne constituent pas deux facteurs.

Pour un seuil τ, un témoin peut imposer `f(x−) ≤ τ − δ` et `f(x+) ≥ τ`, les deux entrées ne différant que par le facteur testé et les conséquences nécessaires de l'intervention. Dans le cas local directement représentable, ces contraintes sont linéaires en θ. δ est une marge de résolution numérique ou de conception déclarée, pas un effet empirique fabriqué.

Lorsque l'émission passe par une chaîne non linéaire, les témoins deviennent des critères d'acceptation après composition. Une fonction qui échoue n'est pas déclarée conforme. Au moins un chemin autorisé d'action du joueur doit atteindre une conséquence observable ; une variation absorbée avant l'événement ne suffit pas.

### 7.5 Identification, validation et recherche active

Un seul profil de référence ne détermine pas les pentes. Le jeu de cibles doit inclure des variations admissibles des parents, des contextes contrastés, des seuils, des cas rares pertinents et des profils secondaires indépendants. Les personnes d'un même foyer, mesures répétées et scénarios presque identiques ne sont pas répartis arbitrairement entre entraînement et validation.

Le taux d'apprentissage règle le déplacement de l'optimiseur. La force d'une influence s'exprime dans les données, contraintes, coefficients et effets marginaux ; elle n'est pas définie par le taux d'apprentissage.

Pour automatiser l'acquisition des cas manquants, retenir les situations admissibles où les fonctions encore compatibles divergent le plus, puis rechercher une observation ou demander un arbitrage ciblé. L'algorithme ne fabrique pas lui-même la vérité de validation.

Si les données manquent, l'optimiseur peut produire une fonction compatible avec les témoins et scénarios de conception. Son statut est « ajustée aux scénarios », jamais « validée par le réel ». Les alternatives admissibles et leur sensibilité sont conservées lorsque les informations ne les départagent pas.

## 8. Deux sorties traitées séparément

### 8.1 Engagement et carrière politiques

Les sorties sont distinctes : intérêt, participation datée par forme, candidature, soutien reçu, attribution d'un mandat. Leurs parents immédiats diffèrent.

Pour participer : activité politiquement pertinente connue, intérêt et identité, efficacité perçue, temps disponible, coûts, exposition au risque, obligations concurrentes, contacts et invitations. Pour être élu ou nommé : candidature ou recrutement, règles, personnes décidantes, soutiens, ressources, information transmise, procédure et possibilité d'exercer le poste.

La chaîne intergénérationnelle retenue est : ressources et droits du foyer → accès et temps de formation → apprentissages et certifications → possibilités d'emploi et revenus → réseaux et ressources mobilisables → participation/candidature → mécanisme institutionnel. Chaque flèche est locale et peut être interrompue ; la ville riche ne contient pas un futur président attribué d'avance.

Un score de présentation [0,100] peut résumer une sortie normalisée. Un seuil d'affichage à 50 reste une convention de jeu si elle est souhaitée ; il ne devient pas une loi universelle reliant richesse et pouvoir. Le modèle canonique conserve les états et actes séparés, ce qui autorise engagement local, retrait, échec, nomination et changement de régime.

### 8.2 Usage de tabac ou autre produit

Les sorties retenues sont l'usage daté, la dose, l'état d'adaptation et le manque, les tentatives d'arrêt et les rechutes. Les parents incluent disponibilité, prix et liquidité, pratiques observées, habitudes de contexte, effets anticipés, état corporel, contraintes locales et alternatives de décision.

Le score arbitraire [-10,1] et le seuil −2 peuvent coder une sortie pour l'interface ou la calibration. Ils ne remplacent pas la dose physique et la chronologie nécessaires aux coûts, intoxications, arrêt et rechute. Les lois de ces sorties sont ajustées séparément de celles de la politique ; aucune relation entre les deux n'est ajoutée par simple proximité dans l'exemple.

## 9. Contrats des interfaces facilement oubliées

- **Soin et dépendance** : besoin du bénéficiaire → demande → aidant compétent et disponible → réservation de temps/moyens → soin exécuté → effets et fatigue/coût de l'aidant. Un soin non reçu ne disparaît pas lors de l'agrégation.
- **Attention** : signal accessible → concurrence entre tâches → allocation d'attention → traitement et observation reçue → fatigue/apprentissage. L'information émise n'est pas nécessairement connue.
- **Secret, authenticité et traduction** : accès → contenu → provenance alléguée et vérifiable → transport → intelligibilité → croyance. Révélation, falsification et authentification sont des actes à coûts et délais.
- **Files** : demande avec arrivée et échéance → règle de priorité et capacité → attente/abandon/contournement → prestation ou échec. La file est visible et manipulable par des actions autorisées.
- **Réversibilité** : engagement → coût de sortie, actifs bloqués, délai et obligations → annulation ou poursuite → état résiduel et responsabilité. Une institution dissoute ne fait pas disparaître les personnes, déchets, dettes ou dossiers.
- **Rétroaction des agrégats** : les agrégats alimentent des demandes, prix, budgets, files et décisions institutionnelles ; une mesure statistique n'écrit pas directement une personnalité ou un destin individuel. Ces canaux transmettent ensuite l'effet aux personnes.

## 10. Vérifications et limites du présent livrable

Le registre fait l'objet de contrôles d'identifiants, couverture, références, séparation des autorités et présence des contrats d'initialisation/transition/vue. Ces contrôles ne prouvent pas que les parents choisis sont causalement vrais ni que les futurs du moteur divergent correctement.

L'acceptation d'une relation dans un moteur exécutable exige ensuite : conservation et unités ; domaine ; stabilité temporelle ; témoins d'incidence jusqu'à l'événement ; accès par une action admissible ; validation indépendante lorsqu'on revendique une adéquation empirique ; composition avec les autres relations sans réoptimisation implicite ; export déterministe et manifeste numérique.

La compilation finale fixe coefficients, bases, tables, arrondis, unités, versions et sérialisation. Les paramètres appris ne sont pas réentraînés pendant une partie ; les états individuels évoluent par les règles du monde. La graine, le livre d'entrées, le snapshot, la version et la politique de résolution déterminent alors le rejeu sous le contrat numérique choisi. Le déterminisme byte-exact du moteur existant n'a pas été vérifié ici.

Restent incertains : décomposition physiologique minimale, taxonomie détaillée de compétences et affects, paramètres de mesure psychologique, couplages entre enquêtes, transferabilité des relations sociales dans le temps et entre territoires, effets hors domaine lors des innovations futures. Ce sont des limites nommées du modèle retenu, pas une obligation de retarder toutes ses relations jusqu'à l'obtention d'une loi universelle.

## Sources primaires consultées

- INSEE, Histoire de vie et Patrimoine : https://www.insee.fr/fr/statistiques/8960185?sommaire=8960228
- INSEE, mobilité intergénérationnelle des revenus : https://www.insee.fr/fr/statistiques/6441712
- OCDE, PIAAC, fichiers et questionnaires : https://www.oecd.org/en/data/datasets/PIAAC-2nd-Cycle-Database.html
- OCDE, questionnaire de contexte : https://www.oecd.org/en/publications/survey-of-adult-skills-2023_3639d1e2-en/full-report/the-background-questionnaire-of-the-2023-survey-of-adult-skills_c1167d58.html
- INSEE, enquête Emploi du temps : https://www.insee.fr/fr/metadonnees/source/serie/s1224
- ESS, questionnaire round 11 : https://www.europeansocialsurvey.org/sites/default/files/2024-01/ESS%20Round%2011%20Source%20Questionnaire_FINAL_Alert%2004.pdf
- NIH–FDA, PATH : https://www.fda.gov/tobacco-products/research/fda-and-nih-study-population-assessment-tobacco-and-health
- ONU, WPP 2024, méthodologie : https://population.un.org/wpp/assets/Files/WPP2024_Methodology.pdf
- FAO/OMS/UNU, Human energy requirements : https://www.fao.org/4/Y5686E/y5686e04.htm
- Sahoo, Lampert et Martius, 2018, Learning Equations for Extrapolation and Control : https://proceedings.mlr.press/v80/sahoo18a.html
- Boyd et Vandenberghe, Convex Optimization : https://web.stanford.edu/~boyd/cvxbook/

Contexte du projet : pages Notion 35a et 35h, relues le 13 décembre 2026. La présente décision ne remplace pas les sources historiques et ne transforme pas les anciens liens documentaires variable–mécanisme en preuves causales.


## Annexe : état du registre après arbitrage

Les 158 identifiants individuels de la source sont présents : {'vue': 93, 'canonique': 60, 'instrument': 2, 'parametre': 3}. Les interfaces additionnelles sont distinguées du compte source. Le registre comporte 583 arêtes directes de conception pour ces fiches ; ce nombre ne mesure ni les interactions réelles par personne ni la causalité prouvée.

Fichiers joints : `registre_individu_arbitre.csv` (lecture par item), `registre_individu_arbitre.json` (toutes les métadonnées), `registre_individu_compact.json` (même contenu avec valeurs communes héritées), `verification_registre.json` (contrôles structurels uniquement).

### Domaines et parents retenus pour chaque identifiant individuel

| Identifiant | Autorité | Domaine retenu | Parents de transition ou de vue |
| --- | --- | --- | --- |
| individu.absorption_toxique[agent] | vue | Q>=0[masse/temps] | extension.flux_compartiment[source,destination,substance,processus] |
| individu.accessibilite_signal[modalite] | vue | RECORD[signal, limitations, aide, intelligibilité] | individu.capacite_fonctionnelle[organe] ; individu.illuminance_recue ; individu.intensite_sonore_recue ; individu.protections_effectives[exposition] ; commun.modele_mesure[capteur] |
| individu.actions_connues | vue | SET[actions et modèles de réalisation] | individu.repertoire_gestes[competence] ; individu.memoire_episodique ; individu.croyance[proposition] |
| individu.actions_physiquement_faisables | vue | SET[actions satisfaisant ressources et préconditions] | individu.capacite_fonctionnelle[organe] ; individu.mobilite_effective ; individu.stock_personnel[ressource] ; individu.temps_disponible ; individu.reservations[objet] ; individu.restrictions_mouvement ; commun.moyens_de_coercition |
| individu.actions_ratees[contexte,action] | vue | Entier non négatif. | individu.observations_disponibles ; individu.memoire_episodique ; extension.temps_physique |
| individu.actions_reussies[contexte,action] | vue | Entier non négatif. | individu.observations_disponibles ; individu.memoire_episodique ; extension.temps_physique |
| individu.actualisation_percue[delai,beneficiaire] | vue | Fonction de pondération d’un futur perçu, sans taux numérique imposé | individu.croyance[proposition] ; individu.attachement[objet] ; individu.projets_personnels ; individu.normes_interiorisees[norme] |
| individu.alias_reconnus[observateur] | vue | SET[signes identifiants reconnus par l'observateur] | individu.identites_attribuees[observateur] |
| individu.appartenances | vue | SET[collectifs, statuts, droits d'entrée et de sortie] | commun.membres[collectif] ; commun.engagements ; commun.regles_en_vigueur |
| individu.attachement[objet] | canonique | [0,1], intensité interne contextuelle ; ancrages et usage causal à calibrer, pas simple conversion d’un ordinal observé. | individu.confiance[personne,domaine] ; individu.memoire_episodique ; individu.normes_interiorisees[norme] ; individu.plasticite_attachement[objet] ; individu.projets_personnels ; individu.satisfaction_activite[acte] |
| individu.attention_disponible | vue | Q>=0[temps d'attention] | individu.etat_conscience ; individu.fatigue ; individu.charge_stress ; individu.sommeil_manquant ; individu.temps_disponible ; commun.budget_attention[decideur] |
| individu.aversion[objet] | canonique | [0,1], intensité interne contextuelle ; ancrages et usage causal à calibrer, pas simple conversion d’un ordinal observé. | individu.memoire_episodique ; individu.douleur ; individu.peur ; individu.normes_interiorisees[norme] |
| individu.aversion_incertitude | canonique | [0,1], intensité interne contextuelle ; ancrages et usage causal à calibrer, pas simple conversion d’un ordinal observé. | individu.memoire_episodique ; individu.croyance[proposition] ; individu.projets_personnels ; individu.charge_stress |
| individu.besoin_actif[besoin] | vue | ENUM[latent, actif, critique, récupération] | individu.regime_besoin[besoin] |
| individu.capacite_emission[canal] | vue | Q>=0[information/temps] | individu.capacite_fonctionnelle[organe] ; individu.competence_effective[competence] ; individu.objets_en_garde ; individu.attention_disponible ; commun.capacite_de_liaison[type] |
| individu.capacite_fonctionnelle[organe] | vue | Q>=0[unité de fonction définie par organe] | individu.integrite_organe[organe] ; individu.developpement_effectif[fonction] ; extension.composition_compartiment[compartiment,substance] ; individu.charge_pathogene[agent_variant] ; individu.temperature_centrale |
| individu.capacite_reproductive | vue | RECORD[fonctions biologiques, limitations, incertitude] | individu.developpement_effectif[fonction] ; individu.integrite_organe[organe] ; individu.date_naissance_historique ; individu.charge_toxique[agent] ; foyer_equipage.registre_soins ; extension.temps_physique |
| individu.capacite_transport[ressource] | vue | Q>=0[unité de ressource/temps] | individu.mobilite_effective ; individu.objets_en_garde ; individu.charge_portee ; commun.capacite_de_liaison[type] |
| individu.charge_pathogene[agent_variant] | canonique | Q>=0[quantité biologique spécifiée] | individu.exposition_infectieuse_cumulee[agent] ; individu.production_pathogene[agent_variant] ; individu.clairance_pathogene[agent_variant] ; individu.memoire_immunitaire[cible] |
| individu.charge_portee | vue | Q>=0[masse] | individu.objets_en_garde ; commun.composition_lot[lot,substance] ; extension.registre_localisation_garde[objet] |
| individu.charge_stress | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.peur ; individu.colere ; individu.douleur ; individu.sentiment_autonomie ; individu.sentiment_securite ; individu.reactivite_stress ; individu.part_temps_repos ; extension.adaptation_pharmacologique[agent] ; individu.charge_toxique[agent] |
| individu.charge_toxique[agent] | vue | Q>=0[masse] | extension.composition_compartiment[compartiment,substance] |
| individu.clairance_pathogene[agent_variant] | vue | Q>=0[quantité biologique/temps] | individu.charge_pathogene[agent_variant] ; individu.memoire_immunitaire[cible] ; individu.capacite_fonctionnelle[organe] ; foyer_equipage.registre_soins |
| individu.colere | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.memoire_episodique ; individu.croyance[proposition] ; individu.aversion[objet] ; individu.normes_interiorisees[norme] ; individu.charge_stress |
| individu.competence_effective[competence] | canonique | [0,1] par compétence et protocole de tâches, maîtrise latente de conception ; performances mesurées et modèle de mesure conservés séparément. | individu.vitesse_apprentissage[competence] ; individu.vitesse_oubli[competence] ; individu.attention_disponible ; extension.instruction_recue[episode,competence] ; extension.activites_executees[personne] ; individu.repertoire_gestes[competence] ; individu.actions_reussies[contexte,action] ; individu.actions_ratees[contexte,action] |
| individu.compteur_contre_factuels_valides | instrument | Entier non négatif. | Contexte initial ou instrument ; voir fiche |
| individu.compteur_evaluations_decision | instrument | Entier non négatif. | Contexte initial ou instrument ; voir fiche |
| individu.confiance[personne,domaine] | canonique | DIST[fiabilité conditionnelle dans un domaine] | individu.observations_disponibles ; individu.plasticite_confiance[relation] ; individu.promesses_rompues[relation,contexte] ; individu.promesses_tenues[relation,contexte] ; individu.provenance_croyance[proposition] |
| individu.consentement[partenaire,acte] | canonique | RECORD[accord/refus, périmètre, date, révocabilité, expiration] | individu.intention_engagee ; individu.croyance[proposition] ; individu.temps_disponible ; extension.evenements_monde |
| individu.contacts_informationnels | vue | GRAPH[émetteurs, récepteurs, canaux, droits] | commun.graphe_de_contact ; commun.messages_en_transit ; commun.graphe_de_circulation |
| individu.contacts_physiques | vue | GRAPH[personnes, lieux, modes de contact datés] | commun.graphe_de_contact ; commun.duree_de_contact[contact] ; commun.intensite_de_contact[contact] ; individu.position |
| individu.cout_changement_intention | vue | S_cout >= 0 | individu.intention_engagee ; individu.reservations[objet] ; individu.obligations ; individu.temps_disponible ; individu.croyance[proposition] |
| individu.creances_detenues | vue | SET[identifiants de contrats financiers] | commun.engagements ; commun.positions_creditrices[contrat] |
| individu.croyance[proposition] | vue | DIST[hypothèses explicitement représentées] | commun.croyances[agent,proposition] |
| individu.culpabilite | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.memoire_episodique ; individu.normes_interiorisees[norme] ; individu.croyance[proposition] ; individu.attachement[objet] |
| individu.curiosite | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.croyance[proposition] ; individu.ennui ; individu.satisfaction_activite[acte] ; individu.fatigue ; individu.projets_personnels |
| individu.date_naissance_historique | parametre | Q[temps] | Contexte initial ou instrument ; voir fiche |
| individu.debit_depenses[devise] | vue | Q>=0[monnaie/temps] | commun.ecritures_comptables ; commun.engagements ; extension.temps_physique |
| individu.debit_gains[devise] | vue | Q>=0[monnaie/temps] | commun.ecritures_comptables ; commun.engagements ; extension.temps_physique |
| individu.debit_messages[canal] | vue | Q>=0[messages/temps] | commun.messages_en_transit ; extension.evenements_monde ; extension.temps_physique |
| individu.derniere_information[objet] | vue | Q[temps de réception] | individu.observations_disponibles |
| individu.dettes_contractees | vue | SET[identifiants de contrats financiers] | commun.engagements ; commun.positions_debitrices[contrat] |
| individu.deuil_en_cours[objet] | canonique | RECORD[perte, mémoire, pratiques, état d'intégration] | individu.attachement[objet] ; individu.croyance[proposition] ; individu.memoire_episodique ; individu.contacts_informationnels ; commun.pratiques_effectives[groupe] |
| individu.developpement_effectif[fonction] | canonique | Trajectoire fonctionnelle dépendant du profil héréditaire et du milieu | extension.composition_compartiment[compartiment,substance] ; extension.temps_physique ; foyer_equipage.registre_soins ; individu.date_naissance_historique ; individu.exposition_toxique_cumulee[agent] ; individu.genotype_initial[marqueur] ; individu.integrite_organe[organe] ; individu.variantes_somatiques[tissu,marqueur] |
| individu.douleur | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.integrite_organe[organe] ; individu.charge_pathogene[agent_variant] ; extension.composition_compartiment[compartiment,substance] ; individu.charge_stress ; foyer_equipage.registre_soins |
| individu.droits_acces[objet] | vue | SET[droits typés, titulaires, périmètres, échéances] | commun.droits_reconnus ; commun.titres_exclusifs[objet,droit] ; commun.regles_en_vigueur |
| individu.duree_confirmation[transition] | vue | Q>=0[temps] | individu.developpement_effectif[fonction] ; individu.capacite_fonctionnelle[organe] ; extension.parametres_forme[forme,sortie,contexte] |
| individu.duree_dans_regime[besoin] | vue | Durée dérivée du temps physique et de la dernière transition | individu.instant_entree_regime[besoin] ; extension.temps_physique |
| individu.engagements_calendaires | vue | SET[réservations temporelles avec objet et bénéficiaire] | extension.calendrier_operations ; commun.engagements ; commun.obligations_de_soin |
| individu.ennui | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.force_habitude[contexte,action] ; individu.satisfaction_activite[acte] ; individu.projets_personnels ; individu.attention_disponible ; individu.memoire_episodique |
| individu.etat_conscience | canonique | ENUM[états fonctionnels explicités] | individu.capacite_fonctionnelle[organe] ; individu.reserve_oxygene_disponible ; individu.charge_toxique[agent] ; individu.sommeil_manquant ; extension.phase_circadienne ; foyer_equipage.registre_soins |
| individu.etat_gestation | canonique | RECORD[état, temps biologique, besoins, complications] | individu.capacite_reproductive ; individu.contacts_physiques ; extension.activites_executees[personne] ; extension.composition_compartiment[compartiment,substance] ; individu.integrite_organe[organe] ; foyer_equipage.registre_soins ; extension.temps_physique |
| individu.excretion[ressource] | vue | Q>=0[masse/temps] | extension.flux_compartiment[source,destination,substance,processus] |
| individu.exposition_infectieuse_cumulee[agent] | canonique | Q>=0[quantité biologique reçue] | individu.contacts_physiques ; commun.intensite_de_contact[contact] ; commun.duree_de_contact[contact] ; commun.concentration[cellule,substance] ; individu.protections_effectives[exposition] ; extension.temps_physique |
| individu.exposition_radiative_cumulee | canonique | Q>=0[énergie/masse] | extension.champ_radiatif[cellule,spectre] ; individu.position ; individu.protections_effectives[exposition] ; extension.temps_physique |
| individu.exposition_toxique_cumulee[agent] | canonique | Q>=0[masse absorbée] | individu.absorption_toxique[agent] ; extension.temps_physique |
| individu.fatigue | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.puissance_effort ; individu.puissance_metabolique ; individu.part_temps_repos ; individu.sommeil_manquant ; individu.charge_stress ; individu.charge_pathogene[agent_variant] |
| individu.force_habitude[contexte,action] | canonique | [0,1] par contexte et action, force persistante de conception ancrée aux choix conditionnels observés. | extension.activites_executees[personne] ; individu.memoire_episodique ; individu.satisfaction_activite[acte] ; individu.preference_activite[acte] |
| individu.genotype_initial[marqueur] | parametre | Profil héréditaire archivé; représentation complète ou approximation explicitement choisie | Contexte initial ou instrument ; voir fiche |
| individu.honte | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.identites_declarees ; individu.croyance[proposition] ; individu.normes_interiorisees[norme] ; individu.memoire_episodique |
| individu.horizon_projection | vue | Q>=0[temps] | individu.attention_disponible ; individu.projets_personnels ; individu.croyance[proposition] ; individu.repertoire_gestes[competence] ; individu.fatigue |
| individu.identifiant_personne | parametre | ID[stable et unique] | Contexte initial ou instrument ; voir fiche |
| individu.identites_attribuees[observateur] | canonique | SET[attributions détenues par chaque observateur] | commun.observations_disponibles[agent] ; commun.provenance_percue[agent,message] ; commun.messages_en_transit |
| individu.identites_declarees | canonique | SET[identifications formulées par la personne] | individu.intention_engagee ; individu.normes_interiorisees[norme] ; individu.attachement[objet] ; extension.evenements_monde |
| individu.illuminance_recue | vue | Q>=0[illuminance] | extension.champ_radiatif[cellule,spectre] ; individu.position ; individu.protections_effectives[exposition] |
| individu.inertie_revision | canonique | [0,1], intensité interne contextuelle ; ancrages et usage causal à calibrer, pas simple conversion d’un ordinal observé. | individu.memoire_episodique ; individu.provenance_croyance[proposition] ; individu.normes_interiorisees[norme] |
| individu.ingestion[ressource] | vue | Q>=0[masse/temps] | extension.activites_executees[personne] ; commun.composition_lot[lot,substance] |
| individu.instant_entree_regime[besoin] | vue | Temps physique du dernier événement valide de transition | extension.evenements_monde |
| individu.integrite_organe[organe] | canonique | [0,1], avec numérateur, dénominateur, période et sens déclarés ; fractions de temps compatibles avec les chevauchements autorisés. | individu.charge_toxique[agent] ; individu.charge_pathogene[agent_variant] ; individu.exposition_radiative_cumulee ; extension.composition_compartiment[compartiment,substance] ; foyer_equipage.registre_soins ; extension.evenements_monde |
| individu.intensite_sonore_recue | vue | Q>=0[puissance/surface] | extension.champ_acoustique[cellule,frequence] ; individu.position ; individu.protections_effectives[exposition] |
| individu.intention_engagee | canonique | RECORD[action, objectif, réservations, conditions de révision] | individu.actualisation_percue[delai,beneficiaire] ; individu.aversion_incertitude ; individu.cout_changement_intention ; individu.culpabilite ; individu.force_habitude[contexte,action] ; individu.honte ; individu.joie ; individu.modele_consequences[action] ; individu.plans_percus_faisables ; individu.poids_attachement ; individu.poids_autonomie ; individu.poids_confort ; individu.poids_curiosite ; individu.poids_devoir ; individu.poids_equite ; individu.poids_identite ; individu.poids_reciprocite ; individu.poids_statut ; individu.poids_survie |
| individu.itineraire_engage | canonique | PATH[graphe de circulation, étapes et réservations] | individu.intention_engagee ; individu.plans_percus_faisables ; commun.graphe_de_circulation ; individu.reservations[objet] |
| individu.joie | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.satisfaction_activite[acte] ; individu.attachement[objet] ; individu.memoire_episodique ; individu.projets_personnels |
| individu.latence_message[canal] | vue | Q>=0[temps] | commun.delai_de_propagation[transfert] ; commun.delai_de_file[demande] ; commun.delai_de_service[operation] |
| individu.legitimite_procedure[institution] | vue | S_jugement ordonné | commun.legitimite[institution,public,critere] |
| individu.legitimite_resultat[institution] | vue | S_jugement ordonné | commun.legitimite[institution,public,critere] |
| individu.liens_dependance | vue | GRAPH[aidant, dépendant, fonction, échéance] | commun.reseau_de_dependance_de_soin ; commun.obligations_de_soin ; commun.engagements ; foyer_equipage.graphe_parentalite |
| individu.mandats | vue | SET[pouvoirs délégués, délégant, portée, expiration] | commun.mandats ; commun.procedure_de_succession ; commun.procedure_de_revocation |
| individu.masse_tissus[tissu] | vue | Q>=0[masse] | extension.composition_compartiment[compartiment,substance] |
| individu.memoire_episodique | canonique | Ensemble de souvenirs avec contenu, source, contexte, date perçue et incertitude | individu.observations_disponibles ; individu.provenance_croyance[proposition] ; individu.attention_disponible ; individu.etat_conscience |
| individu.memoire_immunitaire[cible] | canonique | MAP[cible, état de réponse typé] | individu.exposition_infectieuse_cumulee[agent] ; individu.charge_pathogene[agent_variant] ; foyer_equipage.registre_soins ; individu.developpement_effectif[fonction] ; extension.temps_physique |
| individu.menaces_recues | vue | SET[émetteur, objet, conditions, message, réception, preuves] | individu.observations_disponibles ; individu.provenance_croyance[proposition] |
| individu.milieu_respire | vue | ID[compartiment atmosphérique ou dispositif] | individu.position ; individu.objets_en_garde ; individu.protections_effectives[exposition] ; extension.registre_localisation_garde[objet] |
| individu.mobilite_effective | vue | RECORD[actions de déplacement réalisables, aides requises] | individu.capacite_fonctionnelle[organe] ; individu.fatigue ; individu.douleur ; individu.charge_portee ; individu.protections_effectives[exposition] ; commun.graphe_de_circulation ; individu.restrictions_mouvement |
| individu.modele_consequences[action] | vue | DIST[trajectoires perçues, conditionnées par l'information accessible] | individu.croyance[proposition] ; individu.provenance_croyance[proposition] ; individu.repertoire_gestes[competence] ; individu.memoire_episodique ; individu.force_habitude[contexte,action] ; individu.horizon_projection ; individu.attention_disponible |
| individu.nom_civil | canonique | STRING[forme reconnue dans un registre] | individu.identifiant_personne ; commun.regles_en_vigueur ; extension.evenements_monde |
| individu.normes_interiorisees[norme] | canonique | Ensemble de règles reconnues, exceptions, attachements et anticipations de sanctions | individu.observations_disponibles ; individu.memoire_episodique ; individu.confiance[personne,domaine] ; commun.pratiques_effectives[groupe] |
| individu.objets_en_garde | vue | SET[identifiants d'instances matérielles] | extension.registre_localisation_garde[objet] |
| individu.obligations | vue | SET[contrats et règles avec débiteur, bénéficiaire, portée] | commun.engagements ; commun.obligations_de_soin ; commun.regles_en_vigueur |
| individu.observations_disponibles | vue | SET[mesure, valeur, unité, source, réception, précision] | commun.observations_disponibles[agent] |
| individu.part_temps_apprentissage | vue | [0,1], avec numérateur, dénominateur, période et sens déclarés ; fractions de temps compatibles avec les chevauchements autorisés. | extension.activites_executees[personne] ; extension.temps_physique |
| individu.part_temps_contact[relation] | vue | [0,1], avec numérateur, dénominateur, période et sens déclarés ; fractions de temps compatibles avec les chevauchements autorisés. | commun.duree_de_contact[contact] ; commun.graphe_de_contact ; extension.temps_physique |
| individu.part_temps_repos | vue | [0,1], avec numérateur, dénominateur, période et sens déclarés ; fractions de temps compatibles avec les chevauchements autorisés. | extension.activites_executees[personne] ; extension.temps_physique |
| individu.part_temps_soin_donne | vue | [0,1], avec numérateur, dénominateur, période et sens déclarés ; fractions de temps compatibles avec les chevauchements autorisés. | extension.activites_executees[personne] ; extension.temps_physique |
| individu.part_temps_soin_recu | vue | [0,1], avec numérateur, dénominateur, période et sens déclarés ; fractions de temps compatibles avec les chevauchements autorisés. | extension.activites_executees[personne] ; extension.temps_physique |
| individu.part_temps_travail | vue | [0,1], avec numérateur, dénominateur, période et sens déclarés ; fractions de temps compatibles avec les chevauchements autorisés. | extension.activites_executees[personne] ; extension.temps_physique |
| individu.peur | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.croyance[proposition] ; individu.menaces_recues ; individu.modele_consequences[action] ; individu.charge_stress |
| individu.plans_percus_faisables | vue | Ensemble de plans compatibles avec les croyances et moyens connus de la personne | individu.actions_connues ; individu.croyance[proposition] ; individu.projets_personnels ; individu.repertoire_gestes[competence] |
| individu.plasticite_attachement[objet] | vue | Q>=0[temps^-1] | individu.attachement[objet] ; individu.deuil_en_cours[objet] ; individu.memoire_episodique ; individu.charge_stress |
| individu.plasticite_confiance[relation] | vue | Q>=0[temps^-1] | individu.confiance[personne,domaine] ; individu.provenance_croyance[proposition] ; individu.memoire_episodique |
| individu.poids_attachement | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.attachement[objet] ; individu.deuil_en_cours[objet] ; individu.memoire_episodique |
| individu.poids_autonomie | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.sentiment_autonomie ; individu.projets_personnels ; individu.memoire_episodique |
| individu.poids_confort | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.douleur ; individu.fatigue ; individu.preference_sensorielle[modalite] ; individu.memoire_episodique |
| individu.poids_curiosite | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.curiosite ; individu.projets_personnels ; individu.memoire_episodique |
| individu.poids_devoir | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.normes_interiorisees[norme] ; individu.obligations ; individu.memoire_episodique |
| individu.poids_equite | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.sensibilite_iniquite ; individu.normes_interiorisees[norme] ; individu.memoire_episodique |
| individu.poids_identite | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.identites_declarees ; individu.normes_interiorisees[norme] ; individu.memoire_episodique |
| individu.poids_reciprocite | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.confiance[personne,domaine] ; individu.promesses_tenues[relation,contexte] ; individu.promesses_rompues[relation,contexte] ; individu.memoire_episodique |
| individu.poids_statut | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.croyance[proposition] ; individu.identites_declarees ; individu.normes_interiorisees[norme] ; individu.memoire_episodique |
| individu.poids_survie | canonique | Importance persistante réelle non négative ; somme des importances strictement positive ; poids de décision normalisés dérivés. | individu.peur ; individu.projets_personnels ; individu.memoire_episodique ; individu.charge_stress |
| individu.position | canonique | COORD[référentiel spatiotemporel déclaré] | individu.itineraire_engage ; individu.mobilite_effective ; commun.graphe_de_circulation ; commun.occupation_de_liaison[type] ; extension.calendrier_operations |
| individu.preference_activite[acte] | canonique | [-1,1], échelle interne signée de préférence/évaluation, contexte et ancrages déclarés. | individu.satisfaction_activite[acte] ; individu.memoire_episodique ; individu.force_habitude[contexte,action] ; individu.attachement[objet] |
| individu.preference_sensorielle[modalite] | canonique | [-1,1], échelle interne signée de préférence/évaluation, contexte et ancrages déclarés. | individu.memoire_episodique ; individu.douleur ; individu.accessibilite_signal[modalite] |
| individu.pression_locale | vue | Q>=0[pression] | individu.position ; individu.milieu_respire ; commun.pression[cellule] |
| individu.preuves_disponibles | vue | SET[observations et artefacts avec provenance] | individu.observations_disponibles ; individu.objets_en_garde ; commun.sauvegardes_verifiables |
| individu.production_pathogene[agent_variant] | vue | Q>=0[quantité biologique/temps] | individu.charge_pathogene[agent_variant] ; individu.capacite_fonctionnelle[organe] ; individu.memoire_immunitaire[cible] ; extension.composition_compartiment[compartiment,substance] |
| individu.projets_personnels | canonique | Ensemble d’objectifs, bénéficiaires, horizons, plans et critères de révision | individu.croyance[proposition] ; individu.attachement[objet] ; individu.normes_interiorisees[norme] ; individu.identites_declarees ; individu.memoire_episodique |
| individu.promesses_rompues[relation,contexte] | vue | Entier non négatif. | individu.observations_disponibles ; individu.memoire_episodique ; extension.temps_physique |
| individu.promesses_tenues[relation,contexte] | vue | Entier non négatif. | individu.observations_disponibles ; individu.memoire_episodique ; extension.temps_physique |
| individu.protections_effectives[exposition] | vue | RECORD[moyens, couverture, limites, disponibilité et durée] | individu.objets_en_garde ; commun.integrite[actif,fonction] ; individu.position ; extension.activites_executees[personne] |
| individu.provenance_croyance[proposition] | canonique | GRAPH[sources, observations, dépendances] | commun.observations_disponibles[agent] ; commun.provenance_percue[agent,message] ; commun.messages_en_transit |
| individu.puissance_effort | vue | Q>=0[énergie/temps] | extension.activites_executees[personne] ; individu.charge_portee ; individu.capacite_fonctionnelle[organe] ; individu.position |
| individu.puissance_metabolique | vue | Q>=0[énergie/temps] | extension.composition_compartiment[compartiment,substance] ; individu.capacite_fonctionnelle[organe] ; individu.temperature_centrale ; individu.puissance_effort ; extension.phase_circadienne |
| individu.reactivite_stress | canonique | [0,1], intensité interne contextuelle ; ancrages et usage causal à calibrer, pas simple conversion d’un ordinal observé. | individu.charge_stress ; individu.memoire_episodique ; individu.sommeil_manquant ; individu.developpement_effectif[fonction] |
| individu.refractarite_restante[transition] | vue | Durée ou condition de récupération restante, selon le processus | individu.instant_entree_regime[besoin] ; individu.integrite_organe[organe] ; foyer_equipage.registre_soins ; extension.temps_physique |
| individu.regime_besoin[besoin] | canonique | Énumération de régimes avec mémoire du dernier franchissement | individu.reserve_eau_corporelle ; individu.reserve_substrats[nutriment] ; individu.reserve_oxygene_disponible ; individu.sommeil_manquant ; individu.temperature_centrale ; individu.seuil_besoin_entree[besoin] ; individu.seuil_besoin_sortie[besoin] ; individu.duree_confirmation[transition] |
| individu.repertoire_gestes[competence] | canonique | GRAPH[opérations, préconditions, gestes, observations] | individu.observations_disponibles ; individu.memoire_episodique ; extension.instruction_recue[episode,competence] ; extension.activites_executees[personne] |
| individu.reputation[observateur,domaine] | vue | RECORD[jugement, preuves, incertitude, date] | commun.reputation[source,public,domaine] |
| individu.reservations[objet] | vue | SET[demandes, allocations, fenêtres, priorités] | commun.graphe_de_contention ; commun.droits_de_reservation ; extension.calendrier_operations |
| individu.reserve_eau_corporelle | vue | Q>=0[masse] | extension.composition_compartiment[compartiment,substance] |
| individu.reserve_energie_metabolique | vue | Q>=0[énergie] | extension.composition_compartiment[compartiment,substance] ; individu.capacite_fonctionnelle[organe] ; commun.lois_physiques_retenues |
| individu.reserve_micronutriments[nutriment] | vue | Q>=0[masse] | extension.composition_compartiment[compartiment,substance] |
| individu.reserve_oxygene_disponible | vue | Q>=0[quantité de matière] | extension.composition_compartiment[compartiment,substance] ; individu.capacite_fonctionnelle[organe] ; commun.lois_physiques_retenues |
| individu.reserve_substrats[nutriment] | vue | Q>=0[masse] | extension.composition_compartiment[compartiment,substance] |
| individu.restrictions_mouvement | vue | SET[autorité ou agent imposant, périmètre, moyen effectif, recours] | polity_colonie.restrictions_de_circulation ; commun.moyens_de_coercition ; commun.graphe_de_circulation ; extension.evenements_monde |
| individu.satisfaction_activite[acte] | canonique | [-1,1], échelle interne signée de préférence/évaluation, contexte et ancrages déclarés. | individu.preference_activite[acte] ; individu.projets_personnels ; individu.attachement[objet] ; individu.memoire_episodique ; individu.croyance[proposition] |
| individu.secrets_connus[proposition] | vue | Relation personne-contenu-source-périmètre de divulgation perçu | individu.croyance[proposition] ; individu.provenance_croyance[proposition] ; individu.observations_disponibles ; commun.droits_reconnus |
| individu.sensibilite_iniquite | canonique | [0,1], intensité interne contextuelle ; ancrages et usage causal à calibrer, pas simple conversion d’un ordinal observé. | individu.normes_interiorisees[norme] ; individu.memoire_episodique ; individu.croyance[proposition] |
| individu.sentiment_autonomie | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.plans_percus_faisables ; individu.memoire_episodique ; individu.intention_engagee ; individu.croyance[proposition] |
| individu.sentiment_securite | canonique | [0,1], intensité interne de conception avec ancrages de mesure explicites ; ne revendique pas une échelle naturelle universelle. | individu.croyance[proposition] ; individu.menaces_recues ; individu.confiance[personne,domaine] ; individu.memoire_episodique |
| individu.seuil_besoin_entree[besoin] | vue | Q[unité de la variable de besoin] | individu.developpement_effectif[fonction] ; individu.capacite_fonctionnelle[organe] ; extension.composition_compartiment[compartiment,substance] ; extension.parametres_forme[forme,sortie,contexte] |
| individu.seuil_besoin_sortie[besoin] | vue | Q[unité de la variable de besoin] | individu.developpement_effectif[fonction] ; individu.capacite_fonctionnelle[organe] ; extension.composition_compartiment[compartiment,substance] ; extension.parametres_forme[forme,sortie,contexte] |
| individu.seuil_confiance_action[acte] | vue | Frontière contextuelle de décision ; un scalaire dans l’unité du signal seulement dans un contexte où cette réduction est valide. | individu.modele_consequences[action] ; individu.plans_percus_faisables ; individu.cout_changement_intention ; individu.confiance[personne,domaine] ; individu.attachement[objet] ; individu.normes_interiorisees[norme] |
| individu.seuil_danger_entree[fonction] | vue | Q[unité de la fonction] | individu.developpement_effectif[fonction] ; individu.capacite_fonctionnelle[organe] ; extension.composition_compartiment[compartiment,substance] ; extension.parametres_forme[forme,sortie,contexte] |
| individu.seuil_danger_sortie[fonction] | vue | Q[unité de la fonction] | individu.developpement_effectif[fonction] ; individu.capacite_fonctionnelle[organe] ; extension.composition_compartiment[compartiment,substance] ; extension.parametres_forme[forme,sortie,contexte] |
| individu.seuil_refus[acte] | vue | Frontière contextuelle de décision ; un scalaire dans l’unité du signal seulement dans un contexte où cette réduction est valide. | individu.modele_consequences[action] ; individu.plans_percus_faisables ; individu.cout_changement_intention ; individu.confiance[personne,domaine] ; individu.attachement[objet] ; individu.normes_interiorisees[norme] |
| individu.seuil_rupture_relation[relation] | vue | Frontière contextuelle de décision ; un scalaire dans l’unité du signal seulement dans un contexte où cette réduction est valide. | individu.modele_consequences[action] ; individu.plans_percus_faisables ; individu.cout_changement_intention ; individu.confiance[personne,domaine] ; individu.attachement[objet] ; individu.normes_interiorisees[norme] |
| individu.solde_compte[devise] | vue | Q[unité monétaire de la devise] | commun.ecritures_comptables ; commun.titres_exclusifs[objet,droit] |
| individu.sommeil_manquant | canonique | Q>=0[temps] | individu.part_temps_repos ; individu.etat_conscience ; individu.puissance_effort ; extension.phase_circadienne ; individu.date_naissance_historique ; extension.temps_physique |
| individu.statut_juridique | canonique | RECORD[juridiction, qualités, capacités, restrictions] | commun.regles_en_vigueur ; commun.perimetre_juridique[institution] ; commun.decisions_non_executees ; individu.position ; extension.evenements_monde |
| individu.stock_personnel[ressource] | vue | Q>=0[unité canonique de la ressource] | commun.inventaire_physique[bien,lieu] ; commun.droits_reconnus ; commun.titres_exclusifs[objet,droit] ; extension.registre_localisation_garde[objet] |
| individu.temperature_centrale | vue | Q>=0[température absolue] | extension.energie_thermique[compartiment] ; extension.composition_compartiment[compartiment,substance] ; commun.lois_physiques_retenues |
| individu.temperature_locale | vue | Q>=0[température absolue] | individu.position ; commun.temperature[cellule] |
| individu.temps_deliberation | vue | Q>=0[temps] | individu.actions_connues ; individu.attention_disponible ; individu.force_habitude[contexte,action] ; individu.intention_engagee ; extension.calendrier_operations |
| individu.temps_disponible | vue | Q>=0[temps] | individu.engagements_calendaires ; extension.calendrier_operations ; individu.etat_conscience ; extension.temps_physique |
| individu.variantes_somatiques[tissu,marqueur] | canonique | Ensemble ou distribution de variants dans les cellules représentées | individu.genotype_initial[marqueur] ; individu.exposition_radiative_cumulee ; individu.exposition_toxique_cumulee[agent] ; individu.integrite_organe[organe] ; extension.temps_physique |
| individu.vitesse_apprentissage[competence] | vue | Q>=0[temps^-1] | individu.competence_effective[competence] ; individu.fatigue ; individu.developpement_effectif[fonction] ; individu.capacite_fonctionnelle[organe] ; extension.parametres_forme[forme,sortie,contexte] |
| individu.vitesse_oubli[competence] | vue | Q>=0[temps^-1] | individu.competence_effective[competence] ; individu.memoire_episodique ; extension.activites_executees[personne] ; extension.temps_physique ; extension.parametres_forme[forme,sortie,contexte] |

### Interfaces supplémentaires de formation, économie, politique, usage et réversibilité

| Identifiant | Domaine | Parents | Finalité |
| --- | --- | --- | --- |
| interface.parcours_formation[personne] | Épisodes datés d’inscription, instruction, pratique et achèvement ; contenus, durées et conditions. | extension.instruction_recue[episode,competence] ; extension.activites_executees[personne] | Expose la formation réellement reçue ; ne confond pas l’offre territoriale et l’apprentissage. |
| interface.certifications[personne] | Titres, autorité émettrice, date, domaine, preuve, validité et reconnaissance par institution. | individu.preuves_disponibles ; commun.mandats ; extension.evenements_monde | Vue des actes d’attestation ; la compétence est distincte du titre, et la reconnaissance dépend de la procédure. |
| interface.emplois_et_contrats[personne] | Relations personne–poste–contrat, durée, obligations, rémunération et moyens. | ville.emplois_offerts[competence] ; commun.contrat_conditionnel ; commun.engagements ; extension.activites_executees[personne] | Spécialisation des contrats et épisodes de travail, sans second contrat autonome. |
| interface.revenus_par_source[personne,devise,periode] | Flux effectivement reçus, ventilés par origine ; devise par durée. | individu.debit_gains[devise] ; commun.contrat_conditionnel ; extension.evenements_monde | Vue ventilée des paiements comptabilisés ; revenu attendu et revenu reçu ne se confondent pas. |
| interface.ressources_controlables[personne] | Objets, liquidités, droits mobilisables, obligations et restrictions. | individu.solde_compte[devise] ; individu.droits_acces[objet] ; individu.objets_en_garde ; individu.dettes_contractees | Décrit possibilités économiques sans score global de richesse causale. |
| interface.opportunites_connues[personne,type] | Possibilités connues avec conditions, distance, délais, prix, concurrence et capacité. | individu.observations_disponibles ; individu.actions_connues ; individu.plans_percus_faisables | L’accès initial dépend du lieu et du foyer ; l’accès futur passe par information, transport et contraintes réelles. |
| interface.interet_politique[personne,domaine] | [0,1], vue de conception ancrée au domaine et au questionnaire de mesure. | individu.preference_activite[acte] ; individu.projets_personnels ; individu.croyance[proposition] ; individu.identites_declarees | Dimension distincte de participation, efficacité et détention d’un mandat. |
| interface.efficacite_politique_percue[personne,acte,institution] | Distribution de conséquences politiques perçues ; [0,1] pour la probabilité d’un effet nommé. | individu.modele_consequences[action] ; individu.croyance[proposition] | Jugement de la personne, qui peut être erroné ; pas pouvoir objectif. |
| interface.participation_politique[personne,forme,periode] | Actes datés, durée, coûts et engagements par forme de participation. | extension.activites_executees[personne] ; commun.engagements | Sortie d’activité, sans obligation de candidater ni destin de carrière. |
| interface.candidatures[personne,poste] | Demandes/actes de candidature datés, recevabilité et état de procédure. | commun.engagements ; extension.evenements_monde ; commun.procedure_de_succession | Vue du registre de procédure ; candidater ne suffit pas à obtenir le poste. |
| interface.eligibilite[personne,poste] | Décision juridique contextualisée avec motifs, autorité, date et recours. | individu.statut_juridique ; individu.preuves_disponibles ; commun.procedure_de_succession | Recevabilité sous une règle ; distincte de la prise de pouvoir matérielle. |
| interface.soutiens_politiques[candidat,public] | Engagements, ressources promises et opinions datées par détenteur. | polity_colonie.soutien_a_la_succession[candidat,public] ; commun.engagements | Vue des soutiens et de leur incertitude, pas une ressource magique attribuée au candidat. |
| interface.mandats_occupes[personne,poste] | Actes d’attribution et d’exercice de pouvoirs datés. | commun.mandats ; extension.activites_executees[personne] | Mandats issus d’une procédure/conflit puis de l’exercice réel ; poste vacant explicitement possible. |
| interface.etat_usage[personne,produit] | Jamais utilisé, usage dans une période déclarée, arrêt déclaré/en cours, rechute ; catégories liées aux épisodes et au protocole. | extension.activites_executees[personne] ; individu.projets_personnels ; individu.force_habitude[contexte,action] | Classification d’histoire d’usage ; aucune constante biologique universelle de durée n’est inventée. |
| interface.dose_usage[personne,produit,periode] | Quantité effectivement consommée par voie et période, dans l’unité du produit/substance. | extension.activites_executees[personne] ; extension.flux_compartiment[source,destination,substance,processus] | La dose relie achat, stock, ingestion/inhalation et charge corporelle ; quantité comptée une seule fois. |
| interface.manque[personne,agent] | [0,1] ou vecteur de symptômes avec mesures ancrées ; modèle de conception pharmacodynamique. | extension.adaptation_pharmacologique[agent] ; extension.composition_compartiment[compartiment,substance] ; extension.activites_executees[personne] ; extension.temps_physique | Sortie biologique conditionnelle à l’adaptation et à l’exposition ; ne confond pas habitude et dépendance. |
| interface.tentatives_arret[personne,produit] | Projets et actes d’arrêt datés, conditions, soutien et issue observée. | individu.projets_personnels ; extension.activites_executees[personne] ; extension.evenements_monde | L’arrêt a une histoire et peut être suivi de reprise ; aucun reroll de personnalité. |
| interface.exposition_sociale_usage[personne,produit,periode] | Observations reçues d’usages, messages et normes, avec provenance, période et réseau. | individu.observations_disponibles ; individu.contacts_physiques ; individu.contacts_informationnels ; individu.provenance_croyance[proposition] | Seule la pratique connue ou reçue influence la représentation de l’agent. |
| interface.reversibilite[action] | Conditions d’annulation, délai, coûts, actifs libérables, effets persistants et responsables. | commun.engagements ; commun.contrat_conditionnel ; extension.calendrier_operations ; individu.modele_consequences[action] | Distingue possibilité matérielle d’annuler, permission, et croyance sur la réversibilité. |
| interface.valeur_option[action] | Différence d’utilité anticipée liée aux possibilités futures, horizon et croyances déclarés. | individu.modele_consequences[action] ; individu.projets_personnels ; individu.actualisation_percue[delai,beneficiaire] | Approximation explicite seulement ; ne pas compter deux fois une valeur future déjà comprise dans la trajectoire. |

### Contrats d’interaction entre interfaces

| Contrat | Étapes | Délais | Entrées du joueur | Événements |
| --- | --- | --- | --- | --- |
| R.consommer | demander/réserver → obtenir/acheminer → consommer → absorber et comptabiliser | Attente, transport, acte et absorption. | acquérir ; rationner ; réparer accès ; consommer | consommation ; privation ; variation de réserve |
| R.contention | déposer demandes → évaluer capacités et règle → allouer ou refuser → notifier puis exécuter | Arrivée, file, notification et durée d’occupation. | réserver ; négocier ; augmenter capacité ; modifier règle avec mandat | allocation ; refus ; attente ; abandon |
| R.canal | mettre en file → transporter sur route → interrompre/rétablir si état du canal change → livrer/échouer | Somme des transmissions, attentes et traductions. | émettre ; couper ; réparer ; changer route | message reçu ; rupture ; retard |
| R.croyance | recevoir → examiner provenance et dépendances → traiter avec attention → réviser et mémoriser | Réception, vérification, traduction et traitement. | informer ; enquêter ; falsifier ; authentifier ; former | croyance révisée ; accusation ; information rejetée |
| R.attachement | interaction ou perte reçue → évaluation contextualisée → mise à jour persistante → révision des projets | Temps partagé, perception et dynamique d’adaptation. | aider ; tenir une promesse ; partir ; se réconcilier | lien renforcé ; rupture ; deuil ; engagement |
| R.soin | demander → allouer aidant et moyens → réaliser soin → recevoir effet et charge de l’aidant | Attente, déplacement, soin et réponse biologique. | soigner ; organiser relève ; former ; fournir matériel | soin reçu ; besoin non couvert ; récupération ; épuisement |
| R.apprendre | accéder au contenu → consacrer pratique/attention → recevoir retour → mettre à jour maîtrise et mémoire | Accès, pratique, consolidation et intervalle d’oubli. | enseigner ; s’exercer ; financer ; rendre du temps disponible | compétence modifiée ; tâche réussie/ratée |
| R.travailler | candidater/négocier → engager ressources → produire tâche → vérifier et payer | Recrutement, trajet, travail et échéance de paiement. | candidater ; former ; recruter ; négocier ; investir | contrat ; production ; paiement ; impayé |
| R.politique | connaître occasion → comparer projets et risques → s’engager → exécuter acte | Information, organisation, déplacement et action. | participer ; organiser ; diffuser ; financer ; retirer soutien | participation ; candidature ; retrait |
| R.succession | vacance/contestation → admission des candidatures → mobilisation et information → procédure ou conflit → attribution → exercice et recours | Calendrier, mobilisation, transmissions, procédure et prise de fonction. | candidater ; voter selon droit ; négocier alliance ; contester ; exercer mandat | vacance ; désignation ; usurpation ; échec de prise de fonction |
| R.usage_produit | occasion et accès → arbitrage d’activité → achat/obtention → usage ou abstention → effet et adaptation | Accès, acte, absorption et adaptation. | consommer ; modifier contexte ; chercher soutien ; cesser ; modifier disponibilité avec autorité | usage ; abstinence ; tentative d’arrêt ; rechute |
| R.contagion | émission → transport/contact → réception de dose → établissement/élimination → réponse et symptômes | Contact, transport et évolution biologique. | réduire contact ; ventiler ; protéger ; soigner | exposition ; infection ; guérison ; séquelles |
| R.decision | construire options connues → évaluer conséquences et critères → choisir → engager ou renégocier → tenter exécution | Délibération, coordination, réservation et exécution. | agir selon primitives ; modifier moyens et informations ; proposer accord | engagement ; sacrifice ; trahison ; échec |
| R.norme_et_institution | recevoir expérience institutionnelle → évaluer selon identité et norme → réviser soutien ou maintenir doctrine → agir et transmettre | Expérience, perception, révision et organisation. | coopérer ; contester ; quitter ; réformer selon mandat ; révéler preuve | obéissance ; défection ; alliance ; persistance sous-optimale |
| R.reversibilite | évaluer sortie → consentir/contester annulation → libérer ce qui peut l’être → compenser et conserver responsabilités | Préavis, négociation, restitution et procédures. | annuler ; assurer ; différer ; démanteler ; transférer responsabilité | annulation ; engagement maintenu ; dette résiduelle ; option perdue |
