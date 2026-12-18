# Lost Humanity — P05-F v1 — complément additif du 18 décembre 2026

Statut PARTIAL. Parent de production immuable : `8ad791e28dfc2532237c088ec631b90ae9491958`. Ce dossier ne remplace aucun fichier ni décision de v1. Le rapport Markdown importé est identique à `analysis_pass1.md` et au rapport nommé du parent (blob `46c821422c1fa0f798690340f70b1ad38c284bd5`, SHA-256 dans scope_review.json). Le statut historique de la recherche INPUTS_UNVERIFIED est conservé. Ne pas confondre intégrité de l'archive G2 et ouverture des 80 annexes dans la session native.

## Reproduction du complément
Python 3.13.5, bibliothèque standard. Ne pas exécuter avec -O : les témoins emploient des assertions. Depuis une copie de ce dossier :

```sh
python -B campaign.py > /tmp/p05f-campaign.json
cmp results.json /tmp/p05f-campaign.json
python -B market_fixture.py > /tmp/p05f-market.json
cmp market_results.json /tmp/p05f-market.json
python -B hardening.py > /tmp/p05f-hardening.json
cmp hardening_results.json /tmp/p05f-hardening.json
python -B review_scope.py /chemin/G2_ROOT /chemin/archives > /tmp/p05f-scope.json
cmp scope_review.json /tmp/p05f-scope.json
```

La revue utilise l'archive G2 exacte et les autres archives historiques explicitement listées ; le rapport Markdown original porte le nom de téléchargement `deep-research-report (17).md` dans cette copie. L'original de P04x reste indisponible : la reconstruction a 32/32 empreintes vérifiées. Les archives D/E et P04 v2 ont un CRC valide, pas une nouvelle validation scientifique. Le rattachement distant de l'arbre G2 et des sous-arbres BASE a été contrôlé contre les SHA Git épinglés. La non-régression BASE a d'abord atteint 100 % sans compte final (délai) ; conserver `base_recheck.log`. Puis exécution complète de `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -m pytest -q -p no:cacheprovider` depuis G2_ROOT : 135 tests et 140 sous-tests passés, journal brut `base_recheck_completed.log`.

## Résultats et limites
- Production : 980 combinaisons de ressources, 36 où le mélange de recettes améliore strictement le meilleur choix fixe, 116 avec plusieurs maximisateurs. Conservation de la substance y compris déchets ; aucune préférence de recette n'est inférée de l'UID. Ce sont des recettes fictives et une recherche exhaustive bornée, non un solveur de production validé.
- Finance : 64 configurations de règlements entre deux émetteurs de la même devise (14 acceptées, 50 refusées), dette à maturité unique, cession nominale avec prix explicite, intérêts, arriéré distinct du défaut, paiement interbancaire, remise autorisée. Conservation des réserves par devise et bilans des banques, vérification après chaque transition, refus sans mutation. Pas de FX, politique monétaire, valorisation réelle, garantie ni calendrier civil général.
- Marché : 315 profils, 89 propositions non uniques refusées sans politique explicite, 226 optima uniques ; 315 scénarios chacun de livraison et de retour autorisé, 94 contrôles négatifs. Réservations de budget/stock sans dédoublement, transport exogène, règlement à livraison dans ce profil seulement. Les priorités explicites et l'objectif de maximiser les unités d'un bien sont conventions de fixture. Pas de preuve de délai physique minimal, d'efficacité d'un marché réel, ni de performance à grande échelle.
- Contre-exemples : le premier oracle de marché n'engageait pas le prix exact de l'offre (1 -> 2 accepté à optimum inchangé). `hardening.py` ajoute hash des termes et de la priorité, version/snapshot et horizon. Le premier fixture de dette admettait une accumulation autorisée après solde nul ; profil restreint de l'extension : une dette fermée n'accumule plus d'intérêts sans nouvel instrument. Les sources et résultats précédents restent intacts ; 9 contrôles complémentaires et les deux contre-exemples sont conservés.
- Trois sorties JSON rejouées deux fois, octets identiques. Aucune campagne n'est présentée comme préenregistrée : ce sont des explorations et tests de réfutation locaux, distincts des reçus antérieurs.
- 26 occurrences de ports G2 existants reliées aux témoins complémentaires ; aucun port d'instance ou UID inventé, aucune promotion de fonction. Les 21 spécialisations restent ouvertes, pas d'héritage automatique des writes. Le parent contient 146 lignes de registre, 18 portions testées historiquement ; le présent dossier n'en change aucun statut canonique.

KEEP G2/G1R/P04 et tous les fichiers du parent. R2, D3, Nim, modèle bancaire complet, marché général, lois et données empiriques réelles, SCC inter-lots, intégration et jouabilité humaine restent OPEN. Ne pas utiliser les chiffres fictifs comme coefficients. Les décisions conditionnelles ne sont applicables qu'aux profils explicités. Le corpus de recherche native n'est pas rétroactivement qualifié READY_FOR_RESEARCH.
