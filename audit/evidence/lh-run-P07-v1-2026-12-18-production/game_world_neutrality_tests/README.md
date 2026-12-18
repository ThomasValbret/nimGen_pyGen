# Comparaisons de neutralité et de reprise

Le script scripts/campaign.py compare le moteur sans joueur et l'adaptateur sans intention au même tick. Il compare ensuite l'incarnation directe avec et sans lectures intercalées pour deux acteurs, à graine et intention identiques. Les lectures sont alternées, leurs projections localement modifiées et la sauvegarde du bras observé est sérialisée puis restaurée. L'égalité porte sur tout le snapshot à chaque pas testé.

Les refus d'autorité, de connaissance et de conflit sont confrontés au snapshot précédent. La validation rejette un lot qui mêle un acte autorisé à un acte auteur. Un lot de deux actes portés par des acteurs distincts est comparé à sa permutation. Le montage teste une horloge mondiale commune et un seul processus.

Deux interventions sont testées par comparaison appariée avec l'inaction. La question fait arriver une réponse au délai convenu. La garde réserve des heures et transfère exactement le montant de la fixture. La restauration au sein du même profil maintient les engagements. Le contre-exemple de conversion entre profils reste au précontrôle historique.

Voir results/checks.json, results/trajectories.json et results/regression_worldfit.log. D3, ports de production et équivalence forte R2 ont leurs propres portes ouvertes.
