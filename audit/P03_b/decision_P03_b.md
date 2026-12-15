# P03-b2 — arbitrages candidats, aucun D nouveau
| ID | Recommandation R ou arbitrage A | Preuves et réfutation |
|---|---|---|
| R03-01 | Choisir le moteur par contrat et profil de charge | B01/B02/B06 et scaling ; réfuter par traces/erreurs/coûts sur mêmes lois, pas d'hybride obligatoire |
| R03-02 | Temps canonique entier et phases ; calendrier versionné | B06, DST ; quantum et politique de calendriers A, démontrer absence de seuil sauté et overflow |
| R03-03 | Arbitrage sémantique et commit atomique | B03/B07 ; témoin naïf et recette historique réfutés ; tester équité, vrais conflits d'écriture |
| R03-04 | Numérique par domaine | float/fixe/rationnel/Decimal mesurés ; préserver exacts, erreur bornée pour continus ; profil final A15 |
| R03-05 | RNG adressée avec codec typé et domaines séparés | 8 collisions hiérarchiques FNV32 sur 200000, alias int/string FNV/SHA historique ; 5 profils stables sur 5000, coût d'implémentation non universel ; profil final A |
| R03-06 | Persister échéances et hazard résiduel | B05/B06/A03 ; persister aussi âge actif ; R1 partiel, R2 non démontré |
| R03-07 | G2 ports par instance, pas de transfert global d'autorité | 11 UID reliés, 223 hors circuits, 29 invariants qualifiés |
| A03-08 | Portabilité D3, budget de précision et équité | Python/V8 20 vecteurs FNV seulement ; aucune certification Nim ou multiplateforme |
Les invariants candidats G1 ne sont pas ratifiés. Aucun seuil d'acceptation ajouté après résultat.

R03-09 (R) : choisir SSA/Next Reaction ou approximation selon régime et budget d'erreur ; A02 réfute tau-leap 1h comme équivalent sans validation, A01 réfute équilibre instantané universel. A04/A05 renforcent R03-03, pas de certification distribué. Les coûts sont ceux des implémentations testées.
