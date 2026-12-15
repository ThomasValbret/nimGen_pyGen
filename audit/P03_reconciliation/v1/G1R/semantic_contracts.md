# G1R — delta normatif v1

2026-12-15. Les comparaisons et alternatives P01 restent intégralement consultables au commit 0588e041a21edd2d6e39085c030ea6800ec1dd18. La délégation logique du §1 et §6 bis autorise ces ratifications de portée limitée. Ne pas modifier le moteur ou les registres historiques par simple changement de statut.

## P01-A01 — Identités, création, fusion, scission et extinction

UID séparés, immuables, filiation, tombstones, création/extinction et transfert explicite des engagements; pas de clé naturelle ou empreinte de l'état courant.

E4 et D01; renommage et homonymie réfutent clés naturelles. Maintenir UID existants.

Ouvert : émission UID, continuation de fusion.

## P01-A02 — Ontologie: objet, relation, processus, agrégat, vue

Objet/relation/processus/agrégat/vue typés selon rôle; une vue ne détient pas une seconde valeur canonique; couche et résolution distinctes.

E3/E6/E8 excluent doublon de stock et emboîtement universel; institution porteuse d'engagement autonome possible.

Ouvert : stockage et matérialisation par famille.

## P01-A03 — Propriétaire unique d'état, appartenances multiples et temporalité

Une autorité logique de commit et une représentation comptée par clé et intervalle; propositions et appartenances multiples sous cardinalité déclarée; transfert atomique.

E6/E8 et D02; deux écritures non résolues doublent les comptes; plusieurs consentements n'impliquent pas plusieurs états.

Ouvert : autorités d'instance/cardinalités métier.

## P01-A04 — Faits engagés, croyances, prévisions, latents

Fait engagé daté, assertion/croyance, prévision et latent distincts; corrections datées ou branches, contraintes persistantes et accès/canal/réception versionnés.

E7 stipule quatre catégories; les confondre rend les faits révisables par affichage.

Ouvert : incertitude et matérialisation.

## P01-A05 — Autorité, provenance et vérité institutionnelle

Séparer vérité, émetteur/provenance, propriétaire de commit, droits/mandat/capacité et audience; valeur absente reste absente.

E7/E10; sonde P01 port global auteur ne confère pas droits à l'incarné.

Ouvert : émetteurs, accès et droits par mécanisme.

## P01-A06 — Conservation différenciée, unités et arrondis

Bilans typés exacts dans les unités déclarées, contreparties/transit/résidus explicites; population, dette, droits, savoir, attachement et énergie ont contrats distincts; aucun epsilon global pour bilan exact.

E8; b2.3 frontière gelée dérive malgré solveurs locaux exacts; copier savoir ne le soustrait pas.

Ouvert : quanta, conversion, domaines et modèles physiques.

## P01-A07 — Ordre causal partiel et contentions simultanées

Ordre causal partiel; parent avant enfant, dates locales dérivées, conflits résolus par politique sémantique ou conjointement avant commit. SCC algébriques distinctes des rétroactions retardées.

E4/E9; lots v2 retardent gardes, B03 ordre naïf change gagnant, b2.3 racines multiples.

Ouvert : priorités métier, égalités, politiques calendrier/solveur.

## P01-A08 — Contrat des mécanismes et engagement atomique

Mécanisme versionné; lectures/droits vérifiés, propositions puis commit atomique ou rejet sans mutation; échec d'une action admissible peut consommer via événement engagé. Notifications après commit.

E1/E6/E10; b2.2 tests négatifs droits/parents/versions/échéances et b2.3 refus tardif.

Ouvert : adaptateurs, code interne, ports d'instance.

## P01-A09 — Adressage RNG sémantique et déterminisme

Adresse RNG logique typée, stable, occurrence et rôles, domaines/versions séparés; bits et distribution distincts. D1/D2/D3 séparés; pas de flux global consommé selon le parcours.

E4; permutations v2, KAT Python/C; noms et concaténation ambiguë réfutés; changement PRNG change trajectoire.

Ouvert : algorithme natif, distributions complexes, D3.

## P01-A10 — Lois du monde, politiques d'agents, paramètres ludiques, état initial

Invariant, loi versionnée (même fictionnelle), politique agent, état initial, paramètre ludique non causal et audit distincts. Lore possible non garanti, aucune date scriptée comme cause suffisante.

E1/E2/E5/E10/E12 excluent une loi par mode et découverte forcée.

Ouvert : coefficients, règles fictives, politiques, scénarios.

## P01-A11 — Action incarnée, délégation et intervention d'auteur

Incarnation par défaut; action avec acteur, mandat, primitive, cible, capacité, information accessible, date et délai; délégation révocable limitée; auteur/fixture séparés; observation active causale.

E3/E7/E9; port global auteur P01 ne prouve pas pouvoir joueur.

Ouvert : prises abstraites, instruments, latences.

## P01-A12 — Compatibilité des versions et extension

Manifeste versionne données, loi, protocole, résolution, ordre, numérique, RNG et sérialisation; correction, migration et changement de loi distingués. Extension indépendante préserve hors cône déclaré. Historique/branches conservés.

E4/E11; KAT ne prouve pas distributions; changement profil modifie bits.

Ouvert : format, maintien versions, compaction et coûts.

## P01-A13 — Neutralité, résolution et génération à la demande (Q15)

Lecture passive sans effet sur futur à livre/politique fixés; R0 replay, R1 exact, R2 fort si commutation, faible seulement sous seuils joints ET interventionnels préenregistrés. Autorité/résidu transférés atomiquement.

E1/E4/E6/E7 et contre-exemple analytique P04 marges égales effets 100/50/0; témoin observation rapporté.

Ouvert : suffisance R2, seuils/hystérésis, lift et coûts.

## P01-A14 — Axiome d'incidence: deux facteurs, graphe causal, témoins

Événement endogène: émetteur/version, parents pertinents, date et cause traçable; import t0 frontière sourcée; échéance liée à engagement. Alias/références sans effet non comptés. Revendication jouable exige témoin incarné apparié; médiation exige contrôle.

E5/E9/E10/E12; P01 I24/I26/I29 et sonde alias, échéance ne demande pas deux tirages.

Ouvert : témoins effectifs et couverture; arité A20.

## P01-A15 — Profil numérique et encodage

Exactitude selon dimension/quantum pour bilans; conversions, arrondi, résidu, overflow et ordre déclarés. Approximation continue séparée avec budget justifié.

E8/E10; fixe biaisé, Euler rationnel sensible subdivision, binary64 non-associatif; pas de format universel.

Ouvert : format de production, précision/arrondi, accumulations, budget.

## P01-A16 — Critères de promotion/démotion et équivalence faible

Promotion/démotion seulement sous politique déclarée et R1 exact; R2 mesuré par famille, jamais induite par consultation passive. Marges seules insuffisantes en général.

E6 I07/I28; contre-exemple analytique P04 et routage G2.

Ouvert : représentations, seuils, hystérésis, coûts.

## P01-A17 — Règles de contention et horloges

Temps causal entier canonique avec origine/quantum versionnés; microstep et phase distincts, conflits explicites; horizon borné par garde/échéance/validité. Aucun moteur ni priorité unique.

E4; v2 int64 µs tient sur horizon; B01/B06 et b2.3 seuils/clôture. Ordre mémoire éliminé.

Ouvert : priorités, calendrier, granularité et moteurs.

## P01-A18 — Prises abstraites et instruments de jeu

Prise abstraite exige identité, mandat, porteur de conséquences, portée et accès. Décisions significatives via alternatives incarnées admissibles, temps actif distinct.

E3/E9; nécessaire, pas validation humaine ni préférence ludique.

Ouvert : prise abstraite, métriques, seuils et tests humains.

## P01-A19 — Émission des UID et migration/compaction

Émission UID sans réutilisation/alias; branche/migration explicite et journal/références lisibles. Compaction préserve engagements et rejeu requis.

E4/E11 et D01; alternatives stables non départagées.

Ouvert : allocateur distribué, coût, rétention, migration concrète.

## P01-A20 — Portée de l'axiome à deux facteurs

Minimum causal dur: cause effective traçable pour mécanisme ordinaire, héritage explicite pour échéance/copie/initialisation; deux facteurs seulement si distincts/effectifs et requis par famille. Monofactoriel justifié admissible. Aucune arité universelle artificielle.

I24/I29 et sonde alias; F(x)=x et échéance engagée réfutent strict deux nouveaux facteurs. L'hybride permet seuil strict local.

Ouvert : arité et témoins par mécanisme, validation effective.

## P01-D01 — Clés immuables

Principe UID immuable et renommage cosmétique sans changement de gagnant validé le 13/12; pas décision d'application moteur

Acquis historique P01 conservé sans extension.

Ouvert : aucune extension du périmètre historique.

## P01-D02 — Autorités du registre individuel

60 canoniques, 93 vues, 3 paramètres, 2 instruments pour les 158 fiches arbitrées; aucune extrapolation aux autres couches

Acquis historique P01 conservé sans extension.

Ouvert : aucune extension du périmètre historique.

Critères, alternatives, contre-exemples et preuves dans ../decision_register.jsonl. G1R n'est pas validation du moteur, des modèles ou de la jouabilité humaine.
