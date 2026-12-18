# P04x — reconstruction expérimentale et raccord G1R

**PARTIAL.** Le rapport original de recherche est conservé sans modification dans `sources/P04x_research_original_report.md`. Le ZIP original annoncé (SHA-256 `f19d2e61a53ef0e8231a3effba56d8026e06420b63da0ae9123b0a1be3519f71`) et son harnais n'ont pas été retrouvés dans les pièces accessibles. Il est donc impossible de les republier à l'identique. La présente archive est une nouvelle exécution, préenregistrée et distincte (X01r–X15r), non une reconstitution fictive des traces de l'exécution précédente. Les chiffres originaux demeurent rapportés, pas réexécutés à l'identique.

## Résultats effectivement produits

- 15 expériences nouvelles, 119/119 vérifications positives ou témoins négatifs détectés. Un premier échec de chemin d'entrée a été corrigé et le script initial conservé. Deux exécutions indépendantes du même script : 14/14 sections déterministes égales, mesure de coût exclue (D1 limité).
- 6 archives amont contrôlées CRC et SHA-256 ; 3632 identités candidates, 234 contrats, 12587 arêtes et 158 fiches protégées retrouvés et comptés. La correspondance des items est structurelle, sans fusion ni sélection finale. La famille historique est disponible pour 693 items, les 2939 autres ne sont pas artificiellement classés sous une famille source inexistante.
- X01r–X03r : partition réelle et disjointe de 512 UID avec 64 promotions, conservation de la projection, des références et des obligations, mutations de duplication/recyclage/perte détectées. Le résidu conserve l'association UID/cellule ; il ne s'agit pas d'une cohorte anonyme sans information.
- X06r : vecteur P03-R SHA256-framed reproduit à l'octet (octets, digest, mot, borne 6 et uniforme ouvert), 3 ordres de lecture donnent le même futur ; témoin RNG séquentiel divergent. X07r : action et promotion commutent pour une loi jouet ; rejets sans mutation. X08r : hazard rationnel, pause et reprise : passage à 20 s, contre 22 s après reset ; échéances intactes. La quantification volontaire altère 1000/1000 dates. Ces tests ne certifient pas les lois continues natives.
- X09r/X11r : scission et succession synthétiques avec dette persistante, copie non rivale de savoir. X10r : 500 nœuds de degré 4, anneau vs rewiring ; infections finales anneau [10, 1, 9, 22, 13], réarrangé [451, 1, 467, 468, 465]. Une extinction immédiate dans les deux réseaux est conservée, pas de sélection des graines. X12r : moyenne/variance égales, queues 0.0026998 contre 0,02.

## Initialisation sans oracle privilégié (X13r)

N=10000, entraînement indépendant de taille 400 ou 2000, cinq graines. Seules les marges cibles sont communiquées au fit mixte et descendant ; l'oracle complet est un diagnostic explicitement séparé. La méthode mixte conserve le rapport des chances estimé sur l'échantillon d'entraînement, résout la table 2×2 sous marges entières exactes. L'ascendant tire de l'échantillon ; le descendant suppose indépendance. TV moyenne sur dix cas par régime :

| Régime | Ascendant | Descendant | Mixte hors cible | Oracle diagnostic |
|---|---:|---:|---:|---:|
| independent | 0.02908 | 0.00488 | 0.01730 | 0.00000 |
| positive | 0.02702 | 0.30164 | 0.01240 | 0.00000 |
| negative | 0.02123 | 0.30032 | 0.00856 | 0.00000 |
| shifted | 0.59915 | 0.30164 | 0.59786 | 0.00000 |

La méthode mixte améliore les régimes corrélés lorsque l'échantillon est transportable ; en cas de déplacement de distribution, elle peut être plus mauvaise que le descendant indépendant. Aucune stratégie universelle n'est justifiée. Le zéro structurel infaisable est rejeté. Les données réelles ne sont pas ingérées ; inventaire distinct.

## Long horizon (X15r)

Chaîne de Markov 4 états, population 10 000, cinq graines, 100/200 ans. Les dynamiques microscopique et de comptes joints utilisent la même matrice de transition avec tirages indépendants. Les marges sont reprojetées en indépendance à chaque année. TV moyenne de chaque candidat contre micro :

| Horizon | Joint | Marginal |
|---|---:|---:|
| 100 | 0.00528 | 0.25920 |
| 200 | 0.00856 | 0.26166 |

Les écarts joint/micro incluent le bruit de Monte-Carlo, pas une erreur pure de représentation. Une chaîne multinomiale de comptes est une agrégation exacte en loi pour cette dynamique homogène par cellule, pas un certificat d'intervention individuelle générale. Aucun seuil R2 arbitraire.

## Comparaison des familles et portée

| Famille | Preuve / limitation |
|---|---|
| C1 micro | Référence synthétique, pas moteur complet |
| C2 marges | Contre-exemple X04r/X05r/X15r |
| C3 conjoint | Tables exactes et dynamique de comptes, pas identités anonymes |
| C4 moments | Contre-exemple de queues X12r |
| C5 dormant | Stockage compact mesuré ; évolution dormante générale ouverte |
| C6 latent préassigné | Recette de stockage seulement ; solveur de lift complet ouvert |
| C7 conditionnel progressif | Neutralité de l'adressage vérifiée ; générateur conditionnel général non implémenté |
| C8 par mécanisme | Suffisance à démontrer par port ; X04r/X10r/X12r donnent témoins |
| C9 hybride | Partition disjointe exécutée sur cellules homogènes ; synchronisation générale ouverte |
| C10 particules | Distribution discrète exacte par poids dans X12r, pas de garantie individuelle |

X14r mesure seulement la création de dix formes de stockage à partir d'une micro-population existante, pour 1000, 10000 et 100000 objets, trois répétitions (90 lignes). Ni coût de construction d'un monde réel, ni coût total de simulation, ni budget Nim. Les représentations C6/C7 sont des descriptions de stockage avec générateur à compléter, non des moteurs complets.

## G1R et interfaces

Les principes G1R (autorité exclusive, identité, faits, provenance, conservation différenciée, temporalité, RNG typé, observation passive et R1) sont consommés comme normes ratifiées en amont. Le profil de référence P03R.rng.sha256-framed.v1 est vérifié sur son vecteur gelé ; aucune migration de RNG historique BLAKE2b/P03 vers ce profil n'est imposée. L'ancien rapport est conservé, sans prétendre que ses bits sont identiques au nouveau profil. D1 et D2 limités aux cas exécutés ; D3, R2 général, autorités d'instance, adaptateurs de production, validation empirique et jouabilité restent ouverts.

La recherche bibliographique originale est jointe. Les références et résultats qu'elle contient sont des sources rapportées, non des lectures nouvelles. Aucun résultat de P04 antérieur ou de P05–P11 n'est utilisé comme preuve ou oracle de la nouvelle campagne. G1R est la référence normative même si sa justification amont cite P04. L'indépendance n'est pas aveugle.
