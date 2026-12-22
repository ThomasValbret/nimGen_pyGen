# Lost Humanity — INT-01 · Sélection produit v1

**READY_FOR_INTEGRATION.** Créer `product/lost-humanity` depuis `main` à `9307df90f0258ccb39aae0e8c9f38f76b7b0dd29` après autorisation de l’intégration. La cible était absente de l’instantané distant du 22 décembre 2026 à 20:54 UTC. Recontrôler cette absence avant de créer la référence. Vérifier tout nouveau contenu de la cible si elle apparaît.

L’ordre retenu applique **13 commits ville et 16 extractions** sur le noyau historique. L’essai détaché atteint l’arbre `e7599aa9e9979be8b39e1aafbfc3568b2b56a6d7` et passe **248 tests**. Le dossier donne les SHA complets, les chemins littéraux, les prérequis, les commandes et les arrêts par lot. [Plan exécutable](integration_plan.json) · [Inventaire](sources.csv) · [Vérifications](verification.md)

## Périmètre jouable visé

La première partie proposée se joue localement dans un foyer. Le joueur consulte une vue située, agit sous les droits du personnage, réserve une activité consentie, avance ou interrompt, puis reprend en conservant ses engagements et leurs conséquences. **RAC-01** raccorde l’interface P07 à l’`EmbodiedWorld` déjà opérationnel en test. Sa recette doit passer avant d’annoncer cette partie comme jouable. L’historique P07 garde sa route de reprise et ses propres sauvegardes.

La ville est un mode expérimental explicite et un second point d’entrée pour éprouver génération, trajets, économie et liens sociaux. Son passage dans la partie du foyer attend le raccord d’instance. Les services institutionnels demeurent appelables dans leur profil éprouvé. Le format conseillé au départ est le checkout ou l’archive source versionnée avec ses ressources. L’installation wheel autonome a sa propre recette. Le genre reste ouvert.

| Couche ou capacité | Exécution effectivement observée | Place dans la première livraison |
| --- | --- | --- |
| Individu et social | `GameWorld` et `SocialWorld`, traces, validation, bilans et lecteur de chroniques | Base et commandes conservées. 158 fiches et UID préservés |
| Foyer ou équipage, agenda, actions et vues | `SharedAgenda` et `EmbodiedWorld` exécutent réservation et acte sur le même `D.social`. L’hôte de référence a une vue située et un seul journal | Profil moteur retenu. Exposition locale via RAC-01 |
| Village ou îlot, puis ville | Village historique et `TownWorld` fonctionnent chacun avec leurs scénarios. Ville à 166, trajets et économie exécutés pendant 48 h | Ville en opt-in expérimental, neutralité et empreintes à corriger avant promotion. Composition urbaine du foyer ultérieure |
| Économie et services | La ville tient ses propres comptes et avoirs. `WorldCircuits` et `WorldServices` démontrent fret, règlement, pratique, logements et continuité de services dans leurs profils | Modules réutilisables présents. Les commandes du foyer n’écrivent pas dans ces propriétaires sans un raccord explicite |
| Polity ou colonie, espèce et histoire longue | `InstitutionalServices` vérifie la succession d’un porteur et le maintien d’un service. `civilization.py` compose une référence annuelle à entrées fournies | Le premier reste optionnel. Le second reste épinglé à la source. Raccord horaire-annuel et continuité à grande échelle à développer |
| Sauvegarde et interface | P07 navigable avec SQLite, reprise historique rejouée. P08 et les profils ENGINE ont leurs propres contrats d’ancrage, d’audience et de copie WAL | Store réutilisé. P07 legacy jouable, interface du foyer partagé à raccorder, profils non interchangeables |

## Choix de source et ordre

| Lots | Sélection | Motif |
| --- | --- | --- |
| L0 | `ALREADY_INCLUDED` main | Garde la livraison sociale, ses régimes de version et l’intégralité du catalogue historique et des archives |
| L1–L2 | `CHERRY_PICK` ville, y compris les quatre correctifs finaux | Les derniers commits rétablissent le noyau de décision multicours, l’audience située, la phase de fin d’heure et l’entrée individuelle. Le workflow filtré à la branche et le reçu statique restent en référence |
| L3 | `EXTRACT` ENGINE-00/01/02 | Prendre frontière, Store, corps des ports, circuits, tests et cinq modules issus de P05-J. Les manifests de preuve restent à leur révision |
| L4 | `EXTRACT` EXP-09A puis ENGINE-03 initial et partagé | Amener la modification de calendrier et les actes avant le delta partagé. Le reçu `ACCEPTED_SHARED_REFERENCE_PROFILE` couvre le raccord déjà fait. L’ancien reçu partiel conserve son contexte |
| L5 | `EXTRACT` EXP-01 et IMP-01 | Retenir le refus neutre des candidatures disputées et la reprise testable des circuits. Le banc IMP-01 sous `audit/` est importé par les tests. La cadence et l’encodage par défaut sont conservés |
| L6 | `EXTRACT` META-01/02, EXP-03/04, IMP-02 et ENGINE-04 | Récupérer le préfixe civil et les services sans écraser ENGINE-03. Les deux JSON de contrat et de préfixe requis par les tests sont inclus |
| L7 | `EXTRACT` P07 consolidation et reprise Codex | Trois fichiers ferment le runtime de consolidation et sept celui de reprise. P08 v2 est déjà repris à l’identique dans `worldfit/_p08_store.py`. Le nom de module attendu par P07 peut être préparé dans le dossier d’essai |

**Aucune fusion de tête entière n’est retenue.** Les 106 têtes ont 106 arbres complets distincts. Sur `worldfit/`, `tests/`, `data/` et `pyproject.toml`, 85 têtes partagent les mêmes objets que main. ENGINE-01 et EXP-05 partagent un autre ensemble d’objets et ont des contributions différentes sous `audit/`. Les nombres ENGINE ne décrivent donc pas l’inclusion. ENGINE-03 et ENGINE-05 divergent depuis EXP-09A, avec 5 et 22 commits propres. ENGINE-04 contient déjà IMP-02, EXP-03/04 et META-01/02. Prendre leurs deltas une seule fois préserve les changements et laisse les attestations à leurs SHA.

P07 consolidation et reprise divergent depuis le lanceur. La reprise utilise le code de consolidation et le Store P08 v2, alors que la vérification P08 suit sa propre branche. P05-J est représenté en runtime par cinq blobs identiques, et P06 intervient comme source épinglée de bancs ou de preuves. P07 ne charge aucune trajectoire P06 à l’exécution. Le code concerné sous `audit/` fait partie de la fermeture des dépendances de test ou de compatibilité décrite par le plan. Les exports G2 et G5 gardent leurs UID et chemins historiques.

## Risques et conditions d’arrêt

- **Identités et droits.** Garder les UID d’instances, personnes, sites, activités et occurrences, les porteurs de droits G et la visibilité liée au destinataire. Une succession garde l’identité de l’institution et doit citer la preuve et l’événement qui permettent de rétablir son service.
- **Temps et activité.** Le pas social est horaire. La frontière utilise des entiers en microsecondes et un ordre intra-pas. Déclarer origine, conversion et horizon. Éviter deux avances pour un acte, deux agendas durables ou une admission incompatible avec le travail, le trajet ou un soin déjà engagé. Conserver le refus d’une vacance disputée jusqu’à décision métier explicite.
- **Comptes et ressources.** Les comptes de ville, du foyer et de F/H ont leurs bilans, unités et propriétaires. Aucun transfert, stock consommé ou paiement ne peut être reconnu sur la seule foi d’un autre propriétaire. Tester débit, crédit, disponibilité après trajet et idempotence.
- **Reprise et hasard.** Geler profil, ressources, graine et ordre des commandes. Préserver les tirages adressés et le journal. Rejouer le même historique avec ancre, tête attendue et audience. La ville sérialise actuellement une liste issue d’un ensemble Python non trié. Deux processus peuvent donc produire des snapshots d’ordre différent malgré des traces et bilans égaux. Le tri à l’initialisation et la neutralité du refus en ville sont les corrections de RAC-02.
- **Distribution.** La wheel construite sur main manque les JSON attendus en installation autonome. La version depuis les sources a accès à `data/`. Inclure et tester les ressources du profil choisi avant de promettre une installation wheel.
- **Critère de sortie.** Faire passer les tests du lot avant le suivant. Stopper sur toute divergence d’arbre inattendue, de UID, d’autorité, d’état après refus, d’audience, de bilan ou de sauvegarde. Comparer les témoins historiques à leur SHA de génération et l’exécutable livré à son contrat de profil.

## Exclusions

- **Reportés** dans la première partie, ENGINE-05 pour la continuité d’instance à travers le temps annuel, EXP-02 pour la demande clinique propriétaire et le raccord ville/foyer pour ses règles de temps et de lieu. Le profil de services est bien présent dans le candidat. Une commande du foyer qui le modifie reste un développement à autoriser et vérifier.
- **En référence**, EXP-05/06/07/08, SEL-01, le reste de P05-J, P06, les preuves P08 et les registres P09–P11. Les campagnes EXP-05 et ENGINE-05 se rejouent à leurs commits avec leurs entrées. Le garde-fou emploi EXP-01 entre, comme les apports EXP-03/04 et EXP-09A. Les autorisations en jeu, la qualification humaine, D3 et R2 gardent le périmètre des décisions et des preuves correspondantes.
- **Décisions prises pour le plan**. Le premier profil est le foyer partagé sur stockage local, avec ville séparée. Le standard de livraison initial est l’arbre source complet. Les coefficients de fixture sont limités à leurs profils de référence. Ces choix permettent d’entamer la sélection testée. Les critères RAC-01 à RAC-03 gouvernent l’exposition, la promotion de la ville et la distribution.

Cadrage et état historique recoupés avec les deux pages Notion, les handoffs et le code des têtes Git épinglées. [Audit](https://app.notion.com/p/43e70f92670b813d8817e087630c7786) · [Programme historique](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3)
