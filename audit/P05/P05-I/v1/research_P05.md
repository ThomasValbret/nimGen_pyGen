# Lost Humanity — P05-I v1 — passe 2, 18 décembre 2026

## Statut PARTIAL
Le texte utilisateur de passe 1 est conservé sans réécriture, sous son titre réel du 18 décembre. Les citations natives non résolues restent intactes dans les deux copies. Les affirmations scientifiques de ce rapport ne sont pas automatiquement certifiées. La passe 2 ne relance pas une recherche native.

## Raccord structurel et limites
23 blobs G2 v2 et 24 blobs BASE correspondent aux arbres Git lus via le connecteur. 3 632 UID, 234 mécanismes, 158 fiches historiques intactes. 125 candidats de travail : 16 OWNED (travail pressenti, pas autorité d'instance), 50 SHARED_PORT, 18 KEEP conditionnels, 41 OPEN. 437 CONTEXT, 3 070 OUT_OF_SCOPE pour cette coupe conservatrice. 53 candidats 35i, 60 ARC/technologies/prérequis contextuels. Les 1 287 arêtes touchant la coupe ne comportent aucune causalité validée. Les 46 occurrences M12/M35 concordent avec les listes lues dans G1R. Les autres spécialisations ne reçoivent aucun W par héritage. G1R D04 : composante structurale de 262, dont 24 candidats du périmètre, pas une SCC algébrique démontrée. Deux composantes de projections instantanées candidates restent à résoudre. P05-B conserve les lois de compétence ; le port de compétence G1R a 11 occurrences (9 ouvertes/non liées). P04x reconstruit : 32 empreintes internes ; P04 local : 33. R2/D3 et autorités réelles OPEN. Derniers reçus P04 v2 et P05-B lus, aucun rejeu de leurs campagnes. P05-F plus récent = transfert documentaire, pas livraison métier. P05-G reste PARTIAL.

## Fonctionnement candidat
Quatre sorties ajustées séparément via fit_constrained de worldfit (fitter inchangé). Entrées et cibles synthétiques normalisées explicites dans recipes/ ; 13 profils d'ajustement, 5 profils de comparaison par sortie, 729 points par forme pour vérification monotone/bornée, trois formes (affine positive, min+moyenne, min+produit+moyenne). Contraintes de coefficients positifs et somme ≤ 1, régularisation 1e-5. Les 12 modèles convergent. Après constat d'égalité numérique, la sélection est révisée avec tolérance de 1e-10 et préférence à la forme la plus simple ; la trace initiale est conservée. L'ajustement local ne change pas les autres paramètres. La grille vérifie des propriétés de forme, pas la validité empirique. Les profils réservés servent au choix : pas de test indépendant final. Les cibles sont des conventions expérimentales, pas des observations ni des paramètres ratifiés.

| Sortie | Affine RMSE | Min+moyenne | Complémentarité | Forme retenue (synthétique) |
|---|---:|---:|---:|---|
| Qualité équipe | .224330 | .022833 | .022833 | min+moyenne |
| Accès scolaire | .215266 | .037171 | .037171 | min+moyenne |
| Fidélité d'exécution | .252833 | .024847 | .024847 | min+moyenne |
| Taux actif découverte | .104527 | .027986 | .009914 | complémentarité |

Le modèle de taux est nul si un moyen réservé indispensable est nul dans la fixture. La distinction prérequis durs/accélérateurs est externe, technologie par technologie, et le multiplicateur illustratif d'accélération n'est pas ajusté. Les sorties accès et fidélité sont des proxys scalaires, pas les relations canoniques indexées. Les fonctions de décompte et de différence d'ensembles sont des sous-opérateurs conditionnels exacts, pas des lois de création de capacité. La validation est distincte de la découverte, la capacité distincte de la validation, l'adoption nouvelle est une sortie externe (une adoption historique n'est pas effacée lorsque la capacité se perd).

## Preuves
484/484 références synthétiques ; 21/21 témoins discriminants supplémentaires ; 135/135 tests historiques worldfit. 8 964 lignes de calibration et de grille, plus données brutes des références et discriminants. Pas d'entraînement global. Les scénarios à mêmes budgets mais personnels ou équipements différents réfutent le multiplicateur unique dans la fixture. La perte d'experts ne détruit pas nécessairement les archives ; deux cohortes à marges égales peuvent produire des disponibilités conjointes différentes. Centralisation et distribution ont des compromis opposés en cas de perte d'un site ou de besoin indivisible. Aucune hypothèse de taille d'équipe ou d'effet causal n'est ratifiée. Les profils de jeu ne constituent pas une preuve de jouabilité humaine.

## Données
Pages publiques repérées : [PISA 2022](https://www.oecd.org/en/data/datasets/pisa-2022-database.html), [HERD FY2024](https://ncses.nsf.gov/1639/), [HERD FY2025](https://ncses.nsf.gov/surveys/higher-education-research-development/2025), [OpenAlex](https://help.openalex.org/access/pricing/). Quatre agrégats HERD publiés sont notés dans data/observed_context.csv comme contexte descriptif seulement ; aucun n'est une cible d'ajustement. Aucun microjeu empirique téléchargé, aucune loi causale identifiée, licences de redistribution des microdonnées non closes. Le rapport initial reste source scientifique de la conception ; ses références ne sont pas transformées en coefficients.

## Décisions
Quatre D strictement conditionnels (garde dure, distinction des étapes, unicité des projections, intégration de risque à seuil conservé), 29 KEEP de décisions parents, sept A. Ils n'ouvrent ni nouveaux UID ni producteurs réels. G2 delta volontairement vide. Les autres 6 sorties OWNED sans sous-opérateur démontré restent ouvertes ; deux seulement ont des témoins structurels partiels ; quatre sous-opérateurs conditionnels et quatre proxys de fit. Voir registre, gaps et handoff.
