# Lost Humanity — P05-I — Production du complément

Rapport exact importé : `analysis_pass1.md`, SHA-256 bbed331230d332c8b76ada7973b6587011d1849225c86113e074d18399e97983. Ce document est la note d’exécution, pas une réécriture de la passe 1.

Les 125 fiches du périmètre antérieur, ses quatre décisions D et ses quatre modèles sont conservés. Les 3 632 UID restent inventoriés ; aucune nouvelle identité ou écriture autoritative. L’ancienne table scope_items absente du dépôt est remplacée uniquement dans ce nouveau dossier par une jointure UID déclarée, sans fausse récupération bytewise.

Les protocoles A01-A06 du complément sont exécutés comme scénarios de conception : accès distinct du contact pédagogique ; exploration/développement non interchangeables ; ressources et difficulté distinctes ; publication distincte de corroboration ; archive, pratique et droit séparés ; effets conditionnels sectoriels. Aucun paramètre empirique du rapport n’est importé. Les références bibliographiques restent celles fournies, sans prétention de nouvelle collecte primaire.

| Sortie synthétique | Forme choisie | RMSE train | RMSE sélection | RMSE test final |
| --- | --- | ---: | ---: | ---: |
| access_ratio | structured | 7.9351804e-12 | 6.9695574e-12 | 6.9982775e-12 |
| team_exploration | structured | 2.8202433e-11 | 4.7415955e-11 | 2.0447926e-11 |
| team_development | structured | 5.2887544e-12 | 7.0720162e-12 | 3.8909892e-12 |
| discovery_rate | structured | 1.1759217e-12 | 1.0633383e-12 | 9.9895141e-13 |

Ces erreurs mesurent uniquement l’accord avec des cibles conventionnelles déclarées avant exécution. Le jeu test a des entrées distinctes et ne sélectionne ni forme ni coefficients. Un ancrage unique est explicitement rejeté comme non identifiable. Les perturbations de cibles sont des sensibilités synthétiques, pas des intervalles de confiance empiriques. Les poids des modèles sont versionnés localement et ne deviennent ni les paramètres de P05-B ni des lois de 2026–2226.

G1R/P04 et l’annexe 04 ont été ouverts dans cette production ; la constatation d’absence dans la session de recherche reste intacte. Aucune autre pièce P04/P04x n’est attendue. A01-A06 restent ouverts ; R2/D3, autorités d’instance et adoption P06 ne sont pas certifiés.

## Candidats refusés et essai initial

Dix des douze candidats nouveaux ont un certificat numérique admissible. Les modèles affines team_development et discovery_rate échouent au seuil KKT de stationnarité du fitter inchangé ; leurs coefficients ne sont pas exportés et les reçus complets sont conservés. Ce refus numérique ne réfute pas une forme affine comme loi scientifique. Les critères ne sont pas relâchés après résultat. Le run01 échoué avant tout fit (régularisation nulle interdite par le fitter) et son code exact sont conservés dans evidence/orchestrator/run01. Le run02 emploie la régularisation numérique 1e-10 requise par le contrat, sans changement des cibles, partitions ou critères.
