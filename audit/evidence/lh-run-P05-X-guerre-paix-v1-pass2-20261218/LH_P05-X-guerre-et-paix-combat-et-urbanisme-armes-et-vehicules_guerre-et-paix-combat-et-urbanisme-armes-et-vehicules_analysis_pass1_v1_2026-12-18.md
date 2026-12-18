# Lost Humanity — P05-X-guerre-et-paix-combat-et-urbanisme-armes-et-vehicules — Guerre et paix, combat et urbanisme, armes et véhicules — Analyse passe 1 — v1 — 2026-12-18

## Qualification documentaire, mandat et portée effective

Cette passe est une **analyse scientifique en lecture seule**. Elle n’exécute ni simulation, ni calibration, ni modification de registre, ni production de passe 2. Le mandat importé impose explicitement un support procédural à double usage — simulation et jeu — causal, déterministe et multiscalaire, avec évolution endogène à long terme, tout en séparant loi simulée, politique d’agent, paramètre ludique, scénario et données initiales. Il impose aussi de préserver les éléments déjà validés, les identités historiques et les contrats existants, et interdit de transformer une association, un ajustement ou un paramètre inventé en vérité empirique ou en preuve causale. fileciteturn1file0

Le §8 du mandat impose plus spécifiquement, pour P05, de sélectionner les éléments du corpus par **rôle causal exact** plutôt que par simple proximité lexicale, de préserver les 158 fiches historiques, d’utiliser G2 v2 conjointement avec G1R/P03-R/P04, et de documenter pour chaque élément retenu ses relations, type, domaine, unités, dépendances, temporalité, mémoire et transferts d’échelle. Il demande également de comparer plusieurs familles fonctionnelles lorsque c’est pertinent, d’éviter tout réajustement de sorties exactes ou déjà validées, et de limiter la calibration empirique aux paramètres locaux de relations identifiables avec séparation calibration/validation, analyse de sensibilité, collinéarité, incertitude, extrapolation, interventions et ablations. fileciteturn1file0

### État d’accès réel

Les cinq documents explicitement joints ont été ouverts dans cette session. L’index de lecture affirme que les annexes individuelles existent dans le transfert préparé et classe un sous-ensemble en haute priorité, mais il dit lui-même qu’un index ne remplace jamais le contenu et que le statut `READY_FOR_RESEARCH` doit être confirmé dans la session cible. fileciteturn1file1 Le manifeste donne, pour ces annexes, des chemins, tailles, révisions, SHA-256 et une qualification `PREPARED`, tandis que le verrou d’entrée fixe les révisions amont et les parties attendues ; ces métadonnées documentent la préparation, pas l’ouverture effective de chaque payload dans la présente session. fileciteturn2file0 fileciteturn2file1

| Classe d’accès | État dans cette passe |
|---|---|
| **Ouvert** | `research_input_v1.md`, `input_manifest_v1.json`, `missing_inputs_v1.md`, `input_lock_v1.json`, `annexe458_index_lecture_v1_part001.md` |
| **Seulement référencé** | Les annexes individuelles BASE, G2, G1R, P04, P04x, P02rec, P04rec et lots voisins citées par l’index/manifeste/verrou |
| **Inaccessible comme contenu individuel dans cette session** | Les payloads des annexes prioritaires non joints explicitement, notamment mandat architectural local, snapshot §12.14, contrats G1R détaillés, fichiers G2 détaillés, sources `worldfit/`, profils/ports P04 et reconstruction P04x |
| **Preuve historique rapportée** | Reçus de récupération, concordances de hash, reconstruction P04x, état PARTIAL de P02 et autres affirmations consignées dans `missing_inputs_v1.md` ; elles ne sont pas promues ici au rang de pièces directement inspectées |

Le document de lacunes rapporte notamment que `P04_proofs.zip` et la campagne P04 indépendante originale ne sont pas disponibles, que l’original P04x X01–X15 n’a pas été retrouvé et doit rester distingué de X01r–X15r, que P02 v2 demeure globalement `PARTIAL`, et que les reçus des lots P05 voisins ne confèrent aucune autorité sur leurs fonctions. Il rapporte également que la préparation antérieure n’a pas exécuté `lh.py` nativement mais a substitué des opérations documentaires via API, ce qui interdit de revendiquer un PASS historique de cette CLI. fileciteturn1file2

En conséquence, le statut projet pertinent pour les conclusions qui dépendent des contrats internes reste **`INPUTS_UNVERIFIED`** et non `READY_FOR_RESEARCH`. Ce blocage est local : il empêche de ratifier les UID, ports, propriétaires, mappings exacts et compatibilités internes, mais il n’empêche pas une analyse scientifique indépendante des familles de mécanismes à envisager.

Le périmètre est strictement non opérationnel. Le combat est traité comme résolution symbolique fictionnelle ; les « armes » sont des objets abstraits de jeu ; les véhicules sont des actifs de mobilité et de gestion ; aucune portée, précision, pénétration, ciblage, tactique, optimisation de dommage ou procédure applicable au monde réel n’est modélisée.

**Nom historique demandé :** `LH_P05-X-guerre-et-paix-combat-et-urbanisme-armes-et-vehicules_guerre-et-paix-combat-et-urbanisme-armes-et-vehicules_analysis_pass1_v1_2026-12-17.md`.

**Nom canonique recommandé compte tenu de la date réelle de production :** `LH_P05-X-guerre-et-paix-combat-et-urbanisme-armes-et-vehicules_guerre-et-paix-combat-et-urbanisme-armes-et-vehicules_analysis_pass1_v1_2026-12-18.md`.

## Architecture causale recommandée pour le lot

La difficulté centrale n’est pas de trouver « un modèle de guerre » ou « un modèle de ville », mais de préserver des causalités distinctes sur plusieurs échelles de temps sans introduire une seconde autorité sur des fonctions déjà possédées par d’autres lots. Le protocole ODD recommande précisément de définir explicitement but, entités, variables d’état, échelles, processus, initialisation, données d’entrée et sous-modèles ; sa mise à jour de 2020 souligne aussi l’intérêt d’associer ces choix à des motifs observables servant de critères d’adéquation au but. citeturn317992search0turn317992search1 Cette discipline convient ici mieux qu’un grand modèle monolithique.

La structure la plus défendable est une **composition de sous-systèmes à temporalités différentes**, reliés par des états autoritatifs et des transformations explicites :

| Échelle / cadence | Sous-système recommandé | États propres au lot | Ce qui doit rester une frontière |
|---|---|---|---|
| Instantané / court | Résolution fictionnelle d’un incident ou affrontement | phase, engagement abstrait, coût symbolique, sortie d’incident | physiologie détaillée, mortalité autoritative, psychologie fine |
| Jours / mois | Relations hostiles, négociation, cessez-le-feu, coopération | relation politique, confiance/beliefs, engagements, litiges, coûts attendus | économie générale, droit détaillé, démographie |
| Mois / années | Mobilité, disponibilité d’actifs, services urbains, maintenance | accessibilité, capacité de réseau, état fonctionnel abstrait, backlog | énergie, industrie, emploi si possédés ailleurs |
| Années / décennies | Reconstruction, extension urbaine, renouvellement du parc | stocks bâtis, connectivité, fonctions urbaines, cycles de remplacement | population et migration autoritatives si traitées par un autre lot |
| Décennies / siècles | Transformation institutionnelle et spatiale | héritage des conflits, dépendances de sentier, structure spatiale agrégée | évolution culturelle/biologique autoritative |

Cette séparation est motivée par la nature des modèles disponibles. Par exemple, le Cell Transmission Model de Daganzo est une représentation macroscopique dynamique de circulation sur réseau, cohérente avec la théorie cinématique du trafic, donc adaptée à des dynamiques rapides de flux ; elle ne constitue pas une théorie de l’évolution urbaine à cent ans. citeturn954591search2turn954591search5turn954591search19 À l’inverse, CityGML est un modèle conceptuel standardisé d’objets urbains — bâtiments, occupation du sol, transport, relief, etc. — et donc une bonne référence de **représentation**, mais non une loi causale d’urbanisation. citeturn954591search3turn954591search16 Mélanger ces deux rôles produirait une confusion entre schéma de données, loi dynamique et calcul d’accessibilité.

Le noyau causal devrait donc suivre une règle simple : **un état n’est mis à jour que par l’autorité qui le possède ; P05-X ne consomme et ne publie que des conséquences contractuelles**. Une guerre peut par exemple modifier un état abstrait de perturbation d’infrastructure ; le sous-système propriétaire de la démographie décide ensuite de l’effet sur les individus. Une reconstruction peut restaurer une capacité urbaine sans que P05-X invente lui-même revenu, santé ou fécondité.

Pour le jeu, une seconde couche de lecture peut agréger ou révéler ces mêmes états, mais elle ne doit pas remplacer la loi simulée. Un curseur de difficulté, une probabilité de découverte, un coût d’action ou une quantité d’information présentée au joueur doit rester étiqueté **paramètre ludique** plutôt que devenir subrepticement un paramètre physique ou social. Cette séparation est une contrainte explicite du mandat. fileciteturn1file0

Une architecture déterministe n’interdit pas les phénomènes probabilistes : elle exige que toute stochasticité soit transformée en événement reproductible par un mécanisme RNG contrôlé, avec même état initial, même ordre d’événements et même flux aléatoire donnant le même replay. Toutefois, le contrat RNG G1R individuel est seulement référencé dans l’index et n’a pas été ouvert ici ; la manière exacte de raccorder cette recommandation au projet reste donc **ouverte**, et aucun nom de port ou clé RNG ne doit être inventé. fileciteturn1file1

## Guerre, paix, négociation et conséquences civiles

### Un mécanisme de conflit ne doit pas être réduit à un « score de tension »

La littérature de bargaining fournit une famille théorique utile mais étroite. Fearon montre que, si la guerre est coûteuse, un espace de compromis devrait généralement exister ; les explications rationalistes fortes de l’échec de la négociation reposent notamment sur information privée avec incitation à la déformer et problèmes d’engagement crédible. citeturn317992search4turn317992search5 Ce résultat fournit de bons **mécanismes candidats**, mais pas une loi universelle des guerres : il repose sur des hypothèses d’acteurs et de préférences qui ne couvrent ni toutes les institutions, ni toutes les identités collectives, ni toutes les guerres civiles.

Le modèle P05-X devrait donc représenter au minimum des **états séparés** pour grief/litige, perception, engagement, capacité institutionnelle de négociation et relation diplomatique, au lieu de condenser ces dimensions dans un unique scalaire. Une escalade ne serait pas une fonction monotone d’une « hostilité » magique ; elle résulterait d’une combinaison de désaccord non résolu, information imparfaite, engagement insuffisant, fenêtres d’opportunité et politique d’agent. Les coefficients et formes exactes restent à calibrer ou à choisir selon les preuves disponibles.

Trois familles sont logiquement comparables sans simulation immédiate :

| Famille | Avantage | Limite principale | Usage plausible |
|---|---|---|---|
| Machine à états événementielle | Lisible, déterministe, facile à auditer | Transitions potentiellement arbitraires | Jeu, gouvernance explicable, événements rares |
| Modèle de bargaining / offres | Relie négociation, information et engagement | Hypothèses comportementales fortes | Génération de trajectoires de négociation |
| Modèle de durée / risque | Se calibre sur durées et récidives | Risque de confondre association et mécanisme | Couche empirique descriptive ou locale |

Aucune de ces familles ne mérite d’être déclarée « vraie » avant une comparaison préenregistrée sur les sorties qui importent au projet.

### La paix doit être un état dynamique, pas seulement l’absence de combat

Les travaux de Fortna sur l’après-guerre trouvent que la présence d’opérations de maintien de la paix est associée à une durée de paix accrue après conflits civils et interétatiques, tout en traitant explicitement le problème de sélection non aléatoire des missions. citeturn567117search1turn567117search3 Ses mécanismes proposés — réduction de l’incertitude, prévention d’incidents, contrôle de spirales de reprise — sont particulièrement intéressants pour le design causal. citeturn567117search1 Mais l’évidence est observationnelle et contextuelle ; elle ne justifie donc ni un bonus universel ni un coefficient fixe « peacekeeping = X % de paix ».

Il est préférable de simuler des **fonctions intermédiaires** : surveillance crédible, canal de communication, mécanisme de résolution de litige, garanties, vérification des engagements, légitimité et capacité de réparation. Une institution ou un accord modifie ces médiateurs ; ce sont eux qui affectent ensuite le risque de rupture. Cette structure permet aussi à des institutions fictives différentes de produire des effets analogues sans recopier une institution réelle.

Pour la jouabilité, cette architecture est plus riche : le joueur peut investir dans information, médiation, garanties, concession, réparation ou reconstruction plutôt que n’avoir qu’un choix binaire « combattre/ne pas combattre ». Le coût est alors visible en ressources, temps, réputation, autonomie ou opportunités abandonnées ; l’avantage pacifique n’est pas gratuit et l’action violente n’est pas le seul générateur de contenu.

### Les effets d’un conflit doivent se propager par des médiateurs

La destruction ou perturbation causée par un conflit peut avoir des effets persistants, mais l’intensité et la durée varient fortement selon crédit, institutions, accessibilité et reconstruction. L’étude quasi-expérimentale de Feigenbaum, Lee et Mezzanotti sur les zones touchées par la marche de Sherman trouve des effets durables sur investissement agricole, prix d’actifs et activité manufacturière, avec un rôle de l’accès au crédit dans la récupération. citeturn567117search2 Cette preuve est forte pour son contexte historique, mais ne fournit pas un paramètre portable vers un autre siècle, pays ou monde fictionnel.

Pour P05-X, le schéma causal à privilégier est donc :

**événement conflictuel → altération de stocks/services/accessibilité → changements de contraintes des agents et institutions → réponses adaptatives → reconstruction ou dégradation cumulative**.

Cette médiation est plus robuste que « guerre → -20 % économie ». Elle permet aussi de confier à chaque autre lot ses propres états autoritatifs.

Un point contradictoire important concerne les infrastructures. Un travail de la Banque mondiale sur 192 projets routiers en RDC rapporte une baisse locale de l’incidence de violence après réhabilitation puis une remontée avec la dégradation des routes, tout en discutant explicitement l’endogénéité du placement des projets et du conflit. citeturn567117search0turn567117search8 Ce résultat suggère qu’**accessibilité, maintenance et sécurité peuvent être liées**, mais son statut de working paper, son contexte national et la difficulté d’identification interdisent d’en faire une loi universelle. Le signe d’une infrastructure sur la paix doit donc rester modulé par gouvernance, usages, distribution des bénéfices et contexte, non codé comme bénéfice systématiquement positif.

### Déplacements, vulnérabilité civile et reconstruction

Le lot peut exposer des événements de **pression de déplacement**, perte d’accès à des services, indisponibilité de logements, fragmentation du réseau et besoin de reconstruction, mais il ne doit pas posséder silencieusement la démographie si celle-ci est autoritaire ailleurs. Les mouvements de population doivent consommer des états de capacité urbaine et produire des demandes ou contraintes ; les nouvelles localisations individuelles doivent être attribuées par le propriétaire de l’état résidentiel.

Pour les services, la littérature sur les infrastructures critiques souligne l’importance des dépendances et interdépendances physiques, géographiques, informationnelles et organisationnelles : une défaillance locale peut en provoquer d’autres. citeturn528212search3 Le papier de Rinaldi et collègues est un cadre conceptuel, non un estimateur universel de cascades ; il justifie une **structure de dépendance**, pas des coefficients. Pour la simulation, un graphe de services interconnectés avec états de disponibilité et capacité est donc préférable à un unique « niveau de ville ». Pour le jeu, il rend les arbitrages de reconstruction compréhensibles : rétablir un service peut débloquer plusieurs fonctions, mais parfois au prix de retarder une autre priorité.

## Urbanisme, mobilité, véhicules et objets de combat abstraits

### Représenter la ville comme stocks, réseaux et usages

CityGML 3.0 fournit une taxonomie normalisée des objets urbains et possède notamment des modules pour bâtiments, occupation du sol et transport ; son module Transportation distingue des objets tels que routes, voies ferrées, places, pistes et voies navigables. citeturn954591search3turn954591search16 Pour Lost Humanity, son intérêt est surtout **sémantique** : séparer bâtiment, parcelle/usage, espace de transport et relation topologique. Il ne faut pas importer son schéma intégral ni le confondre avec les contrats P04 existants, qui doivent rester autoritaires une fois leurs annexes ouvertes.

La croissance urbaine sur 100–200 ans devrait être une dynamique de **stocks lents** : construction, transformation, abandon, entretien, changement d’usage et extension de réseau. À l’échelle plus rapide, les mêmes espaces portent des flux de personnes, biens et services. Cette dualité stock/flux évite que la ville se « régénère » en permanence à partir d’une carte statique.

OpenStreetMap est une source potentielle d’initialisation géospatiale, pas une théorie causale. Les données OSM sont distribuées sous ODbL, avec obligations d’attribution et dispositions de partage à l’identique pour certaines bases dérivées ; toute réutilisation devrait donc être vérifiée au niveau de la chaîne de données du projet. citeturn954591search0turn954591search22 Une telle source doit rester étiquetée **donnée initiale externe**, jamais « vérité du monde » ni mécanisme.

### Mobilité : plusieurs niveaux de fidélité sont nécessaires

Un modèle de graphe avec coût généralisé et capacité agrégée suffit pour beaucoup de décisions stratégiques : accessibilité à un service, temps relatif de trajet, connectivité d’un quartier, coût de transport. Lorsque les files, la congestion et la propagation de densités sont réellement importantes pour une sortie validée, un modèle macroscopique de type CTM devient candidat. Daganzo formule le CTM comme une approximation discrète de la dynamique cinématique du trafic, étendue aux réseaux. citeturn954591search2turn954591search19 La théorie cinématique de Lighthill et Whitham est à l’origine de cette classe de modèles de propagation de densité. citeturn954591search30turn954591search40

Le choix doit donc être **adaptatif au niveau de représentation**, non global :

- graphe abstrait pour horizons longs et régions non focales ;
- coûts/capacités agrégés pour villes simulées à moyen détail ;
- modèle de flux dynamique uniquement lorsque congestion et réseau explicite sont nécessaires à une sortie.

Cette proposition est cohérente avec le mandat multiscalaire ; sa compatibilité exacte avec les profils P04 reste néanmoins non ratifiable tant que `representation_profiles`, `representation_contracts`, `boundary_ports` et interfaces P05 n’ont pas été ouverts.

### Véhicules : actifs de mobilité, non plates-formes d’optimisation

Un véhicule de simulation peut être représenté par une petite collection d’états abstraits : classe de mobilité, capacité de transport, disponibilité, état de maintenance, consommation d’une ressource générique, compatibilité avec un réseau, propriété/contrôle et éventuellement restriction institutionnelle. Ces variables suffisent pour produire les relations importantes : immobilisation faute d’entretien, accès différentiel, congestion, coût logistique, remplacement du parc et arbitrage collectif.

Pour des véhicules ayant un rôle fictionnel dans un conflit, la même représentation peut recevoir un **profil symbolique de participation** au résolveur de jeu, sans caractéristiques réelles telles que vitesse tactique, blindage, armement, portée ou vulnérabilité. Le modèle reste ainsi utile à la simulation du coût social et matériel d’un conflit tout en étant non transposable en optimisation opérationnelle.

À l’échelle du siècle, le parc de véhicules doit évoluer comme un **stock avec entrées, vieillissement, maintenance, retrait et substitution technologique**. La politique de remplacement peut dépendre de prix, accessibilité, technologie ou réglementation provenant de leurs lots propriétaires ; P05-X n’a pas à fabriquer ces variables.

### Armes : objets de jeu purement symboliques

La représentation sûre est celle d’un objet de jeu ayant des dimensions telles que catégorie fictionnelle, possession, disponibilité, condition, charge de maintenance, coût en ressource abstraite, contrainte institutionnelle et **classe symbolique d’effet**. Il faut explicitement exclure toute courbe ou paramètre de performance physique exploitable.

La résolution d’un affrontement peut alors prendre trois formes candidates : machine à états déterministe ; table symbolique conditionnelle ; ou mécanisme pseudo-aléatoire reproductible produisant des conséquences abstraites à partir de catégories de contexte. L’issue peut être `désengagement`, `incapacitation abstraite`, `capture`, `retrait`, `perte d’actif`, `pression civile` ou un événement transmis à un lot de santé/démographie. Les blessures et décès réels, lorsqu’ils existent dans le monde fictionnel, doivent être traités par l’autorité correspondante et non par une table de létalité d’arme dans P05-X.

Le critère de jouabilité n’est pas la fidélité balistique. Il est que les choix soient **lisibles, coûteux et réversibles ou irréversibles de façon cohérente**, qu’ils exposent une information imparfaite pertinente et qu’ils produisent des conséquences sociales durables. Une option pacifique doit pouvoir être rationnelle pour des raisons systémiques, pas seulement parce qu’un script lui attribue un bonus arbitraire.

## Calibration, identifiabilité, validation et hiérarchie des preuves

Le mandat demande une calibration **hors simulation sortie par sortie**, locale à la relation concernée, avec séparation entre calibration et validation, et sans optimisation globale de tous les paramètres. fileciteturn1file0 Le snapshot de la méthode §12.14 est référencé comme `annexe000b_calibration_v1_part001.md` dans l’index, mais n’a pas été ouvert comme pièce individuelle dans cette session ; il est donc impossible d’affirmer que tous les détails de la méthode locale ont été vérifiés ici. fileciteturn1file1

Cette prudence est cohérente avec la littérature méthodologique. Raue et al. distinguent non-identifiabilité structurelle — plusieurs paramètres produisant le même comportement même avec des données parfaites — et non-identifiabilité pratique liée à la quantité ou qualité limitée des observations ; leur méthode de profil de vraisemblance sert à détecter ces problèmes et à construire des intervalles de confiance. citeturn317992search2turn317992search3 Pour les modèles multi-agents, Thiele, Kurth et Grimm insistent sur l’usage conjoint de calibration et d’analyse de sensibilité plutôt que sur un simple bon ajustement. citeturn528212search0

Le principal danger pour P05-X serait la **compensation de paramètres** : par exemple, un modèle peut reproduire une même durée moyenne de paix en compensant capacité de médiation, information, coût de rupture et mémoire historique. Un fit apparemment excellent ne prouverait alors rien sur chacun de ces mécanismes. Avant toute calibration future, chaque relation doit donc recevoir une question d’identifiabilité : « quels observables changeraient différemment si ce paramètre était modifié ? ».

La validation aléatoire classique est également insuffisante pour un monde spatio-temporel. Roberts et al. montrent que les données structurées dans le temps ou l’espace peuvent conduire à des erreurs de validation trop optimistes lorsque la séparation train/test ignore cette dépendance, et recommandent des blocs appropriés à la structure de dépendance. citeturn528212search2 Pour P05-X, cela implique de réserver des **périodes, régions, villes ou épisodes entiers** à la validation lorsque le mécanisme est censé se transférer entre contextes, plutôt que de mélanger des observations voisines.

TRACE propose par ailleurs un cadre pour documenter le développement, les tests, l’analyse et l’évaluation d’un modèle, tandis qu’ODD fournit une structure standard de description. citeturn528212search1turn317992search0 Une passe 2 robuste devrait donc pouvoir produire, pour chaque mécanisme, non seulement une recette mais aussi la trace de la question, du domaine de validité, des données, des alternatives, du test discriminant et de la décision.

### Hiérarchie de preuve à appliquer

| Classe de preuve | Ce qu’elle autorise | Ce qu’elle n’autorise pas |
|---|---|---|
| **Documentaire** | Établir qu’une règle, décision ou source existe | Affirmer qu’elle fonctionne dans le code |
| **Structurelle** | Vérifier schémas, types, dépendances, invariants | Prouver un comportement dynamique correct |
| **Synthétique** | Vérifier une propriété sur fixture contrôlée | Démontrer validité empirique |
| **Intégrée** | Montrer que les sous-systèmes s’enchaînent | Prouver causalité externe |
| **Interventionnelle** | Tester que modifier une cause change la sortie attendue dans le modèle | Valider automatiquement l’effet dans le monde réel |
| **Empirique** | Contraindre ou départager des modèles sur données réelles | Transformer une corrélation en causalité |
| **Jouabilité humaine** | Évaluer compréhension, agency, charge cognitive, intérêt | Certifier fidélité scientifique |

Le mandat interdit déjà de confondre ces catégories. fileciteturn1file0 La passe 2 devra conserver cette séparation dans les preuves et reçus.

Les sources empiriques doivent aussi conserver leur licence et domaine. OSM, par exemple, a une licence ODbL explicite. citeturn954591search0 Les articles scientifiques peuvent être librement consultables ou non sans que cela confère un droit de redistribuer leurs données ; les licences doivent être contrôlées dataset par dataset. Pour le working paper sur les routes en RDC, la notice institutionnelle indique une publication Banque mondiale et une diffusion sous licence ouverte dans les métadonnées associées, mais ce statut ne doit pas être généralisé à ses sources de données sous-jacentes. citeturn567117search0turn567117search6

## Décisions analytiques, alternatives et expériences discriminantes

Les statuts ci-dessous sont **des qualifications de cette analyse uniquement** ; ils ne modifient aucun registre. `C` signifie contrainte/constat imposé ou suffisamment établi, `H` hypothèse à éprouver, `R` recommandation, `A` arbitrage ou information encore ouvert, `D` conséquence logiquement tranchable dans la portée de cette passe. La sémantique opérationnelle exacte du registre parent devra être vérifiée sur les annexes G1R avant toute écriture future. Le mandat demande explicitement de distinguer les décisions mûres, les recommandations et les arbitrages plutôt que de tout ratifier prématurément. fileciteturn1file0

| Sujet | Statut | Décision / proposition | Mode et justification |
|---|---|---|---|
| Séparation simulation / jeu | **C** | Une loi simulée ne doit pas être remplacée par un réglage de gameplay | Contrainte explicite du mandat |
| Fidélité du combat | **C** | Résolution symbolique non opérationnelle uniquement | Contrainte explicite de la demande courante |
| Architecture temporelle | **D** | Séparer incident rapide, relation politico-sociale, flux urbains et stocks urbains lents | Les familles scientifiques ont des domaines temporels incompatibles ; les fusionner serait une erreur de type |
| Guerre / paix | **R** | Modèle de bargaining + états institutionnels, comparé à machine à états et modèle de durée | Les mécanismes de Fearon et Fortna sont utiles mais non universels. citeturn317992search4turn567117search3 |
| Infrastructure → paix | **A** | Ne pas fixer le signe global | Les effets sont contextuels et l’identification empirique disponible ne justifie pas une loi universelle. citeturn567117search0turn567117search8 |
| Urbanisme | **R** | Représentation par stocks + réseaux + usages ; standard sémantique externe seulement comme référence | CityGML normalise la représentation mais pas la dynamique. citeturn954591search3turn954591search16 |
| Mobilité | **R** | Graphe simple par défaut, modèle de flux type CTM seulement lorsque nécessaire | Le CTM est spécialisé pour dynamique de trafic, pas pour croissance urbaine séculaire. citeturn954591search2turn954591search19 |
| Calibration | **D** | Calibration locale avec tests d’identifiabilité ; pas de fit global compensatoire | Mandat + risques connus de non-identifiabilité. fileciteturn1file0 citeturn317992search3 |
| Ports/UID/mappings du projet | **A** | Aucun nouveau nom ou mapping | Annexes contractuelles critiques non ouvertes |
| RNG/replay exact | **A** | Principe de replay retenu, raccord exact non ratifié | Contrat RNG G1R seulement référencé |
| Coefficients sociaux et urbains | **H/A** | Toutes les valeurs restent à documenter ou calibrer localement | Aucune donnée ouverte ici ne justifie des valeurs |

### Expériences à préenregistrer pour départager les familles

**Bargaining et récidive.** Comparer une machine à états de conflit, un modèle de négociation explicite et un modèle de durée sur les mêmes épisodes retenus avant analyse. Les sorties préenregistrées devraient être durée d’accord, taux de rupture, dépendance à l’historique, calibration hors échantillon, stabilité aux paramètres et coût computationnel. Une famille ne serait retenue que si elle améliore une sortie nécessaire sans perdre l’explicabilité ou l’identifiabilité. Les mécanismes d’information et d’engagement de Fearon fournissent des contrastes théoriques précis pour cette expérience. citeturn317992search4

**Paix institutionnelle.** Comparer un effet direct « présence d’institution » à un modèle médié par information, vérification, incident et engagement. L’hypothèse discriminante est que le modèle médié devrait mieux transférer entre types d’institutions parce qu’il ne dépend pas d’une étiquette institutionnelle. Les études de Fortna donnent des mécanismes candidats mais, du fait de la sélection non aléatoire des missions, l’effet empirique ne doit pas être utilisé comme coefficient brut. citeturn567117search1turn567117search3

**Infrastructure et conflictualité.** Comparer trois hypothèses préenregistrées : effet monotone bénéfique de l’accessibilité ; absence d’effet propre après contrôle ; effet contextuel avec interaction maintenance/gouvernance/usages. Le résultat RDC donne une raison empirique de ne pas préjuger le signe, tout en fournissant un cas de validation possible hors du corpus de calibration. citeturn567117search0turn567117search8

**Reconstruction urbaine.** Comparer une réparation indépendante de chaque service à un modèle de graphe d’interdépendances. Les critères devraient être capacité à reproduire les cascades définies par fixtures synthétiques, temps de récupération, conservation des stocks et sensibilité à l’ordre de réparation. La littérature sur interdépendances d’infrastructures justifie la famille structurée mais ne fournit pas ses paramètres locaux. citeturn528212search3

**Mobilité.** Comparer accessibilité par graphe, capacité agrégée et CTM sur les seules sorties demandant une congestion explicite. Avant exécution, fixer les métriques : erreur de temps de trajet ou de débit sur données de validation, différence dans les décisions de jeu, coût CPU/mémoire et stabilité au changement de résolution. Si le CTM n’améliore pas une sortie utile, la représentation plus simple doit être conservée. Le CTM a une base théorique solide pour le trafic, mais sa complexité n’est pas gratuitement justifiée. citeturn954591search2turn954591search19

**Résolution fictionnelle du combat.** Comparer un résolveur entièrement déterministe, un résolveur à tables symboliques et un résolveur pseudo-aléatoire reproductible. Ne mesurer aucune performance d’arme réelle. Les critères doivent être répétabilité, sensibilité monotone aux états abstraits, absence de stratégies dominantes triviales, capacité du joueur à prédire qualitativement les conséquences et préférence/agency en test humain.

**Échelle et agrégation.** Pour tout mécanisme existant à la fois au niveau individu et collectivité, comparer « agrégation d’événements » à « stock-flux collectif autonome ». Les tests doivent vérifier conservation, absence de double comptage, invariance sous raffinement/coarsening et respect de l’autorité de l’état. Cette expérience dépend directement des contrats de représentation P04/G1R et ne peut être finalisée avant leur ouverture.

**Calibration locale.** Pour chaque relation non exacte, préenregistrer au moins une forme parcimonieuse et une alternative flexible ; tester identifiabilité, profils de vraisemblance ou diagnostic équivalent, sensibilité globale/localisée, collinéarité et validation bloquée temporelle/spatiale. Les travaux de Raue et de Roberts motivent respectivement l’examen d’identifiabilité et la validation structurée. citeturn317992search3turn528212search2

Ces expériences doivent rester **discriminantes**, et non devenir une course au meilleur score après observation des résultats. Le protocole, les métriques, seuils de décision et exclusions doivent être fixés avant exécution ; si deux modèles sont empiriquement indiscernables, la parcimonie, l’auditabilité et le coût deviennent des critères légitimes, mais pas une prétendue preuve de vérité.

## Limites, pièces nécessaires à la reprise et conclusion de passe

La conclusion scientifique indépendante est suffisamment robuste pour retenir une architecture : guerre et paix comme processus relationnels et institutionnels, combat comme résolveur fictionnel abstrait, ville comme combinaison de stocks et réseaux, mobilité comme flux à fidélité adaptative, véhicules comme actifs de mobilité et maintenance, et armes comme objets symboliques. Les effets entre ces sous-systèmes doivent passer par des médiateurs observables — accessibilité, capacité, disponibilité, engagements, information, confiance, service — plutôt que par de grands coefficients globaux. Cette architecture est cohérente avec la littérature sur bargaining, maintien de la paix, infrastructures interdépendantes, trafic et validation des modèles. citeturn317992search4turn567117search1turn528212search3turn954591search2turn317992search3

En revanche, la **conclusion d’intégration au projet** reste suspendue. Les pièces suivantes sont les minimums à ouvrir individuellement pour lever ce blocage sans exiger de ZIP :

| Groupe | Pièces nécessaires à la reprise |
|---|---|
| Mandat et méthode | `LH_P05-X-..._annexe000_mandat_architecture_v1_part001.md` ; `LH_P05-X-..._annexe000b_calibration_v1_part001.md` |
| BASE — preuves et runtime | `annexe001_base_SOURCES`, `annexe012_base_kernel_contracts`, `annexe016_base_registre_individu_arbitre`, `annexe020_base_evidence_bindings`, `annexe171_base_fitter`, `annexe173_base_game_core`, `annexe174_base_game_links`, `annexe176_base_kernels`, `annexe177_base_pipeline`, `annexe179_base_runtime` |
| G2 | `annexe183_g2_M40_port_spec`, `185_candidate_items`, `189_crosswalk`, `190_dependency_edges`, `191_functional_hierarchy`, `192_gaps`, `193_gate_receipt`, `194_historical_producer_routes`, `195_historical_schema_fields`, `205_mechanism_contracts_candidates`, `207_producer_role_rules`, `212_review_receipt`, `213_scc_plan`, `219_source_manifest`, `223_specialized_mechanism_review` |
| G1R | `annexe227_KEEP`, `229_epistemic_contract`, `230_identity_and_authority`, `231_invariants`, `232_semantic_contracts`, `233_transition_contract`, `239_coupling_contract`, `240_execution_contract`, `241_numeric_contract`, `242_replay_contract`, `243_resolution_handoff`, `244_rng_contract`, `245_time_contract`, `246_decision_register`, `249_gate_receipt`, `253_P05`, `259_manifest`, `264_mechanism_scheduler_matrix`, `273_temporal_overlay` |
| P04 v2 | `annexe291_boundary_ports`, `296_decision_P04`, `316_gate_receipt`, `317_handoff`, `318_initial_world_schema`, `319_manifest`, `360_representation_contracts` |
| P04x | `annexe371_delivery_receipt`, `annexe374_boundary_ports` parties 001–003, `annexe387_P05_interface`, `annexe394_representation_contracts` parties 001–003, `annexe397_run_manifest`, `annexe400_gate_receipt` |

Ces noms et leur caractère prioritaire proviennent de l’index préparé ; ils sont ici demandés précisément parce qu’ils contrôlent les identités, contrats, frontières, temporalités et méthodes dont dépendrait une production P05-X. fileciteturn1file1 Le manifeste et le verrou rapportent leurs révisions et empreintes, mais la reprise doit vérifier leur contenu et non se contenter des métadonnées. fileciteturn2file0 fileciteturn2file1

Les absences historiques déjà connues restent circonscrites : l’absence de `P04_proofs.zip` n’empêche pas l’analyse indépendante ; l’original P04x doit rester distingué de sa reconstruction ; P02 v2 doit rester qualifié `PARTIAL`; et les reçus des lots voisins ne doivent pas être interprétés comme délégation d’autorité. fileciteturn1file2

La passe 1 aboutit donc aux conclusions suivantes : **scientifiquement, les familles de mécanismes et les expériences discriminantes sont suffisamment définies pour informer une future passe de production ; contractuellement, les annexes critiques n’étant pas ouvertes individuellement dans cette session, aucun UID, port, mapping de fonction, coefficient, recette finale ni décision parentale ne peut être ratifié. Le statut n’est pas `READY_FOR_RESEARCH` pour l’intégration projet ; il reste `INPUTS_UNVERIFIED` sur ce sous-périmètre. Aucune passe 2 n’est exécutée ici.**