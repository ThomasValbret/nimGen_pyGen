# Lost Humanity — P05-D (§8) : foyers, équipages, travail, revenus, consommation, loisirs, soin et dépendance

## Corpus réellement disponible, limites documentaires et statut des preuves

La présente passe reste strictement limitée à P05-D. Aucune connexion à Notion ou GitHub n’a été tentée, aucun registre ni dépôt n’a été modifié, et aucun artefact de livraison n’a été créé. Les liens Notion/GitHub fournis dans le mandat sont donc traités comme provenance uniquement.

La pièce explicitement demandée, `Lost_Humanity_programme_autonome_2026-12-16.md`, n’est pas présente parmi les fichiers effectivement accessibles dans l’espace importé examiné. Le dossier de préparation précédent ne contient pas non plus les trois fichiers obligatoires annoncés (`LH_P05-D_research_input.md`, `input_manifest.json`, `missing_inputs.md`). La tentative de recherche plein texte dans les fichiers importés n’a pas abouti côté moteur de recherche documentaire ; l’analyse a donc été fondée sur les fichiers réellement présents dans `/mnt/data`, sans présumer l’existence d’une pièce absente.

Le corpus local utile est néanmoins substantiel. L’archive [G2 v2](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip) contient bien une racine `nimGen_pyGen-94fd654febe73f0c54c094fbd17e37aec80f8662`, ce qui correspond exactement au commit G2 v2 donné dans le mandat. Son SHA-256 local est `89a923a97fb6a51ef62c071b4a46555bb935918a4ad85628f069825953941f91`. Le rapport [Contrats fondamentaux](sandbox:/mnt/data/Contrats%20fondamentaux.txt), SHA-256 `7b3a23be5080cec5318aa23c6f8ab75fc3886c6199827d10c51f335c621d018b`, décrit G1 comme `PARTIAL`, avec ratification encore ouverte. Le rapport [Représentation multiscalaire](sandbox:/mnt/data/Repr%C3%A9sentation%20multiscalaire.md), SHA-256 `d2535d8815a708af284fe28aaf2c975ea14ecd001fde3f8bf9e25be96d8a62e4`, fournit les résultats P04. Le rapport [P04x Recherche contradictoire](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md), SHA-256 `539a719c1cf814426e707be3f0d4daf4352c64f56bdbc4ef121882e866cba491`, est disponible, mais le paquet complet de preuves P04x mentionné dans le mandat ne l’est pas ici.

Le sous-périmètre **G1R/P03-R exact** reste donc bloqué : aucun paquet dont on puisse vérifier localement le commit `6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa` et les contrats ratifiés correspondants n’a été trouvé dans les pièces accessibles. Il serait donc incorrect d’affirmer qu’un UID, un port ou une décision spécifique est « ratifié G1R » sur la seule base des rapports antérieurs. De même, P04x indique lui-même que ses recommandations R-A à R-G restent en attente de ratification, et que C8/C9 sont des candidats, non des décisions définitives. [P04x Recherche contradictoire](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md)

En revanche, G2 v2 est exploitable comme inventaire candidat. Son propre `README.md` indique explicitement que G2 reste `PARTIAL`, que P05/P06/P07 consomment les contrats candidats, et qu’il n’existe **aucune ratification implicite**. Son `coverage_report.md` précise également que foyer et équipage sont des organisations distinctes, porteuses de contrats, de logement/support-vie et de soins ; la ville, elle, porte notamment le réseau de travail, soins, loisirs et services. [Archive G2 v2](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip)

**Conséquence de méthode.** Les décisions proposées ci-dessous ne sont pas présentées comme ratifiées. Les éléments G2 existants sont conservés par identité lorsqu’ils sont pertinents, mais ils restent candidats tant qu’une ratification documentaire n’est pas vérifiable. Les conclusions scientifiques externes servent à comparer les modèles et à définir des expériences discriminantes, pas à fabriquer rétroactivement un contrat de projet.

## Contraintes KEEP héritées et noyau P05-D à préserver

Le socle accessible impose plusieurs contraintes qui doivent être traitées comme **KEEP**, même lorsque leur statut de ratification finale ne peut pas être reconstitué ici. P01 sépare identité, représentation et résolution ; préconise une autorité logique unique par clé d’état ; distingue faits, croyances, prévisions et latents ; demande des mécanismes avec proposition, vérification des préconditions et commit atomique ; exige une neutralité ludique où le jeu utilise les lois du monde sans les modifier implicitement ; et demande de ne pas faire dépendre les futurs de l’ordre d’une observation passive. [Contrats fondamentaux](sandbox:/mnt/data/Contrats%20fondamentaux.txt)

P04 fournit sur ce point des preuves locales plus fortes : quinze invariants synthétiques passent, dont persistance des UID/références, unicité de l’autorité logique, conservation comptable, échéances, neutralité d’observation passive et adressage RNG sémantique. Il montre aussi qu’un RNG global consommé selon l’ordre d’observation peut modifier massivement les états latents, tandis qu’un adressage sémantique stable évite cette dépendance. La conclusion P04 reste `PARTIAL`, mais les contre-exemples produits rendent non défendable un P05-D où ouvrir un panneau « foyer », inspecter un équipage ou changer le niveau de détail modifierait les allocations futures. [Représentation multiscalaire](sandbox:/mnt/data/Repr%C3%A9sentation%20multiscalaire.md)

P04x renforce cette séparation entre **ontologie, résolution de calcul et autorité sur l’état**. Ses expériences montrent notamment que préserver seulement des marges ou des moments peut détruire des dépendances causales importantes, et que la représentation doit être suffisante pour le mécanisme considéré. Ses interfaces P05 sont candidates et non ratifiées ; il faut donc conserver le principe sans adopter silencieusement un schéma précis absent du paquet de preuves complet. [P04x Recherche contradictoire](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md)

G2 v2 fournit des identités candidates directement pertinentes. Elles ne doivent ni être renommées ni remplacées sans raison démontrée :

| UID G2 v2 | Élément candidat | Implication P05-D |
|---|---|---|
| `p02:866b75d69bde90ba` | `foyer_equipage.norme_partage` | règle explicite de contribution/allocation interne |
| `p02:7ce68417a6afc013` | `foyer_equipage.norme_soin` | engagements envers personnes dépendantes |
| `p02:73269fae113d5961` | `foyer_equipage.contribution_membre[membre,devise]` | flux membre → collectif |
| `p02:3291609cdbb114c3` | `foyer_equipage.paiements_exterieurs[devise]` | sorties du collectif |
| `p02:78b5560ee47301f7` | `foyer_equipage.revenus_exterieurs[devise]` | entrées externes du collectif |
| `p02:873430f82b704879` | `foyer_equipage.service_dette[contrat]` | vue dérivée, non stock autonome |
| `p02:6807b2c122f58e6f` | `foyer_equipage.soin_affecte[beneficiaire,aidant]` | affectation concrète du soin |
| `p02:fc925fed6045319d` | `foyer_equipage.travail_affecte[tache,membre]` | affectation du travail |
| `p02:c3e7c03ba8cb55b8` | `foyer_equipage.approvisionnement[ressource]` | entrées physiques |
| `p02:9530cfb78beceead` | `foyer_equipage.consommation[ressource,usage]` | sorties physiques par usage |
| `p02:0ef2ef5e512d9058` | `foyer_equipage.graphe_appartenance` | appartenance organisationnelle |
| `p02:20e9f90a959e20f1` | `foyer_equipage.graphe_soin` | réseau aidant–bénéficiaire |
| `p02:5755b369d56cdee7` | `foyer_equipage.reservations_partagees[ressource]` | contention et réservation |
| `p02:173bc266d34e6be8` | `foyer_equipage.charte_collective` | règles/droits/obligations |
| `p02:3cbe298f2313619b` | `foyer_equipage.regle_admission` | entrée dans le collectif |
| `p02:7d77de43f70a8808` | `foyer_equipage.regle_depart` | sortie et obligations résiduelles |
| `p02:c415306c7068c031` | `foyer_equipage.regle_urgence` | pouvoirs d’urgence explicites |
| `p02:3e692dcd3282623b` | `foyer_equipage.repartition_autorite` | rôles et droits décisionnels |

Tous sont issus de l’archive G2 v2 effectivement disponible ; le propriétaire candidat y est formulé comme « actual household OR crew UID, never assumed equal » pour plusieurs états collectifs. Cela interdit précisément de confondre foyer et équipage sous prétexte qu’ils partagent une interface. [Archive G2 v2](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip)

Le bon niveau P05-D est donc celui d’un **collectif organisé qui reçoit des flux externes, alloue du temps et des ressources, entretient des engagements et produit des consommations/soins/travaux**, sans s’approprier les mécanismes du marché du travail, de la ville, du système de santé ou de la macroéconomie qui appartiennent à d’autres lots. P05-D doit consommer leurs offres, prix, services, contraintes et contrats par ports explicites ; il ne doit pas les recalculer localement.

## Foyer et équipage : modèle organisationnel contradictoire

Le premier arbitrage scientifique important est de rejeter le « foyer unitaire » comme hypothèse générale. Dans un modèle unitaire, le foyer se comporte comme s’il possédait une préférence unique et mettait intégralement en commun ses ressources. Chiappori développe au contraire un modèle collectif où les membres conservent leurs préférences et où une règle de partage répartit les ressources avant les choix individuels ; cette structure produit des restrictions empiriquement testables. citeturn419380search3 L’expérience naturelle étudiée par Lundberg, Pollak et Wales sur la réforme britannique des allocations familiales rejette précisément l’idée que seule la somme totale du revenu du couple compte : changer le bénéficiaire du transfert a modifié la structure des dépenses. citeturn419380search8turn419380search9

Cela correspond remarquablement bien à `norme_partage`, `contribution_membre`, `revenus_exterieurs` et `paiements_exterieurs` déjà présents dans G2. La recommandation P05-D n’est donc **pas** « un portefeuille par foyer », mais un système à deux niveaux : comptes et droits individuels d’une part, comptes/ressources réellement collectivisés d’autre part. L’entrée d’un salaire chez un membre ne doit pas automatiquement devenir un actif commun ; un mécanisme de contribution, transfert, mandat, propriété ou obligation doit effectuer ce passage. Cette règle préserve simultanément la littérature empirique et la séparation d’autorité G1.

Une forme minimale candidate est :

\[
F_h^{c}(t)=R^{ext}_{h,c}(t)+\sum_i C_{i\to h,c}(t)
-P^{ext}_{h,c}(t)-A_{h,c}(t)-D_{h,c}(t),
\]

où \(F_h^c\) est le flux net collectif dans la devise \(c\), \(R^{ext}\) les revenus reçus directement par le collectif, \(C_{i\to h}\) les contributions réellement effectuées par les membres, \(P^{ext}\) les paiements externes, \(A\) les acquisitions et \(D\) le service de dette. Cette équation est un **contrat comptable candidat**, pas une nouvelle ontologie monétaire : elle ne doit pas dupliquer les comptes source ni transformer un flux en stock. `service_dette` étant déjà qualifié comme vue dérivée dans G2, il ne devrait notamment pas devenir un deuxième solde de dette indépendant. [Archive G2 v2](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip)

L’équipage doit partager cette interface générale tout en ajoutant des contraintes que le foyer ordinaire n’a pas nécessairement. La version F de NASA-STD-3001 Volume 2, datée du 14 juillet 2026 et active, traite explicitement la répartition des tâches, la charge de travail, le sommeil, l’intimité, les loisirs, les fonctions médicales et l’habitabilité comme déterminants de santé et de performance des équipages. citeturn275258search0turn275258search1 Le standard impose des accommodations de sommeil adaptées et, pour les missions longues de plus de 30 jours, des possibilités d’intimité individuelle ; il lie ces exigences à la santé comportementale et à la performance. citeturn275258search2 Il considère également la recreation, le traitement médical, l’exercice, le stockage et la compatibilité des activités comme des contraintes d’architecture qui croissent avec la durée de mission. citeturn275258search7

Il serait cependant excessif d’en déduire une « loi universelle de cohésion d’équipage ». Le programme de recherche humain de la NASA reconnaît encore des lacunes sur les indicateurs, les seuils et la prédiction de la performance collective en missions longues, et souligne que de nombreuses populations d’étude diffèrent des astronautes. citeturn275258search5turn275258search6 Ainsi, P05-D peut exiger sommeil, repos, intimité, tâches et soins comme contraintes explicites pour un équipage, mais **ne devrait pas coder un coefficient universel de dégradation de cohésion avec le temps**.

Le modèle candidat le plus robuste est donc une interface commune `CollectifOrganisé`, avec deux espèces ontologiques distinctes : `Foyer` et `Equipage`. Elles partagent appartenance, autorité, ressources partagées, engagements, travail collectif, soin et règles de contribution, mais l’équipage peut activer des contraintes opérationnelles supplémentaires : rôle de mission, habilitation, tour de garde, incompatibilité de tâches, niveau minimal de repos, capacité médicale, support-vie et procédures d’urgence. Cette spécialisation conserve G2 sans fusionner les deux entités.

## Travail, revenus, consommation et loisirs

La contrainte la plus fondamentale du travail et du loisir est une contrainte de **temps**, pas une fonction de préférence. Becker a formalisé le fait que les ménages combinent biens de marché et temps pour produire des activités/« commodities », avec un coût d’opportunité du temps et un budget temporel conjoint au budget monétaire. citeturn419380search0turn419380search2 Pour Lost Humanity, le point utile n’est pas d’adopter toute la théorie de Becker, mais de rendre impossible la création implicite de temps lorsqu’un agent travaille, soigne, se déplace, dort et se divertit.

Le contrat minimal candidat est :

\[
T_i =
T_i^{sommeil}
+T_i^{travail}
+T_i^{domestique}
+T_i^{soin}
+T_i^{loisir}
+T_i^{trajet}
+T_i^{autre},
\]

sur une fenêtre temporelle explicitement définie. Une activité secondaire simultanée peut exister — par exemple surveiller un proche pendant une tâche domestique — mais elle doit alors porter une structure de simultanéité/capacité plutôt qu’être comptée deux fois comme temps intégral. L’étude de journaux de temps d’Urwin et al., portant sur 5 670 adultes et 11 003 journées, constate justement chez les aidants davantage de travail non marchand, moins de travail marchand et de sommeil, ainsi que davantage de multitâche et de fragmentation temporelle. citeturn419380search4turn419380search7

`travail_affecte[tache,membre]` doit donc être interprété comme une **affectation sous contraintes**, non comme un simple coefficient de production. Une tâche \(j\) de durée \(d_j\) ne peut être assignée au membre \(i\) que si compétence, disponibilité, équipement, santé et autorisation sont compatibles, et :

\[
\sum_j x_{ij}d_j \leq T_i^{disponible},
\qquad x_{ij}\in\{0,1\}
\]

pour les tâches incompatibles simultanément. Pour les équipages, cette structure est directement cohérente avec l’exigence NASA d’analyser les tâches, la charge de travail et leur répartition entre équipage et automatisation. citeturn275258search0turn275258search7 La productivité peut ensuite dépendre de la compétence, des outils, de la santé, de la fatigue et de l’environnement, mais P05-D ne dispose d’aucune preuve permettant de fixer une fonction universelle de productivité. Ce paramétrage doit donc rester mécanisme/scénario-dépendant.

Pour les **revenus**, P05-D ne devrait pas générer lui-même le marché du travail. Les offres, contrats, salaires, transferts ou prix doivent arriver par les mécanismes extérieurs compétents. Le foyer/équipage décide ensuite qui accepte une tâche, quels flux restent individuels et quelles contributions deviennent collectives. Cela évite que `revenus_exterieurs` fasse double emploi avec le mécanisme salarial externe. Le revenu du collectif est un résultat de contrats et de transferts, pas une caractéristique intrinsèque du foyer.

Pour la **consommation**, trois familles de modèles sont en concurrence. Le Linear Expenditure System de Stone permet de représenter des besoins minimaux \(\gamma_g\) et l’allocation du budget discrétionnaire entre catégories :

\[
q_g=\gamma_g+\frac{\beta_g}{p_g}
\left(Y-\sum_h p_h\gamma_h\right),
\qquad \sum_g\beta_g=1.
\]

Le système de Stone est historiquement une méthode de demande empirique et offre un bon compromis pour une simulation où l’on veut des planchers de besoin et des arbitrages simples. citeturn367134search2 Mais il devient inadapté sous forte pénurie si le « supernumerary income » est négatif : dans ce régime, il faut un mécanisme explicite de rationnement, substitution, dette, privation ou aide, pas une consommation négative.

Les modèles de demande plus riches, comme l’Almost Ideal Demand System, sont utiles pour la calibration empirique de parts budgétaires et d’élasticités, mais ils introduisent davantage de paramètres et n’apportent pas à eux seuls la logique de propriété, de partage ou de pénurie dont P05-D a besoin. Le noyau de simulation devrait donc rester stock-flux + besoins + règles de décision ; une demande économétrique peut être un module de calibration, pas l’autorité du monde.

Il faut aussi éviter une échelle d’équivalence domestique universelle. Deaton et Paxson montrent un paradoxe empirique important : à dépense totale par tête donnée, la dépense alimentaire par tête diminue avec la taille du ménage, alors que le raisonnement simple par économies d’échelle de biens publics domestiques pouvait prédire l’inverse pour un bien privé comme la nourriture. citeturn367134search3 Associé au rejet empirique du pooling intégral par Lundberg et al., ce résultat plaide contre une formule du type « besoin du foyer = taille × coefficient fixe » utilisée partout. citeturn419380search8turn419380search9

Le bon noyau est donc de distinguer au moins biens strictement individuels, biens partageables, capacités communes et biens rivaux à accès partagé. `approvisionnement[ressource]` doit modifier les stocks ou droits du collectif ; `consommation[ressource,usage]` doit les diminuer ou transformer selon un usage identifié ; `reservations_partagees[ressource]` doit arbitrer les contentions avant consommation effective. Cette séparation préserve les contrats G2 et permet au jeu d’exposer une décision lisible — qui reçoit la ration, qui utilise l’outil, qui occupe le lit — sans compromettre la simulation.

Le **loisir** ne devrait pas être « tout ce qui reste ». Il faut en faire un usage explicite du temps, avec activités, ressources et éventuellement participants. Pour un foyer, sa valeur comportementale peut dépendre des préférences individuelles, de relations sociales et du coût d’opportunité. Pour un équipage, les exigences NASA reconnaissent explicitement des capacités récréatives comme élément de santé comportementale ; sommeil, intimité et loisir ne sont donc pas interchangeables. citeturn275258search2turn275258search3 Il reste toutefois injustifié d’attribuer une conversion universelle « 1 heure de loisir = X bien-être ». Les effets doivent rester calibrables et, lorsqu’ils influencent une variable de santé ou de cohésion, passer par un mécanisme causal déclaré.

## Soin et dépendance : de l’état fonctionnel aux tâches réelles

Le terme « dépendance » doit être séparé de la maladie. Une personne peut souffrir d’une pathologie tout en restant autonome pour les actes quotidiens ; inversement, une limitation fonctionnelle peut produire un besoin d’assistance sans que P05-D ait à simuler toute l’étiologie médicale. Cette séparation permet de respecter le périmètre : P05-D traite les **besoins d’aide, leur assignation, leur coût en temps et ressources et leurs conséquences organisationnelles** ; le moteur médical ou physiologique éventuel reste une dépendance extérieure.

Deux instruments historiques donnent une base observable. L’Index of Activities of Daily Living de Katz et al. résume les fonctions de base : toilette corporelle, habillage, usage des toilettes, transferts, continence et alimentation ; l’étude originale s’appuyait sur plus de 2 000 évaluations de 1 001 personnes. citeturn367134search0turn367134search4 Lawton et Brody ont ensuite développé les activités instrumentales de la vie quotidienne, destinées à apprécier des capacités nécessaires à une vie indépendante au-delà des actes élémentaires. citeturn367134search1 Ces instruments ne sont pas des lois universelles de simulation et sont issus de la gérontologie ; ils constituent néanmoins une bonne inspiration pour représenter la dépendance comme **vecteur de capacités fonctionnelles**, plutôt que comme score unique opaque.

La recommandation est donc un vecteur de besoins :

\[
D_i =
(d_i^{alimentation},
d_i^{toilette},
d_i^{transfert},
d_i^{habillage},
d_i^{continence},
d_i^{mobilité},
d_i^{instrumental},\ldots)
\]

où chaque dimension est reliée à des **tâches de soin concrètes** définies par fréquence, durée, compétence, matériel, fenêtre temporelle, possibilité ou non de report et criticité. Les valeurs exactes de durée ne doivent pas être inventées à partir des échelles ADL/IADL : ces échelles indiquent une capacité fonctionnelle, pas un nombre universel de minutes de soin. Les durées devront être calibrées sur des données adaptées à la population ou au scénario.

`norme_soin` peut représenter l’engagement collectif ; `graphe_soin` représente qui peut ou doit aider qui ; `soin_affecte[beneficiaire,aidant]` est alors l’assignation effective d’une tâche. L’écart entre demande et affectation doit rester visible comme **soin non couvert, retardé ou externalisé**, jamais disparaître silencieusement. Cette architecture rend possibles des conséquences réalistes : perte de temps de travail, réduction de sommeil, déplacement de loisir, achat d’un service externe ou intervention d’un autre membre. L’association empirique observée par Urwin et al. entre soins informels, réduction du travail marchand et du sommeil, multitâche et fragmentation du temps soutient précisément cette intégration au budget temporel. citeturn419380search4turn419380search7

Pour un équipage, le même schéma s’étend au soin mutuel et aux urgences, mais avec exigences d’habilitation et de matériel. NASA-STD-3001 traite explicitement les fonctions médicales, la capacité de traitement et la conception des espaces en fonction du nombre de membres d’équipage, du niveau de soin et de la possibilité que plusieurs personnes nécessitent simultanément une attention médicale. citeturn275258search7 Une `regle_urgence` peut donc légitimement modifier temporairement l’ordre des priorités ou les pouvoirs décisionnels, à condition que l’urgence soit un événement causal explicite, avec début, autorité, contrôle et restitution — ce qui correspond déjà au domaine candidat de `p02:c415306c7068c031`. [Archive G2 v2](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip)

La dépendance crée enfin une contrainte multiscalaire importante. Une cohorte « 12 % de personnes dépendantes » peut suffire pour une statistique descriptive, mais pas pour un mécanisme d’affectation si les aidants, bénéficiaires, relations de parenté, compétences et horaires importent. P04/P04x ont déjà montré de façon générale que les marges seules peuvent être insuffisantes lorsqu’une relation ou une intervention dépend de la structure jointe. [Représentation multiscalaire](sandbox:/mnt/data/Repr%C3%A9sentation%20multiscalaire.md) [P04x Recherche contradictoire](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md) P05-D doit donc déclarer les statistiques suffisantes par mécanisme : agrégation possible pour une demande globale de repas, raffinement probablement nécessaire pour un soin nominatif à heure fixe ou une garde d’équipage critique.

## Fonctions candidates, expériences discriminantes et décisions proposées

Les fonctions candidates les plus défendables ne forment pas un « simulateur économique complet » ; elles constituent un contrat minimal permettant aux autres mécanismes du monde d’interagir avec le foyer ou l’équipage sans créer d’état redondant. Le noyau devrait comprendre une fonction d’appartenance/admission/départ ; une fonction de partage des droits et flux ; une affectation contrainte de tâches ; un budget temporel exact ; un traitement des revenus et paiements par ledger ; un mécanisme de consommation stock-flux ; une réservation de ressources partagées ; une génération de besoins de soin à partir de limitations fonctionnelles ; une affectation aidant–bénéficiaire ; et un agenda explicite de loisir/repos. Les modèles économétriques et psychosociaux plus riches doivent rester des extensions calibrées.

Les expériences discriminantes à mener ultérieurement sont les suivantes :

1. **Pooling contre partage explicite.** Construire deux foyers identiques en revenu total mais transférer une même somme à des membres différents. Un modèle de pooling intégral prédit une invariance de la consommation ; un modèle collectif peut prévoir une différence. La littérature Lundberg–Pollak–Wales donne une direction empirique claire pour rejeter l’invariance universelle. citeturn419380search8turn419380search9  
2. **Conservation du temps sous choc de soin.** Ajouter une tâche de soin non déléguable et vérifier qu’elle réduit nécessairement une autre utilisation de temps, déclenche une substitution/embauche ou devient explicitement non couverte. Aucun test ne doit créer une heure supplémentaire. Urwin et al. fournissent des directions empiriques plausibles mais pas un coefficient universel à reproduire. citeturn419380search4  
3. **Contention de travail.** Affecter à un même membre deux tâches incompatibles sur le même intervalle. Une seule doit pouvoir être engagée, ou une règle d’arbitrage explicite doit les séquencer. C’est la traduction P05-D directe des invariants G1 de contention et commit atomique. [Contrats fondamentaux](sandbox:/mnt/data/Contrats%20fondamentaux.txt)  
4. **Consommation sous pénurie.** Faire passer le revenu disponible sous le coût des minima d’un LES. Le système ne doit jamais produire de quantité négative ; il doit passer vers rationnement, substitution, dette, privation ou aide. Stone justifie la famille LES comme candidate, non le comportement hors domaine. citeturn367134search2  
5. **Économies d’échelle contradictoires.** Comparer une règle d’équivalence fixe à des structures de consommation où certains biens sont publics, privés ou partageables. Le modèle ne doit pas être « calibré » en forçant l’intuition simple que les grandes familles consomment davantage de tout bien privé par tête, puisque Deaton–Paxson documentent le paradoxe opposé pour l’alimentation. citeturn367134search3  
6. **Dépendance vectorielle contre score scalaire.** Donner à deux individus le même score synthétique mais des déficits fonctionnels différents ; si les tâches de soin requises diffèrent, le score scalaire est insuffisant. Katz et Lawton-Brody motivent la séparation entre catégories fonctionnelles. citeturn367134search0turn367134search1  
7. **Foyer contre équipage.** Soumettre les deux à la même demande de travail. Le foyer peut arbitrer par règles internes ordinaires ; l’équipage doit en plus respecter tours, rôles critiques, repos, intimité, habilitations médicales et contraintes de mission lorsque le scénario les active. Les exigences NASA rendent cette différence structurelle défendable. citeturn275258search0turn275258search2turn275258search7  
8. **Neutralité jeu/simulation et résolution.** Exécuter un monde avec et sans consultation répétée du panneau foyer/équipage, puis avec raffinement/déraffinement de représentation. À actions causales identiques, comptes, contrats, échéances et futurs adressés doivent rester identiques. Ce test réemploie les preuves P04/P04x au lieu de les recommencer. [Représentation multiscalaire](sandbox:/mnt/data/Repr%C3%A9sentation%20multiscalaire.md) [P04x Recherche contradictoire](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md)

À l’issue de cette passe, les **décisions proposées** sont les suivantes, sans les qualifier de ratifiées : conserver les UID G2 v2 pertinents plutôt que créer des doublons ; maintenir foyer et équipage comme identités distinctes partageant une interface organisationnelle ; garder simultanément droits/comptes individuels et ressources effectivement mutualisées ; rendre le pooling explicite via `norme_partage`/contributions ; imposer un budget temporel conservatif ; traiter le travail et le soin comme affectations sous contraintes ; rendre la dépendance multidimensionnelle et fonctionnelle ; représenter le soin non couvert au lieu de le faire disparaître ; faire de la consommation un mécanisme stock-flux avec besoins et rationnement explicites ; considérer LES comme option de politique/calibration simple, non comme loi du monde ; garder les modèles de demande plus riches comme extensions ; rendre le loisir explicite et non résiduel ; et spécialiser l’équipage par contraintes de mission, repos, intimité, support-vie, urgence et capacité médicale. Ces choix sont compatibles avec les preuves scientifiques disponibles et avec le socle local accessible, sans empiéter sur le marché du travail, la macroéconomie ou la médecine.

Les **arbitrages ouverts** restent substantiels : forme précise de la règle de partage ; traitement de la propriété privée/commune ; modèle de formation et dissolution des foyers ; taux et durée des tâches de soin ; définition opérationnelle des activités instrumentales hors contexte gériatrique ; mécanismes de substitution entre aidants ; effets quantifiés de fatigue et loisir ; apprentissage des compétences ; consommation en nature ; crédit et défaut ; choix des catégories de biens ; calibration des économies d’échelle ; dynamique de cohésion d’équipage ; et statistiques suffisantes autorisant l’agrégation de chaque mécanisme. Aucun de ces points ne dispose ici d’une justification suffisante pour recevoir un coefficient universel.

Les **lacunes documentaires** sont circonscrites : mandat autonome exact non vérifiable faute de `Lost_Humanity_programme_autonome_2026-12-16.md`, ratifications G1R/P03-R non vérifiables faute du paquet correspondant, et preuves P04x complètes absentes malgré le rapport disponible. Elles empêchent de déclarer certains ports, UID ou décisions comme ratifiés, mais elles ne bloquent pas la conclusion scientifique centrale : P05-D doit être un système d’allocations et d’engagements explicites, conservatif en temps et ressources, sensible à la distribution intra-collectif, capable de gérer le soin comme charge réelle, et assez structuré pour distinguer un foyer civil d’un équipage opérationnel.

Enfin, **aucune nouvelle décision n’est ratifiée par cette passe**. G2 v2 dit explicitement qu’il n’y a pas de ratification implicite ; P01 reste `PARTIAL` ; P04 reste `PARTIAL` ; P04x conserve ses recommandations en attente. [Archive G2 v2](sandbox:/mnt/data/G2_v2_nimGen_pyGen_94fd654.zip) [Contrats fondamentaux](sandbox:/mnt/data/Contrats%20fondamentaux.txt) [Représentation multiscalaire](sandbox:/mnt/data/Repr%C3%A9sentation%20multiscalaire.md) [P04x Recherche contradictoire](sandbox:/mnt/data/P04x%20Recherche%20contradictoire.md) Le résultat de P05-D à ce stade est donc un **ensemble d’options fortement discriminées et de décisions proposées**, non un registre de ratification.