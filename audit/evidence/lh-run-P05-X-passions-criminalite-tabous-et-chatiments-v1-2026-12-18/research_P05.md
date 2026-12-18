# P05-X — Recherche de production, v1

Le §8, le guide 0.0.6 et les §12.14 et 15 de 35h ont été relus. L’export exact de Recherche approfondie a déterminé la tranche de production. Le dossier autonome a fourni les hypothèses, les 24 expériences initiales et la bibliographie S1–S33. Ses instructions s’adressaient à la recherche native de passe 1. La passe 2 suit l’autorisation directe de Quentin, le mandat actualisé et les preuves relues.

## Périmètre et reprises

La tranche contient 53 UID existants, dont 13 mécanismes et un candidat de travail OWNED sur la préférence. Cette désignation attribue un travail d’ajustement, avec l’autorité d’écriture d’instance maintenue ouverte. Les 3 632 candidats, 158 fiches protégées, 234 mécanismes, 12 587 arêtes ont été recomptés sur G2 v2. Les 80 pièces manifestées du transfert Git correspondent à leurs SHA-256 et à leurs tailles, sur 82 fichiers Git avec lock et manifeste. Ce contrôle date de la passe 2. Le statut d’ouverture de la session native de passe 1 reste INPUTS_UNVERIFIED.

Le complément P02 du 18 décembre restaure des pièces historiques dans un sous-arbre. Le socle G2 reste au SHA indiqué par le mandat. P04 v2 a été relu avec ses compléments et son reçu d’archives postérieur. Le ZIP G1R P04x est récupérable et vérifié en SHA-256 et CRC. Le paquet historique X01–X15 reste indisponible parmi les pièces recensées. G1R et P04-V2-D01/D02 entrent en KEEP. Les preuves worldfit de la chronique sociale et du correctif du vol sont reprises dans leur périmètre historique. La campagne historique multi-graines n’a pas été relancée.

## Ajustements hors simulation

Chaque sortie utilise un profil d’ancrage, des variations séparées et des profils réservés par sortie. Les trois familles testées sont l’inertie, la relaxation symétrique et la relaxation asymétrique. Le cas général repose sur `y = x + a(s - x)`. La version asymétrique distingue coefficient de hausse et coefficient de baisse. Les coefficients sont bornés dans [0,1], ce qui maintient l’intervalle entre l’état lu et le signal. Le seuil synthétique de validation (RMSE 0,06) et la marge de parcimonie de sélection (0,01) sont déclarés dans la recette. Le signal est imposé pendant le fit local et les coefficients sont ensuite gelés avant composition.

| Sortie | Profils ajustement / réserve | Forme retenue dans le banc | RMSE réservée |
| --- | ---: | --- | ---: |
| Préférence envers une activité | 6 / 4 | Relaxation asymétrique | 0,01772 |
| Force d’habitude par contexte | 5 / 3 | Relaxation asymétrique | 0,01215 |
| Attente descriptive adressée | 5 / 3 | Relaxation symétrique | 0,01420 |

Pour l’attente descriptive, l’asymétrie réduit l’erreur d’ajustement de 0,00355 environ. La règle préenregistrée favorise la forme symétrique. L’attente du banc est une lecture spécialisée d’une croyance adressée, portée par un profil sans UID autonome. M10 et M30 demeurent les mécanismes amont. Pour la préférence, le signal « satisfaction évaluée » n’est pas raccordé à un nouvel adaptateur de production. Les références M34/M38 sont conservées, avec le choix de l’interface d’instance et le modèle d’évaluation ouverts. Le modèle d’habitude est un candidat du banc consommant la frontière P05-B. Chaque alternative conserve ses prédictions et résidus dans les résultats.

Le seul point d’ancrage ne sépare pas les directions. Les modèles hiérarchiques, à état latent, semi-Markov ou à effets de réseau restent ouverts. La taille et la provenance des profils empêchent une comparaison externe de ces familles. Les seuils de la recette sont des choix de conception pour le banc. L’ajustement ne modifie aucun paramètre de worldfit ni aucun registre parent.

## Empirie, causalité et jeu

**Empirie héritée et vérifiée.** Edwards et al., PATH, [table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/). Les probabilités de rechute à l’entretien suivant sont 25,7 %, 8,5 % et 1,6 % selon les trois strates retenues par l’extraction historique. Les IC publiés n’ont pas d’intersection commune. La borne inférieure maximale vaut 22,9 % et la borne supérieure minimale 2,0 %. C’est un diagnostic descriptif sur des IC marginaux. La durée d’abstinence est initiale, les intervalles sont approximativement annuels et le fichier précise la pondération. La comparaison ne fixe ni hazard journalier ni effet d’intervention. Aucune source humaine nouvelle ne renseigne les trajectoires judiciaires, les attitudes privées ou la victimisation. Voir `empirical_gaps.csv`.

**Causalité dans le modèle.** Les interventions synthétiques comparent crédit-temps, droit, information et signalement à état initial apparié. Le changement de créneau agit sur les possibilités et les minutes, avec maintien de la préférence lorsqu’aucune expérience ne se produit. Le changement de signalement modifie le compte administratif à fait inchangé. Le changement de couplage entre caractéristiques modifie la réponse à marges égales. Les conclusions sont circonscrites aux transitions déclarées par le banc.

**Jeu.** La décision de pratiquer exige une action faisable, un droit et une préférence pour l’option devant l’alternative. Le test modifie séparément droit, faisabilité, valeur de l’option et valeur concurrente. La consultation du banc restitue les éléments visibles sans écrire. La réparation produit un effet matériel à dommage initial conservé. L’intégration du joueur dans le moteur, les retours sur lisibilité et intérêt des choix relèvent des essais d’intégration et de P07.

## Choix clos et ouvertures

Pour ce lot, le raccord de consentement exige un accord explicite, adressé et borné. Les fonctions de préférence, habitude et évaluation restent distinctes. Les statistiques administratives doivent conserver leur provenance de signalement. Ces trois principes font l’objet de ratifications locales, sans dupliquer les décisions parentes. Les séparations vérité, qualification, exécution et réparation relèvent des KEEP des invariants G1R et de leur vérification de composition. Aucune autorité de justice effective ne se déduit d’une seule famille M ou d’un succès local.

Deux anomalies sont confirmées dans G2 et reprises dans la reconstruction P04x. Le domaine de `commun.affaires_en_instance` est une séquence ordonnée, avec une dimension candidate `area`. Le contrat de `village_ilot.sanctions_du_commun` décrit une relation infraction-sanction-procédure, avec un propriétaire candidat générique de lot/actif/compartiment. Les deux enregistrements sont conservés avec propositions de delta. La première correction vise le typage de métadonnées, la seconde exige une juridiction et un mandat d’instance avant raccord. Aucun nouveau port ni UID d’item n’a été émis.
