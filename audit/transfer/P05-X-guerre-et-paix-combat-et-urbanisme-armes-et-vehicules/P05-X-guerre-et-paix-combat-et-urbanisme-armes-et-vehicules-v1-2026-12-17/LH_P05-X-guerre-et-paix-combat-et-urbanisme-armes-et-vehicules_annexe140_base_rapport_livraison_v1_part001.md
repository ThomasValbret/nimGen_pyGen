# Interactions causales — livraison du 14 décembre 2026

## Résultat et statut

Le prototype `worldfit 0.3.0` contient une correction du vol et un mode social expérimental exécuté. Il conserve les personnes, comptes, stocks, besoins corporels, horloge, journal d'entrées et identifiants du noyau existant. Il ajoute des routines, rencontres situées, relations dirigées, décisions réciproques, déclarations, connaissances privées, enquêtes et engagements familiaux.

**Correction de conception demandée par Quentin : chaque comportement doit être construit depuis d'autres choses.** Une variable supplémentaire n'explique rien si elle sert simplement à déclencher le résultat attendu. Le travail distingue donc racines initiales, états acquis, vues dérivées, connaissances reçues et paramètres des règles.

**Statut :** mécanismes proposés et réalisés dans un prototype révisable. Leur implémentation ne ratifie ni une psychologie universelle, ni le modèle de toutes les couches du monde. Les coefficients sont des conventions de jeu déclarées. Les résultats chiffrés ci-dessous sont des mesures des exécutions livrées.

## D'où viennent les choses

| État ou action | Construction effective dans ce lot | Frontière restant explicite |
|---|---|---|
| A devient employé | candidature, poste disponible, budget, compétence effective, disponibilité et salaire acceptable | Le poste, le budget et la date de candidature sont fournis par le cas d'essai. |
| F rencontre A | contrats et horaires compatibles, déplacements, présence réelle et tâche commune | Le planificateur utilise un petit ensemble de lieux et de créneaux. |
| F apprécie A | expériences répétées, préférences des deux participants, qualité de tâche issue de leurs capacités et compétences | Les préférences initiales sont choisies, pas reconstruites depuis une biographie entière. |
| F et A se donnent rendez-vous | évaluations distinctes, accord réciproque, disponibilité, trajet et maintien de l'accord lors de l'exécution | Le répertoire des rendez-vous reste limité. |
| F reste au foyer et dissimule | attachement, enfants, normes, autonomie, logement de remplacement, fonds réellement accessibles et soutien effectivement versé | Les possibilités de logement et de garde sont des offres collectives explicites. |
| H s'interroge | retour attendu manqué ou autre indice réellement observé, explication reçue, incohérence avec une connaissance précédente | La croyance est une approximation bornée, pas une inférence probabiliste générale. |
| H vérifie une sortie | état de ses informations, coût du temps et du salaire perdu, garde, respect de la vie privée et autres options | Il se rend au lieu qu'il connaît, même si ce lieu est devenu faux à son insu. |
| C donne un témoignage | souvenir d'un départ effectivement vu, présence du demandeur, transmission différée | Il témoigne d'une heure de départ, pas d'une destination qu'il ignore. |
| Les enfants réagissent | présence ou absence des adultes, garde, dispute entendue, besoins et attachements | Ils n'acquièrent pas magiquement la connaissance de la liaison. |

Les dimensions générales réutilisent le catalogue : affiliation et attachement, curiosité, confort, autonomie, normes d'honnêteté, d'engagement, de discrétion et de responsabilité parentale ; les intérêts utilisent les préférences d'activité. L'ouverture aux contacts romantiques est une préférence générale, jamais une attirance initiale pour une personne désignée. Le raccord provisoire de la franchise à la réactivité est une approximation particulièrement discutable, déclarée dans la configuration, sans équivalence psychologique revendiquée.

Le premier rendez-vous ne constitue pas automatiquement une liaison. Le désir d'un participant n'engage pas l'autre. Une déclaration n'est pas le fait qu'elle affirme. Un doute n'est pas une preuve. Ces distinctions portent sur des objets et mises à jour distincts dans l'exécution.

### Ce qui est choisi au départ

La famille, les deux enfants, les emplois existants, les lieux, les moyens, les dispositions et les horaires connus sont des conditions initiales synthétiques. La candidature de A est inscrite dans le livre à l'heure simulée 48. Son acceptation est calculée selon les conditions du poste. Le moteur n'a pas encore produit cette candidature depuis une économie complète et une trajectoire professionnelle.

Aucune entrée du livre n'ordonne une liaison, un mensonge, une découverte ou une rupture à une date donnée. Le cas initial favorise néanmoins la situation à éprouver : les trois graines de base suivent les mêmes principales étapes sociales. Cette campagne prouve une chaîne réalisable et des bifurcations contrôlées ; elle ne prouve pas une diversité satisfaisante de toute une population.

## Chronique réellement obtenue

Graine `foyer-a`, six personnes, trente jours. J1 commence à l'heure simulée zéro. Les dates suivantes sont extraites du journal d'événements, pas inscrites comme objectifs de la simulation.

| Temps simulé | Événement | Référence dans la trace |
|---|---|---|
| J3, 00 h | Candidature acceptée | `event-000000188` |
| J5, 14 h | Premier intérêt de F pour A | `event-000000461` |
| J8, 17 h | Premier rendez-vous, sans intimité | `event-000000719` |
| J10, 06 h | H demande une explication | `event-000000900` |
| J11, 06 h | H choisit de vérifier la sortie | `event-000001013` |
| J11, 17 h | Premier rendez-vous intime | `event-000001054` |
| J11, 17 h | F choisit de dissimuler | `event-000001055` |
| J11, 18 h | H reçoit le témoignage sur le départ | `event-000001056` |
| J12, 08 h | H révise son attente sur la fin du travail | `event-000001141` |
| J13, 06 h | H choisit de suivre F | `event-000001245` |
| J15, 17 h | H observe un geste intime | `event-000001433` |
| J16, 06 h | Première confrontation | `event-000001508` |
| J17, 19 h | Une soirée promise est manquée | `event-000001679` |
| J20, 19 h | Une soirée promise est tenue | `event-000001983` |

L'explication reçue peut modifier l'horaire attendu : H prend en compte une déclaration jugée crédible même si elle est fausse. Le moteur ne consulte pas un drapeau caché de mensonge pour décider s'il faut la croire. Un témoignage sur un départ d'hier reste daté ; il ne réécrit pas automatiquement l'horaire habituel de demain.

Après confrontation, une proposition de soirée familiale peut être acceptée. La confiance n'augmente pas au seul mot « négocier » : il faut une réponse, un engagement, puis l'observation de son respect ou de son échec. La trace contient des engagements manqués et tenus. La famille ne se sépare pas dans ces trois exécutions par défaut ; les possibilités de séparation sont contrôlées par des cas dédiés, avec logement et fonds réellement nécessaires.

## Interventions qui coupent ou déplacent la chaîne

| Intervention, même graine | Résultat observé | Ce qu'elle vérifie |
|---|---|---|
| Horaires de A sans chevauchement avec F | Aucun contact de travail entre eux ; familiarité, attirance et intimité restent nulles ; aucune relation romantique. | L'embauche ou le temps écoulé ne suffit pas. |
| A refuse la relation | Les contacts de travail demeurent ; attirance et familiarité peuvent progresser ; aucune intimité réciproque. | Le désir de F ne remplace pas le choix de A. |
| Le joueur confronte après une absence observée | Les états mécaniques divergent ; la liaison peut néanmoins continuer. | Une intervention a des conséquences sans garantir le résultat souhaité. |
| Le joueur finance une garde avant une absence | Les événements de garde non couverte passent de quatre à deux ; le paiement et la durée de garde sont effectifs. | Les enfants et les moyens matériels participent à la chaîne. |

Les événements de garde comptent ici des heures non couvertes pour un enfant ; ce ne sont ni quatre enfants différents ni une mesure clinique. Les interventions de confrontation et de garde ciblent des moments repérés dans l'exécution de référence : le protocole le déclare. La divergence compare des corps, relations, croyances, ressources et présences, en excluant la seule différence du livre ou des identifiants de trace.

## Correction du vol

L'ancien score accordait un bénéfice de survie à un vol même lorsque le personnage disposait déjà de la portion utile. Le classement des cibles mélangeait aussi des millilitres et des kilojoules. Enfin, un besoin ordinaire pouvait activer une exception normative de survie.

Le choix vise désormais un bien concret, une quantité accessible et encore utile, une cible présente et des coûts. Le bien prévu reste le même jusqu'à l'exécution. L'exception de survie exige le seuil corporel critique prévu à cet effet. Le vol reste possible ; aucun quota ou taux cible n'a été ajouté.

Même ensemble de trois graines, quarante personnes, 168 heures par monde, sans intervention :

| Graine | Décisions de voler avant | Décisions de voler après |
|---|---:|---:|
| village-a | 88 | 43 |
| village-b | 16 | 1 |
| village-c | 94 | 47 |
| **Total** | **198** | **91** |

Les transferts effectivement réussis passent de 189 à 88. Les décisions de voler alors que la portion utile est déjà détenue passent de 89 à zéro dans cette campagne. Ces chiffres mesurent cette correction ; ils ne sont pas un taux de criminalité calibré. L'accumulation pour revente et les marchés du recel ne sont pas des objectifs modélisés ici.

Le reçu `results/theft/comparison.json` conserve les empreintes des versions comparées. `final_model_replay.json` rattache les résultats corrigés aux octets de la version finale après changement de son identifiant. Un ancien cas de test a été corrigé explicitement : il dépendait accidentellement du classement d'une soif ordinaire comme urgence vitale. Ses assertions sont conservées et sa condition normative initiale est désormais déclarée.

## Vérifications et portée des preuves

- **135 tests logiciels sur 135 passent**, sans erreur, échec ni test ignoré. Ils comprennent les tests historiques de l'atelier, du village, du vol et des interactions sociales.
- **20 contrôles de campagne sur 20 passent** : rejeu à l'octet, sauvegarde et reprise, conservation, présence réelle de la chaîne témoin, suppression d'occasions, refus, effets de garde et divergences mécaniques.
- Les sources sont identiques avant et après la campagne ; leurs empreintes sont enregistrées.
- Les tests sociaux couvrent notamment connaissance privée, absence de témoin omniscient, rendez-vous empêché, horaire secret non connu de l'enquêteur, révision des attentes, soins et paiements effectifs, absence de logement gratuit et invalidation d'une commande impossible avant son ajout au livre.
- Un audit complémentaire a réintroduit localement 12 défauts matériels : chacun a été rejeté par une assertion, sans erreur technique. Son reçu est conservé comme expérience intermédiaire sur une révision antérieure, pas présenté comme un rejeu historique ni comme une campagne de mutation des octets finaux.

Ces contrôles ne prouvent pas l'arité effective de toutes les émissions dans tous les états, l'intérêt de chaque couche, la validité empirique d'un coefficient ou la capacité à simuler des milliards d'individus pendant deux siècles.

## Utilisation

Ouvrir `chronique_causale_foyer_2026-12-14.html` dans un navigateur. Le lecteur fonctionne hors ligne. Il permet de choisir H, F, A ou un autre personnage, puis de consulter une vue « Atelier — faits complets » explicitement omnisciente. Les événements affichent les décisions, termes de scores et liens de causalité enregistrés qui sont disponibles dans le point de vue choisi. Le fichier d'atelier contient toutes les traces pour permettre ces comparaisons ; ce n'est pas une frontière de sécurité destinée à un joueur hostile.

Depuis le dossier extrait, Python 3.11 ou ultérieur suffit pour le jeu :

```bash
python -m worldfit chronicle --seed foyer-a --days 30 --output results/social/manual
python audit_social.py --output results/social/my_audit
```

L'audit complet, incluant l'atelier d'ajustement et ses dépendances scientifiques, s'obtient avec `python audit_social.py --full --output results/social/my_full_audit`. Les configurations, entrées et points d'intervention sont documentés dans le README. Le lecteur HTML consulte une trace ; les interventions se donnent au moteur par son livre JSON et sa commande, pas par des boutons dans ce lecteur.

## Limites et prochaine question de conception

Le mode social partage le noyau matériel, mais remplace le sélecteur d'activités libres du village par une politique de routines. Il ne faut donc pas déclarer les 153 liaisons historiques revalidées dans toutes les nouvelles actions. Les interactions amicales hors travail, les emplois du temps véritablement généraux, les biographies, le marché du travail, le droit de la famille et les changements de granularité demandent encore leur propre raccord.

La question suivante est la généralité des générateurs d'occasions : les mêmes expériences, objets de préférence, propositions et obligations doivent pouvoir produire entraide, amitié, rivalité, coopération et secrets professionnels. Le présent lot fournit des objets et contrôles réutilisables, mais son répertoire social reste centré sur le cas étudié.

## Contenu et traçabilité

L'archive fournit les sources complètes, données, recettes, tests, le contrat de conception `docs/causalite_sociale.md`, les sept exécutions sociales complètes (trois références et quatre interventions), leurs états, livres, observations, chroniques, reçus d'audit et la comparaison du vol. Les rapports synthétiques antérieurs du village et de l'ajustement sont conservés comme histoire. Les volumineuses traces brutes du village de la livraison précédente et les essais sociaux intermédiaires sont exclus et restent dans l'archive antérieure. Le manifeste décrit chaque fichier livré.

Les résultats viennent des fichiers `results/social/release/verification.json`, `results/social/release/campaign/campaign.json`, des journaux de cette campagne et de `results/theft`. Le document de conception ci-dessous donne les justifications structurelles et les sources primaires, distinctes de toute calibration des paramètres.

---

# Construire les interactions depuis leurs causes

Date : 14 décembre 2026.

Statut : contrat de conception et justification du prototype social. Les résultats effectivement exécutés sont consignés séparément dans `results/social`. Les nombres des configurations sont des conventions de jeu, sans prétention de calibration psychologique.

## Correction demandée

Quentin demande des interactions spécifiques, avec des chaînes causales visibles. Son exemple est une famille dont un parent noue une relation avec un collègue, conserve des raisons matérielles et familiales de rester dans son couple, dissimule des rendez-vous, et devient l'objet de soupçons puis éventuellement d'une enquête et d'une confrontation. Il précise : « il ne faut pas que ça vienne de nul part, ça doit être construit depuis d'autres choses ».

Le scénario sert donc à éprouver des mécanismes composables. Il ne prescrit ni liaison, ni mensonge, ni découverte, ni rupture. Les routines et les états initiaux sont les données de l'expérience ; une suite d'événements futurs ne doit pas être enregistrée dans ces données.

## Le manque du premier prototype

Les formes partagées sont nécessaires, mais un choix entre onze activités génériques ne définit pas suffisamment ce que les personnes font. `socialiser` ne précise ni interlocuteur, ni objet de la conversation, ni connaissance échangée, ni engagement. Une affinité globale ne permet pas de conserver simultanément un attachement au conjoint, une attirance pour un collègue et une obligation envers un enfant.

Il faut distinguer une formule, les données sur lesquelles elle porte et l'acte qu'elle évalue. La formule peut rester commune ; l'instance doit porter des personnes, un lieu, un objet, une période, des ressources, un contenu et une réponse. Une proposition de rendez-vous et une demande de garde utilisent plusieurs formes communes, tout en ayant des conditions et conséquences différentes.

## Origines admissibles des variables

Chaque champ nouveau doit appartenir à l'un des cas suivants.

| Origine | Exemple | Exigence |
|---|---|---|
| Fait initial | mariage existant, enfant, emploi, résidence | Donnée du scénario ou provenance de génération ; pas une conclusion future déjà injectée. |
| Disposition persistante | poids accordé à l'attachement ou au devoir | Réutiliser le registre individuel ; si nouvelle disposition, l'identifier et la relier aux formes qu'elle modifie. |
| État construit | confiance envers une personne | Historique des expériences pertinentes et règle de mise à jour. |
| Vue dérivée | coût anticipé de quitter le foyer | Calcul depuis logement accessible, ressources, droits, revenus et garde. |
| Connaissance | heure de départ supposée du conjoint | Observation, déclaration reçue ou inférence ; auteur, date et provenance. |
| Paramètre de la règle | vitesse d'apprentissage, durée du trajet | Convention ou donnée explicitement versionnée, commune à plusieurs instances. |
| Port d'une autre couche | poste vacant, salaire proposé | Producteur et autorité nommés ; valeur imposée dans un test déclarée comme condition de bord. |

Une variable n'est pas expliquée par le simple fait d'avoir reçu un nouveau nom. « Désir de tromper » ou « probabilité de découvrir » demanderaient eux aussi des causes ; les employer comme déclencheurs ne résout pas la question.

## Décomposition de l'exemple

### Emploi et occasions de rencontre

Un établissement a du travail à accomplir, des postes ou capacités disponibles et un budget. Un candidat a des compétences, une disponibilité, des informations sur l'offre et un intérêt à l'accepter. Leur combinaison peut former un contrat. Lorsque la couche de l'établissement n'est pas simulée, ces conditions sont des ports explicites du scénario.

Le contrat produit des créneaux, des lieux et des obligations. La présence effective dépend ensuite du trajet, des absences, des autres engagements et de l'état de la personne. Deux employés ne deviennent pas proches simplement parce que leur employeur est identique : il faut une occasion d'interagir.

### Expériences et relations adressées

Une relation est dirigée : F vers A est distinct de A vers F. Elle garde plusieurs dimensions, notamment familiarité, attachement, confiance, attirance et ressentiment. Le statut de couple ou l'accord d'exclusivité est un engagement, pas la valeur d'un sentiment.

Une mise à jour simple peut prendre la forme d'un apprentissage borné à partir d'une expérience. Le taux dépend de dispositions persistantes ; la cible et le signe dépendent du contenu de l'interaction et des préférences de l'acteur. La répétition seule ne suffit pas à imposer une évolution favorable : une personne peut apprécier une aide, s'ennuyer pendant une conversation ou mal vivre une transgression.

L'expression « après x jours » désigne alors une date de premier passage dans une situation où une action devient possible et intéressante. Elle dépend du nombre d'occasions, de leur qualité, des absences, des refus et des alternatives. Aucun délai universel de formation d'une liaison n'est nécessaire.

### Proposition, réponse et réalisation

Une envie ne réserve pas le temps de l'autre. Un acteur choisit de proposer ; le destinataire choisit sa réponse ; l'exécution vérifie encore le créneau, le lieu, les moyens, la présence et le maintien de l'accord. L'acceptation d'une conversation n'est pas l'acceptation de toute autre interaction.

Un statut relationnel vient d'actes accomplis et mutuellement acceptés. Une occasion manquée ou un refus doit interrompre ou modifier la chaîne. Les conditions sont évaluées à l'exécution : une ancienne intention n'autorise pas une interaction devenue impossible.

### Désirs concurrents et foyer

F peut simultanément apprécier A, rester attachée à H, bénéficier d'un logement et de ressources partagées, vouloir éviter un conflit et tenir à ses enfants. Ces conséquences sont évaluées séparément. La situation matérielle de H agit sur la sécurité du foyer et les possibilités de sortie, sans devenir un coefficient général d'infidélité.

Le coût de sortie doit renvoyer à des opérations concrètes : trouver un logement, obtenir un accès à des fonds, répartir les tâches, assurer la garde. Une approximation peut agréger ces coûts, mais sa décomposition doit rester inspectable. Les préférences du personnage pondèrent ces conséquences ; le moteur n'impose pas une priorité universelle.

### Temps et traces visibles

Un rendez-vous occupe un intervalle. Cet intervalle concurrence le travail, le trajet, le repas, le sommeil et les obligations familiales. Une absence peut réduire un revenu, imposer une tâche au conjoint ou laisser un besoin d'enfant insatisfait.

Un changement de sentiment caché ne modifie pas directement la connaissance de H. H peut constater un retour tardif, une promesse manquée, une conversation écourtée ou une explication incompatible avec un témoignage. Chacun de ces indices doit venir d'un acte ou d'une observation effectivement produit.

### Mensonge et connaissance

Le fait réel, la déclaration et la croyance sont des objets distincts. « F est restée au travail » est une proposition avec une période ; sa déclaration possède un auteur et un destinataire. Une personne peut mentir pour protéger un engagement, un avantage ou une relation, selon les coûts qu'elle anticipe.

Le collègue présent à une sortie peut connaître l'heure de départ. Il ne connaît pas automatiquement la destination. H peut recevoir ce témoignage avec retard et une confiance limitée. Une contradiction d'horaire soutient une hypothèse d'explication incorrecte ; elle n'établit pas à elle seule une liaison.

Les inférences doivent conserver leurs supports. Plusieurs répétitions du même récit ne sont pas plusieurs observations indépendantes. La mémoire et la crédibilité peuvent être approximées ; la provenance doit rester intelligible.

### Enquête, confrontation et enfants

Vérifier une sortie, suivre une personne ou poser une question sont des actions qui prennent du temps et répondent à une incertitude propre à l'acteur. Une filature exige une position, un horaire et une continuité d'observation. Si elle perd la personne, elle ne retrouve pas automatiquement sa destination cachée.

La confrontation dépend de ce qui a été appris et des options envisagées : demander une explication, négocier un engagement, se séparer ou maintenir le foyer. Une observation ne prescrit pas une réaction morale universelle et ne déclenche pas automatiquement de violence.

Les enfants sont des personnes avec des besoins, une présence, des liens et des informations limitées. Ils peuvent subir une absence ou un conflit observé et demander une présence. Ils n'ont pas à connaître une liaison pour modifier les contraintes du foyer. Une obligation de garde peut empêcher un rendez-vous ou retarder une enquête.

## Pourquoi ces formes mathématiques

Les bilans rendent le temps et les ressources exclusifs : une même heure disponible ne peut pas financer deux occupations incompatibles. Les mises à jour bornées séparent une expérience ponctuelle d'une relation durable. L'hystérésis évite qu'un engagement change à chaque variation infime. Les décisions multicritères compensatoires permettent des arbitrages contradictoires sans formule spéciale par personne.

La représentation explicite des propositions permet de comparer un témoignage au fait auquel il se rapporte. Une approximation de révision de croyance peut suffire au jeu si elle distingue doute et preuve, garde les sources et n'assimile pas répétition à indépendance. Une inférence bayésienne complète, une planification sous observabilité partielle et une négociation stratégique plus riche existent comme directions mathématiques, avec un coût de spécification et de calcul supérieur ; elles ne sont pas des prérequis à ce prototype.

La trace de causalité doit enregistrer les valeurs et alternatives consultées au moment de la décision. Le texte du journal est produit depuis ces enregistrements. Une explication reconstruite après le résultat pourrait inventer une raison qui n'a jamais participé au choix.

## Réfutations utiles

- Supprimer les occasions de rencontre doit supprimer la progression attribuée à ces rencontres.
- Le refus d'un participant doit empêcher la relation mutuellement consentie, même si l'autre la désire fortement.
- Modifier un fait caché sans modifier les observations ni l'état propre de H doit conserver ses choix dans cette situation.
- Un retard innocent peut créer une incertitude ; il ne constitue pas une preuve automatique de liaison.
- Un témoin absent ne fournit pas une heure de sortie qu'il n'a pas observée.
- Changer un horaire doit modifier les occasions et les contraintes avant de modifier les relations.
- Modifier les moyens de garde doit peser sur les occupations compatibles, pas seulement sur une ligne de texte.
- Un nom d'affichage n'est pas une règle de comportement ; l'algorithme ne doit pas tester les lettres F, H ou A.
- Même graine, même configuration et mêmes entrées doivent reproduire états, connaissances et événements.
- Les causes présentées dans une vue de personnage doivent être accessibles à ce personnage. La vue auteur est distincte.

## Sources d'architecture

Ces sources décrivent des systèmes et des choix de conception ; elles ne fournissent pas des coefficients psychologiques pour ce prototype.

- Ryan, Summerville, Mateas et Wardrip-Fruin, *Toward Characters Who Observe, Tell, Misremember, and Lie* (2015) : routines, connaissances propres aux personnages, observation, transmission et mensonge dans *Talk of the Town*. Le papier distingue la simulation alors réalisée du gameplay encore en développement. https://expressiveintelligence.github.io/papers/ryanEtAl_TowardCharactersWhoObserveTellMisrememberLie.pdf
- Evans et Short, *The AI Architecture of Versu* : pratiques sociales instanciées par des participants, décisions autonomes, relations et présentation des états au joueur. https://versu.com/wp-content/uploads/2014/05/versu.pdf

## Portée

Ce lot examine une couche individuelle située dans un foyer et des lieux de travail. Il ne constitue pas un moteur complet du droit, des entreprises ou de la démographie. Les conditions de bord de ces couches doivent être indiquées. Le même travail reste nécessaire lors de leur raccord : attribuer une autorité, conserver les objets et expliciter comment leurs états deviennent des possibilités ou contraintes pour les personnes.
