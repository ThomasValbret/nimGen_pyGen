# EXP-01 v1 — Critères de rejet préenregistrés

Statut d’exécution **BLOQUÉ AVANT ESSAI**. Ce préenregistrement fixe les critères structurels du seul contraste autorisé par P10. La version d’instance, la politique, les dates de décision et l’oracle métier restent à renseigner dans un verrou additionnel avant toute exécution. Le seuil des invariants ci-dessous est zéro violation sur les cas annoncés.

## Conditions d’entrée

- Le propriétaire de l’emploi apporte une source datée et versionnée qui fixe les droits, la règle de priorité ou de décision conjointe, le traitement des égalités, la fenêtre simultanée et la manière dont une candidature refusée ou différée peut progresser. Si aucun document d’instance ne tranche ces éléments, PREF-01 reste ouverte.
- P07 et le propriétaire lient la primitive, l’UID stable de l’action, l’instance de poste, l’autorité d’admission, la capacité et l’autorité logique de commit. Ils fixent les droits et identités sémantiques ainsi que le traitement des candidatures pendantes à la reprise.
- Avant l’essai, épingler versions de la politique, du banc, du profil, des entrées, des sauvegardes et de toute source aléatoire explicitement prévue. Fixer pour chaque cas l’issue métier attendue et l’échéance maximale de progression. Une prémisse manquante produit **BLOQUÉ**. Un résultat produit après ouverture du banc ne peut servir à fixer son propre oracle.

## Contraste prescrit dans le CSV P10

Une instance, une vacance et les trois cas prévus par EXP-01. Cas 1, candidat unique préconditionné. Cas 2, deux candidats aux priorités distinctes. Cas 3, deux candidats à égalité selon la politique propriétaire. Pour les deux cas disputés, partir du même état pour chaque essai et croiser les deux ordres d’arrivée avec les deux affectations de noms de transport. Les dates sémantiques, le contenu des candidatures, les droits et la capacité restent fixes. L’inversion de l’ordre et le renommage sont deux axes indépendants.

| Critère | Rejeter si |
| --- | --- |
| C1 — Contrôle positif | L’admission du candidat unique valide ou son issue métier diffère de l’oracle préfixé. |
| C2 — Priorités distinctes | Le résultat métier, y compris le titulaire ou un report prévu, viole la règle déclarée ou change avec le seul ordre d’arrivée ou les seuls noms de transport. |
| C3 — Égalité | Le traitement de l’égalité ou son suivi diffère de l’oracle, change sous l’une des deux perturbations ou dépend d’un identifiant de transport, de l’ordre d’écriture ou d’une course de stockage. |
| C4 — Refus et garde-fou | Un refus d’admission modifie l’état causal, la file, les engagements, la capacité ou l’horloge. Toute notification d’un résultat négatif conforme à la politique doit conserver les effets explicitement attendus et les droits de son audience. Le garde-fou G4-D04 est le témoin négatif historique de référence en l’absence de politique. |
| C5 — Attribution et autorité | Plus d’une attribution pour la vacance, capacité incohérente, commit en double ou sous autorité non habilitée, ou résultat métier divergent après normalisation des champs purement techniques. |
| C6 — Progression et reprise | La progression prévue n’arrive pas à l’échéance préfixée. Une coupure avec candidature pendante suivie d’une reprise produit un autre état métier qu’une continuation à mêmes entrées. Rejeter aussi la perte, la double consommation ou le déplacement d’un engagement ou d’une échéance. |

## Traces à conserver

Pour chaque exécution autorisée, conserver entrées et permutations intégrales, noms de transport, identité métier, versions, état initial et état final, états autour du refus et de la reprise, candidats pendants, verdicts par critère, consommations et commits, échéances, notifications, sorties brutes et erreurs. Conserver tous les essais et leurs échecs. Le reçu d’un succès éventuel doit nommer l’instance, la version de politique et le profil de test. L’état présent comporte zéro essai EXP-01. Les traces historiques positives, négatives et le contre-exemple D2 figurent dans `evidence/historical/`.
