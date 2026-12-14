# P01 — Fondations sémantiques (candidat 0.1)

P01 du [mandat](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3). G1 **PARTIAL** : dossier complet, arbitrages non ratifiés, conformité moteur non démontrée. Baseline moteur 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29; livraison P00 29e4256a43a9b78732efafb7d8b8f53d6d5627bd. Aucun changement du code de production, de main ni des registres historiques.

## Livrables

- [Comparaison des contrats](semantic_contracts.md) — 14 familles, 52 alternatives ; exigences, critères, coûts/risques, options et réfutations.
- [Contrat épistémique](epistemic_contract.md) — faits/croyances/prévisions/latents, indépendance de la lecture passive, R0/R1/R2.
- [Invariants et exemples](invariants.json) — 29 prédicats candidats, 129 cas.
- [Identité/autorité](identity_and_authority.schema.json) et [transition](transition_contract.schema.json) — formats logiques d'échange, pas choix du stockage.
- [Arbitrages](decision_candidates.csv) — A01–A20 non ratifiés ; deux acquis antérieurs D de portée limitée.
- [Manifeste](source_manifest.json), [porte G1](gate_receipt.json), [reçu oracle](reference_oracle_receipt.json), [sondes baseline](baseline_probes.json).

## Réexécution

```sh
node audit/P01/run_invariants.mjs
python -m pip install jsonschema
python audit/P01/validate_schemas.py
python -B audit/P01/probe_baseline.py /path/to/Lost_Humanity_P00_preuves_2026-12-14.zip
```

Le test de référence a réellement été exécuté dans un isolate JS/V8 sur les 129 cas (40 PASS attendus, 86 FAIL attendus, 3 OPEN attendus, zéro divergence après correction). Le lanceur Node autonome est fourni mais n'a pas été invoqué dans cet environnement. Les 8 exemples de schéma ont donné 8 verdicts attendus sur un interpréteur JS limité aux mots-clés employés ; la validation standard Draft 2020-12 via jsonschema n'a pas été réexécutée. Les quatre sondes Python ont réellement été exécutées dans une copie temporaire, avec contrôle d'intégrité et conservation des sources.

## Limites d'interprétation

Un PASS sur une fixture ne prouve ni la nécessité ni la suffisance universelle du prédicat ; l'oracle ne reçoit pas encore de traces via un adaptateur moteur. Une assertion déclarée dans un reçu n'est pas une preuve sans vérification de la trace. I08 illustre une période de validité fermée connue ; pour un fait initialement sans date de fin, la clôture effective résulte d'un événement ultérieur, jamais d'une modification rétroactive du fait enregistré. I07 porte sur des ancrages d'identité persistants, non sur la matérialisation de tous les individus. I03 conserve les obligations lors d'un transfert sans extinction légitime. Une extinction contractuelle doit être un événement explicite. I28 utilise une distance illustrative et des seuils synthétiques, non une tolérance ratifiée ni une campagne statistique. I29 ne transforme pas deux chemins d'accès à une même variable en deux facteurs causalement distincts.

P02 peut préparer les familles, références, preuves et hypothèses sous contrats candidats, mais ne doit pas inscrire de nouveaux D ni figer une ontologie ou architecture avant arbitrage. Les essais suivants doivent fournir les seuils et témoins manquants.
