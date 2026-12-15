# P04 — Conclusions de la recherche approfondie (15 décembre 2026)

Statut global : PARTIAL. Recommandations R et arbitrages A, aucune décision D nouvelle. Ce document est une synthèse de transfert du rapport de recherche approfondie, pas le fichier original de campagne ni une réexécution. Le rapport est visible dans la conversation de recherche P04 (session 6b20a916-fa18-83ed-8e38-7bcf72012782). L'archive P04_proofs.zip annoncée n'est pas accessible dans l'environnement de transfert; les valeurs ci-dessous sont rapportées par ce rapport, pas vérifiées sur les traces brutes.

## Entrées figées

- Mandat P04 et socle commun : https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3
- G1 PARTIAL : 0588e041a21edd2d6e39085c030ea6800ec1dd18
- G2 v2 PARTIAL : 94fd654febe73f0c54c094fbd17e37aec80f8662 (3632 candidats, 234 mécanismes, 12587 arêtes, 158 fiches protégées; 3183 lacunes)
- P03 v2 PARTIAL : e0bfb5a1f76846752f42ff6610413cce8c8ea802; audit/P03/v2/interfaces/P04_time_rng_interface.json et numeric_rng_protocol.json. L'interface a été lue lors de la passe préparatoire; le rapport approfondi n'a pas rejoué les vecteurs exacts.
- P04 ne remplace ni les registres historiques ni les contrats candidats G1/G2/P03.

## Conclusions candidates

| ID | Statut | Proposition et raison | Réfutation / condition |
|---|---|---|---|
| P04-R01 | R | Résolution hybride par mécanisme, indépendante de la couche ontologique et de l'horloge. Microsimulation comme référence sur circuits réduits. | Comparer coût, observables et interventions avec la même loi; rejeter tout invariant dur violé. |
| P04-R02 | R | Cohortes conjointes ou stratifiées si les statistiques retenues suffisent pour la dynamique et les interventions. Les seules marges ne sont pas un résumé universel. | Tester lumpability/erreurs transitoires, dépendances de chemin, queues et observables non calibrées. |
| P04-R03 | R | Ancrages d'identités et engagements; registre résiduel disjoint; projection/lift/transfer atomique avec bilans par dimension. | Vérifier bijection des UID référencés, conservation, droits, obligations, échéances et autorité à chaque transfert. |
| P04-R04 | R | Préassignation implicite par identité et contraintes OU génération progressive conditionnelle cohérente; lectures sans mutation canonique. | Tester les permutations de requêtes, points de vue, reprises et raffinement avant/après action. Une loi conditionnelle correcte en distribution ne prouve pas une réalisation identique par UID. |
| P04-R05 | R | Initialisation mixte : agrégats officiels datés, structures conjointes autorisées, optimisation/échantillonnage sous contraintes et validation séparée. | Comparer bottom-up, top-down, IPF+integerisation, IPU/HIPF, entropie et solveur entier sur mêmes données, marges tenues à l'écart et impossibilités documentées. |
| P04-R06 | R | Registres non conservatifs distincts (savoir copiable, croyances, droits) des stocks additifs; conserver les réseaux nécessaires. | Tests par famille, jamais inférer une relation individuelle ou un droit à partir d'une simple moyenne. |
| P04-A01 | A | Politique d'hystérésis, seuils R2, budgets d'erreur, profils temporels et coûts restent ouverts. | Courbes de sensibilité préenregistrées et arbitrage explicite avant adoption. |

## Mesures rapportées par la session approfondie

- 15/15 invariants exacts sur harnais synthétique (pas une preuve moteur).
- 0/1000 UID modifiés par inversion de lectures pour préassignation implicite; 722/1000 pour génération progressive avec RNG global séquentiel. Le deuxième témoin réfute ce flux RNG, pas toutes les générations progressives.
- SIR jouet, dix graines par taille : écart moyen de taux d'attaque 0,01115 à N=1000 et 0,00239 à N=10000. Non calibré; seuil R2 non fixé; pas de généralisation au réseau social réel.
- Stress démographique 100 et 200 ans rapporté terminé avec effectifs entiers non négatifs; pas une trajectoire six couches validée.
- Contre-exemple analytique : trois tables jointes [500,0,0,500], [250,250,250,250], [0,500,500,0], risques [.02,.08,.10,.40], intervention divisant le dernier risque par deux : 100/50/0 événements évités en espérance. Une reconstruction indépendante a une distance de variation totale de 0,5 aux deux extrêmes et erreur d'effet de -50/+50. Aucun coefficient empirique.

## Contrats de frontière à conserver

P03 : tick physique int64 microsecondes, phase causale, adresse RNG versionnée par monde, seed, mécanisme/révision, rôles/UID, occurrence stable, motif, index et distribution. Pas de sel issu du zoom, de l'ordre de visite, du worker ou du nom. Conserver le seuil de hazard et le budget intégré, les échéances, versions, parents et résidus; transfert à barrière avec une seule autorité. D3 non certifié. Les lectures passives ne modifient pas la trace engagée à politique de résolution constante; les observations actives sont des actions explicites.

## Sources de la recherche (sélection, transmises par le rapport)

- Lumpability et réduction : [Buchholz, Exact and ordinary lumpability](https://www.cambridge.org/core/journals/journal-of-applied-probability/article/abs/exact-and-ordinary-lumpability-in-finite-markov-chains/2DC748F09D80BEEB03CCF18036E149D7), [Formal error bounds, DOI 10.1016/j.peva.2024.102464](https://doi.org/10.1016/j.peva.2024.102464).
- Fermetures de moments : https://pubmed.ncbi.nlm.nih.gov/25173001/ ; https://pubmed.ncbi.nlm.nih.gov/26567686/ ; validité dépendante du régime, possibles résultats non physiques.
- Multifidélité : https://doi.org/10.1137/16M1082469 ; utile pour estimation statistique, non preuve d'équivalence des autorités d'état.
- Couplage discret/continu : https://pmc.ncbi.nlm.nih.gov/articles/PMC4424691/ ; transposition au monde social à démontrer.
- Population synthétique : https://jasss.soc.surrey.ac.uk/18/2/21.html ; https://www.jasss.org/24/2/5.html ; https://pmc.ncbi.nlm.nih.gov/articles/PMC11957385/ ; integerisation et contraintes ménage/personne, impossibilité de déduire une unique population à partir des marges.
- Données candidates : https://population.un.org/wpp ; https://www.insee.fr/fr/statistiques/9006167 ; https://www.insee.fr/fr/statistiques/9006414 ; https://ec.europa.eu/eurostat/web/population-demography/population-housing-censuses/information-data ; https://www.who.int/data/data-collection-tools/who-mortality-database ; https://ilostat.ilo.org/data/bulk/ ; https://www.openstreetmap.org/copyright ; https://www.data.gouv.fr/datasets/legi-codes-lois-et-reglements-consolides ; https://ec.europa.eu/eurostat/en/web/energy/information-data. Licences et millésimes à vérifier au niveau fichier; pas de données réelles téléchargées dans la passe de transfert. Les sources ne valident pas des coefficients individuels.

## Reprise requise / portes

- Récupérer P04_proofs.zip original; contrôler SHA-256, préenregistrement, code, traces, environnement; ne pas reconstruire artificiellement les preuves manquantes.
- Raccorder les familles aux identités exactes G2 v2 (sans fusion par nom), puis M40 et autres mécanismes; conserver les 158 fiches et les ports ouverts.
- Exécuter P03 exact sur le prototype P04 et tester les boucles fin/grossier, cas négatifs, variation des taux, interventions et neutralité à l'observation.
- Tester initialisations concurrentes sous contraintes communes, moments et événements rares; qualification des données réelles et licences.
- P05 : fournir ports versionnés, contexte conjoint et erreurs de projection; P06 : préserver prérequis, savoir et capacités ancrés; P07 : distinguer lecture et action, conserver identités/engagements; P08 : mesurer coûts réels et transferts, pas seulement la taille de quatre cellules.
- Porte recherche : rapport livré; vérification bibliographique indépendante non effectuée dans cette passe de transfert. Porte tests synthétiques : résultats rapportés, preuve brute non accessible ici. Porte intégration G2/P03, R2 général et validation empirique : BLOCKED/PARTIAL. Ratification : OPEN.
