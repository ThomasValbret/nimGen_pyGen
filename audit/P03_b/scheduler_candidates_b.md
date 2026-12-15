# P03-b2 — Ordonnanceurs et solveurs candidats
Statut R/A. Le harnais V8 a mesuré B01–B07, Python a rejoué les recettes et comparé file à tas/balayage. Un moteur universel n'est pas établi.

| Famille | Candidat | Domaine | Réfutation / preuve |
|---|---|---|---|
| Synchrone fixe | lots ordonnés et commit | dense, pas connu | B01 décalage et transition perdue ; B02/B06 coût des scans ; B07 trace égale sur grille alignée |
| DES tas | file par temps + lots sémantiques | rare et échéances | B06, Python six paires de traces égales ; coût relatif dépend densité |
| Calendrier/buckets | tranches bornées + événements locaux | dates discrètes à densité modérée | hypothèse : distribution de dates et coût de replanification à mesurer |
| Multirate | échéances par processus + barrières | constantes de temps éloignées | A01 couplage mesuré contre solution analytique ; aucun budget ratifié |
| ODE avec événements | localiser seuil et discontinuité | dynamique continue | B01 analytique et rapport b1 ODE non rejoué ; limites multi-zéros, stabilité |
| Markov/semi-Markov | horloge de séjour, hazard résiduel | transitions aléatoires | B05 et A03 Weibull âge actif ; reprise exacte ; certification générale ouverte |
| SSA/Next-Reaction | risque intégré par canal | populations discrètes, intensités définies | A02 SSA/Next Reaction/tau-leap, 25 000 trajectoires ; distribution analytique, seuil R2 ouvert |
| Bilan/équilibre | solveur explicite, résidus et frontière | quasi-statique | A01 équilibre instantané perd transitoire ; solveur de bilan général à tester |
| DAG/SCC | ordonnancement par dépendance ; solveur de SCC instantanée séparé | couplage | G2 SCC structurelle ≠ boucle algébrique ; preuve de commutation/convergence requise |
| Optimiste | rollback uniquement avant commit | partition avec retards | hypothèse ; mesurer violations, mémoire undo, latence, jamais de rollback de fait public |

Les résultats historiques révèlent un changement de politique de priorité, une création artificielle de stock et une troncature de temps. Ne pas traiter les trois moteurs historiques comme trois implémentations strictement équivalentes.

A04 : trois ordonnanceurs dynamiques, 64 commits et état par lot identiques. A05 : garde Zénon et rejet version périmée. Mesures CPU Python et évaluations V8 ne sont pas un benchmark de production.
