# EXP-07 v1 — Préenregistrement structurel

**Bloqué avant essai.** Les règles ci-dessous sont fixées avant toute mesure EXP-07. Un verrou complémentaire signé ou référencé par P04/P04x et le propriétaire du mécanisme doit documenter les valeurs d’instance avant toute exécution.

## Conditions d’entrée

1. Désigner une classe effectivement requise et fournir son domaine borné, son mécanisme et sa version, sa source de règle métier, l’action commune et son oracle de décision. Fixer la fenêtre et l’horizon, le détail de référence, le profil compact candidat et la politique datée de promotion/démotion.
2. Lier les producteurs des ports, les UID d’instance, les clés, propriétaires et versions par intervalle, le transfert et la frontière de commit. Épingler les entrées, la configuration, le script, le checkpoint et les éventuelles sources aléatoires. Déclarer le point de coupure et l’état attendu à la reprise.
3. Déclarer les deux micro-états du même domaine, leurs marges pertinentes identiques, ce qui distingue leur structure jointe et les observables conjoints et interventionnels. Fixer les unités, les fenêtres, les métriques et les marges justifiées des observables approximés, ou la preuve de commutation exacte pour la classe. Fixer la règle de comparaison à la référence et celle de décision avant mesure.
4. Si un élément requis manque, enregistrer `BLOCKED_PRECONDITIONS`. Les valeurs d’un témoin historique et les sorties de l’essai ne servent pas à choisir les marges.

## Contraste prescrit

Comparer chacun des deux micro-états à son exécution détaillée sous la même action, avec les mêmes entrées exogènes et la même politique. Exercer la promotion, la démotion et la coupure prévue. Pour la coupure, comparer la reprise à la continuation de la même trajectoire jusqu’aux points d’observation préfixés. Conserver le détail comme témoin positif selon l’oracle et le couple à marges égales comme témoin de discrimination. Documenter l’écart attendu de toute projection servant de témoin négatif. Garder la portée à la seule classe autorisée.

| Critère | Rejeter si |
| --- | --- |
| Validité du contraste | Les deux états sortent du domaine, leurs marges déclarées divergent, la référence détaillée ou un témoin échoue à son oracle, ou une version, une entrée, une action ou une fenêtre diffère du verrou. L’essai est alors irrecevable. |
| Invariants exacts | Une identité, ancre, référence, obligation, échéance, occurrence, unité ou un bilan diffère de la référence. Rejeter aussi toute violation de contrainte dure, création artificielle, perte ou double compte du résidu. Seuil de rejet dès la première violation. |
| Autorité et frontières | Une promotion ou démotion viole la politique, un registre canonique est muté par l’observation passive, une écriture est sans autorité, deux propriétaires couvrent une même clé au même instant ou le transfert dissocie autorité, ancres et résidu. |
| Coupure et reprise | L’état causal et les obligations à la reprise diffèrent de la continuation prévue, une occurrence ou un engagement est perdu, dupliqué ou déplacé, ou une version, un résidu de hazard ou l’âge actif applicable diverge. |
| Suffisance interventionnelle | La trajectoire jointe ou le contraste interventionnel sort d’une marge préfixée pour l’un des deux états. Pour une revendication exacte, rejeter toute divergence dans les observables déclarés et toute commutation non établie dans le domaine. |

Avec un banc recevable, une violation du profil candidat implique le maintien du détail. Une admission éventuelle nomme la classe, le domaine, les versions, les preuves et les marges applicables. Consigner séparément un défaut de prémisse, un échec du témoin et un rejet du candidat.

## Traces à conserver

Conserver le verrou, les deux micro-états complets et leurs marges, les projections, les états et journaux autour de chaque transition et de la coupure, les intervalles et versions d’autorité, les bilans, les observables joints et les résultats comparés aux oracles. Conserver la recette, les sorties brutes, les écarts, refus, erreurs, témoins et journaux de toutes les tentatives autorisées. Le reçu v1 enregistre zéro tentative EXP-07.
