# P04 v2 — delta d'exécution de la passe 2 (16 décembre 2026)

Le rapport de la passe 1 est conservé sans retouche dans `analysis_pass1.md` (export utilisateur `deep-research-report (6).md`, 49 047 octets, SHA-256 `274411bd342c632522c170233896892fd66cbb73a3bf50016239ecc6fef7e043`). Ce rapport de production est un delta, pas un remplacement.

## Sources et KEEP

G2 v2 `94fd654febe73f0c54c094fbd17e37aec80f8662` ; G1R `6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa` ; P04 `2e7a104349191e543ad5aaa5e89c81e4b0774319` ; P04x `d3c89f733f34b146bc9c8cc07e311892833206f0`. L'archive d'entrée, ses 194 entrées et les 12 blobs de G2 cités par le reçu P04 sont conformes. 25 UID cités par la passe 1 ont été résolus sans invention dans les sources G2. Raccord distant : commits `5a828edd0df1c93e9591a19919a51b07c201a037` (234 mécanismes, 1363 occurrences de ports, 3632 routes, 158 protégées, aucune incompatibilité structurelle détectée) et `e312fdc0e359eb16f6692b444b985f2ff686360b` (116 familles, 693 schémas, 12 profils). Garder les 2939 sans famille historique et les profils R. Les 27 décisions G1R, les 37 cibles d'adaptation et les 335 lignes temporelles sont à préserver ; aucun binding d'instance n'a été ajouté. Les preuves historiques P04/P04x ne sont pas réexécutées. Les rapports et reçus historiques ne deviennent pas preuves brutes disponibles.

## Corrections explicites de la passe 1 (sans réécriture)

- `p02:82ebeee0068e4859` (commun.observations_disponibles[agent]) est un candidat d'état canonique et un port d'écriture proposé de M10, non une simple vue passive ; `p02:90ec362101dcb42f` est une vue individuelle. Une lecture d'UI est pure ; acquisition/commit d'information relève du mécanisme et de son autorité.
- `p02:e2ac73cc1a8e96a4` (espece.population_par_habitat_et_cohorte), `p02:46286c80ded5d04c` (individu.dettes_contractees), `p02:40dea0adb9bb4887` (individu.engagements_calendaires) sont des vues : elles ne constituent pas une seconde autorité.
- D3 désigne portabilité/reproductibilité inter-implémentations, distincte de validation empirique et de R2. La formule « validation empirique D3 » dans la passe 1 ne fusionne pas ces axes.

## Expériences nouvelles

Préenregistrement `preregistration.json` gelé avant campagne, scripts et résultats sous `scripts/`, `evidence/`. Premier harnais : 106/106 contrôles internes, puis découverte documentaire d'une non-conformité : `valid_until_tick=null` n'est pas accepté par le schéma G1R. V1, mesures, traces et incident conservés sous `evidence/pilot_v1/`. V2 : intervalle fini explicite et exclusif, rejet de null/expiration, transfert conservant la borne finale. 109/109 contrôles locaux réussis. Les sorties numériques déterministes IPF et DTMC sont égales entre V1 et V2. Le contrôle n'est pas une validation complète JSON Schema du snapshot de production. Le fixture utilise une adresse opaque historique persistée et un seuil fixé synthétique ; aucun nouveau RNG ni test de bits de production.

- Temps : conversion exacte minute→microseconde, valeur >2^53 conservée, rejet de flottants, d'overflow, phase non mappée, microstep négatif. L'exemple choisit explicitement la phase sémantique ; pas de mappage métier universel.
- Frontière : unicité d'autorité sur intervalle semi-ouvert, rejet du transfert hors barrière ou version périmée ; ancre, montant, événements et occurrence préservés ; changement de taux et pause conservent le seuil, l'âge actif et l'adresse ; croisement exact à tick 20 dans la fixture. Une consultation de quatre vues permutées (24 ordres) ne change ni état causal ni futur représenté ; l'observation active crée une croyance et un engagement dans la fixture. Pas de test réseau distribué, de crash réel, ni preuve de commit effectif d'un moteur intégré.
- DTMC à quatre micro-états : partition A/B exactement lumpable pour loi de base, égalité rationnelle à 1/5/20/100 pas pour deux états initiaux. Une intervention ciblant seulement A0 modifie la probabilité de sortie de A0 mais pas A1 ; la partition ne commute plus avec cette classe d'action. Ce test local ne fixe aucun budget R2 global.
- Initialisation réelle bornée : 21 cellules de tableaux âge × sexe INSEE RP2023, géographie 01/01/2026, trois territoires. 18 ajustements (six transferts ordonnés, trois méthodes). La référence conjointe cible n'est pas transmise au fit hors marges. La méthode source_joint_proxy utilise une distribution agrégée source rescalée, **pas** de vraies microdonnées. IPF ajuste les marges et conserve la structure de départ; integerisation sur deux colonnes. Les totaux imprimés divergent de la somme des cellules de +1 homme à Lyon 3 et −1 femme à Paris ; les écarts sont explicitement conservés, sans altération des données officielles. La contrainte expérimentale utilise les sommes des cellules arrondies. Rejet de marges incompatibles. Pas de géographie carroyée, de données de ménages, ni de validation causale réelle.

| Méthode | TV moyenne | TV max | Écart L1 marges âge (somme des six cas) |
|---|---:|---:|---:|
| Proxy source | 0,065394 | 0,085423 | 706928 |
| Marges indépendantes | 0,029271 | 0,031758 | 0 |
| IPF | 0,013004 | 0,016854 | 0 |

IPF a la plus petite TV dans les six transferts considérés, non une supériorité universelle. Par exemple l'erreur sur la cellule femmes 80+ peut encore être 4239 personnes dans un transfert vers Paris. Un effet fictif de 10 % de cette cellule illustre la sensibilité, sans prétention causale empirique. Les coûts sont des mesures locales de l'ajustement de 14 cellules, pas d'une microsimulation de 2 millions d'agents ; ils ne sont pas des budgets Nim.

## Suite

R2 reste OPEN pour toutes les représentations de production : le test DTMC n'est qu'un domaine exact. C8/C9, C6/C7, IPF/IPU/optimisation, moments et événements rares restent candidats selon les familles. Les campagnes historiques sur queues/réseaux, SIR et 100/200 ans sont KEEP dans leur domaine, sans inventer des preuves brutes ou refaire des études probantes. Le raccord des instances/lois, l'initialisation réelle multi-attributs et spatiale, les budgets de coût/latence, les mesures empiriques et D3 sont ouverts. P05 reçoit les profils et les contrats de ports sans coefficients inventés, P06 les engagements/ancres/savoir, P07 la séparation observation/action, P08 les traces et les limites de coût. Voir `decision_P04.md`, `handoff.json`, `gate_receipt.json`.
