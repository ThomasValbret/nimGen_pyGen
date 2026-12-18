# Recherche et production P05-X v1

Deux relations ont été calibrées séparément hors simulation sur des cibles de conception explicites. Le pilote compare trois formes par sortie, fige les parents de chaque relation et ne touche ni aux fonctions du prototype worldfit ni aux versions de G2. La porte scientifique reste **PARTIAL**. Les expériences qualifient les fonctions de référence dans le domaine indiqué par les fixtures. Les producteurs d’instance, la validation empirique et la jouabilité humaine restent ouverts.

## Sources et reprise

Le rapport de Prompt 2 porte le titre v2 daté du 18 décembre. Les deux copies totalisent chacune 40 063 octets et portent le SHA-256 `b06726f693ea317e4fa511a961e30f39f4938a5154eafe06299fea969356e042`. `import-report` a accepté l’export après déclaration locale du lot dérivé de la fiche générique P05-X. Le titre et le contenu du rapport ont servi à qualifier la provenance fournie dans la demande. Les marqueurs de citations internes de l’export sont conservés dans le texte exact.

Les cinq pièces documentaires jointes correspondent au transfert Git `cd8603d`. Les 469 pièces du transfert représentent 46 424 650 octets. Vérification des SHA-256 et tailles de toutes les pièces, des références de blob lorsqu’elles figurent au manifeste et du contenu de 457 blobs Git parents. Trois snapshots non Git correspondent à leurs fragments verrouillés. L’archive de reconstruction P04x a passé le contrôle CRC complet et le SHA-256 attendu. La lecture en passe 2 ne constitue aucune attestation d’ouverture des annexes dans la session de passe 1. [Transfert préparatoire](https://github.com/ThomasValbret/nimGen_pyGen/tree/cd8603def8aa5e156550fe8b86e0cd6630435d76/audit/transfer/P05-X-guerre-et-paix-combat-et-urbanisme-armes-et-vehicules)

G2 reste au SHA `94fd654` pour les UID et contrats. Les décisions G1R et la protection des 158 fiches restent applicables. Les routes P04 établissent une représentation, et l’interface P04x demande toujours les statistiques suffisantes, une clé d’autorité d’instance, un témoin causal et un budget. Le dossier plus récent P04 contient des reprises, dont les archives d’entrées et de passe 2. `P04_proofs.zip` et le paquet original P04x X01–X15 restent des lacunes historiques circonscrites. [G1R](https://github.com/ThomasValbret/nimGen_pyGen/tree/6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa/audit/P03_reconciliation/v1) · [P04, archives récupérées](https://github.com/ThomasValbret/nimGen_pyGen/tree/a22de0eb6690e049ff467db19ffaed181b50a38c/audit/P04/v2) · [P04x, vérification](https://github.com/ThomasValbret/nimGen_pyGen/tree/863ec1b56637db68c6e3e6758bcc4c2c2b74df61/audit/P04x)

## Sorties de simulation

| Sortie | Fonction et domaine écoulé | Limite de représentation |
| --- | --- | --- |
| Réparation | Réponse saturante et gain plafonné au déficit du stock. Effort entre 0 et 10 et stock en unités fictives par période. | La capacité de service du pilote relève d’un scénario. L’intégrité du réseau canonique se rapporte à des actifs et des composants. |
| Confiance | Réponse proportionnelle au signal de vérification, avec mémoire et réaction à une rupture donnée. | Le score de fixture ne fixe aucune probabilité externe de récidive ni décision institutionnelle. |
| Parc civil | Projection exacte par catégorie à partir d’actifs uniques et d’un snapshot de disponibilité. | L’état de parc, les horaires et l’initiation d’une nouvelle période relèvent des producteurs d’instance à lier. |
| Capacité en série | Minimum des capacités déjà exprimées dans la même unité de service par période. | La fixture suppose une conversion constante de quatre places par actif opérationnel et par période et des dépendances en série. La congestion, le partage, les cycles et les capacités alternatives nécessitent leurs contrats. |
| Accès | Plus court trajet sur le graphe non orienté de la fixture à poids strictement positifs. | Une distance ponctuelle n’établit aucune distribution de cohortes ni fiabilité de réseau. |

Les 24 UID sont qualifiés via les contrats d’item, les rôles M40 déclarés lorsqu’ils existent, les routes P04 et les arêtes G2. Les familles documentaires ne confèrent pas un rôle de lecture ou d’écriture. Le premier résultat attendu des frontières ouvertes est une unité, un intervalle et un producteur unique vérifiables. Rien ne réclame un changement G2 immédiatement. [Programme §8](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3)

## Calibration locale et limites

L’objectif est l’erreur quadratique sur quatre contextes par sortie, avec validation sur quatre autres contextes. Les formes sont proportionnelle, saturante et à seuil. Les coefficients sont explorés séparément sur une grille de 17 valeurs entre 0 et 4. Les constantes de courbure, de mémoire et de sensibilité à une rupture sont des conventions fixées à l’avance. Chaque sortie retient sa forme d’après la calibration et conserve les paramètres amont. [Méthode §12.14](https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020)

| Sortie | Coefficient choisi | RMSE hors calibration | Plafond du protocole |
| --- | ---: | ---: | ---: |
| Réparation | 1,5, forme saturante | 0,0272 unités fictives | 0,45 |
| Confiance | 0,5, forme proportionnelle | 0,1118 points fictifs | 0,50 |

Chaque profil d’erreur présente un minimum unique sur la grille retenue avec les quatre contextes. Le premier contexte seul laisse les 17 valeurs à égalité pour les deux sorties. L’ablation du coefficient aggrave l’erreur sur les cibles réservées. Le résultat démontre la discrimination des fixtures pour ces familles et cette grille. Il n’établit ni identifiabilité continue, ni incertitude sur d’autres populations, ni stabilité à un changement d’échelle ou d’époque. Les cibles artificielles favorisent des formes simples parce qu’elles ont été construites pour tester leur discrimination.

## Portée des preuves et du jeu

Le niveau structurel documente la séparation entre stocks, capacités, projections et choix. Les variantes d’effort, de liaison et de vérification apportent des témoins interventionnels **dans le pilote**. Les données disponibles dans cette livraison n’identifient aucun effet réel de la maintenance, des institutions ou de l’accessibilité sur la paix. La comparaison entre graphe et modèle de flux, le changement de représentation et la dynamique de très long terme restent ouverts. La passe 1 en donne les familles candidates et `empirical_gaps.csv` les conditions de reprise.

La résolution symbolique traite un incident par médiation, maintien du dialogue ou clôture. Un test de 12 combinaisons vérifie disponibilité des choix, consommation explicite de jetons et prise en compte du consentement fictif. La lisibilité et la diversité perçue des choix nécessitent des sessions humaines. Le jeu reste isolé des stocks civils et de la relation d’accord. La simulation ne définit aucune performance physique d’armes ou de véhicules militaires.
