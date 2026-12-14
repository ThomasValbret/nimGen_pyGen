# P00 — Réconciliation des acquis, audit et référence de travail

**Date : 14 décembre 2026. G0 = PARTIAL.** Référence : `9307df90f0258ccb39aae0e8c9f38f76b7b0dd29`. Aucun code de production, registre historique ni `main` modifié. Les écritures sont des artefacts de contrôle sur cette branche. C = constat vérifié dans son périmètre ; H = hypothèse ; R = recommandation réfutable ; A = arbitrage ouvert ; D = décision explicite de Quentin limitée à son texte source.

## Sources et comptes

C. Voir [source_manifest.json](source_manifest.json), [corpus_inventory.csv](corpus_inventory.csv), [git-tree-baseline.json](git-tree-baseline.json). 22 corps de pages Notion lus et hachés, dont les deux copies de 35i et du registre 33 identiques par contenu ; 26 fichiers originaux récupérés et hachés ; 238 blobs Git inventoriés. Le clone direct a échoué (DNS) ; l'archive sociale originale du 14/12 correspond au blob Git, et 118 fichiers d'entrée (59 data, 12 examples, 16 recipes, 10 tests, 16 worldfit, 5 scripts/config racine) correspondent octet pour octet au SHA par empreintes Git. Ce n'est pas une prétention de checkout intégral. Les 27 contrôles documentaires corrigés réussissent ; le premier harnais comparait à tort deux listes vides à l'entier 0. Son échec est conservé dans les preuves, sans correction du moteur.

C. Catalogue source : 693 schémas uniques = 138 commun + 158 individu + 129 foyer/équipage + 57 village/îlot + 64 ville + 71 polity/colonie + 76 espèce. Même ensemble classé 486 canoniques, 195 vues, 8 paramètres, 4 instruments. Les trois CSV de projection (138/287/268) recomposent exactement le catalogue, ainsi que les champs du passage. 197 déclarations (157 variantes + 40 M) et 5153 participations distinctes, 689 variables référencées vers 40 M, aucun orphelin. 890 enregistrements typés dans ce périmètre, pas 890 variables et pas une fusion sémantique. Les empreintes des quatre originaux correspondent à verification_passage_693.json.

C. Les deux parties Notion 79+79 avec defaults reconstruisent le registre JSON du dépôt, identique au fichier complet de la bibliothèque (SHA-256 5a563c70b14240fc20c83612beafca8ed9dc757756d93af71f86d5ce6394381f). Les 138 interfaces communes sont des schémas existants ; les 158 individuels sont un sous-ensemble des 693. Autorités de l'arbitrage individuel : 60 canoniques, 93 vues, 3 paramètres, 2 instruments, au lieu de 131/22/3/2. 14 extensions, 20 interfaces et 2 vues d'exemple distinctes donnent 729 schémas référencés par le compilateur ; 15 contrats R sont des décompositions, pas des variables additionnelles. Aucun de ces nombres n'est un nombre de scalaires par habitant.

C. [item_crosswalk_seed.csv](item_crosswalk_seed.csv) : 2886 identifiants sources uniques ; 693 variables de base, 197 déclarations d'interactions, 14 extensions, 20 interfaces, 2 vues d'exemple, 15 contrats, 1917 déclarations candidates de 35b–g et 28 entrées candidates ARC/technologies de 35i. L'extraction est syntaxique, par section/table/bullet et localisateur de ligne du corps Notion haché : 35b 584, c 131, d 237, e 136, f 448, g 381, i 28. Les labels groupés, les répétitions, les éléments en prose et les correspondances sémantiques doivent être revus ; aucun rejet silencieux ni fusion par ressemblance. Les deux JSON de variantes permettent de retrouver les déclarations. A. Ne pas traiter 2886 comme nombre final ; 826 de 35h n'est pas recalculé comme union. Aucun nouveau choix de canonisation.

## État réel de la chaîne logicielle au SHA

| Niveau | C. Présent | Limites |
|---|---|---|
| Catalogue/compiler | registre versionné, choix sémantiques, kernels typés, fixtures, index externe, portage de références, 8 JSON reproductibles | 58 contrats exécutables sur ports fournis, 3 archives, 2 instruments, 54 sémantiques bloquées, 31 modèles bloqués, 10 opérateurs partiels ; 38 des 63 sans fixture d'item |
| Atelier fit | worldfit/fitter.py, pipeline.py, runtime.py ; recettes de calibration par sortie, modèles exportés, evidence_bindings.json ; vérification de contraintes et évaluateur rationnel | distinguer recettes historiques, exécution locale et validation empirique ; aucun modèle global de société ni preuve causale |
| GameWorld | worldfit/game_core.py : pas horaire fixe, entrées ordonnées par ID et journal haché, file d'effets, bilans et seuils, choix multicritères, contention, contrats, succession locale ; game_links.py : 158 projections, dont 153 liaisons exécutées, 3 immuables, 2 instruments | les projections ne certifient pas tous les parents ; ports collectifs et modifications de scénario ne sont pas des pouvoirs gratuits d'avatar ; pas de six couches autonomes |
| SocialWorld | sous-classe et step propre : arrivées, messages, flux d'approvisionnement, investigations, travail partagé, rencontres, routines, repas, physiologie, observation, soins/enfants, engagements | 6 personnes, village/foyer synthétique, 30 jours ; pas de simulation complète des foyers/population réelle ni d'échelle ville |
| Déterminisme | canon JSON UTF-8 trié sans floats dans l'état, entiers fixe (SCALE=1000), divisions et arrondis explicites ; adressage SHA-256 de graine et adresse ; tests de reprise et lectures pures | pas certification toutes plateformes, parallélisme, migrations ou fermeture agrégée. L'atelier d'optimisation utilise NumPy/SciPy et n'a pas le même contrat de portabilité |

C. Séparer compiler -> fit -> game : les ports du compilateur peuvent être fournis artificiellement ; les modèles empiriques ont leurs propres domaines ; GameWorld utilise des conventions de jeu, non un raccord universel des coefficients appris à chaque contrat. Les sorties figées de results/ sont historiques. Le reçu individuel historique PASS (35 tests, 28 contrôles, 30 comparaisons, 106 témoins bruts) n'est plus applicable comme reçu actuel : quatre des douze fichiers couverts ont changé (default_parameters.json, test_game_contracts.py, game_core.py, game_links.py). Voir baseline_receipt.json pour résultats nouveaux.

## Réexécutions au 14/12

C. Archive atelier du 13/12 : 47 tests, 80 fixtures, double régénération 8 JSON. Sur archive à entrées égales au HEAD : 135 tests, 80 fixtures, régénération double et comparaison des 8 fichiers versionnés byte-exact. Audit social --full : 135/135 et 20/20 contrôles, trois graines foyer-a/b/c, six personnes et 30 jours, source stable. L'audit individuel original a donné 42 tests PASS, puis timeout 124 après trois trajectoires de référence et sept comparaisons. Les 23 restantes ont été rejouées en quatre processus indépendants avec la fonction originale counterfactual, sans modifier les sources. Contrôles indépendants : 30/30 effets mécaniques, 30/30 dans la famille attendue, 21/30 choix effectifs divergents ; trois rejeux des snapshots identiques et 28/28 prédicats du harnais recomposés. Ce PASS fractionné n'est pas un PASS inventé du processus interrompu. 107 témoins bruts, 106 variables de simulation (dont 101 à action de personne), 1 instrument, 51 sans témoin brut dont 47 liaisons de simulation ; l'absence de témoin n'est pas une réfutation universelle. Aucune médiation exhaustive ou validation scientifique. Voir reçu, traces et scripts joints. CI distante 49345164856 : failure, zéro artefact, logs 404 ; pas de diagnostic de cause fictif.

C. Atelier reconstruit intégralement dans une copie jetable par `python -B verify_delivery.py` : exit 0, 26 modèles, 16 sorties ajustées, 135 tests, 80 fixtures ; empreintes des sources stables. Le reçu historique individuel rencontré par cet atelier reste RECHECK_REQUIRED (normal : résultats historiques conservés), le nouveau reçu indépendant est dans baseline_receipt.json. Archive de preuves brute livrée séparément (46 274 951 octets ; SHA-256 1110523d9b72a83ba91c2c81574f866e5d41d4832b852c375e11da3fae7013a6), 355 fichiers et manifeste SHA-256. Les données de calibration ne sont pas déclarées causalement validées.

## Recettes historiques, inventaire de réutilisation

| Source | Comportement documenté | Raccord/limite |
|---|---|---|
| [Génération procédurale générale](https://app.notion.com/p/42d70f92670b81e09ba8d5f5bc3dae5c) | adressage sous-graines, bruits interpolés/fBm, automates, L-systèmes, procédés de génération et noms | recettes isolées historiques ; comparer adressage actuel SHA-256, aucune migration choisie |
| [Cycles de besoins](https://app.notion.com/p/43170f92670b8198af66c67514c98da0) | stocks, flux, seuils/hystérésis ; pas fin vs grossier naïf vs événementiel | aliasing démontré dans le prototype cité ; valeurs de paramètres et commutation à retester ; pas global du GameWorld actuel horaire |
| [Foyers/travail](https://app.notion.com/p/43270f92670b81bca9d6ebf0c76b1446) | ménages, caisse, métier, courses, trajet, emploi du temps | plafond de caisse 1 et règles de shift anciennes explicitement révisés dans corps ; ne pas retenir comme loi |
| [Personnages](https://app.notion.com/p/43270f92670b81b88182cda5dd6c99fe) | dispositions initiales, sympathie dyadique, conversations, jalousie, métier/santé | analogie stock relationnel ; distinction vue/état, rôle de l'information, autorité des relations à vérifier |
| [Organes et vices](https://app.notion.com/p/43370f92670b81e49a56e0ab03f0d7d3) | chaîne sociale, garde d'aptitude, organes/expositions, soins, détresse | seuils et paramètres de prototype, pas résultats cliniques ; pas fin/grossier comparé historiquement ; ne pas importer tels quels |
| [Dynamique entrecroisée](https://app.notion.com/p/42d70f92670b81ef967ddbece4f96103) | réseaux de provenance, témoins, publications, décisions institutionnelles différées, boucles statistiques et spatiales | non-omniscience et latence comme exigences ; système politique/urbain complet hors baseline actuelle |
| [35i](https://app.notion.com/p/43570f92670b8189bd6cebbeeb2e6553) | savoir, compétence, recherche, financement, découverte, secret, diffusion, obsolescence ; graphe ARC | propositions, nombres et délais non calibrés ; copie identique ; candidats extraits, pas mécanismes exécutés |

Les six recettes Notion sont lues, non réexécutées. La branche de ville procédurale mentionnée ultérieurement en 35h n'est pas le SHA de cette campagne ; ne pas confondre ses preuves éventuelles avec main.

## Couverture E1–E12 (mandat, non ratification d'architecture)

| Exigence | Niveau P00 | Preuve / manque |
|---|---|---|
| E1 Monde causal unique six couches | PARTIAL | individu/social + ports ; pas univers partagé six couches |
| E2 Jeux sur un seul monde | BLOCKED | pas de preuve multi-jeu, règles indépendantes de la prise |
| E3 Incarnation et positions | PARTIAL | actions incarnées distinguées des ports ; identité abstraite ouverte |
| E4 Rejeu exact | PASS_LOCAL / PARTIAL_GLOBAL | même protocole et sources, trois snapshots, reprise, social ; portabilité et ordre distribué non testés |
| E5 Évolution 100–200 ans endogène | BLOCKED | ARC documentés, pas de campagne longue |
| E6 Résolutions mixtes | BLOCKED | pas promotion/démotion ni commutation |
| E7 Faits, croyances, latent | PARTIAL | messages, provenance, connaissance locale, livre ; modèle latent global absent |
| E8 Conservation différenciée | PARTIAL | bilans locaux, droits/dettes et tests, pas toutes frontières |
| E9 Jouabilité mesurable | PARTIAL | contrefactuels et choix ; intérêt humain et densité en temps actif non mesurés |
| E10 Auditabilité | PARTIAL | traces/reçus, hashes, tests ; médiation et provenance exhaustives non établies |
| E11 Extensibilité/migrations | PARTIAL | contrats/compile, pas migration de mondes certifiée |
| E12 Lore possible sans garantie | BLOCKED | propositions tech, pas tests 100–200 ans |

## Couverture Q1–Q15 (questions de l'étude, pas conclusions adoptées)

| Question | Acquis inventorié | Reste ouvert |
|---|---|---|
| Q1 moteurs | pas fixe et micro-prototype, recettes événementielles | benchmark comparatif, couplage hybride |
| Q2 fonctions | 26 kernels, fit par sortie, transitions, projections | contrat universel de composition, arité effective |
| Q3 objets | identifiants stables, registres, graphes | matérialisation de collectifs et cycle de vie général |
| Q4 temps | horaire, délais et files ; recettes seuils | horloges inter-couches et sauts validés |
| Q5 jeu | entrées admissibles, refus, observations | multi-jeux, mandats et ergonomie de toutes couches |
| Q6 mémoire | livre append-only, snapshots, traces | compaction et enquête séculaire |
| Q7 déterminisme | local, entier/fixe, tirages adressés, JSON | cross-plateforme, concurrence, ordre des réductions |
| Q8 agrégation | schémas, ports, comptes, contrats proposés | commutation, promotion, démotion, mémoires de résumé |
| Q9 concurrence | ordre canonique et tests locaux | parallélisme du monde, partition/migration |
| Q10 coûts | mesures de l'exécution locale et prototypes | benchmark reproductible par charge et budget |
| Q11 tests | tests, 80 fixtures, campagnes et contrôleur proposé | inventaire de tous émetteurs, médiation, six couches |
| Q12 évolution code | version, empreintes, registre inchangé | migrations et conservation des mondes existants |
| Q13 émergence | choix, liens, causalité sociale, ARC | émergence technologique et collective sur deux siècles |
| Q14 gouvernance | registre 33 et 35h §14 lus ; D limités aux décisions explicites | ratification des candidats P01/G1 et G4 |
| Q15 angle mort | projection pure et rejeu testés localement | invariance des futurs sous observation adaptative, équivalence des distributions |

## Porte G0 et passage

G0 PARTIAL : référence documentaire/expérimentale vérifiable pour le sous-périmètre ; corpus source non réduit à une union sémantique, extraction des variantes à contrôler manuellement, ancien snapshot texte non retrouvé, recettes historiques non rejouées, CI distante sans logs et monde global non certifié. Aucun passage automatique à une sélection définitive. P01 peut s'appuyer sur les preuves locales et arbitrages existants en respectant E1–E12 ; distinguer D explicites et R/A. Le dossier de contradictions et de manques est une entrée pour P01/P02, pas un changement silencieux de sémantique.
