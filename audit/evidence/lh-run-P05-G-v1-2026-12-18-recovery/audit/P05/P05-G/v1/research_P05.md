# P05-G — livraison v1 / passe 2, 17 décembre 2026

Le rapport de recherche visible dans le fil est conservé séparément, sans réécriture, dans `analysis_pass1.md` et sous le nom de livraison v2. La provenance distingue cette copie textuelle intégrale de l'export original non disponible. Le programme et guide actualisés ont été relus via Notion. G2 v2 vérifié par SHA-256 et blobs Git ; G1R et P04 v2 actualisés par lecture authentifiée. La reconstruction P04x locale a passé CRC et 32/32 contrôles internes ; aucune réexécution des campagnes amont.

## Résultat expérimental

- 224/224 assertions de référence, dont permutations de bulletins et rejets explicites. Elles portent sur des entrées synthétiques déjà typées : mandats, préconditions, droits, distinction revendication/reconnaissance, quorum, amendements, dates, files, succession et capacité. Les opérateurs historiques `identity` et `project_records` sont invoqués sans modification pour des cas de frontière. Le verdict des fonctions n'est pas une autorité de commit runtime.
- 8/8 fits sur deux sorties indépendantes, 4 formes par sortie, soit linéaire contraint, logit additif, logit avec interaction, probit avec interaction. Le fitter historique est utilisé sans changement pour les 2 ajustements linéaires, avec certificat KKT numérique. Les jeux synthétiques contiennent chacun 5120 lignes, dont 2880 train, 320 test et 1920 exclues par séparation stricte des groupes et périodes. Les matrices colinéaires artificielles sont détectées par perte de rang. Les coefficients sont des résultats de fixture, non des paramètres du jeu.
- 9/9 fichiers de données et résultats sont identiques au rejeu local (même environnement et versions). Les deux sorties de fit n'écrivent pas dans les autres modèles. Aucun nouveau fit empirique ni loi comportementale retenue.

| Sortie | Linéaire contraint | Logit additif | Logit interaction | Probit interaction |
|---|---:|---:|---:|---:|
| Légitimité, logloss | 0.567073 | 0.585306 | 0.569004 | 0.568597 |
| Conformité, logloss | 0.612553 | 0.621735 | 0.613081 | 0.612867 |

Le générateur étant logistique avec interaction par construction, cette campagne ne permet pas de choisir une loi humaine. Le classement légèrement meilleur de la forme linéaire sur le test fini ne démontre ni sa supériorité générale ni une causalité empirique. La première sortie est un proxy binaire de jugement et ne remplit pas le contrat ordinal G2. La seconde n'est pas un hazard de durée. Le contraste jouet de coopération ne teste que les implications de politiques prédéfinies et le bilan de stock, pas la coopération humaine.

## Critères et ratifications

D01 : explicitation du corps électoral, dénominateur, quorum, seuil et strictness ; aucune préférence de régime politique choisie. D02 : trois dates/états distincts pour la révocation (effet normatif, réception, exécution physique) ; aucune règle universelle émission/réception. D03 : comptage et bilan exacts sous registre fermé et unité connue, séparation décision/exécution. Les preuves et limites sont dans le registre. Les décisions G1R et P04 restent KEEP. Aucun delta G2.

## Limites techniques

Pas de clone Git natif depuis le shell (DNS bloqué), ni Nim installé. `import-report`, `run`, `review`, `publish`, `verify-publication` de l'orchestrateur ne sont pas exécutés ici. La recette locale a été exécutée directement avec le Python disponible. L'ancien titre de rapport ne correspond pas au gabarit d'import v2 ; copie conservée avec provenance. Les lectures GitHub authentifiées constituent des contrôles documentaires/structurels ; elles ne certifient pas un port runtime. Les jeux empiriques WVS/V-Dem/WJP ne sont pas intégrés à cette livraison : aucun droit d'usage/redistribution inféré, aucune loi calibrée sur des humains.
