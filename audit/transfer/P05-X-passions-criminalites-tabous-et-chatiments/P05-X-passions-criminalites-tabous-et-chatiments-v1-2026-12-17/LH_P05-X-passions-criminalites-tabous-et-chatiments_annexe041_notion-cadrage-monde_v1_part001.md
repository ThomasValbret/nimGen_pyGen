# 35 — Prompt : variables et interactions d'un monde jouable à toute échelle

Source : https://app.notion.com/p/43470f92670b81ef80f7ed50c66856b3
Révision : 2026-12-14T02:25:32.719Z

Rédigé le 12 décembre 2026 à la demande de Quentin, pour produire la spécification complète des variables et interactions du monde (réponse et complément de spécification disponibles dans la sous-page 35a ; propositions non adoptées, moteur non audité). Le socle des contraintes vient de la conversation du jour : axiome d'incidence, invariants, 2030 réel, échelles arbitraires, refus de l'optimalité comme critère d'émergence. Le prompt est à donner tel quel.

```javascript
PROMPT — Variables nommées et interactions d'un monde jouable à toute échelle

Contexte. Un moteur de monde procédural existe : déterministe byte-exact, une partie est tirée et le reste émerge (besoins en stocks/flux/seuils/hystérésis, organes et expositions, chaîne sociale, graphes de contact et de contention, calendriers d'événements, deux horloges, régime différé). Il est une preuve d'existence, pas une référence : tout peut être reconstruit, les mécaniques actuelles ne sont ni mathématiquement optimales ni complètes en nombre. L'univers est le nôtre : conditions initiales réelles de 2030 (villes, maladies, technologies, tensions et personnes nommées, valeurs sourcées), sans FTL, latence matérielle, échelles de temps arbitraires (un ou deux siècles simulés doivent être jouables).

Question. Dans un monde où la granularité doit rendre chaque couche intéressante à jouer pour elle-même, de l'individu à l'espèce (individu, foyer/équipage, village/îlot, ville, polity/colonie, espèce), quelles sont les variables nommées attendues pour rendre le jeu intéressant, et quelles doivent être les interactions ?

Axiome d'incidence. Aucun événement observable ne doit être une fonction directe d'une valeur tirée de la graine : tout événement doit résulter de l'interaction d'au moins deux valeurs, tirées ou d'état ; sinon les actions du joueur n'ont aucune incidence. Corollaire : toute variable nommée doit participer à au moins une chaîne d'interactions par laquelle une action du joueur peut changer la suite du monde ; une variable sans point d'incidence est décorative et doit être signalée comme telle. L'entrée du joueur est une perturbation exogène inscrite au journal des entrées (le livre), jamais dans la graine.

Livrables :

1. Variables nommées, par couche. Pour chaque couche, l'énumération par famille : dispositions tirées, stocks, flux, seuils et hystérésis, topologie et capacités des graphes (contact, contention, circulation), monnaies de décision, institutions et légitimité, environnement, observables et compteurs. Pour chaque variable : nom, domaine, couche, dérivation (tirée ou d'état), et interaction de participation. L'exhaustivité en nombre prime sur l'élégance : vérifier les familles manquantes du moteur actuel (attachement et ses objets, contagion, climat, démographie, information et croyance, droit, monnaie et dette, énergie, matière, savoir et savoir-faire, identité et réputation) et ajouter celles que l'énumération elle-même révèle.

2. Interactions. Pour chaque interaction : variables liées, arité, longueur en étapes (une interaction peut être une chaîne de nombre arbitraire d'étapes, chacune testable), événements émis, délai de propagation de l'effet (rien n'est instantané à l'échelle du monde : le transport fait partie de l'interaction), et points d'entrée du joueur. Couvrir au minimum : la contention (exclusion sur objet rare), la rupture de canal, la conversion entre régimes, la transmission (contagion, information, dette), la négociation et l'alliance (intérêt, échange, identité, périmètre), la sélection entre institutions (y compris la survie sous-optimale par doctrine), la décision multicours (survie, confort, attachement : le sacrifice et la trahison doivent tous deux être atteignables par la même formule), et le franchissement de seuil. Vérifier couche par couche que le joueur y dispose d'interactions à incidence.

3. Invariants. L'agrégat du fin redonne le grossier ; conservation de ce qui ne doit pas exister en double exemplaire (une instance active au plus, les dettes s'annulent entre débit et crédit) ; le livre est append-only ; déterminisme byte-exact pour une graine et un journal d'entrées donnés.

4. Critères de réfutation, exécutables. (a) Contrefactuel : même graine, une action du joueur modifiée, les futurs divergent ; aucune action, tout est identique. (b) Profondeur d'émergence : aucun événement observable ne se reproduit à partir d'une seule valeur de graine. (c) Intérêt par couche : définir une mesure de densité de décisions significatives par unité de temps de jeu à chaque couche, et proposer le seuil qui sépare une couche jouable d'une couche décorative. (d) Incidence : une variable est validée si une action du joueur peut en changer le cours à travers au moins une chaîne d'interactions.

5. Statut des réponses. Distinguer diagnostic, recommandation et décision ; aucune proposition présentée comme adoptée. Aucun chiffre inventé : les valeurs numériques sont des inconnues à sourcer ou à mesurer ; ne livrer que noms, domaines et structures. Lister séparément les questions ouvertes et les familles dont l'énumération reste incertaine.

Méthode. Partir des principes (stocks, flux, seuils, graphes, décisions multicritères, information partielle, files d'événements), pas du code existant. Exiger de chaque mécanisme une justification mathématique brève (pourquoi cette forme plutôt qu'une autre), et signaler où une meilleure mathématique existe mais coûte plus cher. Le monde doit pouvoir embarrasser son auteur : aucune trajectoire protégée, aucune institution éternelle par décret.
```

<page url="https://app.notion.com/p/43470f92670b8171997bd8055b3c7460">
35a — Exemple de réponse : variables nommées et interactions
</page>

<page url="https://app.notion.com/p/43470f92670b81a2a12cfe2ce4a5eed9">
35b — Réponse complète : référentiel à 44 interactions
</page>

<page url="https://app.notion.com/p/43470f92670b81c999ebf268cb7c2252">
35c — Autre réponse : noyau à 10 interactions, typage virgule fixe
</page>

<page url="https://app.notion.com/p/43470f92670b81e1bc4edf15903b96f8">
35d — Autre réponse : référentiel par familles et couches, 14 interactions, deux horloges
</page>

<page url="https://app.notion.com/p/43470f92670b81baa9cff339422d95b5">
35e — Autre réponse : variables par porteurs (dérivation T/E/D/R), 13 interactions, latence universelle
</page>

<page url="https://app.notion.com/p/43470f92670b813fbdddcd52142f4a4e">
35f — Autre réponse : processus couplés, noyau commun avec file d'effets différés, 22 interactions, chaîne de reproduction
</page>

<page url="https://app.notion.com/p/43570f92670b817a8765cfecb7c24530">
35g — Autre réponse : 29 interactions IX, six couches et substrat traversant, typologie des violences, deux horloges, catalogue des horreurs, registre des décoratives
</page>

<page url="https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020">
35h — Critiques des réponses et du prompt : simulateur riche mais injouable, joueur ontologique, axiome interventionnel ; ce qu'un modèle aligné n'écrirait pas
</page>

## Cadrage précisé — monde contemporain, histoire simulée et prises de jeu

Précision de Quentin, <date start="2026-12-13" />. Statut : l’objectif porte sur un monde contemporain évoluant sur de longues durées et jouable à différentes échelles. Une initialisation principalement grossière avec quelques éléments fins est une hypothèse de construction proposée pour examen, pas un objectif ni une contrainte adoptée. Les conséquences techniques proposées ci-dessous restent des recommandations.

### Finalité

Partir d’une représentation du monde contemporain, puis faire évoluer ce monde pendant un ou deux siècles selon le jeu. Le monde obtenu doit pouvoir accueillir des expériences très différentes : espèce entière, équipage spatial, colonie gérée à la manière de Dwarf Fortress, assassin corporate, survivants dans les décombres de Paris, ou circulaire arrivant dans une enveloppe sur un autre monde.

<b>Hypothèse de construction, explicitement requalifiée par Quentin.</b> Une représentation initiale concentrée sur les couches supérieures, avec quelques objets détaillés aux couches inférieures, est une piste à comparer. Elle ne doit pas servir de prémisse pour écarter une meilleure méthode. L’assistant doit examiner et proposer d’autres constructions lorsqu’elles servent mieux les objectifs. Initialisation, ordre de développement, granularité des données et fréquence des calculs sont des choix distincts.

Le choix du jeu détermine le point d’entrée, les possibilités d’action, l’information accessible et la résolution requise. Plusieurs jeux peuvent exploiter ce support ; ils n’ont pas à partager une interface unique ni à être pratiqués successivement par le joueur. La simulation préparatoire peut produire l’histoire avant l’ouverture de la partie.

La formulation actuelle parle du monde « d’aujourd’hui ». Le prompt historique ci-dessus conserve son repère 2030 ; la date exacte du jeu de données initial devra être explicite dans chaque état de départ, avec la distinction entre faits sourcés, estimations et hypothèses.

### Exemples existants retrouvés et relus

Quentin rappelle que les exemples sont déjà dans Notion, notamment un petit collectif d’environ quarante personnes. La série retrouvée documente un îlot de 48 personnes dans 27 foyers, après une première expérience à sept habitants.

| Document existant | Apport à la finalité |
| --- | --- |
| <mention url="https://app.notion.com/p/43170f92670b8153b3f0fd4abb97c712">Génération urbaine — voirie, îlots, immeubles, étages, pièces</mention> | Adressage de la ville jusqu’aux pièces, habitation et observation située. |
| <mention url="https://app.notion.com/p/43170f92670b8198af66c67514c98da0">Cycles de besoins et pas de temps — stocks, flux, seuils, trois moteurs</mention> | Besoins en stocks, flux et hystérésis ; comparaison de pas d’intégration ; modes aventure et forteresse sur les mêmes habitants. |
| <mention url="https://app.notion.com/p/43270f92670b81bca9d6ebf0c76b1446">Foyers, travail et argent — la vie à plusieurs dans l'îlot</mention> | 48 personnes, 27 foyers, caisse commune, travail, disponibilités et transactions partagées. |
| <mention url="https://app.notion.com/p/43270f92670b81b88182cda5dd6c99fe">Personnages, santé et conversations — habiter les personnages</mention> | Dispositions tirées, relations et situations sociales résultant des interactions. |
| <mention url="https://app.notion.com/p/43370f92670b81e49a56e0ab03f0d7d3">Organes, vices et détresse — habiter les corps</mention> | Organes, expositions, accès aux soins, détresse ; coût de l’année simulée et comparaison de pas de temps dans ce prototype. |
| <mention url="https://app.notion.com/p/42d70f92670b81ef967ddbece4f96103">Dynamique entrecroisée de l'architecture</mention> | Couplage entre informations, institutions et effets matériels ; grille locale matérialisée à la demande. |
| <mention url="https://app.notion.com/p/81c70f92670b82d380e2810a186063d3">03 — Systèmes partagés et simulation mutualisable</mention> | Causalité mutualisable, résolution différente selon les jeux, sauvegarde indépendante de la caméra ; possibilité qu’une colonie devienne un port visité dans un autre jeu. |

Lecture documentaire effectuée ; le code de ces exemples n’a pas été réexécuté dans cette vérification. Les sorties rapportées sont celles des pages. Leurs paramètres de démonstration et limites restent ceux qu’elles documentent, sans validation empirique nouvelle.

Ces exemples sont les preuves d’existence à reprendre. Ils ne constituent pas encore une démonstration de cohérence mondiale sur plusieurs siècles. En particulier, la page des corps rapporte une dépendance des résultats au pas dans son prototype composé : le déterminisme à pas fixé et l’équivalence entre résolutions sont deux propriétés distinctes.

### Recommandations déduites du cadrage

<b>Représentation mixte.</b> Le monde peut contenir simultanément des populations représentées par des distributions, des institutions nommées, des transports individualisés et quelques personnes ou lieux détaillés. Le niveau de représentation doit suivre les interactions à résoudre. Une frontière géographique ne suffit pas : une créance, un message, un appareil de production ou un passager peut relier des lieux lointains.

<b>Continuité lors du raffinement.</b> Ouvrir un lieu en détail doit respecter les bilans, identités, droits, liens et événements déjà engagés. Un personnage devenu jouable reste membre de la population à laquelle il était comptablement rattaché. Son inventaire n’est pas créé en plus du stock collectif. Une dette garde ses deux contreparties et un message conserve sa date de départ et son trajet.

<b>Histoire conservée ou complétée sous contraintes.</b> Si le modèle conserve ou permet de rejouer une trajectoire fine, le détail peut être retrouvé. Si seul un agrégat a été calculé, plusieurs réalisations fines peuvent rester compatibles : la matérialisation doit choisir de manière reproductible parmi elles, sans prétendre récupérer un passé individuel unique qui n’avait jamais été déterminé. Les détails nouveaux doivent respecter tous les effets déjà produits ailleurs. Une même graine ne suffit pas à prouver cette compatibilité.

<b>Contrôle distinct de la résolution.</b> Jouer une colonie, un équipage ou un individu change les entrées du joueur et la présentation. Le contrôle direct, la délégation ou des primitives plus abstraites relèvent des paramètres du jeu. Le monde garde les mêmes identités, conséquences et règles de traçabilité. Consulter une vue technique et agir dans le monde doivent être distingués : l’ordre des actions peut changer l’histoire ; le simple ordre d’affichage ne doit pas l’inventer.

### Place du lore

Les circulaires, les enveloppes et les médecins cryogénisés des vaisseaux de colonisation sont des exemples souhaités de situations jouables. Quentin évoque une fonction de médecin préservé pendant un trajet pouvant durer des décennies, disponible à l’arrivée pour les colons et la natalité, ainsi qu’une institution liée dans son lore à une révolte de Proxima b.

Ce lore reste conditionnel aux trajectoires produites : la révolte, les voyages, les technologies, le corps spécialisé et l’organisation politique concernés ne sont pas déclarés événements obligatoires par cette précision. Les hypothèses technologiques doivent être distinguées des événements que la simulation doit faire émerger. Aucun voyage ni communication supraluminique n’est introduit.

Le récit proposé peut guider la recherche de mécanismes capables de produire de telles situations : durée des transports, vieillissement, compétences disponibles, soins, reproduction, transmission institutionnelle, mémoire des crises et décisions d’équipement. Il ne garantit pas la réalisation d’une institution ou d’un épisode particulier dans chaque histoire.

### Conséquence pour la fusion des catalogues

La fusion doit rendre le monde utilisable à ces différentes prises et temporalités. Les items instancient toujours des formes communes avec leurs paramètres ; cette finalité n’impose aucune formule propre par item. Les correspondances doivent notamment identifier ce qui reste canonique, ce qui peut être agrégé, les informations nécessaires au raffinement, les effets de frontière et les instruments applicables.

Critère de démonstration supplémentaire recommandé : faire évoluer une représentation grossière avec quelques ancres fines, matérialiser une situation locale, vérifier sa compatibilité avec l’histoire et les bilans, y appliquer des entrées du joueur, puis vérifier que leurs conséquences se propagent au reste du même monde. Les tests de granularité et les seuils de jouabilité restent à établir pour les formes concernées ; aucune performance mondiale n’est déduite du seul exemple de l’îlot.

## Personnes nommées, trajectoires sociales et modes de jeu possibles

Précisions de Quentin, <date start="2026-12-13" />. Statut : la possibilité de plusieurs modes de jeu est un objectif explicite ; l’attribution des rôles par prévalence de caractéristiques pertinentes est une hypothèse de conception à formaliser.

### Population, trajectoire et rôle

Quentin rapproche la cible de l’évolution historique de Dwarf Fortress et de l’émergence vécue dans RimWorld. Les personnes visibles à l’échelle de l’espèce peuvent être dirigeants, scientifiques, officiers, capitaines d’industrie, personnalités politiques ou agents clandestins ; la liste et la forme des positions dépendent de la société.

Exemple de chaîne proposé par Quentin : ville riche et proche de la capitale → accès à une meilleure éducation → parents davantage instruits à la génération suivante → transmission d’un patrimoine intellectuel et financier → probabilité accrue d’accès à certaines fonctions politiques, selon les mécanismes du pouvoir. C’est une hypothèse causale qualitative, pas une loi empirique établie ni une règle garantissant un président à une ville.

Recommandation : la prévalence sert à représenter les viviers de trajectoires possibles. L’attribution effective d’une fonction dépend ensuite de son existence, de son accessibilité, d’une succession, nomination, compétition, élection ou autre mécanisme institutionnel. La disparition ou la transformation d’une institution doit pouvoir changer les fonctions proposées et les critères de sélection.

Distinguer :

- population susceptible de présenter les caractéristiques pertinentes ;
- admissibilité et accès effectif au processus ;
- détention de la fonction et pouvoir réellement exercé ;
- visibilité de la personne pour un observateur donné.

La visibilité n’est pas identique à l’importance causale : un espion peut agir sans être connu ; une figure publique peut être très visible et disposer de peu de moyens.

### Transmission et représentation agrégée

Recommandation : conserver les associations utiles entre instruction parentale, ressources, réseaux, accès aux établissements, compétences, âges, lieux et mobilité. Des moyennes séparées ne suffisent pas à établir qui cumule ces possibilités. Le patrimoine intellectuel désigne ici les connaissances, pratiques, langues et moyens d’apprentissage transmis ; le patrimoine financier suit ses propres détentions et transferts.

La proximité d’une capitale agit par des canaux concrets : transports, temps d’accès, établissements, recrutements, réseaux et dépenses possibles. Les lieux de naissance, de résidence, de formation et de carrière peuvent différer.

Lorsqu’une personne devient explicite, son identité et sa trajectoire doivent rester compatibles avec la population et les faits déjà engagés. Sa matérialisation ne doit ni la compter en supplément du groupe d’origine, ni lui inventer des antécédents contradictoires pour justifier une fonction déjà attribuée. Les personnes déjà explicites participent aux mêmes mécanismes que les personnes représentées de façon agrégée.

### Exemple d’intrigue, sans engagement de développer ce jeu

Quentin imagine un tueur en série opérant dans la ville natale d’un personnage important ; ce dernier est innocent, mais un groupuscule parvient à le faire accuser par le joueur. Le succès de la manipulation doit être procédural. L’échec du joueur et ses conséquences font partie des résultats possibles.

Précision explicite de Quentin : ce mode de jeu n’existera peut-être jamais, mais il doit demeurer possible. Ce cas est donc un test de capacité du support, pas une décision de créer un jeu d’enquête, une campagne ou une intrigue obligatoire.

Capacités nécessaires à préserver :

- des faits réels et une attribution des actions indépendants des croyances ;
- des traces, témoignages, documents et observations situés ;
- des acteurs poursuivant des objectifs et pouvant modifier la circulation ou le contenu des informations selon leurs moyens ;
- des croyances distinctes par acteur, avec provenance, incertitude et délais ;
- une accusation comme acte du joueur ou d’une institution, suivie d’effets matériels, sociaux ou juridiques ;
- la possibilité de déjouer la manipulation, de se tromper ou de découvrir l’erreur ultérieurement.

Le rôle social d’une personne n’assigne pas sa culpabilité. La vérité d’un événement engagé ne doit pas être réattribuée parce que le joueur a désigné un suspect. Les récits contradictoires peuvent évoluer sans que le moteur réécrive le fait pour produire un retournement.

La causalité générale doit permettre ces situations sans porter une règle particulière du type « faire accuser le dirigeant innocent ». Un résultat qui n’est pas atteint par les interactions et conditions du monde reste absent de cette histoire.

### Continuité des personnes et du nom public

L’exemple humoristique « Musk tweete encore en 2255 » est conservé comme possibilité narrative. La personne initiale, ses descendants, son nom public et un éventuel compte ou simulacre persistant restent des identités distinctes. La présence ultérieure d’une même personne dépendrait des hypothèses technologiques et de sa trajectoire ; aucune célébrité ne reçoit de survie ou d’influence garantie.

### Appuis documentaires

Le prototype des corps possède déjà une chaîne parents → milieu → éducation → études → métier → revenus → conditions de vie : <mention url="https://app.notion.com/p/43370f92670b81e49a56e0ab03f0d7d3">Organes, vices et détresse — habiter les corps</mention>. Le concept intergénérationnel conserve les infrastructures, dettes, institutions et archives à travers les générations : <mention url="https://app.notion.com/p/01a70f92670b82ee832a81282a5a5a80">20 — Concept : Générations d’habitat</mention>.

Les prototypes informationnels distinguent perception, transmission, publication et décisions sur bases privées : <mention url="https://app.notion.com/p/42d70f92670b81ef967ddbece4f96103">Dynamique entrecroisée de l'architecture</mention>. Le module de fusion comporte déjà une attribution politique défavorable via une chaîne médiatique, dans un scénario de test : <mention url="https://app.notion.com/p/42d70f92670b8132a0edf0b33df2e0de">fusion.py — les trois chaînes de fuite</mention>. Cela constitue un appui existant ; cela ne démontre pas à lui seul l’émergence complète de l’intrigue imaginée.

Les documents officiels de [Dwarf Fortress](https://bay12games.com/dwarves/features.html) décrivent un monde persistant avec une histoire sur plusieurs siècles. Dans [Dwarf Fortress Talk 20](https://bay12games.com/media/df_talk_20_transcript.html), Tarn Adams explique l’articulation entre figures historiques et populations abstraites, notamment pour les migrations et le remplacement de postes. [RimWorld](https://rimworldgame.com/) met particulièrement en avant les histoires de colons et un conteur qui choisit des événements. Ces références éclairent deux aspects voisins du projet ; leurs architectures ne sont pas déclarées identiques.

## Granularité adaptative et population mondiale — proposition à éprouver

<date start="2026-12-13" />. Statut : proposition exploratoire de Quentin et recommandations techniques ; aucune architecture adoptée, aucun benchmark mondial effectué. Cette note précise le contrat possible entre échelles, sans modifier rétroactivement les exigences du prompt ni déclarer validés les mécanismes du catalogue.

### Liberté de reconstruire les mathématiques

Précision explicite de Quentin : les modèles mathématiques des exemples n’ont aucune obligation d’être repris et ne prétendent pas être optimaux. Ils servent de preuves d’existence et d’exemples de comportements explorés. Équations, intégrateurs, représentations, agrégations et formes du catalogue peuvent être remplacés. La conception doit partir des propriétés recherchées et comparer les options selon leur incidence, leur cohérence entre échelles, leur capacité de reconstruction, leur jouabilité et leur coût mesuré. Même le modèle fin utilisé pour évaluer une approximation reste à concevoir : reproduire les sorties des prototypes ne constitue pas un critère de réussite suffisant. Les méthodes scientifiques citées ci-dessous sont des candidates à examiner, sans adoption automatique.

Précision complémentaire de Quentin, <date start="2026-12-13" /> : le réalisme total n’est pas l’objectif. La construction peut commencer par les mécanismes individuels ou collectifs et employer des données existantes, des formules de psychologie ou de sociologie, leurs simplifications, des extrapolations ou des règles inventées. Une loi collective peut servir à définir des fonctions individuelles ; il s’agit alors d’un choix de modèle, sans obligation préalable de microfondation scientifique complète. Les résultats émergents du prototype peuvent orienter la construction des mécanismes suivants. La précision recherchée porte sur les états, leurs relations, leurs effets et les possibilités de jeu, sans imposer un degré maximal de fidélité empirique. Les valeurs factuelles restent à sourcer ; inventer une règle de jeu ne transforme pas ses paramètres en données observées.

Quentin demande une hiérarchie au sein de chaque couche pour permettre le passage à la suivante. L’articulation proposée pour cette demande est détaillée en section 12.13 de <mention url="https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020">35h — Critiques des réponses et du prompt : simulateur riche mais injouable, joueur ontologique, axiome interventionnel ; ce qu'un modèle aligné n'écrirait pas</mention> : organisation fonctionnelle des mécanismes, boucles de rétroaction et structures collectives produites. Cette articulation reste une recommandation ; aucune hiérarchie sociale universelle, priorité immuable entre besoins ou succession historique obligatoire des couches n’est adoptée.

### Précision apportée par Quentin

Pouvoir jouer un individu dans un village ou une ville, puis prendre le contrôle du quartier avec les mêmes habitants et habitudes. Une transition proche peut conserver presque toute la résolution. À une échelle urbaine plus large, les processus individuels devenus peu pertinents peuvent céder la place à une représentation conditionnelle, décrite intuitivement comme une « fonction d’onde ».

« Visible » désigne ici les informations spécifiques qui ont un sens pour le joueur ; cela ne se limite ni à la caméra, ni à ce que sait son personnage. Exemple : un meurtre peut rester un événement individuel au niveau du quartier et un fait historique résumé au niveau de la ville, tandis que le détail de la découverte de l’adultère n’est plus exécuté ou conservé.

Quentin admet que jouer dans des modes différents peut produire des futurs différents. Cette concession ouvre un contrat d’approximation moins exigeant que l’identité de toutes les trajectoires microscopiques. Il reste à distinguer la divergence due aux actions du joueur de celle due au changement du modèle numérique.

### Recommandation : population commune, résolution par processus

Séparer l’existence d’une personne, la conservation de ses engagements et l’exécution détaillée de ses processus. Une personne peut avoir une identité, une filiation et une dette exactes, tout en participant statistiquement à la consommation, aux déplacements ou à certains contacts.

Trois représentations peuvent coexister :

- personnes et processus actuellement détaillés ;
- personnes ancrées, avec fiche persistante mais processus routiniers dormants ou collectifs ;
- population représentée par cohortes, distributions conditionnelles, structures de foyers et identités procédurales encore implicites.

Matérialiser une personne la retire de la population résiduelle correspondante. Ses biens ne s’ajoutent pas au stock existant. Réagréger restitue sa contribution une seule fois. La résolution d’un lieu peut rester hétérogène : une ville agrégée peut contenir un foyer détaillé, un hôpital, un transport ou une négociation explicitement simulés.

Les habitants déjà connus et leurs habitudes ne sont pas retirés au hasard à chaque visite. Les routines persistantes peuvent être représentées par leurs paramètres et leurs modifications durables ; chaque occurrence de chaque routine n’a pas à être exécutée.

### Représentation conditionnelle et engagements

La représentation latente peut être notée P(détails \| état conservé, histoire engagée). Elle reste implicite : cohortes, facteurs, règles de génération, contraintes et exceptions. Construire la distribution jointe exhaustive de tous les individus ne résoudrait pas le problème de coût.

Conserver les dépendances nécessaires : âge et foyer, ressources et instruction, activité et lieux, maladie et exposition, relations et accès à l’information. Des moyennes séparées perdent ces associations. Une partition cartésienne de toutes les variables serait, à l’inverse, susceptible d’exploser. Les dimensions et corrélations nécessaires dépendent des formes d’interaction actives.

Distinguer quatre statuts :

- fait engagé : contraint toute continuation et tout raffinement, même inconnu du joueur ;
- affirmation, rapport ou croyance : l’existence de l’affirmation est engagée, son contenu n’est pas automatiquement vrai ;
- prévision conditionnelle : révisable si les conditions changent ;
- détail latent : plusieurs réalisations restent compatibles avec ce qui est fixé.

Un fait est engagé dès qu’il doit être conservé pour respecter une identité, une observation, une obligation ou une conséquence déjà produite. Le critère dépasse ce qui a été affiché.

### Meurtre et histoire reconstructible

Si l’événement réalisé fixe victime, auteur et motif, ces éléments demeurent fixes. Une reconstruction ultérieure peut préciser le moyen de découverte, à condition de respecter les lieux, relations, moyens de communication, chronologie et effets déjà engagés. Si seul un rapport policier fixe cette attribution, la reconstruction doit respecter le rapport sans transformer automatiquement son contenu en vérité.

La graine ne garantit pas à elle seule qu’un moteur grossier et un moteur fin indépendants produisent le même meurtre. Il faut une reconstruction conditionnée par le fait engagé et un modèle commun des mécanismes. Les détails nouveaux ne sont pas une récupération certaine d’une scène qui n’avait jamais été déterminée.

Pour un événement lourd de conséquences, recommandation : conserver une petite trace causale constructive — participants ou identifiants réservés, préconditions effectivement satisfaites, cause représentée, contraintes temporelles, effets et liens avec les faits antérieurs. Si la forme agrégée ne peut garantir une réalisation compatible, résoudre temporairement le noyau causal concerné avant d’engager l’événement.

Ce témoin local n’est pas une preuve automatique de compatibilité de toute une histoire. Les interactions avec d’autres engagements doivent rester vérifiées. Plus les contraintes anciennes deviennent nombreuses et fines, plus la reconstruction peut coûter cher.

Une projection future de meurtre n’a pas ce statut. Le joueur arrivant avant sa réalisation peut changer les conditions et empêcher l’événement. Le moteur ne doit pas inventer une autre cause pour imposer la projection. Rejouer depuis une date antérieure avec d’autres actions constitue une autre continuation ; compléter le passé de la partie courante ne permet pas de le réécrire.

### Trois garanties distinctes entre échelles

<b>Contraintes exactes.</b> Identités engagées, quantités conservées, contreparties des dettes, unicité des objets, trajets, faits historiques et conséquences connues. Raffiner puis agréger retrouve les quantités canoniques et les engagements conservés. Une prévision ou une espérance statistique n’est pas un bilan exact à imposer à chaque réalisation.

<b>Dynamique compatible statistiquement.</b> Les modes fins et agrégés doivent donner des distributions et réponses aux interventions suffisamment proches pour les observables retenus. Les événements rares, les corrélations, les seuils et les délais font partie de la vérification. Accorder seulement des moyennes de référence ne garantit pas l’incidence correcte d’une politique du joueur.

<b>Continuité jouée.</b> Un changement de vue ne duplique pas une personne, ne réattribue pas un crime engagé et ne donne pas un nouveau tirage à chaque aller-retour sans écoulement du temps. Un changement effectif de modèle peut produire une autre trajectoire future si ce contrat d’approximation est explicitement retenu.

Lorsque deux états fins possèdent le même résumé mais des suites différentes, une évolution grossière utilisant ce seul résumé ne peut reproduire exactement les deux. Il faut enrichir le résumé, conserver une mémoire, raffiner ou accepter une approximation mesurée. Exemples de mémoires : durées depuis infection, entretien accumulé, échéances, expositions et engagements relationnels.

### Calcul du monde éloigné et incidence

Les formes grossières doivent dépendre d’états modifiables et de canaux matériels ou informationnels. Un tirage peut fixer un seuil d’horloge ; l’état, l’exposition et les capacités déterminent la vitesse à laquelle ce seuil est atteint. Modifier ces facteurs doit modifier la suite. Ajouter deux arguments sans incidence effective ne satisfait pas ce contrat.

Les événements fréquents peuvent être traités par lots quand leurs conditions varient suffisamment peu. Les événements rares, les petites populations, les seuils proches ou les interactions dont les conséquences sont importantes demandent davantage de détail. Les fluctuations et causes communes ne doivent pas disparaître dans une moyenne uniforme.

L’ensemble détaillé suit les dépendances causales : objet contrôlé, lien avec une action, engagement proche, canal entrant, erreur estimée, rôle singulier ou événement endogène. Il peut inclure des processus éloignés et inconnus du joueur. Les seuils de promotion et de démotion doivent être distincts pour éviter des changements de représentation incessants.

Les flux franchissant une frontière possèdent un engagement commun : départ, contenu, destination, délai et conditions. Le transit fait partie du bilan. Les messages, personnes et marchandises ne sont pas recréés indépendamment par les deux côtés.

### Temps, coût et déterminisme

Chaque processus possède ses échéances et une borne de validité de son approximation. Une zone avance jusqu’au prochain événement pertinent, à un changement de régime ou à cette borne. Un siècle accéléré correspond à une succession de transitions et de sauts admissibles. Augmenter partout le pas d’une simulation individuelle peut perdre les transitions qui rendent les mécanismes cohérents ; le prototype <mention url="https://app.notion.com/p/43370f92670b81e49a56e0ab03f0d7d3">Organes, vices et détresse — habiter les corps</mention> rapporte déjà une dépendance au pas, sans que ce code ait été réexécuté ici.

Le budget à mesurer dépend des processus détaillés actifs, des fiches persistantes, des cohortes, des liens explicites, des événements en attente et du journal. Le gain exige leur compressibilité. Les histoires individuelles arbitraires, les réseaux denses ou une crise fortement couplée peuvent rendre le calcul coûteux. Aucune capacité matérielle ni vitesse mondiale n’est affirmée.

Les tirages doivent être adressés par des identifiants stables et des événements sémantiques. Le parcours des fils d’exécution ne doit pas consommer une chaîne aléatoire commune. Cela ne remplace ni les contraintes de reconstruction ni les règles numériques reproductibles.

Le contrat de rejeu proposé porte sur la même version, la même graine et le même livre, incluant les changements de mode qui affectent le calcul. La politique automatique de résolution doit être déterministe. Une variation du temps de calcul disponible ne doit pas changer silencieusement les lois appliquées. Les entrées ludiques et les changements techniques de résolution doivent être distingués pour ne pas compter un artefact numérique comme incidence du joueur.

### Vérifications recommandées et questions ouvertes

Vérifier : conservation et unicité aux frontières ; conservation des personnes et engagements après agrégation et raffinement ; distinction vérité/rapports ; faisabilité causale des événements engagés ; absence de nouveau tirage lors d’un simple aller-retour ; rejeu identique à protocole fixé ; réponses aux mêmes interventions en mode fin et grossier ; événements rares et corrélations ; coût en fonction des ensembles réellement actifs et de l’histoire accumulée.

Les seuils d’erreur, temps de réponse et densités de décisions significatives restent à mesurer. Le succès de l’exemple local ne démontre pas à lui seul la capacité mondiale.

Questions ouvertes : quels détails entrent dans le passé engagé ; quelles variables ferment suffisamment chaque processus ; comment certifier la compatibilité des reconstructions ; quelles différences entre modes restent acceptables ; comment borner le coût du journal et des personnes ancrées ; comment détecter un événement singulier sans détailler toute la population.

Pour la fusion, ces contrats appartiennent aux formes communes : projection, reconstruction conditionnelle, mémoires nécessaires, transferts conservés, conditions de validité, critères de raffinement et tests. Chaque item fournit ses paramètres et correspondances. Aucune formule particulière par item n’est requise.

### Appuis scientifiques et limites de leur transfert

- [Kevrekidis et al. — Equation-free, coarse-grained multiscale computation](https://www.csc.kth.se/~olofr/Publications/eqfree.pdf) : restriction, reconstruction compatible et microsimulations courtes pour des calculs grossiers ; hypothèses de fermeture et de relaxation.
- [E, Engquist et Huang — Heterogeneous multiscale method](https://web.math.princeton.edu/~weinan/pdf_files/hmm%20general.pdf) : couplage des modèles microscopiques et macroscopiques, calcul local des informations manquantes.
- [Golightly et Sherlock — Efficient sampling of conditioned Markov jump processes](https://link.springer.com/article/10.1007/s11222-019-09861-5) : trajectoires conditionnées par des observations ; difficulté et coût de la reconstruction.
- [Gillespie — Approximate accelerated stochastic simulation](https://math.pku.edu.cn/teachers/litj/notes/stoch_topics2015/JChemPhys_115_1716_GillespieTau.pdf) : regroupement d’événements sous condition de variation limitée des propensions.
- [Salmon et al. — Parallel Random Numbers: As Easy as 1, 2, 3](https://thesalmons.org/john/random123/papers/random123sc11.pdf) : générateurs à compteur adaptés aux tirages adressés et au calcul parallèle.

Ces travaux portent sur des modèles et hypothèses déterminés. Leur application au monde social du projet est une recommandation de recherche et d’architecture ; ils ne démontrent ni sa fermeture, ni sa fidélité, ni sa performance pour huit milliards d’individus sur plusieurs siècles.

## Examen critique des ajout du 13/12/2026 (ajouté lors de la retranscription, 13/12/2026)

Les trois sections ajoutées (cadrage précisé ; personnes nommées et trajectoires sociales ; granularité adaptative) retranscrivent des cadrages de Quentin avec recommandations techniques.

### Statuts

Corrects sur toute la page : hypothèse de construction requalifiée et distinguée de l'objectif ; « aucune architecture adoptée, aucun benchmark mondial effectué » ; « aucune performance mondiale n'est affirmée » ; appuis scientifiques cités avec leurs limites de transfert ; prototypes cités sans réexécution (« les sorties rapportées sont celles des pages ») : aucun chiffre inventé. Rien au registre.

### Apports propres

1. Quatre statuts épistémiques du passé simulé : fait engagé, affirmation ou croyance, prévision conditionnelle, détail latent. Extension distincte des statuts de données de la section 8 du complément de 35a (appliqués aux conditions initiales), ici appliqués à l'histoire produite. Le critère d'engagement (« dès qu'il doit être conservé pour respecter une identité, une observation, une obligation ou une conséquence déjà produite ») dépasse l'affiché : correct.
2. Trois garanties distinctes entre échelles (contraintes exactes ; dynamique compatible statistiquement ; continuité jouée) : reformulation opérationnelle de la commutation du point D4 du premier texte critique. La concession de Quentin (des modes différents peuvent produire des futurs différents) est intégrée comme contrat d'approximation explicite, bornée par la clause : « distinguer la divergence due aux actions du joueur de celle due au changement du modèle numérique ».
3. Trace causale constructive pour les événements lourds, avec résolution temporaire du noyau causal avant engagement : réponse concrète au problème de reconstruction du meurtre, honnête sur ses limites (« ce témoin n'est pas une preuve automatique de compatibilité »).
4. Scénario du tueur en série : vérité des faits engagés indépendante des croyances, manipulation procédurale, possibilité de déjouer ou de découvrir l'erreur, aucune règle dédiée du type « faire accuser ». Conforme à l'axiome d'incidence ; le statut de test de capacité \[O\] est respecté.
5. « Musk tweete encore en 2255 » : personne initiale, descendants, nom public et compte dissociés ; aucune survie ni influence garantie. Cohérent avec le statut des personnes réelles nommées du complément de 35a.
6. La table des sept documents internes relie les preuves d'existence existantes au lieu de les redéfinir : bonne pratique de traçabilité.

### Critiques

1. Le terme « visible » est défini comme « les informations spécifiques qui ont un sens pour le joueur ». Cette définition mélange deux plans : la visibilité comme propriété des canaux d'observation du monde (qui peut observer quoi, avec quel délai et quelle erreur) est un invariant ; la sélection de ce qui a du sens pour le joueur est un paramètre de présentation. La page pose la distinction pour la caméra (« ni la caméra, ni ce que sait son personnage ») puis la brouille dans la définition du mot. La frontière invariants/paramètres exige deux termes distincts ; à corriger avant tout contrat de reconstruction fondé sur le « visible ».
2. La chaîne ville riche → éducation → transmission → fonctions politiques est correctement qualifiée d'hypothèse qualitative, mais son aboutissement dépend des mécanismes de succession (M27), d'institution (M19) et de mandat (M32) du complément de 35a ; le renvoi n'est pas fait sur la page.
3. Les vérifications recommandées (conservation aux frontières, absence de nouveau tirage en aller-retour, rejeu à protocole fixé, réponses aux interventions fin contre grossier) recoupent les instruments I1-I10 de 35h sans les citer : deux jeux de tests parallèles risquent d'exister ; la fusion devra les unifier.
4. La « fonction d'onde » intuitive est reformulée en P(détails \| état conservé, histoire engagée), avec la précision « reste implicite » : évite correctement le piège de la distribution jointe exhaustive. Les dimensions de corrélation à conserver (âge-foyer, ressources-instruction, activité-lieux, maladie-exposition) sont listées sans hiérarchie ni critère de sélection : la page le reconnaît dans ses questions ouvertes finales, qui sont réelles et non décoratives.

### Suite

Ces cadrages s'intègrent sans contradiction aux invariants candidats du fil (statuts épistémiques, contrats d'approximation déclarés, livre append-only avec révisions en branches). Le point « visible » est le seul à corriger avant ratification. Les examens des sections 12 de 35a et 35h figurent sur ces pages.

<page url="https://app.notion.com/p/43570f92670b8189bd6cebbeeb2e6553">
35i — Arbre technologique 2026-2226 : scientifiques, politiques éducatives, financement et découverte
</page>

<page url="https://app.notion.com/p/43670f92670b816db47ec4b37d46bd62">
35j — Prompt d'étude d'architecture agnostique (retranscription, 14/12/2026)
</page>
