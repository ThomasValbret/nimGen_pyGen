# Lost Humanity — P07 / emploi — EXP-01 v1

**Décision A. EXP-01 est bloqué avant exécution.** La règle de vacance disputée n’est pas ratifiable sur les pièces disponibles. Le delta consomme G4 v1 et conserve le garde-fou G4-D04 dans sa portée ratifiée. G4 classe l’ouverture comme `BLOCKS_ACTIVATION`. P11 peut garder l’emploi au catalogue et poursuivre les dispositions indépendantes.

## Référence et autorité

| Élément | Source et périmètre |
| --- | --- |
| Mandat | EXP-01, propriétaire **P07 + propriétaire de l’emploi**. G4 v1 scellé au commit `61d00c0d6e946a4047dae414fa35951419aeda2a`, reçu P10 à `a16c7b633a36636413e32075dd2dc3dc336402ed`. |
| UID d’offre | `p02:61036a79ac3ab647`, `35a:variables:ville.emplois_offerts[competence]`, G2 v2 au commit `94fd654febe73f0c54c094fbd17e37aec80f8662`. Domaine source « Ensemble de postes avec conditions, moyens et candidature ». Rôle de lecture M22. Producteur ou contexte initial à lier. |
| Ports autorisés | `social.job_join \| admission \| capacité \| commit` selon EXP-01. G4-D04 porte sur `social.job_join`, l’admission et le commit d’emploi dans le domaine éprouvé. |
| Autorités contractuelles | G1R `6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa` sépare droits, autorité logique de commit par clé et intervalle, et traitement sémantique de la contention avant commit. Le registre G2 indique un propriétaire candidat territorial ou opérateur de service. L’autorité d’emploi effective reste à lier. |
| Primitive | P07 v2 consigne `SocialWorld._apply_input` comme propriétaire **de fixture** au profil historique `9307df90f0258ccb39aae0e8c9f38f76b7b0dd29`. L’UID d’action d’instance reste absent, de même que les autorités d’instance d’admission, de capacité et de commit. |
| Préférence métier | La recherche ciblée dans G4, P07, P09, les sources contractuelles et Notion n’a pas retrouvé de politique d’instance versionnée ni de règle d’égalité. PREF-01 reste ouverte. Le code historique vérifie l’éligibilité locale et traite les entrées dues par identifiant technique. P10 écarte cet ordre comme règle métier. |

## Témoins préservés

- **Positif historique.** P09 relit une candidature unique admise à l’admission P07 v2, au tick 1. Cette preuve porte sur l’admission.
- **Négatif historique.** P07 v2 et P09 conservent les deux ordres de la même vacance disputée. Les deux sont refusés à l’identique, avec état inchangé et horloge au tick 0.
- **Échec historique d’invariance.** La permutation des noms de transport du chemin SocialWorld historique fait passer le gagnant de `person-0002` à `person-0003`. Le contrôle publié est marqué réussi parce qu’il reproduit le contre-exemple. L’invariance de la vacance échoue.
- Les deux références de preuve de la ligne EXP-01 et les quatre de G4-D04 ont été vérifiées en taille et SHA-256. Le verrou conserve les commits, chemins et blobs. Les trois pièces historiques recopiées sont identiques octet pour octet aux sources épinglées. La trace étendue P09 reste accessible à son commit d’origine.

Le [préenregistrement](preregistration.md) fixe le discriminant et les rejets avant tout essai. Le [reçu de porte](gate_receipt.json) enregistre **NOT_RUN**, zéro nouvelle trace et zéro séance humaine. La [décision](decision_register.jsonl) précise les conditions de réouverture. Les relais [P10](handoffs/P10.json) et [P11](handoffs/P11.json) portent l’état du delta. Le reçu de publication de l’orchestrateur est conservé à part du paquet scellé.
