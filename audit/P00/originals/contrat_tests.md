# Contrat proposé de réfutation du monde jouable

Statut : recommandation de contrat d'adaptation et de tests. Aucune adoption de mécanisme de jeu, aucun moteur audité, aucune donnée empirique fournie. Le fichier `audit_monde.py` est un contrôleur autonome en Python standard ; ce n'est pas le moteur et il ne remplace pas un audit de son instrumentation.

## Exécution et portée

```bash
python audit_monde.py --self-test
python audit_monde.py --adapter mon_adaptateur --fixtures mes_temoins.json --output resultat_audit.json
```

Un adaptateur objet s'importe aussi avec `module:fabrique`. Il doit se trouver dans le chemin d'import Python. Aucun adaptateur fictif n'est livré. Sans adaptateur et sans témoins, le programme retourne `INCOMPLETE`, code de sortie 2. Un invariant réfuté retourne `FAIL`, code 1. Un succès sur les seuls témoins déclarés retourne `PASS`, code 0. Une campagne vide, une famille absente, une variable déclarée sans témoin, une exception ou une mesure de jouabilité manquante ne devient jamais un succès.

L'exécution avec `python -O`, `python -OO` ou une valeur de `PYTHONOPTIMIZE` qui désactive les assertions est refusée : elle retourne `INCOMPLETE`. Le refus vaut aussi pour les auto-tests et pour la construction de l'auditeur importé dans un autre programme.

`--self-test` vérifie uniquement les utilitaires d'audit : arithmétique rationnelle, comparaison sémantique, rejet des campagnes vides, des chemins visant le livre des entrées, des quantités flottantes, des chemins absents, des témoins qui modifient le tirage censé rester fixe et de l'incidence dépourvue de chemin causal. Il vérifie aussi qu'un témoin de parent concernant une sortie ne valide pas une autre sortie du même mécanisme. Aucun moteur ni transition de monde fictif n'est fourni à ces tests. Ce résultat ne dit rien du moteur.

Les listes de variables, d'émetteurs et d'agrégats sont un inventaire de couverture déclaré. Il faut contrôler leur exhaustivité contre la spécification et le moteur. Un adaptateur qui omet des événements, ment sur ses exports ou reconstruit les « preuves » à partir de résultats attendus rend les tests sans valeur. Une revue indépendante des exports et des témoins reste indispensable.

## Interface minimale de l'adaptateur

`manifest()` renvoie un dictionnaire avec :

- `model_fingerprint` : identifiant non vide du paquet fixe règles + données initiales + schéma + conventions arithmétiques et de sérialisation.
- `layers` : exactement `individu`, `foyer_equipage`, `village_ilot`, `ville`, `polity_colonie`, `espece`.
- `variables` : liste non vide d'objets `{name, kind}` ; `kind` vaut notamment `state`, `derived`, `observation`, `parameter` ou `decorative`.
- `mechanisms` : liste non vide des noms des transitions, y compris les mécanismes internes nécessaires aux chaînes d'incidence.
- `emitters` : liste non vide des noms des mécanismes qui émettent des événements observables.
- `primitive_dependencies` : liste explicite d'objets `{mechanism, primitive, input}`. Chaque objet associe un émetteur, un tirage primitif identifié et son nom d'entrée dans le test. La liste ne peut être vide que si l'absence de dépendance à des tirages primitifs est justifiée et examinée indépendamment ; tous les émetteurs doivent aussi figurer dans `mechanisms`.
- `aggregates` : liste non vide des noms des agrégats à vérifier.

`simulate(seed=..., inputs=..., until=..., execution_policy=...)` renvoie :

- `model_fingerprint`, identique au manifeste.
- `canonical_state: bytes` et `canonical_events: bytes`, produits par le moteur suivant son contrat canonique, sans métadonnées de l'exécution hôte.
- `semantic_outcome: dict`, export explicite du domaine permettant des sélections par chemins. Il contient les valeurs nommées, les objets fins et les agrégats nécessaires aux témoins. Il exclut les reçus de commande, le livre, les identifiants de branche et les horodatages d'interface des observables utilisés pour la divergence.
- `accepted_input_ids: list[str]`, pour vérifier que l'action testée était admissible et effectivement reçue.
- `book_handle`, identifiant opaque permettant de relire une véritable version du livre. Il ne fait pas partie des octets canoniques du monde.
- `evidence`, export de preuves élémentaires décrit plus bas.
- `causal_trace`, export des instances réelles de nœuds et de transitions nécessaires aux certificats d'incidence décrits plus bas. Sans cet export, l'incidence stricte reste incomplète.

Chaque simulation doit utiliser le même temps physique final et la même sémantique d'entrée. Une politique d'exécution autre que `canonical` doit réellement changer l'ordonnancement, le zoom, le partitionnement ou le chemin sauvegarde/reprise tout en conservant la même spécification. Il faut refuser les politiques non implémentées ; renvoyer silencieusement le mode canonique ne teste rien. La comparaison entre architectures matérielles demande de collecter les mêmes exports sur les plateformes concernées ; ce contrôleur local ne prétend pas l'avoir fait.

`evaluate_transition(mechanism, assignment)` renvoie `{valid: bool, semantic_output: dict}`. Pour les tests de suffisance primitive, il ajoute `primitive_values`, dictionnaire exposant les valeurs primitives réellement utilisées, indexées par les identifiants `primitive` du manifeste. Il exécute la vraie transition isolée, avec ses préconditions, plutôt qu'une copie simplifiée de sa formule. Les affectations des témoins doivent respecter les unités, les capacités et les lois de conservation. Une intervention impossible est un témoin invalide.

`export_input_book(book_handle=...)` renvoie une liste d'octets, une entrée canonique effectivement stockée par élément. Il ne doit pas renvoyer une reconstruction de l'argument `inputs`. Le test compare un préfixe non vide avant et après un ajout strict. Cela réfute une réécriture observée ; l'impossibilité d'une réécriture arbitraire au niveau du stockage demande en plus un audit du mécanisme de persistance et des crash tests.

## Témoins JSON attendus

Le document de témoins est un objet JSON. Les valeurs concrètes proviennent des données du projet, de petits scénarios formels déclarés ou de mesures. Aucun seuil scientifique ni graine de référence n'est imposé par ce contrôleur.

### Rejouabilité

`replays` est une liste d'objets `{id, seed, inputs, until, execution_variants}`. Le programme compare les octets de deux replays identiques et de deux replays sans aucune entrée. Il compare ensuite les modes d'exécution demandés au résultat canonique. Il conserve le premier résultat sous `id` pour les autres familles de tests.

### Contrefactuels

`counterfactuals` contient `{id, seed, prefix, action_a, action_b, until, paths, layers}`. Une des deux actions peut être `null`, ce qui représente son absence. Sinon les deux actions ont le même `id` et diffèrent sur au moins un champ autre que l'identifiant, l'horodatage client ou le nonce. Le préfixe est commun ; aucune autre action n'est ajoutée après le choix. L'horizon doit dépasser le délai causal pertinent, ce que le concepteur du témoin doit justifier.

Les `paths` sont des listes de clés/index dans `semantic_outcome`. Au moins un de ces chemins doit différer. Une naissance ou une destruction peut rendre un chemin absent d'un côté, ce qui compte comme une différence ; un chemin absent des deux côtés invalide le témoin. Une différence du livre des entrées ne compte jamais. Le contrôleur rejette plusieurs noms réservés, mais aucune liste de noms ne remplace la revue sémantique des projections.

`layers` indique les couches effectivement impliquées dans la décision. Il faut justifier ce classement : modifier un individu puis constater le total mondial ne démontre pas à lui seul la jouabilité de la couche espèce.

Il n'est pas demandé que toute commande, dans toute situation, change toujours une issue. Un refus admissible, une intervention trop tardive ou un changement absorbé par un tampon peut ne rien changer. Un témoin de capacité d'incidence doit choisir un contexte où deux actions réalisables ont des conséquences distinctes.

### Parents effectifs

`parent_tests` contient `{id, mechanism, output_paths, witnesses}`. Chaque témoin contient `{parent, factor, kind, a, b}`. Les dictionnaires `a` et `b` ont exactement les mêmes clés et diffèrent sur le seul parent testé. `factor` identifie le facteur sémantique indépendant de ses alias de stockage ; deux copies du même facteur ne comptent pas deux fois. Au moins deux facteurs distincts doivent avoir une influence effective pour un émetteur observable. Une transition interne peut être unaire, mais doit avoir au moins un parent effectif testé pour participer à une chaîne certifiée.

La preuve est conservée pour chaque triplet mécanisme/parent/sortie effectivement modifiée. Si un mécanisme produit plusieurs sorties, modifier l'une ne valide pas automatiquement les autres. Le booléen `valid` renvoyé par l'adaptateur doit être exactement `true`, pas une chaîne ou une valeur seulement considérée comme vraie par Python.

Les variables lues mais multipliées par zéro échouent à ce test. Un horodatage de planification ajouté pour déclencher un événement déjà fixé, un identifiant ou un alias ne peut fabriquer artificiellement une arité. En revanche, la durée physique d'une exposition ou une phase physique peut être une cause effective : elle est admise sous `kind: "physical_duration"` ou `kind: "physical_phase"` et doit réussir le même test contrefactuel. Les autres catégories admises sont `state`, `parameter` et `action`. Les paramètres tirés peuvent être variés dans ce test de mécanisme, même s'ils restent constants pendant une partie ; cela ne prouve pas qu'un joueur puisse les modifier.

Ce test prouve une dépendance effective du mécanisme sur les cas examinés. Il ne prouve ni l'indépendance statistique des tirages, ni une profondeur universelle d'émergence, ni l'absence de chemins non instrumentés. Il faut ajouter une analyse des dépendances des émetteurs et, lorsque les domaines le permettent, une exploration exhaustive ou une preuve SMT. Une grande profondeur de chaîne peut aussi n'être qu'un calcul artificiellement découpé.

### Non-suffisance d'un tirage primitif

`primitive_sufficiency_tests` contient `{id, mechanism, primitive, a, b, output_paths}`. La paire émetteur/tirage doit être déclarée dans `primitive_dependencies`. Les deux contextes sont admissibles et exposent les mêmes entrées. Le tirage identifié est exactement identique. Pour éviter une divergence due au déplacement d'autres tirages, ce contrôleur exige également que tous les autres tirages déclarés pour cet émetteur restent fixes ; au moins une entrée non aléatoire du contexte doit changer. Les valeurs primitives effectivement utilisées par la transition doivent correspondre aux valeurs fixées dans chaque contexte. Au moins une sortie sémantique projetée doit différer.

Un témoin réussi montre que ce tirage ne suffit pas à produire la même issue dans ces contextes admissibles. Une couverture est exigée pour chaque paire déclarée. Si les dépendances sont explicitement vides, une liste de tests explicitement vide est acceptée avec la mention de non-applicabilité ; cette exemption demande une revue de l'inventaire. Aucun résultat n'autorise à déduire une propriété universelle d'un échantillon fini, ni à traiter la graine complète comme un simple facteur isolé. Le booléen d'admissibilité de l'adaptateur ne remplace pas une preuve d'atteignabilité globale depuis une histoire de jeu : celle-ci doit être justifiée par le scénario ou son replay. Le mécanisme peut nécessiter un contexte construit par replay pour exposer un tirage initial et sa transformation ; l'adaptateur doit préserver cette provenance.

### Incidence des variables

`incidence` contient `{id, variable, counterfactual, value_path, causal_path}`. Le contrefactuel référencé doit déjà avoir démontré une divergence sémantique ; `value_path` doit montrer que cette variable a changé. Le changement de deux valeurs dans le même replay ne suffit pas : sans le chemin causal suivant, le verdict reste `INCOMPLETE` et la variable n'est pas couverte.

`causal_path` contient `{branch, nodes, transitions}`. `branch` vaut `a` ou `b`. `nodes` donne les identifiants d'instances successives ; `transitions` donne, entre chaque paire de nœuds, l'identifiant de la transition réelle enregistrée. Le chemin commence par la véritable entrée modifiée, traverse l'instance de la variable testée et se termine par un événement observable dont la projection diverge effectivement. Aucun nœud d'instance ne se répète ; le temps simulé ne recule pas.

Le replay exporte `causal_trace: {nodes, transitions}`. Un nœud possède `{id, kind, time}`. Un nœud d'entrée ajoute `action`, l'objet d'entrée exact. Un nœud de variable ajoute `name` et `value_path`. Un nœud de paramètre utilise `kind: "parameter"`, `name` et `value_path`. Un nœud d'événement ajoute `emitter`, `observable: true` et `outcome_paths`. Chaque nœud produit sur le chemin fournit aussi `transition_output_paths`, la correspondance avec ses sorties locales dans `semantic_output` de la transition isolée. Cette correspondance doit être exportée depuis le véritable schéma, pas fabriquée par le témoin. Une transition possède `{id, mechanism, reads, writes}` : `reads` associe chaque nom de parent formel à l'identifiant de l'instance effectivement lue ; `writes` liste les instances produites. Pour chaque arête du chemin, la transition doit lire la source et produire la destination ; le parent correspondant doit avoir réussi un test portant sur cette sortie précise. Le mécanisme terminal doit être l'émetteur de l'événement final.

Ces contrôles relient un chemin exécuté à des mécanismes et sorties testés, au lieu de confondre deux conséquences parallèles. Ils ne démontrent pas automatiquement une médiation non nulle dans le contexte précis de chaque arête ni dans tous les contextes : un parent peut être effectif dans un témoin et neutralisé par une condition dans une autre exécution. L'authenticité et l'exhaustivité de l'instrumentation restent à auditer ; une preuve universelle ou une analyse de médiation contextuelle demande des obligations supplémentaires. Le verdict porte donc sur ce certificat instrumenté et ses témoins, pas sur une preuve causale universelle.

Pour un paramètre immuable, l'exigence littérale « le joueur en change le cours » est incompatible avec l'immuabilité. Le contrôleur le signale par défaut comme incomplet. Une éventuelle décision de design peut choisir `immutable_parameter_policy: "validate_effect_not_value"`. Le témoin doit alors fournir aussi `mechanism`, `parent` et `effect_path` : le paramètre reste identique entre les deux parties, son effet diffère avec l'action, et un test de parent effectif montre qu'il participe réellement au mécanisme. Le chemin de l'action ne traverse pas artificiellement la valeur immuable : l'une de ses transitions doit lire conjointement cette valeur et l'effet provenant de l'action. L'événement terminal doit correspondre à `effect_path`. Ce choix est une exception explicite proposée, pas une décision déjà prise. Les variables déclarées décoratives restent signalées et empêchent un verdict de couverture totale.

### Agrégation

`aggregations` contient `{id, run, aggregate, records_path, id_path, operation, reported_path}`. `operation` peut être `count`, `sum` ou `ratio_of_sums`. `sum` ajoute `value_path`. `ratio_of_sums` ajoute `numerator_path` et `denominator_path`. Un `filter: {path, equals}` optionnel sélectionne les objets concernés. Chaque objet fin doit avoir un identifiant unique dans le périmètre comptable choisi.

Les calculs de référence sont faits par le contrôleur, en rationnels exacts, à partir de l'export fin. L'agrégat déclaré doit leur être égal. Les rapports doivent agréger les numérateurs et dénominateurs ; faire la moyenne de rapports locaux n'est généralement pas la même opération. Les projections de topologie, de distributions, de quantiles ou d'histoires causales demandent d'autres agrégateurs indépendants, non implémentés ici. La cohérence d'un instantané ne prouve pas la fermeture de la dynamique grossière.

### Unicité, comptes et latence

`evidence` doit déclarer les listes suivantes, quitte à les laisser explicitement vides pour un scénario donné :

- `objects` : `{id, active, authority}`. Une identité possède au plus une autorité de simulation active. Les copies d'affichage et les snapshots ne sont pas des instances actives.
- `claims` : `{id, side, owner, counterparty, unit, amount}`. Chaque dette contractuelle active possède exactement un actif et un passif (`side` vaut `asset` ou `liability`), avec mêmes parties inversées, unité et montant non négatif. Les provisions pour risque et les valorisations de marché doivent être des écritures séparées : ce test porte sur le contrat, pas sur l'égalité de toutes les valeurs comptables.
- `postings` : `{transaction, currency, account, amount}`. La somme algébrique des écritures d'une transaction, pour chaque devise, doit être nulle. Cela autorise la création monétaire avec contrepartie ; cela n'impose pas une masse monétaire constante.
- `conserved_postings` : `{transaction, dimension, account, amount}`. Chaque dimension déclarée conservée doit s'équilibrer. Les réservoirs externes, déchets, chaleur et rayonnement doivent avoir des comptes ; une source physique ne disparaît pas dans une correction silencieuse. Les conversions nucléaires demandent une convention de masse-énergie adaptée, pas une conservation chimique aveugle.
- `transfers` : `{id, depart, arrive, minimum_delay, remote}`. `arrive` peut être `null` pendant le transit. La borne minimale est non négative, strictement positive pour un transport distant, et l'arrivée ne peut la précéder. La borne elle-même doit être calculée et auditée à partir de la distance, du support, des files et de la capacité ; l'export seul ne prouve pas que cette borne est physiquement correcte.
- `effects` : `{id, transfer, time}`. Un effet dépendant d'une livraison ne peut précéder cette livraison. Un transfert encore en transit ne peut avoir déjà causé un effet de réception.

Les quantités et temps sont des entiers ou des chaînes décimales/rationnelles exactes. Les flottants hôtes sont refusés dans ces calculs. La campagne doit contenir au moins un exemple réel de chaque famille de preuve ; des exports toujours vides ne valident pas la conservation ou la latence.

`book_tests` contient `{id, earlier_run, later_run}` où les deux identifiants désignent des replays qui exposent des versions du même livre avant et après un ajout.

## Densité de décisions et seuil à mesurer

Définition proposée : `D_l = N_l / T_l`, où `N_l` compte des classes distinctes de décisions significatives à la couche `l`, et `T_l` est le temps de jeu actif mesuré selon un protocole préenregistré. Le temps simulé n'est pas le dénominateur. Une décision significative possède des alternatives réalisables à temps, des effets distincts pertinents pour les enjeux annoncés et un arbitrage compréhensible ; répéter un bouton ou fractionner une commande ne crée pas de nouvelles classes. Une décision peut être pertinente même si les issues réalisées coïncident dans un tirage particulier : les différences de risques ou d'options futures doivent alors être mesurées explicitement.

Le seuil `theta_l` est une inconnue à calibrer. Proposition de règle : déclarer la couche jouable lorsque `D_l >= theta_l`, puis vérifier sur des sessions tenues à l'écart de la calibration que cette règle prédit un jugement d'intérêt recueilli indépendamment. Il faut aussi contrôler les longs intervalles sans prise, la lisibilité et la surcharge ; la densité seule ne capture pas tout l'intérêt.

Le contrôleur accepte un objet optionnel `density` avec : `protocol_source`, `calibration_source`, `training_ids`, `thresholds` par couche, `family_error_probability`, `error_limits` (`false_positive`, `false_negative`) et `holdout`. Chaque session tenue à l'écart contient `{session_id, layer, active_play_time, significant_decision_classes, independent_interest_label}` ; le label vaut `playable` ou `decorative` et ne doit pas être calculé à partir de la densité.

Le programme calcule les densités, les erreurs de classement et des bornes supérieures de Hoeffding unilatérales avec correction de Bonferroni sur les deux erreurs pour chacune des couches. Tous les seuils, tolérances et niveaux d'erreur sont fournis, jamais inventés. Les garanties de concentration supposent des unités d'observation indépendantes et un seuil fixé avant l'échantillon de validation. Des sessions répétées d'une même personne ou d'une même campagne peuvent être dépendantes : il faut alors agréger au niveau du groupe indépendant ou utiliser une analyse adaptée. Le contrôleur ne peut pas vérifier l'authenticité des étiquettes ni l'indépendance des participants ; le protocole et les données de mesure doivent le documenter.

## Tests supplémentaires nécessaires avant une validation complète

- Vérifier le graphe causal des vrais émetteurs, les alias et les chemins action → variable → événement ; les tests de valeur ne prouvent pas seuls la médiation.
- Prouver ou réfuter la fermeture de chaque transition grossière ; comparer la même histoire d'entrées à plusieurs niveaux de détail et modes différés.
- Tester crash/reprise aux frontières de transaction du livre, sans double application des commandes ni perte d'entrée validée.
- Comparer les plateformes et compilations revendiquées avec les mêmes jeux d'octets canoniques ; figer les conventions de dépassement entier, d'arrondi, de fonctions transcendantes et d'ordre d'itération.
- Vérifier les bornes physiques des transports, la présence de toutes les frontières de conservation et l'exhaustivité du manifeste.
- Examiner les classes de cas absentes des témoins et la pertinence des mesures de jeu. Aucun échantillon fini ne démontre à lui seul « tous les futurs possibles ».
