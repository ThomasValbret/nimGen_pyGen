# P03 v2 — dossier de décision candidat (15/12/2026)

## Résultat expérimental

C — 73 exécutions enregistrées, 0 erreur; 29/29 tests replay/ordination; 38/38 sondes; 7/7 checks d'interface. Les tests sont des assertions locales, pas 74 invariants G1 indépendants. Quatre moteurs partagent **les mêmes fonctions** de fatigue et hystérésis, calendrier travail/repos, demande et réservation de dose, trajet (73 min), effet (37 min), épreuve de découverte à taux constant conditionné par attribution. Référence minute; lots 15/60 min + délais exacts; hybride heap + gardes analytiques sur réseau minute. Même SHA256/seed, mêmes fonctions. Modèle artificial : fatigue échelle 60, entrée 600, sortie 250, récupération 90/h (recette/historique), charge 54/h inventée vs ancien 18/h, durée min 60min et confirmation simplifiée; doses et hazard inventés. Le « soin » est une impulsion, non pharmacométrie. Pas de garde réelle de nuit, c'est un calendrier synthétique de disponibilité/repos/demande.

### Temps CPU médian (3 graines, 7 jours)

| N | Fine 1min | Lots 15min | Lots 60min | Hybride |
|--:|--:|--:|--:|--:|
|16|0,1111|0,01154|0,00529|0,00415|
|64|0,4249|0,04144|0,02126|0,01408|
|256|1,7074|0,18774|0,10762|0,05259|

Hybride : égalité trace et état engagés 9/9. Lot 15 et 60 : différents hashes 9/9 chacun; retard maximum de marque 14 et 59 min respectivement, sans changement attribution ni marques manquantes/extra sur ces graines; pas de conclusion universelle sur allocations. Décalages peuvent passer une limite d'action; un mécanisme à seuil entre deux points peut être manqué (sonde triangle). Courbes toutes graines dans CSV. N=64 sur 7 jours : hybride ~30,2 fois moins de CPU que minute, ~2,94 fois moins que lot15. N=256 ~32,5 fois moins que minute. Année effective 8 personnes : 3,186/0,276/0,118/0,075 s (fine/lot15/lot60/hybride). 200 ans idéalisés (2 personnes, 73000 jours) hybride 4,836 s CPU. Les temps ~millisecondes sont bruités; pas extrapolation à monde complet. CSV : CPU/365j normalisée, wall, RSS processus (interpréteur + traces si conservées), rounds, appels flows/guards/roots/proposals/RNG, heap/stale, trace bytes, exactitude. Les 4 traces intégrales sont le cas 16×7 seed17; autres runs ont hashes/compteurs, reproductibles par commande. Pour les lots fixes un délai physique déclenche aussi une observation de garde : ce n'est pas un modèle à uniquement grille.

### RNG, arithmétique et horloges : expérience factorisée

Même adresses (20k) et mêmes mécanismes hybrides, 3 graines, 4 RNG. SHA256 0,0542 s CPU pour 20k; BLAKE2b 0,0620; Philox 0,1926; Threefry 0,1845. Ces mesures incluent encoding adresses; contre-candidats counter pure Python + hash de mapping. Les 6 KAT Random123 passent. Quatre classes de RNG ont passé les tests D1/D2 (20). Une perturbation de draw indépendant et simulation intercalée d'un monde disjoint n'est pas une preuve d'indépendance de deux mécanismes avec état dans un même monde. Tirage équitable 2 demandeurs iso-priorité sur 1000 seeds : SHA 493/507, BLAKE2 521/479, Philox 494/506, Threefry 512/488 contre UID 1000/0. Descriptif, non test de qualité statistique complet. Pas d'égalité de trajectoires inter-algorithmes attendue; rejeter migration silencieuse.

Recurrence conservatrice x += 17/60 par minute et -3 toutes 47 min, 200000 pas, oracle Fraction : 131705/3. Entier numérateur/60 exact (0,01442 s), Fraction 0,11727, fixe 1e-6 biais -0,0666667 (0,01539), fixe 1e-9 -0,00006667 (0,01524), float64 erreur ~-7,146e-8 (0,01864). Le premier seuil 1000 franchi t=4546 pour tous; aucun taux universel d'erreur n'en découle. Le même taux ne doit pas être quantifié de nouveau à chaque pas. Non-associativité démontrée. Horloge float64 seconde : ULP 0,477 µs à 100 ans, 0,954 µs à 200 ans; 0,1 µs indistinct, 1µs distinct dans points testés; int64 µs à 200 ans 6 307 200 000 000 000 tient (et résolution µs assumée, pas de sous-µs). Seconde entière alias les échéances sous-seconde. DST fold Europe/Paris deux UTC distants d'une heure; gap nécessite une politique; mois clamp n'est pas inversible. Dense 100k deadlines en 2048 slots : tri 0,0322 s, heap 0,0907 s, bucket wheel 0,0401 s, ordre identique; workload borné hors ligne, pas simulation dynamique. Sonde Zeno illustre un budget de microsteps, non test d'un SCC intégré.

## R — candidats et alternatives, par famille

M40 : voir mechanism_scheduler_matrix.json (IDs exacts G2, aucune nouvelle autorité, ports R encore ouverts) et CSV. 7 analogues du circuit : M03/M04/M07/M09/M22/M33/M35; aucune implémentation complète d'un M. Les 33 autres M : recommandations non mesurées; 194 autres mécanismes/candidats G2 restent à spécialiser, sans fusion par label. Respect des 158 individu historiques; aucun registre changé.

| R | Exigences | Cas d'utilisation / alternatives | Réfutation et dépendance |
|---|---|---|---|
| R03-01 orchestration hybride à événements et pas par processus | E1 E4 E5 E6 E10 | Heap sparse, analytic flow, batch synchrone sémantique; ODE stiff/guard, semi-Markov, bilan SCC; aucune couche n'impose le moteur | Divergence fine, garde manquée, coût dense; P05 doit certifier par sortie, P04 couplage |
| R03-02 horloge physique µs + phase et calendriers versionnés | E1 E4 E5 E6 E11 E12 | int64 checked, alternative rational time ou ns lattice si résolution exige; calendrier civil + horloge risque/biologique, temps joueur hors causalité | Délais incompatibles, précision insuffisante, overflow; P04 transfert et P08 persistence |
| R03-03 numérique mixte avec bilan exact | E4 E8 E10 | entier numérateur/scale, rationnel oracle, float strict pour dynamiques; réduction exacte/reproductible; conversion enregistrée | Drift, overflow, erreur à seuil, nonconvergence ; P05 tolérances, P08 compiler/replay |
| R03-04 RNG sémantiquement adressé, SHA256 référence de migration, Philox/Threefry options | E4 E5 E6 E11 E12 | SHA sur mêmes champs en première référence candidate, hash existant à préserver pour ancienne sauvegarde ; Philox/Threefry à benchmarker nativement, BLAKE2b ; flux locaux isolés | Alias type/role/occurrence, biais, KAT, D1 D2 D3, coût Nim; dépend P04 ancrages et P08 manifeste |
| R03-05 transactions + ordonnanceur dépendances | E1 E3 E7 E8 E9 E10 | immutable reads, policy arbitration, commit atomique, rollback avant engagement seulement, SCC explicite | Concurrent stale writes, parents incohérents, double autorité, zéro-délai non résolu; P05/P08 |
| R03-06 neutralité représentation/lecture | E1 E2 E3 E6 E7 E11 | mêmes UID/occurrences/deadlines et hazard budget, R1 exact/R2 borné; replay indépendant de la présentation | boucle refine/lift, interventions, obligations, distribution; P04 expérimentation requise |

R03-04 **révise** la priorité provisoire du rapport P03 précédent (Philox d'abord) : ici SHA est moins coûteux en Python et le dépôt possède déjà des chemins SHA. Ne signifie pas que les mots sont compatibles; P08 migration explicite. D3/SIMD Nim à départager. Pas d'adoption par l'auteur.

## Socle commun / G1

I01/I18/I21 : renommage et order/thread tests scope proposals + adresses; pas registre mondial de tombstones. I13 : dose stock, transit, effet, numérateur et résidu; pas tous bilans. I20/I24 : ordonnancement local, deadline et parent schema exemple; pas graphe causal exhaustif. I05/I22 : propriétaire candidat et syntaxe commit/rejet; aucun oracle transactionnel crash. I08/I23/I25/I28 : interfaces seulement, pas migration, lectures passives inter-résolution ni equivalence. I29 : G1 schema ne prouve pas l'arity effective; exemple deux parents factices à exporter par vrai adapter. Autres invariants non évalués. G1 et G2 restent PARTIAL; aucune sélection ni ratification finale.

## Portes et travail aval

- PASS scoped : reproductibilité Python circuit (29), probes (38), exemple syntaxique G1/coverage M40 (7); sources Git récupérées et empreintes.
- PARTIAL : comparaison moteur quatre profils ; horloges/arithmetic microprobes ; critique et handoff ; G2 exact read/write/projection ids référencés; aucune intégration runtime.
- OPEN : budget s/année pour population réelle, tolérances par observable, unité physique finale, calendrier et leap-second profile, type/encoding seed strict, mapping stable des occurrences, round/quantisation, policy de partage, choix RNG natif. D3 non certifié; effort/risk.
- BLOCKED pour certification de monde complet : G1/G2 non ratifiés, SCC et producteurs non fermés; portage ARM/Nim, real-world integration, dynamique non-linéaire, diversité des graines/familles, résolution P04, calibration P05, journal/crash P08. L'ancien ZIP inaccessible.
- P04 : interfaces/P04_time_rng_interface.json ; préserver identité, engagements, résidus et budget de hazard; tester zoom sans redessiner.
- P05 : interfaces/P05_function_interface.json ; signatures fonctionnelles, unités, gardes, horizon, profils solver, no-fitting-runtime; utiliser matrix et prereg; seuils par sortie.
- P08 : interfaces/P08_runtime_interface.json ; hash, manifest, checkpoints, deadines, causal IDs et coûts de référence; D1/D2/D3 séparés.
- P09+ : intégrer circuit avec vrais ports G1/G2, tester conflit/rollback/crash/perturbation d'un mécanisme indépendant dans même monde et variations rates/hazard/SCC; qualif globale impossible avant.
