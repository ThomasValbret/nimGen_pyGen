# Lost Humanity — Intégration du monde commun, v2

Date : 2026-12-23. Statut : chantier ouvert, première contribution additive en revue.
Base d'implémentation : `product/lost-humanity` à `1ca9de4fce2f3517d44e7e5e545f4776da7e8e09`.
Ce document prolonge `docs/integration/produit-v1/`. Il ne remplace ni les registres G2/G5 ni leurs preuves historiques.

## 1. Résultat recherché et limites de ce premier lot

Construire un même monde où les six niveaux d'organisation possèdent une richesse fonctionnelle propre : individu ; foyer/équipage, distincts ; village/îlot ; ville ; polity/colonie ; espèce. Ils ne constituent ni six moteurs indépendants, ni six parts exclusives des domaines matériels, sociaux, économiques et informationnels. Les relations peuvent traverser plusieurs niveaux ou relier deux entités d'un même niveau. L'espèce n'est pas automatiquement un acteur unitaire.

Chaque niveau doit devenir inspectable en détail. Il faut distinguer état réel, observations des agents, informations reçues et vue d'analyse. Une information peut être inconnue depuis une prise de jeu sans que sa cause manque à la simulation. Une consultation passive ne choisit pas les lois ou le futur du monde.

Le contrôle humain doit pouvoir remplacer une partie des choix autonomes sans isoler les entités contrôlées : actions paramétrables, ordres, priorités, plans persistants, délégation et interventions indirectes. Les possibilités de jeu seront éprouvées dans ce monde avant de choisir un genre. Aucun résultat de récit n'est garanti.

La portée n'est pas le foyer à quatre commandes d'INT-02. Cette livraison reste un acquis technique. Les capacités différées dans INT-01 doivent être réexaminées, pas définitivement exclues.

**Premier lot effectivement développé ici :** inventaire Git en lecture seule et observatoire hors ligne des exports d'état, avec tests. Aucun nouveau simulateur, aucune loi modifiée et aucun raccord ville–foyer ou horaire–annuel prétendu terminé. La vue auteur n'est pas une nouvelle interface de jeu. Le plan complet n'est pas réputé implémenté par la publication de ce lot.

## 2. Préserver le corpus, pas seulement la branche produit

### Sources et rapprochement

Repartir des références et correspondances existantes : P00/P01 ; P02/G2 v2 ; G1R ; P03/P04/P04x ; P05 A–J et extensions ; P06 ; P07/P07-R ; P08–P11/G5 ; prototypes urbains et résultats d'intégration. Le matériel exécutable sous `audit/` fait partie de la recherche. Les versions remplacées et contre-exemples gardent leur provenance.

Le corpus Notion comprend aussi les premières pages de conception, les séries 35 et leurs compléments, recettes, corrections, identités du monde et nuances en prose. Une recherche par titre ou une table G2 ne démontre pas à elle seule une couverture exhaustive. Suivre les liens et sources des registres, dédupliquer par provenance et contenu sans fusion sémantique par nom. Conserver séparément : décision adoptée, hypothèse, recommandation, convention de jeu, constat empirique, preuve de fixture et limite.

Pour chaque contribution, relier : source/version → définition/porteur/unité/temps → mécanismes et dépendances → code/données → activation → observation/intervention → preuve et limites. L'absence sur product ne prouve pas l'absence dans le projet ; la présence dans un registre ne prouve pas l'exécution.

**Confidentialité.** Le dépôt était public lors de l'ouverture de ce chantier. Les pages, extraits et données privés de Notion ne sont pas copiés ici. Leur registre détaillé reste dans l'espace autorisé ; un transfert vers ce dépôt public nécessite un périmètre explicitement publiable. Les documents techniques déjà présents dans Git restent des sources disponibles. Aucun changement de visibilité n'est demandé ou effectué.

### Couverture mesurable, sans nouveau quota d'items

Conserver deux couvertures distinctes : (a) sources effectivement recensées/lues, avec références inaccessibles ou non encore lues ; (b) fonctions effectivement composées et observables. Le dénominateur est le périmètre des sources gelées, pas une prétendue totalité du projet. Les nouvelles sources peuvent agrandir ce périmètre.

`tools/world_corpus_inventory.py` produit un index de provenance des versions de fichiers atteignables depuis les têtes locales et distantes déjà récupérées. Il ne consulte pas Notion, ne récupère pas les branches à distance, ne lit pas les contenus et ne décide d'aucune équivalence de concepts. Son résultat doit alimenter les tables existantes, pas devenir un catalogue sémantique concurrent.

## 3. Réviser une règle sans supprimer la capacité qu'elle devait soutenir

L'autorisation du chantier comprend la révision de règles prévues lorsqu'un conflit avec le sens du monde, les possibilités narratives recherchées ou la composition de la simulation est établi. Les anciennes consignes de gel des lois ne doivent pas empêcher cette révision explicite. L'historique reste intact ; une preuve ancienne reste attachée à son ancien profil.

### Procédure pour chaque modification de loi

1. Retrouver la règle exacte, sa version, ses hypothèses et sa fonction : quelle possibilité, distinction ou dépendance devait-elle représenter ? Distinguer une loi du monde d'un paramètre, d'une restriction d'interface ou d'un artifice de banc.
2. Décrire un cas contradictoire reproductible : possibilité narrative rendue impossible sans raison du monde, conséquence incompatible avec les états, causalité comptée deux fois, temporalité incohérente, information inaccessible utilisée, etc. Une corrélation surprenante ne suffit pas à réfuter la loi.
3. Comparer les solutions pertinentes : corriger un raccord/unité, spécialiser le domaine, ajuster un paramètre motivé, changer la formule, remplacer le mécanisme. Ne pas choisir la suppression parce que l'intégration est difficile.
4. Déclarer ce qui est préservé, ce qui change et ce qui reste incertain. Ajouter un témoin positif, un témoin négatif et une comparaison avant/après sur des entrées épinglées. Les contre-exemples ne doivent pas être écrits pour que les deux règles passent indistinctement.
5. Versionner le nouveau profil, établir les dépendances affectées et la reprise : migration explicite ou refus explicite des anciennes sauvegardes. Une partie ne change pas de loi silencieusement. Réévaluer les tests de l'ancienne règle dont l'attente était précisément le défaut ; conserver leurs résultats historiques.
6. Inscrire la décision et sa justification dans le registre existant approprié, avec correspondance aux UID et nouvelles preuves. Le fichier `rule_reviews.jsonl` de ce lot n'est qu'une file de cas à examiner, pas une nouvelle ontologie ni une ratification de remplacements.

**Suppression :** admise seulement pour un doublon sémantique démontré ou une règle réfutée dont la fonction est reprise par un remplacement documenté ; sinon la lacune demeure visible. Un désaccord de vision du monde ou deux alternatives qui modifient fortement le sens exigent un arbitrage explicitement identifié, sans bloquer les autres lots. Ne pas convertir une convention pratique en vérité empirique.

**Narration :** soutenir la capacité de produire des histoires cohérentes, y compris inattendues et déplaisantes, ne signifie pas garantir un arc, une réussite, la survie d'un personnage ou la stabilité d'une institution. Les textes consultables doivent refléter les faits et incertitudes du modèle, non corriger narrativement une causalité absente.

## 4. Architecture d'intégration à établir à partir des sources

Conserver les entités et phénomènes communs plutôt que synchroniser plusieurs copies indépendantes. Les autorités d'écriture doivent être situées ; ne pas confondre contrôle informatique, capacité physique, autorisation institutionnelle et consentement d'un autre acteur.

Pour chaque frontière, préciser producteur, consommateur, identité, quantité/unité, période de validité, délai, capacité, refus/échec, engagement, contrepartie et information transmise. Les étapes intention, admissibilité perçue, tentative, réservation, exécution, interruption et résultat doivent rester distinctes.

Les états propres à une organisation ne sont pas ses agrégats. Les agrégats dérivés ne produisent pas une deuxième fois le même effet. Les mécanismes de population, production, crédit, savoir et réputation ne partagent pas nécessairement les mêmes lois de conservation. Une causalité locale et son indicateur macro ne sont pas deux causes indépendantes.

L'initialisation doit conserver les structures conjointes utiles : familles, lieux, métiers, revenus, calendriers, relations, réseaux, équipements et compétences. Ne pas tirer indépendamment toutes les marges puis inventer les relations pour les faire coïncider. Les corrélations peuvent évoluer après intervention ; elles ne sont ni des effets directs automatiques ni des constantes à imposer universellement.

Une couche n'est pas une résolution ni un pas de temps. Définir les échanges entre calendriers courts et longs avant de remplacer les événements préprogrammés des bancs par les producteurs correspondants. Profiler le coût réel avant un portage ou une réduction de résolution ; toute approximation doit identifier les informations perdues et les effets qu'elle conserve.

## 5. Lots, dépendances et critères de sortie

Les lots sont des ensembles de capacités, non des silos par couche. Les premiers témoins traversants ne clôturent pas la couverture générale. Le code commence pendant la réconciliation ; aucune encyclopédie nouvelle n'est un prérequis global.

| Lot | Travail et sources principales | Dépendances | Critère de sortie |
| --- | --- | --- | --- |
| W0 — Corpus et règles | Prolonger INT-01/P00/G2/G5, retrouver la prose et les variantes, rapprocher code et sens, ouvrir les révisions justifiées. | Références accessibles gelées. | Chaque contribution examinée a une destination ou une raison explicite de maintien à l'étude ; les trous de couverture restent visibles. |
| W1 — Identité et observation | Étendre les projections existantes et indexer personnes, lieux, objets, organisations, activités, histoires, sources et incertitudes ; distinguer auteur et prises situées. | W0 ciblé par capacité ; exports existants immédiatement utilisables. | Navigation depuis une entité vers ses relations et activités réelles ; aucun nom, historique ou niveau inventé ; lecture passive testée. |
| W2 — État commun et temps | Raccorder GameWorld/SocialWorld/TownWorld, les ports P05-J/ENGINE et P08 : identité, lieu, temps, ressources, comptes et engagements. | W0 des contrats concernés, W1 pour examiner les effets. | Un même objet/acteur/stock est suivi sans double création ; une opération traverse les propriétaires et revient vers l'état observable ; reprise pendant un engagement. |
| W3 — Activités et moyens | Corps/soins, travail, équipements, production, habitat, transport, énergie et entretien, avec compétences et disponibilités. | W2 par frontière ; P05-A/D/F/H, P05-J et branches EXP/IMP. | Projets matériels réalisables par des chaînes alternatives ; ressources et temps consommés, services réellement rendus, échecs et effets partiels conservés. |
| W4 — Relations, connaissance et initiative | Cognition, attachement, confiance par domaine, information, mémoire, apprentissage, sociabilité et projets autonomes. | W2/W3 nécessaires ; P05-B/C/D/I et P07. | Acteurs agissant à partir de leurs informations, relations et moyens ; effets sociaux/matériels réciproques ; activité ordinaire non réduite aux crises. |
| W5 — Organisations et longue durée | Institutions, règles et transgressions, décisions collectives, marchés/dettes, démographie/migrations, écologie, recherche/diffusion et renouvellement. | Frontières W2–W4 pertinentes ; P05-E/F/G/H/I/J, extensions, P06, ENGINE-04/05. | Processus endogènes remplaçant les calendriers imposés là où requis ; feedbacks locaux/collectifs ; les six couches possèdent des fonctions propres sans personnage global fictif. |
| W6 — Actions, ordres et plans | Exposer les primitives raccordées avec cibles/moyens ; ordres conditionnels, priorités, plans persistants et délégation ; ne pas créer une seconde API sans correspondances. | W1 et capacités fermées W2–W5 ; P07/P07-R. | Même monde avec plusieurs prises provisoires ; remplacement d'une politique, pas des lois ; plusieurs chemins vers un objectif et révision du plan lorsque le monde réagit. |
| W7 — Qualification intégrée | Autonomie longue, contrastes causaux, structures conjointes, surprises explicables, visibilité, performance, sauvegardes et essais humains. | Continu à chaque lot, recette générale après composition. | Verdict par capacité et par couche ; aucun PASS global déduit du nombre de tests, aucune jouabilité humaine inventée. |

### Ordre initial et parallélisme

W0 et W1 démarrent maintenant. Le raccord W2 est le prochain chantier de runtime : préférer les points d'entrée et identités déjà présents, sans poser d'emblée un nouveau moteur universel. W3–W5 avancent par sous-ensembles fermés, avec des interfaces publiées et de petites PR ; les parties indépendantes peuvent être développées sur des branches séparées, mais un seul intégrateur modifie chaque frontière commune. W6 commence dès qu'un sous-ensemble réel permet des commandes composées ; il n'attend pas l'épuisement du corpus. W7 accompagne tout le travail.

### Tableau de couverture des couches

Pour chaque couche, suivre les fonctions issues du corpus et leur état réel : décrite ; implémentée isolément ; raccordée ; évoluant de façon autonome ; inspectable ; influençable directement/indirectement ; testée dans la composition. Ne pas interpréter ces états comme des scores de plaisir. Chaque couche doit aussi avoir une identité, une mémoire, des transformations et des relations pertinentes, pas seulement des totaux.

Psychologie, économie, politique, technique et information traversent les niveaux avec des sémantiques différentes. On n'attribue pas un domaine entier à une seule couche. Les fonctions sans commande joueur directe peuvent rester essentielles au monde.

## 6. Première contribution et vérifications reproductibles

### Inventaire de provenance

Dans un clone dont les références autorisées ont été récupérées, sans modifier les branches sources :

```sh
python tools/world_corpus_inventory.py --repo . --out /chemin/neuf/inventaire
```

Le mode par défaut suit l'historique atteignable, y compris les versions de fichiers remplacées ou supprimées. Les tags et objets inatteignables sont hors périmètre et doivent être repris séparément lorsqu'ils sont cités par une source. Un clone superficiel est refusé pour l'historique. `--tips-only` est un mode partiel explicitement signalé. Les sous-modules sont signalés, pas traversés. Les pointeurs LFS ne valent pas leurs données binaires. Une simple présence dans cet inventaire ne vaut pas lecture ou intégration sémantique.

### Observatoire d'un export réel

```sh
python -m worldfit.observatory --snapshot /chemin/etat.json \
  --output /chemin/neuf/observatoire.html --view author \
  --declared-ref SHA_DE_LA_SOURCE
```

L'export doit provenir d'une commande réelle de la version examinée. L'outil ne récupère pas automatiquement les données du serveur `play`. Il indexe tous les champs, conserve les noms distincts, affiche les grands entiers sans passage par Number dans le navigateur, permet recherche, chemin JSON Pointer, occurrences textuelles et téléchargement des octets source UTF-8. Les références lexicales ne sont pas des liens sémantiques qualifiés. Aucun niveau absent n'est synthétisé.

Cette vue complète relève de l'auteur/analyse ; `--view player` est refusé. Les projections situées, cartes relationnelles et vues six couches sont des travaux W1 ultérieurs, pas des capacités annoncées par ce lecteur générique.

### Tests

```sh
python -m unittest discover -s tests -p 'test_world_observatory*.py' -v
python -m unittest discover -s tests -p 'test_world_corpus_inventory.py' -v
python tests/browser_world_observatory.py --chromium /usr/bin/chromium --out /chemin/neuf/navigateur
```

Les tests de trajectoire importent le `SocialWorld` du checkout testé ; identifier sa révision. Le navigateur du contexte de lancement bloque les URL `file://`. Les essais ont donc rendu le HTML généré en mémoire, sans modifier cette politique ; l'ouverture du fichier téléchargé dans un navigateur utilisateur n'est pas validée par ce test.

Voir `launch_receipt.json` pour les tests effectivement exécutés, leur portée et les limites. Aucun test de cette contribution ne démontre la complétude du produit ou des six couches.

## 7. Politique de livraison et statut réel

Branche de travail dédiée depuis le SHA produit vérifié ; PR de revue vers `product/lost-humanity`. Pas d'écriture sur main, de force-push, d'écrasement des sources ni de migration silencieuse. Les correctifs et lois nouvelles sont versionnés avec leur provenance ; les pièces historiques ne sont pas réécrites.

La promotion exige les tests du lot et les régressions pertinentes sur le checkout complet candidat. Les 255 tests rapportés par INT-02 restent un reçu historique, pas les résultats de cette contribution. Un défaut de règle justifie de réviser un test comportemental avec trace, non de supprimer arbitrairement l'assertion gênante. Une évolution de représentation justifie un nouveau contrat et ses migrations, pas un ancien manifeste artificiellement rendu vert.

Ce lancement comprend les outils, leurs tests et cette feuille de route. La réconciliation exhaustive des pages/branches, la composition des six couches et le jeu résultant restent à réaliser. Aucune exécution autonome future n'est créée par le dépôt de ce document ou l'ouverture d'une PR.
