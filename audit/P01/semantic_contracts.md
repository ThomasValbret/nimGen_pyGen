# P01 — Contrats fondamentaux, arbitrage agnostique

Date : 14 décembre 2026. Version p01.semantic.v0.1. Statut R/A, G1 PARTIAL (ratification Quentin non reçue, couverture moteur non certifiée). G0 reste PARTIAL, mais autorisation explicite de poursuivre P01. Aucun choix d'ECS, graphe, relationnel, stockage, langage, ordonnanceur, générateur RNG ni noyau de fonctions. La syntaxe des artefacts est un contrat d'échange et un oracle de test, pas une architecture.

## Mandat, méthode et sources

Mandat E1–E12 [35j](https://app.notion.com/p/43670f92670b816db47ec4b37d46bd62), [socle commun et P01](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3), [étude Q1–Q14/Q15](https://app.notion.com/p/43670f92670b81429c5ee758ffcebb4d), [35h §12.2–12.10 et §14](https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020), [P00 Notion](https://app.notion.com/p/43670f92670b813bb45af673570557f9), [P00 immuable](https://github.com/ThomasValbret/nimGen_pyGen/tree/29e4256a43a9b78732efafb7d8b8f53d6d5627bd/audit/P00). 35h §12.2–12.10 est une proposition; §14 valide uniquement le principe des identités immuables comme clés et l'invariance au renommage cosmétique, non son application moteur. D01 et D02 de decision_candidates.csv sont des acquisitions de portée limitée, pas des nouvelles ratifications.

C: observation documentée ou preuve dans un périmètre. H: hypothèse. R: proposition réfutable. A: arbitrage. D: uniquement décision utilisateur explicitement sourcée. Les métriques et critères ci-dessous sont définis avant l'exécution des oracles; aucun score global. Un échec dur est éliminatoire. Les coûts sont qualitatifs, pas des mesures. Un PASS de fixture ne signifie pas PASS moteur; validité structurelle, compilation, intégration, témoin, calibration, validation empirique et ratification sont orthogonaux.

Ordre agnostique: partir des E1–E12, comparer alternatives selon critères, définir cas réfutants; confronter à l'existant seulement en fin. La couche ontologique, le niveau de résolution, le temps, le statut épistémique et la prise ludique sont des axes distincts. Un jeu n'est ni une couche causale ni une nouvelle loi. Proposer des variantes paramétrables lorsque décision manque; les seuils numériques/statistiques sont ouverts jusqu'à protocoles pré-enregistrés.

### Notation de contrat (indépendante de la représentation)

W = monde de filiation, b = branche, v = manifeste de protocole, S = état engagé, L = livre d'entrées et journal engagé, C = contraintes de faits/engagements, r = politique de résolution, a = intention/entrée typée, e = événement, P = projection. T(v,r,S,a) = transition validée; F(S,L) = projection canonique de ce qui doit rester exact. Les équations ne présupposent pas que S soit un dictionnaire ni que le livre soit le stockage primaire. Deux versions ne sont comparables que sur une projection et des conditions explicitement définies.

## Comparaisons des contrats

Chaque ligne d'option décrit le coût et le mode de défaillance avant choix; les candidats peuvent coexister pour des familles différentes. Les invariants référencés Ixx sont des IDs P01, sans renumérotation des IX/M/I historiques.

### P01-A01 — Identités, création, fusion, scission et extinction

Exigences: E1,E3,E4,E6,E7,E10,E11. Questions: Q3,Q7,Q8,Q12. Parents: 35h §12.2, §14; P00 C02,C05,C11. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Nombre de réutilisations d'identité, références orphelines, altérations de tirages au renommage; coûts de création, résolution et migration; obligations conservées. **Porte:** 0 réutilisation, 0 perte d'engagement, 0 divergence au renommage purement cosmétique; coûts à mesurer.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Clé naturelle composite (nom, lieu, couche) | Lecture et recherche faciles | Un déménagement, changement de nom ou reclassement réadresse tout; collision d'homonymes | Éliminée comme clé d'identité; acceptable comme index non autoritatif. |
| Empreinte de contenu ou de propriétés courantes | Déduplication et vérification | Une modification normale fait naître un autre objet; deux jumeaux identiques deviennent un seul objet | Éliminée comme identité mutable; utile comme empreinte d'intégrité. |
| UID opaque alloué par registre durable | Identité indépendante de la description, traçabilité | Compteurs concurrents, unicité inter-partitions, dépendance au protocole d'allocation | Candidate; comparer allocation séquentielle canonique, namespaces partitionnés et allocation par occurrence causale. |
| UID dérivé d'une occurrence de naissance stable | Rejeu et génération distribuée sans séquence globale | Dépend de l'identité de l'occurrence; deux créations avec même clé; migration d'un émetteur | Candidate d'émission, non un choix d'algorithme de hachage. |

**Candidat:** Séparer UID de schéma, instance, événement, version et référence de source (page, snapshot, registre, ID local). L'espace d'identité est le monde de filiation; les branches préservent les UID préexistants, les créations divergentes ont une clé de création distincte (namespace de branche ou preuve d'unicité). Jamais de réutilisation après extinction. Création avec événement ou entrée initiale, extinction par tombstone, fusion/scission par événements avec bilan et liens prédécesseur/successeur. Deux conventions ouvertes: nouvel UID pour fusion ou continuation explicite d'un des UID; jamais deux continuateurs du même UID simultanément. Conserver anciennes références et obligations; alias != fusion.

**Réfutation:** Un changement de prénom réadresse un tirage; deux personnes au même nom fusionnent; fusion d'institutions efface un prêt; branche réutilise un UID pour un autre être. Ces cas invalident le profil, même si rapide.

**Dépendances et conséquences:** P02 peut qualifier les identifiants sans résoudre l'union; définir l'émission stable en P03. Ni UUID, ni hash, ni base de données imposés. Invariants: I01,I02,I03,I18,I25.

### P01-A02 — Ontologie: objet, relation, processus, agrégat, vue

Exigences: E1,E3,E5,E6,E8,E10,E11,E12. Questions: Q2,Q3,Q8. Parents: 35h §12.2, §12.8–12.10; étude Q3,Q8; P00 C05. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Objets sans état autonome; duplications de valeur; relations orphelines; conservation des engagements; coût des requêtes, des liens et de la matérialisation. **Porte:** 0 vue dotée d'un second état canonique pour la même variable; 0 engagement perdu; coût comparatif ouvert.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Tout objet autonome, y compris relations et indices | Uniformité, méthodes communes | Explosion d'objets, doubles écritures sur des sommes, indices pris pour causes | Non universalisable. |
| Seulement faits et processus; reconstruire objets et agrégats | Historique naturel, causalité explicite | Reconstructions coûteuses, engagements persistants difficilement adressables | Possible avec identité logique et caches non propriétaires. |
| Ontologie typée sémantiquement, représentation libre | Sépare les rôles; autorité par clé; projections calculables | Effort de classification et de contrats, migrations si mauvais type | Candidate. |
| Collectifs toujours objets emboîtés par couche | Navigation simple | Appartenances croisées impossibles, foyer et employeur confondus | Éliminée comme ontologie universelle. |

**Candidat:** Objet si porteur d'identité et d'état/engagement autonome; relation typée n-aire, éventuellement porteuse d'engagement propre; processus = dynamique avec état mémoire uniquement si nécessaire, échéance et ports; agrégat de représentation = propriétaire du résidu représenté, pas automatiquement acteur; agrégat institutionnel = objet si mandat, compte ou continuité propre; vue = projection sans seconde autorité. Une publication d'indice est un nouvel événement/fait de publication, pas une écriture dans l'état mesuré. Les six couches sont des portées de jeu, le commun n'est pas une septième couche. Aucun type de stockage déduit.

**Réfutation:** Un total de population est écrit indépendamment de ses composants; une société sans actif ni obligation est matérialisée seulement pour affichage; un droit est rangé dans l'objet et effacé à son transfert.

**Dépendances et conséquences:** P02 classe les schémas avec porteur, temporalité, unités et rôle; P04 décidera quand et comment matérialiser. Préserve l'arbitrage individuel 60 canoniques/93 vues/3 paramètres/2 instruments sans généraliser ses classes. Invariants: I04,I05,I06,I14.

### P01-A03 — Propriétaire unique d'état, appartenances multiples et temporalité

Exigences: E1,E3,E6,E8,E10. Questions: Q3,Q4,Q8. Parents: 35h §12.5, §12.8, §12.10; étude Q8; P00 E6. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Chevauchement d'autorités, double comptabilisation, cohérence des intervalles, coût des migrations, latence des lectures. **Porte:** 0 chevauchement d'écrivains sur une même clé au même instant; 0 membre compté deux fois dans un bilan; appartenances non exclusives permises.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Arbre propriétaire par couche | Agrégation et parcours simples | Un médecin parent salarié élu appartient à plusieurs collectifs; conflit d'écriture ou perte de rôle | Écarté comme relation d'appartenance universelle. |
| Multi-maître / CRDT pour tout état | Disponibilité, fusion distribuée | Un lit ou une réserve ne peut être vendu deux fois; conflit non commutatif; obligations incompatibles | Réservé aux opérations effectivement commutatives, pas autorité finale de tout état. |
| Autorité unique logique par clé, relations temporelles multiples | Bilan exact et liens croisés | Coordination lors de transfert, disponibilité et coût | Candidate; l'autorité logique peut être un service, un quorum ou une transaction, non un processus matériel unique. |

**Candidat:** Clé d'état = (monde, UID porteur, UID de schéma, indices typés, domaine comptable). À t donné, une seule autorité logique de commit et une seule représentation comptée; lecture par vues multiples. Les appartenances ont type, intervalle demi-ouvert [début,fin), mandat et conditions; plusieurs foyers sociaux, professions et institutions peuvent coexister, selon cardinalité déclarée par relation. Localisation physique exclusive seulement pour les entités et types concernés (transit explicitement compté). Promotion/démotion: transaction transfère résidu, engagements, échéances et propriétaires, pas un double stock.

**Réfutation:** Cohorte de 100 + 1 personne détaillée comptée 101 alors qu'elle vient des 100; deux écritures valides simultanées sur le même compte; disparition de l'emploi au changement de foyer.

**Dépendances et conséquences:** P02 doit typer liens et cardinalités, P04 définir transfert atomique et budgets de représentation; P08 peut comparer partitionnement et réplication. Invariants: I05,I06,I07,I14.

### P01-A04 — Faits engagés, croyances, prévisions, latents

Exigences: E1,E4,E6,E7,E10,E11. Questions: Q3,Q7,Q8,Q15. Parents: 35j E7; 35h §12.7,§12.10; étude Q6,Q15. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Contradictions d'engagement, fuite d'informations, révision non tracée, coût de rétention et erreurs de calibration des croyances. **Porte:** 0 réécriture rétroactive de fait engagé; 0 fuite non autorisée; prévision non utilisée comme vérité sans engagement.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Tout détail préinstancié comme fait | Vérité unique, enquêtes faciles | Coût énorme, confusion entre vérité mécanique et croyance; ne traite pas la prévision | Possible profil de référence fin, pas nécessaire à tout monde. |
| Tout récit contextualisé et modifiable | Souplesse narrative et faible mémoire | Deux témoins incompatibles réécrivent un décès ou une dette | Éliminée pour faits engagés. |
| Quatre statuts épistémiques typés avec journal | Non-omniscience, latence et monde latent compatibles | Coût de contraintes et de provenance; modèle d'information à expliciter | Candidate. |

**Candidat:** Un fait engagé est immutable comme assertion datée, pas comme valeur éternelle; l'état évolue par nouveaux événements. Une croyance est un fait de croyance/affirmation dont le contenu peut être faux; versionner sa révision. Une prévision porte conditions, modèle et validité; elle expire ou est révisée, jamais convertie implicitement en fait. Un latent est un ensemble de réalisations compatibles, jamais un fait arbitrairement révocable. Un agent reçoit une observation seulement par canal, réception, droit/capacité et délai; auteur/audit séparé. Lire epistemic_contract.md.

**Réfutation:** Un individu croit un autre mort, le moteur le tue; une simulation de demain efface un prêt d'hier; ouvrir une vue révèle un message privé non reçu.

**Dépendances et conséquences:** P04 lie contraintes de réalisation et engagement; P07 sépare requête de lecture et acte matériel; P08 définit journal et compaction. Invariants: I08,I09,I10,I11,I12,I23.

### P01-A05 — Autorité, provenance et vérité institutionnelle

Exigences: E1,E3,E5,E7,E8,E10,E11. Questions: Q2,Q3,Q7,Q8. Parents: 35h §12.5,§12.7–12.10; étude Q2,Q6. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Sources manquantes, version/temps de validité manquant, écritures hors mandat, taux de reconstruction des chaînes, coût de journal et divulgation. **Porte:** 0 commit sans provenance ni compétence; 0 assimilation automatique d'une assertion à un fait vrai; couverture de provenance exigée sur canoniques et sorties revendiquées.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Autorité globale omnisciente | Simplicité | Donne à tous le savoir moteur, confond force, droit, légitimité et titre | Éliminée comme autorité diégétique; audit moteur peut être omniscient. |
| Autorité par institution/attestation signée | Traçabilité des déclarations et responsabilités | Signature ne prouve pas vérité; revendications opposées, juridictions variables | Utile comme provenance d'affirmation, pas vérité universelle. |
| Provenance causale typée + autorité de commit séparée des droits | Permet conflits, audit, information partielle | Stockage, coût de validation, chaînes longues | Candidate; conserver les preuves nécessaires aux observables et engagements. |

**Candidat:** Séparer (1) vérité mécanique et autorité d'écriture, (2) auteur/émetteur d'une assertion, (3) droit, mandat et capacité effective de l'acteur, (4) réception/audience. Toute valeur déclare provenance observée, estimée, extrapolée, inventée, apprise ou manquante; date de validité, méthode, domaine et source/version; ne pas assimiler licence, certitude et origine. Une source contradictoire crée deux assertions, pas deux vrais états. Source inconnue explicite, jamais zéro fabriqué. Une correction documentaire après t0 crée révision/branche. Démantèlement conserve traces, prétentions et obligations même sans exécutant.

**Réfutation:** Décret non notifié modifie immédiatement une croyance; un registre de prétentions annule automatiquement une possession; donnée de 2030 dite observée en décembre 2026.

**Dépendances et conséquences:** P02 typage source/port; P05 métadonnées des fonctions; P06 distingue découverte, validation, diffusion, adoption; P07 droits; P08 archives. Invariants: I08,I09,I10,I12,I19,I24.

### P01-A06 — Conservation différenciée, unités et arrondis

Exigences: E1,E5,E6,E8,E10. Questions: Q2,Q7,Q8. Parents: 35h §12.5,§12.8,§12.10; 35j E8; P00 E8. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Résidu exact par compte, frontière, unité et intervalle; désaccord de contreparties; erreur de conversion, croissance des dénominateurs; mémoire et vitesse. **Porte:** 0 résidu pour quantités déclarées exactes dans leur quantum canonique; 0 transfert unilatéral; pour dynamiques approchées, tolérance distincte pré-enregistrée P03/P04.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Conserver toute quantité par un bilan scalaire générique | Infrastructure simple | Savoir copié, attachement non additif, droit non substance; masse et énergie mal mélangées | Éliminée. |
| Bilans flottants approchés avec epsilon global | Numérique rapide | Accumulation de création monétaire ou de matière, unités incompatibles; dépendance d'ordre | Éliminée pour bilans exacts, admissible pour une dynamique non conservée sous profil explicite. |
| Comptes typés exacts et contrats différenciés | Détecte double compte, transit et conversions; droits/savoir séparés | Coût de granularité et conversion; limites de précision | Candidate. |
| Quantités rationnelles exactes partout | Conversions exactes | Croissance des dénominateurs, coût et complexité pour équations continues | Candidate numérique locale, à mesurer; non imposée. |

**Candidat:** Par dimension et frontière: S(t1)-S(t0)=entrées-sorties+transformations déclarées. Inclure stocks en transit et résidus; transfert interne paire débit/crédit dans même unité, transformations qualifiées. Matière: masse/espèces pertinentes, stœchiométrie et réservoirs; énergie: énergie stockée/travail/chaleur et échange de frontière, conversion de masse-énergie seulement si profil la modélise, pas supposer conservation séparée en régime relativiste. Population: naissances/décès/migrations, aucun individu doublé; dette: instrument unique, débiteur/créancier, solde nominal et échéance, valorisations distinctes, défaut événement. Monnaie: émission/destruction par règle et écriture, pas conservation naïve du total de monnaie. Droits: faisceau, régime d'exclusivité, prétentions contestées. Savoir: acquisition/copie/oubli possibles, support et coût séparés. Attachement: dynamique dirigée, non conservée, ne disparaît pas par reclassement. Unités avec dimension, conversion, quantum, arrondi et attribution explicite du résidu; aucun epsilon global pour écritures exactes.

**Réfutation:** 1 unité retirée de A mais 2 ajoutées à B; 1 kg ajouté à 1 joule; décès réduit cohortes et individu détaillé deux fois; défaut efface uniquement la créance; copier un savoir détruit l'original.

**Dépendances et conséquences:** P02 annote chaque schéma; P03 mesure entier/fixe, rationnel, flottant strict/logiciel ou mixte; P04 prouve raccords et P05 déclare unités de fonctions. Invariants: I13,I14,I15,I16,I17.

### P01-A07 — Ordre causal partiel et contentions simultanées

Exigences: E1,E4,E5,E6,E8,E9,E10. Questions: Q2,Q4,Q7,Q8. Parents: 35h §12.4,§12.8; étude Q4,Q7; P00 ordre ID. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Inversions causales; cycles instantanés non résolus; divergence sous permutations indépendantes; conflits d'accès; biais de départage et latence. **Porte:** 0 inversion ni cycle causal instantané; 0 gagnant changé par renommage; 0 contention décidée implicitement par ordre de parcours. Tolérances numériques selon profil.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Ordre total de boucle/pas global | Reproductible et simple | Ordre mémoire ou ID peut décider un lit sans justification; surcalcul | Candidat d'exécution uniquement si conflits sémantiquement arbitrés. |
| Concurrence optimiste + fusion/rollback | Parallélisme | Rollbacks de faits déjà engagés; non-commutativité et coûts | Admissible avant commit, jamais après engagement dans la même branche. |
| Ordre partiel causal + groupes de contention et règle explicite | Indépendants commutent, conflits légitimes | Détection de conflits; mécanisme institutionnel ou physique à déclarer | Candidate. |
| Résolution conjointe par solveur d'allocation | Optimisation et équité possibles | Coût, convergence, objectif social implicite; choix de politiques | Candidate pour conflits non commutatifs. |

**Candidat:** Temps de référence t et ordre logique d'événements à t égal; parent causal précède enfant, dates locales et temps actif de jeu ne réordonnent pas le monde. Les propositions indépendantes commutent sur la projection canonique; les conflits non commutatifs passent par une règle déclarée: priorité institutionnelle, transaction conjointe, enchère, tirage adressé, etc. Un hash utilisé comme départage est causal et doit être déclaré. Boucles instantanées algébriques = solveur et critère de convergence distinct du DAG d'événements engagés; rétroactions ordinaires retardées. Les échéances tirent leur causalité de l'événement de planification et du temps physique/calendaire pertinent.

**Réfutation:** Deux demandes de même lit traitées par ordre des noms; une arrivée précède le départ; boucle A→B→A à même phase sans solveur; pas grossier saute un seuil et annule une échéance.

**Dépendances et conséquences:** P03 choisit moteurs et horloges; P04 impose conservation au raccord; P07 instrumente la contention; P08 compare ordre distribué. Invariants: I20,I21,I22,I18.

### P01-A08 — Contrat des mécanismes et engagement atomique

Exigences: E1,E4,E5,E6,E8,E9,E10,E11,E12. Questions: Q2,Q4,Q7,Q8. Parents: 35h §12.3,§12.8–12.10; étude Q2; P00 C06,C09. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Écritures non déclarées; lectures obsolètes; violation d'unité/droit; invalidations manquées; couverture des ports; coût d'ajout et expressivité. **Porte:** 0 commit hors préconditions/droits, 0 écriture non propriétaire, 0 effet partiel d'un refus; dépendances et invalidations observables; coût à mesurer.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Fonctions ad hoc mutantes | Direct, performant pour prototype | Ordre caché, effets partiels, audit difficile, duplication | Conservable derrière adaptateur si contrat observé. |
| Règles déclaratives seules | Composition et analyse | Conflits, cycles, difficulté des dynamiques continues | Candidat par famille; nécessite arbitrage et solveur. |
| Proposition évaluée puis validation/commit atomique | Contrat uniforme sans imposer forme mathématique | Coût de read-set, version et contention; adaptation du code | Candidate sémantique. |
| Modèles paramétrés/appris par sortie | Réutilisation/calibration | Domaine hors distribution; causalité non démontrée; port manquant | Candidat de conception hors simulation; sortie conforme au contrat, pas substitut à l'autorité. |

**Candidat:** Mécanisme = identifiant/révision, déclencheur, lectures versionnées, ports, paramètres et domaine, préconditions, droits/capacités, tirages adressés, proposition de delta, transferts, événements, échéances, invalidations, provenance; vérification du read-set et de l'autorité avant commit atomique (ou refus sans écriture). Une action mécaniquement admissible mais échouant peut consommer temps/ressources via commit d'un résultat d'échec; distinct d'une demande rejetée. Les lectures externes manquantes sont ports bloqués/approximations déclarées, pas valeurs fictives silencieuses. Effets sociaux peuvent relire indices, décisions et capacités, jamais écrire directement des vues. Une interface n'impose ni pureté interne, ni ECS, ni fonction universelle.

**Réfutation:** Mécanisme A lit compte 5, B dépense 5, A dépense sans revalidation; écriture secondaire après refus; paramètre non sourcé; projection modifiée à la place du stock.

**Dépendances et conséquences:** P02 doit inventorier tous les mécanismes de chaque couche et codépendances; P05 comparera formes, non un noyau unique; P03/P08 testent atomicité/ordonnancement. Invariants: I04,I05,I19,I20,I21,I22,I24,I26.

### P01-A09 — Adressage RNG sémantique et déterminisme

Exigences: E1,E4,E6,E10,E11. Questions: Q2,Q4,Q7,Q8. Parents: 35h §12.2,§12.4,§14; étude Q7; P00 C10,C11. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Divergence sous renommage, permutation, ajout indépendant, reprise; collisions d'adresses; corrélations entre usages; coût par tirage; portabilité. **Porte:** 0 divergence de rejeu à protocole fixé et mêmes entrées; 0 collision sémantique d'adresse pour deux occurrences distinctes; D3 portabilité à mesurer séparément.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Flux global séquentiel | Très rapide et simple | Une lecture ou un mécanisme indépendant décale tous les tirages | Éliminé comme adressage du monde. |
| Flux par objet | Isolation partielle | Insertion d'un appel local décale les décisions futures du même objet; migration d'objets | Utile si sous-domaines/occurrences garantis, insuffisant seul. |
| Tirage adressé par tuple sémantique | Invariance aux ordres de parcours, audit et appariement | Coût, gestion d'occurrence, distributions versionnées | Candidate; PRF de hash, générateur à compteur, table de référence à comparer. |
| Table de tirages figée | Oracle testable et replay simple | Taille et difficulté de futures occurrences | Candidat de test, pas nécessairement production. |

**Candidat:** Adresse logique = (version domaine RNG, graine monde, UID/révision mécanisme si changement sémantique, sujets/rôles stables, occurrence causale ou intervalle sémantique, usage, index sémantique, version distribution). Encodage non ambigu, domaines séparés identité/intégrité/RNG/ordre/instrument. Le nombre d'appels et les noms mutables n'entrent jamais dans la clé. Occurrence stable définie avant distribution, usages disjoints; tirages d'extension indépendante n'affectent pas l'ancien domaine. Révisions d'algorithme/distribution changent le protocole et exigent branche ou migration déclarée. D1 replay fixé, D2 invariance d'exécution admissible, D3 portabilité distincte; pas d'algorithme/format retenu.

**Réfutation:** Ajouter un appel de présentation modifie la météo; traiter deux personnes dans l'ordre inverse change leurs tirages; clé construite par concaténation ambiguë de 'ab','c' et 'a','bc'.

**Dépendances et conséquences:** P03 compare SHA/PRF, compteur, tables, encodages et distributions; P08 mesure distribution/parallélisme. D: principe UID immuable comme clé validé §14, pas choix du générateur ni décision d'application moteur. Invariants: I18,I23,I25.

### P01-A10 — Lois du monde, politiques d'agents, paramètres ludiques, état initial

Exigences: E1,E2,E4,E5,E7,E9,E10,E11,E12. Questions: Q2,Q7,Q8,Q15. Parents: 35j E1,E2,E5,E12; 35h §12.6,§12.7,§12.10; étude Q5,Q13; P00 C13. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Modifications de lois selon jeu/caméra; paramètres non classés; intervention de scénario masquée; scénarios divergents; couverture provenance. **Porte:** 0 changement de loi ou de politique mécanique par seul changement de jeu; 0 résultat imposé pour le lore; 0 donnée future présentée comme observée.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Configuration unique modifiable par jeu | Facile à régler | Change les lois et le monde selon caméra; calibration et gameplay confondus | Éliminée. |
| Lois figées, toute politique et tout paramètre en code | Protection du déterminisme | Les institutions ne peuvent évoluer, réglages cachés, migrations lourdes | Insuffisant. |
| Manifestes typés + état/politiques dynamiques et interface de jeu séparée | Neutralité, provenance et variations explicites | Coût de classification, versions et validation | Candidate. |

**Candidat:** Classes orthogonales: invariant monde (contrat dur); règle/paramètre mécanique versionné du modèle (valeur peut être fictionnelle); politique/disposition d'agent (état ou règle locale évoluant par mécanisme autorisé); paramètre de jeu (UI, sélection d'objectifs, métriques, rythme actif) ne modifie pas les lois; donnée initiale sourcée/estimée/extrapolée/inventée/apprise/manquante; instrument d'audit non causal. Un réglage de gameplay qui modifie réellement une loi devient un autre profil de monde, pas un simple paramètre ludique. Les variables de décision d'agents peuvent être multicours, sans imposer survie ni utilité universelle. Initial t0: snapshot et empreinte; 2030 futur en 2026, parties projetées explicitement. Lore 2155 possible mais non garanti, découverte endogène par projet, ressources et mécanismes.

**Réfutation:** Le même habitat reçoit plus d'oxygène parce qu'on passe en mode survie; la date 2155 déclenche une découverte indépendamment des projets; facteur de jeu présenté comme estimateur scientifique.

**Dépendances et conséquences:** P02 et P05 classent statut et maturité séparément; P06 teste trajectoires avec et sans découverte; P07 sépare décisions significatives des clics. Invariants: I12,I23,I24,I26,I27.

### P01-A11 — Action incarnée, délégation et intervention d'auteur

Exigences: E1,E2,E3,E7,E9,E10. Questions: Q2,Q3,Q4,Q8,Q15. Parents: 35j E3,E9; 35h §12.3,§12.6,§12.10; étude Q5; P00 E3. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Actions sans acteur/mandat/capacité, fuite d'information, latence décision-effet, refus, effets contrefactuels et identité du bénéficiaire/porteur des conséquences. **Porte:** 0 écriture arbitraire par action incarnée; 0 réécriture de passé par auteur dans même branche; aucune exigence de supériorité humaine.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Commande omnisciente de l'agrégat | Gestion fluide | Ontologie du joueur indéfinie, court-circuit des moyens et informations | Éliminée comme action incarnée; auteur/test possible séparé. |
| Un avatar unique exclusivement | Responsabilité claire | Interdit équipage, succession, mandats cumulés et délégation | Trop restrictif. |
| Intentions par acteur + mandat/capacité/information, délégation et entrée auteur séparée | Compatible avec plusieurs positions et jeux | Coût UX, latence, droits et refus à modéliser | Candidate. |
| Prise abstraite via contrôleur institutionnel borné | Jeu stratégique possible | Risque d'agence sans corps ni conséquence; doit définir identité, mandat et coût | A ouvert, non validé. |

**Candidat:** Une commande incarnée cite acteur UID, mandat, primitive, cible, arguments, information réellement accessible, instant et source; le moteur valide faisabilité, autorité, délai et résolution; acceptation n'implique pas succès. Délégation à un agent du monde avec mandat révocable, coût et limites. Interventions d'auteur/fixtures entrent au livre exogène séparé, jamais comme action de personne; correction passée = branche/révision explicite. Prise abstraite possible uniquement avec identité, porteur de conséquences, périmètre et accès définis. P07 mesure significativité à alternatives admissibles et horizon fixé, densité par temps actif; pas de priorité morale universelle.

**Réfutation:** Un joueur maire écrit directement la faim de ses habitants; un spectateur en pause déclenche du temps simulé; une commande test d'eau sans acteur est comptée comme preuve de jouabilité.

**Dépendances et conséquences:** P02 distingue actions/ports/instruments; P07 définit primitives, mandats, identité abstraite, délégation et tests humains. Neutralité maintenue pour même livre. Invariants: I09,I19,I22,I23,I26.

### P01-A12 — Compatibilité des versions et extension

Exigences: E1,E4,E6,E7,E10,E11. Questions: Q2,Q3,Q7,Q8,Q12. Parents: 35h §12.2,§12.4,§12.7,§12.10; étude Q12; P00 C07,C10. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Perte d'identité, engagement, bilans et échéances à migration; byte replay à version fixe; divergences hors domaine causal; coût de conservation des moteurs et transformations. **Porte:** 0 perte canonique ou silencieuse; 0 migration destructive sous étiquette compatible; 0 réécriture du passé dans branche source.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Écrasement à la dernière version | Maintenance simple | Ancien monde change sans trace, replay impossible | Éliminé. |
| Moteur et données gelés par monde | Replay historique | Maintenance et vulnérabilités, pas de nouvelles capacités | Candidat de conservation de protocole. |
| Migration explicite format compatible + tests d'équivalence | Évolution technique sans changer le sens | Adaptateurs, pertes de précision, coût | Candidate si preuve des invariants et équivalence revendiquée. |
| Branche de révision sémantique, ancien monde préservé | Permet nouvelles lois et corrections | Stockage/compatibilité, comparabilité limitée | Candidate nécessaire si changement de sens. |

**Candidat:** Manifeste versionne schémas, modèle/algorithmes, données et paramètres, unités/arrondis, solveurs, RNG/distributions, ordre de conflits, politique de résolution, sérialisation et environnement requis. Différencier correctif équivalent, migration de représentation/format, révision de loi et événement interne de monde. Pour extension indépendante, test de non-interférence sur domaine non affecté par dépendances et même protocole déclaré; sinon expliciter divergence. Conserver anciennes références, livre, contraintes et branches; pas de promesse universelle de fermeture nulle. A: durée de maintien des anciens moteurs, stratégie de compaction et format, à mesurer.

**Réfutation:** Migration change le titulaire d'un office; nouveau kernel déplace les tirages des anciens; données de départ corrigées en place; arrondi perd un solde.

**Dépendances et conséquences:** P02 garde crosswalk versionné, P03 adresse versions, P04 migrations de représentation, P08 benchmark stockage/restauration; P09 test d'extension. Invariants: I02,I08,I13,I18,I25.

### P01-A13 — Neutralité, résolution et génération à la demande (Q15)

Exigences: E1,E2,E4,E6,E7,E8,E9,E10,E11. Questions: Q3,Q4,Q7,Q8,Q15. Parents: 35h §12.5,§12.9–12.10; étude Q8,Q15; P00 E6 et observation locale. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Écart de faits/identités et résidus; divergence de futur à livre identique sous lectures passives; distance de distributions jointes et réponses aux interventions; événements rares; coût et latence. **Porte:** 0 différence d'engagement, identité, bilan exact ou futur sous seules lectures passives à protocole et politique fixés. Seuils statistiques/causaux à fixer avant mesure (A); ne pas déclarer équivalence si inconnus.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Micromonde entièrement déterminé, projection pure | Identité de réalisation exacte, référence oracle | Coût de détail permanent, nombreuses valeurs non nécessaires | Candidat de référence sur petit monde. |
| Latents définis par oracle adressé et contraintes, raffinement déterministe | Même réalisation si commutation/conditionnement prouvés | Un tirage conditionné après contrainte peut être incompatible avec échantillon antérieur; coût de contraintes | Candidat fort, non démontré. |
| Réalisation conditionnelle à politique de résolution explicite et indépendante des requêtes | Futures différentes admissibles entre profils; évite faux inverse de l'agrégation | Biais des déclencheurs, pertes de corrélation et effets d'intervention | Candidat faible conditionnel aux mêmes entrées et engagements; évaluer statistiquement. |
| Génération déclenchée directement par observation UI | Faible coût initial | Le joueur change le monde en regardant, sélection adaptative exploitable | Éliminée comme lecture passive; acte diégétique distinct possible. |

**Candidat:** Trois niveaux: R0 rejouabilité byte-exact à protocole fixé; R1 mêmes engagements, UID ancrés, obligations et bilans exacts pour tout changement de représentation; R2 identité forte de réalisation/futur si la projection commute avec la transition et les actions, sinon R2-faible = équivalence statistique ET interventionnelle pré-enregistrée entre politiques de résolution, jamais licence de réécrire R1. Une lecture passive ne modifie ni état ni tirages ni planificateur ni future réalisation sous même politique; peut retourner inconnu, vue d'un fait engagé ou aperçu hypothétique non autoritatif. Un acte matériel d'observation consomme ressources, transmet info et peut légitimement changer le futur. Promotion déclenchée par nécessité causale/contrat de monde, pas caméra. Voir epistemic_contract.md pour formalisation et sélection adaptative.

**Réfutation:** Cohorte de 2, un malade: inspecter A tire sa maladie; inspecter B d'abord change le futur de A à mêmes actions. Une population conserve sa moyenne mais perd corrélation soins/maladie, donc intervention devient biaisée. Un prêt engagé est perdu en démotion.

**Dépendances et conséquences:** P04 compare projection/relèvement/fermeture sous interventions; P03 fixe RNG/temps; P07 sépare lectures et actes; P08 mesure coût. G1 ne certifie pas R2. Invariants: I07,I08,I10,I11,I13,I14,I23,I28.

### P01-A14 — Axiome d'incidence: deux facteurs, graphe causal, témoins

Exigences: E1,E5,E8,E9,E10,E12. Questions: Q2,Q4,Q8,Q13,Q15. Parents: 35h §12.3,§12.6,§12.9; étude confrontation Q13; P00 C08,C09. Phase: RATIFIER_INTERFACE. Statut R/A.

**Critères préalables:** Émetteurs sans parents sémantiques; doublons/alias; interventions indépendantes effectives; faux positifs de causalité; chemins de médiation; événements d'échéance acceptés; couverture et coût. **Porte:** 0 événement endogène sans mécanisme et causalité traçable; 0 preuve de modification fondée uniquement sur nom, horloge technique, compteur ou sortie d'instrument. Arity≥2 comme politique optionnelle à ratifier; 0 variable revendiquée jouable sans témoin ou statut explicitement non validé.

| Alternative | Intérêt | Coût / échec | Disposition |
| --- | --- | --- | --- |
| Axiome strict: deux facteurs sémantiques non redondants pour tout événement endogène | Contraint les événements scriptés et factices | Non nécessaire pour échéance déjà engagée ou transformation monofactorielle; deux facteurs fictifs suffisent si simple compte de chemins | Candidat exigeant si exceptions causales définies; éliminer la version purement syntaxique. |
| Graphe causal typé et provenance avec parents/temps | Suffit à auditer le chemin et détecter orphelins | Un parent déclaré ou une racine distincte ne prouve pas l'effet; peut couvrir un script déguisé | Nécessaire mais insuffisant pour prouver incidence. |
| Témoins interventionnels sur mécanismes et variables jouables | Distingue effet et parent décoratif, quantifie alternatives | Coût de campagnes, contexte atteignable, confusion médiation et effet total | Complément nécessaire pour revendications; pas preuve universelle. |
| Contrat hybride: DAG + témoin effectif, règle d'arité explicite par famille | Traite échéances, imports, mécanismes et interventions | Coût de spécification et couverture; demande arbitrage de portée | Candidate. |

**Candidat:** Obligatoire candidat: tout événement endogène cite émetteur/version, parents pertinents et temps, cause effective évaluée quand revendiquée; à t0 l'import est frontière documentée, toute transition endogène à t0 est ordinaire. Une échéance déjà engagée à t0/t>0 se rattache à l'événement de planification et au délai, pas à deux nouveaux tirages. Une copie comptable/invalidation conserve la cause du commit, ne crée pas de faux facteurs. Pour mécanisme ordinaire, comparer profil A strict à deux facteurs réellement modulables non redondants, profil B dépendance effective au moins une + justification des cas monofactoriels, profil C hybride par famille. Pour variable jouable: au moins une alternative incarnée admissible dans contexte atteignable, même graine/entrées hors intervention, trajectoire divergente sur la variable puis un observable sémantique; médiation requiert blocage/contrôle de la variable pour attribuer effet via elle, et non simple co-variation. Marquer NON_TESTÉ si absence de témoin; une action refusée ou redondante peut ne rien changer. Un paramètre immutable peut moduler causalité sans être modifiable. Préserver compte des témoins, pas un score global.

**Réfutation:** F(x,y)=x, y déclaré mais sans effet; F(x,x_alias) compte deux chemins; timer déjà engagé rejeté pour manque de deux parents; intervention modifie variable et observable via un chemin parallèle, pas via la variable.

**Dépendances et conséquences:** P02 typage émetteurs/ports/causes et cycles; P05 instrument par sortie; P06 test endogénéité; P07 témoins incarnés et médiation. Ne pas ratifier deux facteurs sans arbitrage explicite. Invariants: I20,I24,I26,I27,I29.

## Arbitrages à ratifier et à mesurer (ne pas les confondre)

À ratifier avant de considérer G1 adopté: A01–A14 comme contrats d'interface (identité/continuité, propriété logique, typage, vérité/latent, provenance, bilans exacts, ordre causal, proposition/commit, adressage, séparation des catégories, action/auteur, versions, neutralité et causalité), et A20 sur la portée de l'incidence. L'adoption d'une interface ne valide pas ses coefficients, format ou moteur. Recommandation R: adopter le socle minimal commun aux profils, garder fortes/faibles et cas limites comme variantes déclarées. D01 est déjà principe validé, D02 historique limité; ne pas inscrire de nouvelles décisions D.

À mesurer puis ratifier: A15 profil numérique/encodage, A16 résolution et équivalence statistique/interventionnelle, A17 contention/ordonnanceurs/temps par famille, A18 prises abstraites et instruments, A19 émission UID, migrations/compaction. Les tolérances dynamiques et budgets matériels ne sont pas fournis; P03/P04/P07/P08 doivent les pré-enregistrer ou publier courbes de sensibilité. A20: une stricte arité sémantique peut être choisie comme discipline de design mais non comme vérité logique; comparer les profils sur des mécanismes représentatifs avant généralisation.

Dépendances: A01 + A02 + A03 + A04 + A05 → A06/A08/A09; A07 + A08 + A09 → ports de temps/transition; A06 + A03 + A04 + A09 → A13; A10/A11 utilisent A05/A08 et contraignent A13; A14 dépend de A08 et A07, alimente témoins P05/P07; A12 traverse tous. P02 peut avancer sur le sous-périmètre invariant (qualifier sources et liaisons, classer candidats, distinguer autorités historiques et propositions); ne pas figer les arbitrages ouverts ni déclarer G1 PASS. P03–P08 comparent des profils sous contrats explicitement provisoires. Ne pas réduire à un village ou à une boucle de gameplay.

## Cas transversaux et interfaces à préserver pour P02

- Succession: office != titulaire != mandat != prétendants != moyens. Vacance/provisoire, notification, contestation, transfert, abandon; un décès n'efface pas un office ni les contrats. Une collectivité peut se dissoudre et laisser dommages, archives et dettes.
- Publication d'indice: somme calculée -> publication datée -> réception -> croyance -> procédure -> décision -> allocation -> effets ascendants/descendants. Le même index ne doit pas être écrit deux fois. Une politique peut viser une cohorte sans matérialiser tous ses membres.
- Droit/propriété: revendication, titre, droit, capacité d'exécution, occupation et reconnaissance distincts; normes versionnées, juridiction, contestation. Tour de parole = règle de contention institutionnelle, pas ordre machine.
- Savoir et technologie: savoir, compétence, projet, résultat validé, capacité, infrastructure et adoption distincts; pas de date garantie. Programme privé ou secret soumis aux mêmes lois mais audience différente. Copie du savoir et oubli ont leurs propres coûts.
- Douleur/plaisir et attachement: deux composantes représentables vs axe signé comme vue, choix ouvert; pas indépendance statistique postulée. Deuil = perte, réception et dynamique des dispositions. Réserve/redondance: capacité, maintenance, dépendances communes et mobilisation.
- Unités, cadastres, normes et traduction: dimension, conversion, précision, date, revendications concurrentes, coûts et perte de sens. Ne pas fusionner IX de variantes ni M par numéro; 35a/IX-13 et 35g/IX-13 sont des identifiants de sources différents.
- Pour chaque mécanisme P02: porteur, entrées/ports, unité, horizon, déclencheur, autorité, parents initiaux, cycles temporels vs algébriques, couches lues/affectées, sorties/événements, préconditions et invalidations; un port fictif est explicitement marqué. Dépendances d'une couche et entre couches dès conception. Aucun rejet silencieux.

## Confrontation finale à la baseline P00 (C, pas préférence architecturale)

P00 29e4256… sur moteur main 9307df90… : 693 schémas historiques, 197 déclarations, 5153 participations, 2886 références de passage dont candidats syntaxiques; 158 fiches arbitrées 60/93/3/2; 63 contrats compilables sur ports dont 38 sans fixture propre; 153 liaisons de jeu + 3 immuables + 2 audit. Ne pas compter les 158 deux fois ni fusionner 2886 en nouveaux items. P00 135 tests, 80 fixtures, 20/20 contrôles sociaux, 30 comparaisons individuelles en campagne fractionnée (processus original timeout 124), 106 variables simulées témoins, 101 à action de personne, 1 instrument, 47 liaisons sans témoin. Ces chiffres sont reçus P00, non réexécution P01; la preuve brute jointe a été contrôlée CRC et 355 SHA-256. 26 modèles/16 ajustements et tests ne prouvent pas causalité empirique; six couches, agrégation, migration, port Nim, CI distante restent non certifiés.

| Confrontation C | Ce qui survit | Ce qui manque / delta candidat |
| --- | --- | --- |
| game_core.py L32–48, L236–237: JSON trié sans floats, SHA-256(graine,adresse) | Exemple de D1 exact et support adressé | Aucun choix CBOR/PRF déduit; tous les appels n'ont pas été audités, adressage d'occurrence et D2/D3 restent à tester |
| game_core.py L242–258: _emit exige deux chemins distincts | Provenance minimale | La contre-épreuve P01 injecte deux chemins alias du même facteur: acceptée. Compter chemins n'établit pas arité effective. Ne pas conclure que les événements réels ont de faux parents. |
| game_core.py L268–285: inputs globaux exemptés de l'acteur | Port scénario/test utilisable | Une livraison sans acteur est acceptée par validate_input (P01). La distinguer des commandes incarnées; pas de preuve que l'UI accorde ce pouvoir. |
| game_core.py L94–150 et L1267+: pas horaire, état, livre, pending, compteurs, scénario | Référence locale de reproduction | Pas d'arbitrage général d'autorité, succession/fusion, temps à l'espèce ou profil multi-moteur. |
| social_life.py L1017–1050: step propre, tri par ID, phases sociales | Délais, rencontres et flux en prototype | Vérifier indépendance de la prise, contentions et cohérence des phases; le tri technique n'est pas preuve d'arbitrage diégétique. |
| social_life.py L1072–1098: vue auteur vs personnage, filtrage parents et audience | Non-omniscience locale | Contrat général de réception, publication, latent et vérification de fuite; pas d'audit exhaustif. |
| game_links.py L1090–1109: projection pure, manque de champ refusé | Projection sans écriture (sonde P01: snapshot égal) | Ne prouve pas invariant de résolution, neutralité multi-jeu, ni induction causale sur 153 liaisons. |
| P00 C05,C06,C08,C09,C13 | Registres et traces réutilisables, compile/fit/game séparés | Médiation, témoins, portabilité, validation scientifique orthogonaux; conserver choix historiques et delta candidat. |
| P00 M02,M03,M07–M14 | Sous-périmètre prouvé | CI failure/logs 404 historique; six recettes non réexécutées, corpus variantes non fusionné, adaptateur 6 couches absent; pas de certification G1 globale. |

## Couverture E1–E12 / suites

| E | Contrats P01 | Preuve future, non certifiée P01 |
| --- | --- | --- |
| E1 | A02,A03,A06,A07,A08,A10,A13 | Monde six couches, interdépendances, tests P09 |
| E2 | A10,A11,A13 | Même livre / jeux simultanés, P07/P09 |
| E3 | A01,A03,A05,A11 | Mandats et identité abstraite, P07 |
| E4 | A01,A07,A09,A12,A13,A15 | Rejeu D1/D2/D3, P03/P08 |
| E5 | A05,A06,A08,A10,A14 | Évolution 100–200 ans, P06/P09 |
| E6 | A01–A04,A06,A13,A16 | Projection/relèvement, P04 |
| E7 | A04,A05,A11,A13 | Latents, croyances et délais, P04/P07 |
| E8 | A03,A06,A08,A13 | Bilans frontières par famille, P04/P09 |
| E9 | A07,A11,A14,A18 | Témoins admissibles, temps actif et tests humains, P07 |
| E10 | Tous | Adaptateurs et audit de couverture, P02/P09/P10 |
| E11 | A01,A08,A09,A12,A19 | Migration/extension, P08/P09 |
| E12 | A08,A10,A14 | Lore possible non garanti, trajectoires alternatives, P06/P09 |

## Porte G1

- PASS documentaire dans le périmètre lu: 14 familles de contrats confrontées, au moins trois alternatives chacune, métriques et cas réfutants, parent P00 figé.
- PASS des oracles de fixtures seulement si le reçu d'exécution le confirme; les schémas sont structurels, les prédicats sont inter-enregistrements/transitionnels. Aucun oracle n'est preuve de conformité globale.
- PARTIAL sémantique: règles compatibles en tant que socle candidat, variantes ouvertes (A15–A20), aucun nouveau D. P02 qualification/portée indépendante possible; décisions dépendantes restent bloquées ou branchées.
- BLOCKED certification moteur six couches, dynamique inter-résolution, équivalence interventionnelle statistique, représentativité et intérêt humain, portage Nim, portabilité, migration complète. Ne pas remplacer ces preuves par P00 ou par fixtures.
- G1 global = PARTIAL jusqu'à ratification explicite. Aucun main, historique, registre ou données sources modifiés. Les ajouts sont confinés au répertoire audit/P01 de la branche isolée issue de P00.
