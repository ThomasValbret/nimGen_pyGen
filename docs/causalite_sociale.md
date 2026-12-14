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
