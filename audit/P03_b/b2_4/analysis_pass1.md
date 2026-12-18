# Lost Humanity — P03-b : contre-expertise indépendante sur moteurs, temps, arithmétiques et RNG

## Résultat de la recherche et de l’expérimentation

P03-b a été exécuté comme une contre-expertise indépendante, avec préenregistrement local avant les résultats, sept mécanismes contrôlés B01–B07, quatorze couples mécanisme/candidat mesurés, des témoins de déterminisme, de biais RNG, d’overflow, de Zeno, de tempête d’événements, de reprise et de sensibilité à l’ordre. Les artefacts P03/P04–P11 préexistants n’ont pas été employés comme preuves ou comme entrées de la campagne. Le raccord sémantique s’appuie sur G1 tel qu’il est disponible localement et sur les identifiants de familles demandés M01/M03/M04/M05/M07/ARC ; je n’ai pas inventé les UID ou noms de ports G2 qui n’étaient pas lisibles dans cette session.

Le verdict est **PARTIAL**. Il n’existe pas de moteur universel justifié par ces résultats. La meilleure architecture candidate est un **moteur hybride déterminé par le contrat du mécanisme** : DES pour échéances et événements rares ; intégration continue avec détection d’événements pour les seuils physiques ; pas fixe ou multirate lorsqu’un budget d’erreur explicite le permet ; SSA/Next-Reaction pour certains processus discrets à hazards ; solveurs de bilan pour les sous-systèmes quasi-statiques. Gillespie fournit une simulation stochastique exacte sous les hypothèses de son modèle, tandis que Gibson–Bruck améliore l’ordonnancement des canaux et étend le traitement aux taux dépendant du temps et à certains processus non markoviens. citeturn777707search8turn777707search9

L’expérience B01 confirme concrètement pourquoi le moteur doit faire partie du contrat de la loi. Pour la même relaxation physiologique avec hystérésis, le pas journalier détecte les quatre transitions aux jours `36 / 53 / 186 / 197`; l’intégrateur à événements les localise vers `36,4333 / 52,5517 / 186,4140 / 196,5100`. Le premier ne consomme que 365 évaluations, le second 5 556 dans ce harnais. C’est cohérent avec le fonctionnement documenté de `solve_ivp`, dont les événements sont localisés par recherche de zéro mais qui peut manquer plusieurs passages si plusieurs zéros surviennent dans un même pas. citeturn173488search0

| Mécanisme | Candidat A | Candidat B | Observation locale |
|---|---|---|---|
| B01 M07 seuil/hystérésis | pas fixe 1 j | ODE + événements | 365 vs 5 556 évaluations ; différence de localisation des seuils |
| B02 M03/M07 garde/soin | DES | tick journalier | 175 soins servis dans les deux ; sémantique temporelle différente |
| B03 M01/M03 stock | résolution sémantique | ordre de parcours naïf | le candidat naïf change de gagnant sous permutation |
| B04 M04/M05 trajet/panne | exponentielle exacte | hazard journalier | `p=0,4482` vs `0,4450` sur 10 000 trajets |
| B05 ARC risque variable | inversion hazard intégrée | commit journalier | moyenne `175,169` vs `175,671` jours |
| B06 effet différé | file d’événements | scan quotidien | 200 événements utiles vs 73 149 évaluations sur 200 ans |
| B07 composition | ordre normal | ordre inversé | état canonique identique avec RNG/adresses sémantiques |

Les mesures séparées de RSS par candidat montrent ici une empreinte de processus proche de 183–184 MiB pour l’ensemble des prototypes Python/SciPy/JAX ; cette valeur est dominée par l’environnement importé et ne permet donc **pas** de départager les candidats sur la mémoire métier. Le stress de file de 100 000 événements a pris environ `0,32 s CPU` dans le harnais. Le stress 200 ans B06 confirme surtout la différence algorithmique : la file événementielle est proportionnelle au nombre d’obligations, tandis que le tick journalier balaie 73 149 instants.

## Horloges, files et ordonnancement

Le contrat temporel candidat retient un **temps physique canonique entier**, monotone et sérialisable, avec une unité déclarée et des phases explicites `préconditions → propositions → résolution des contentions → commit → notifications dérivées`. Les calendriers civils, biologiques et institutionnels sont des projections du temps causal, non des horloges concurrentes. Le temps actif du joueur reste un compteur séparé et ne peut jamais réordonner les causes du monde.

Cette séparation est particulièrement importante pour les calendriers institutionnels. RFC 3339 est un format d’échange d’instants, tandis que les règles locales réelles dépendent de données de fuseau versionnées. La base IANA tzdb évolue précisément lorsque des autorités changent les offsets et règles de DST ; la version actuellement publiée est `2026f`, sortie le 27 octobre 2026. citeturn665357search0turn665357search2 Le contrat P03-b impose donc que la version du calendrier civil fasse partie du checkpoint lorsque la simulation en dépend.

La résolution des contentions doit être indépendante de l’ordre de stockage. B03 donne une contre-preuve directe : une consommation séquentielle naïve change les bénéficiaires lorsque l’ordre des requêtes est permuté, alors que la collecte de propositions suivie d’un tri par politique sémantique reste stable. Pour le parallélisme, les DAG peuvent ordonner les dépendances acycliques ; une SCC doit représenter explicitement une boucle qui demande résolution/itération, plutôt que masquer un cycle dans l’ordre de parcours.

Le rollback optimiste ne doit être envisagé qu’avant commit. Le protocole Time Warp de Jefferson repose précisément sur le lookahead, le rollback et les anti-messages ; il ne transforme pas un effet externe irréversible en opération annulable. citeturn491418search8 En conséquence, P08 doit considérer comme frontière ferme : **aucun effet externe ou engagement public avant commit**, et un undo-log/anti-événement obligatoire si un scheduler optimiste est retenu.

Le test Zeno de P03-b injecte des échéances dont l’intervalle est continuellement divisé par deux. Avec un quantum minimal de `1e-12`, le garde se déclenche après 39 événements au lieu de boucler silencieusement. La politique proposée est donc l’échec explicite, jamais la troncature implicite.

## Arithmétiques et générateurs pseudo-aléatoires

Le protocole numérique distingue cinq usages. Les temps, comptes, stocks discrets et bilans exacts privilégient entier ou fixe avec overflow contrôlé. Les noyaux continus peuvent employer IEEE-754 binary64 dans un profil d’évaluation déclaré. Les rationnels et `Decimal` sont réservés aux oracles ou domaines qui exigent leur sémantique. IEEE 754 spécifie les formats, opérations et conditions nécessaires à la reproductibilité, mais celle-ci suppose aussi une séquence d’opérations non ambiguë et la coopération du langage/compilateur. citeturn476143search3turn476143search6

Les témoins exécutés montrent pourquoi cela doit être contractuel. Une addition naïve de `0,1` répétée 100 000 fois produit `10000.000000018848`; deux ordres d’addition algébriquement équivalents donnent `0,0` et `1,0`; et une addition `int64(max)+1` reboucle vers `-2^63` dans NumPy si l’overflow n’est pas intercepté. Python documente que ses `float` correspondent usuellement à IEEE-754 binary64 et que chaque opération peut introduire un arrondi ; `Decimal` permet de contrôler précisément arrondis et opérations décimales, tandis que `Fraction` fournit de l’arithmétique rationnelle exacte. citeturn476143search0turn476143search1turn476143search2

Pour la RNG, P03-b sépare strictement **algorithme de bits**, **adresse sémantique** et **transformation en distribution**. Philox est un générateur à compteur doté d’un compteur et d’une clé ; NumPy documente aussi son usage pour des flux indépendants. citeturn173488search2turn173488search5 Threefry appartient à la même famille Random123 ; JAX l’utilise précisément avec un modèle fonctionnel de séparation de clés afin d’éviter une contrainte globale d’ordre d’évaluation. citeturn173488search6turn814832search0turn814832search1

Les résultats de la campagne RNG sont nets :

| Candidat | UID modifiés par inversion du parcours | Modifiés par ajout d’un mécanisme indépendant |
|---|---:|---:|
| SHA-256 adressé | 0 / 2 000 | 0 / 2 000 |
| Philox adressé | 0 / 2 000 | 0 / 2 000 |
| Threefry adressé | 0 / 2 000 | 0 / 2 000 |
| PCG64 flux mutable témoin | 2 000 / 2 000 | non applicable |

Ce témoin ne réfute pas PCG64 comme PRNG local ; il réfute le **flux mutable global consommé selon l’ordre de parcours** comme source d’aléa sémantique du monde.

Deux autres contre-preuves ont été exécutées. Une adresse encodée naïvement avec `|` confond `["a|b","c"]` et `["a","b|c"]`, tandis que l’encodage à champs préfixés par longueur ne les confond pas. Et mapper uniformément un octet vers six classes avec `% 6` donne les cardinalités `43,43,43,43,42,42`; un rejet sur `0..251` donne `42` dans chaque classe. Le contrat `rng_contract_b` interdit donc à la fois les concaténations ambiguës et le modulo brut lorsque la cardinalité du mot n’est pas divisible par celle de la distribution cible.

## Déterminisme D1–D3 et garanties R0–R2

La campagne conserve la séparation demandée. **D1** signifie le rejeu exact dans un profil d’exécution donné. Les scénarios B01 pas fixe, B01 solveur événementiel, B02 DES, B06 file/checkpoint et B07 ont chacun produit deux hashes canoniques identiques lors de deux rejeux locaux.

**D2** est plus fort : la mécanique ne doit pas dépendre de l’ordre technique. B02 reste identique lorsque l’ordre d’insertion est inversé ; B03 à résolution sémantique reste identique sous permutations alors que le témoin naïf échoue ; B07 produit exactement le même état sous ordre normal et inversé ; et 5 000 tirages adressés exécutés séquentiellement puis via `ThreadPoolExecutor` sur les trois CPU disponibles donnent zéro divergence. Cela établit des contre-tests utiles, mais pas encore une certification de commutation générale des écritures concurrentes.

**D3 reste explicitement non certifié.** IEEE 754 définit des conditions de reproductibilité, mais l’équivalence réelle Lost Humanity doit être exécutée sur plusieurs plateformes, compilateurs et implémentations avant d’être revendiquée. citeturn476143search6 Il faudra au minimum croiser Python et Nim, plusieurs chaînes de compilation et deux environnements OS/architecture avec les mêmes vecteurs RNG, sérialisations et hashes d’état.

R0/R1/R2 restent orthogonaux à D1–D3. R0 est la reproductibilité exacte ; R1 exige la conservation inter-résolution des UID ancrés, faits engagés, obligations et bilans ; R2 porte sur l’équivalence dynamique forte ou, lorsque celle-ci n’est pas démontrable, sur une équivalence statistique et interventionnelle sous seuils explicites. P03-b ne transforme aucun résultat local en certification R2.

B06 apporte un témoin important pour R1 : à mi-parcours d’un scénario de 200 ans, 100 obligations futures sont présentes dans le checkpoint et les 100 sont restaurées après reprise. Le contrat ajoute le **hazard résiduel** à cet état persistant : un processus à risque ne doit pas être arbitrairement réinitialisé par une sauvegarde/reprise.

## Interfaces livrées à P04, P05 et P08

Les six interfaces demandées existent en version `b1`, restent candidates et n’inventent aucune autorité G2. `time_contract_b.json` formalise temps canonique, phases, calendriers, tie-breaks, Zeno et échéances. `rng_contract_b.json` formalise adresse, algorithmes, distribution, D1/D2/D3 et vecteurs de test. `resolution_handoff_b.json` porte vers P04 les UID ancrés, engagements, bilans, événements pendants et hazards résiduels. `kernel_execution_b.json` donne à P05 une signature où le scheduler possède le temps et où le noyau ne peut lire ni wall-clock ni RNG global. `scheduler_workloads_b.json` expose à P08 les classes de charge, métriques et contraintes de rollback. `replay_contract_b.json` fixe checkpoints, journal, reprise et conditions de certification.

Le paquet contient également `research_P03_b.md`, `scheduler_candidates_b.md`, `numeric_rng_protocol_b.json`, `test_vectors_b.json`, `benchmark_P03_b.csv`, `decision_P03_b.md`, le préenregistrement, le harnais Python, les données brutes, les campagnes de scaling, les mesures RSS, le reçu d’exécution, l’environnement et un manifeste SHA-256.

| Livrable | Accès |
|---|---|
| Rapport principal | [research_P03_b.md](sandbox:/mnt/data/P03_b/research_P03_b.md) |
| Décision | [decision_P03_b.md](sandbox:/mnt/data/P03_b/decision_P03_b.md) |
| Benchmarks | [benchmark_P03_b.csv](sandbox:/mnt/data/P03_b/results/benchmark_P03_b.csv) |
| Scaling | [scaling_b.csv](sandbox:/mnt/data/P03_b/results/scaling_b.csv) |
| RSS candidats | [rss_candidates_b.csv](sandbox:/mnt/data/P03_b/results/rss_candidates_b.csv) |
| Reçu d’exécution | [campaign_receipt_b.json](sandbox:/mnt/data/P03_b/results/campaign_receipt_b.json) |
| Contrat temps | [time_contract_b.json](sandbox:/mnt/data/P03_b/contracts/time_contract_b.json) |
| Contrat RNG | [rng_contract_b.json](sandbox:/mnt/data/P03_b/contracts/rng_contract_b.json) |
| Handoff P04 | [resolution_handoff_b.json](sandbox:/mnt/data/P03_b/contracts/resolution_handoff_b.json) |
| Interface P05 | [kernel_execution_b.json](sandbox:/mnt/data/P03_b/contracts/kernel_execution_b.json) |
| Charges P08 | [scheduler_workloads_b.json](sandbox:/mnt/data/P03_b/contracts/scheduler_workloads_b.json) |
| Replay P08 | [replay_contract_b.json](sandbox:/mnt/data/P03_b/contracts/replay_contract_b.json) |
| Vecteurs RNG | [test_vectors_b.json](sandbox:/mnt/data/P03_b/tests/test_vectors_b.json) |
| Harnais | [p03b_harness.py](sandbox:/mnt/data/P03_b/src/p03b_harness.py) |
| Manifeste | [manifest_b.json](sandbox:/mnt/data/P03_b/manifest_b.json) |
| Archive complète | [P03_b_proofs.zip](sandbox:/mnt/data/P03_b_proofs.zip) |
| Empreinte archive | [P03_b_proofs.zip.sha256](sandbox:/mnt/data/P03_b_proofs.zip.sha256) |

## Limites d’accès et état de publication

Le point incomplet n’est pas l’exécution locale : elle a bien eu lieu. Il concerne les sources privées et la publication. Dans cette session, aucun outil Notion ou GitHub authentifié n’est exposé ; les URL privées Notion et les snapshots GitHub demandés ne sont pas lisibles via le navigateur web, et le réseau du conteneur ne peut pas joindre GitHub. Je n’ai donc pas pu relire `M40_port_spec.json`, `gate_receipt.json`, les recettes historiques RNG/temps privées, ni publier la branche `audit/p03-b-2026-12-15`. Le manifeste marque explicitement `branch_created: false`.

Cela empêche trois affirmations : le raccord exact aux **3 632 items, 234 contrats/entrées et 12 587 arêtes de G2**, la réexécution des recettes historiques privées, et la vérification des écritures Notion/GitHub. Ces parties restent non exécutées plutôt que simulées. Les interfaces ont volontairement des champs génériques là où un nom exact de port G2 aurait constitué une invention.

La conclusion opérationnelle de P03-b est donc : **hybride par contrat de mécanisme, horloge canonique entière, conflits résolus avant commit, RNG sémantiquement adressée, arithmétique choisie par domaine, échéances et hazards persistants, D3 non certifié**. Le DES est fortement soutenu pour les mécanismes rares et différés par les résultats B02/B06 ; l’intégration événementielle est soutenue pour les franchissements continus par B01 ; le flux RNG mutable global et l’ordre de parcours comme tie-break sont réfutés par les témoins correspondants. Philox et Threefry restent des candidats solides pour l’aléa adressable et parallèle, conformément à leur conception à compteur, sans qu’un choix final entre eux et la recette SHA-256 historique soit ratifié ici. citeturn173488search2turn814832search0