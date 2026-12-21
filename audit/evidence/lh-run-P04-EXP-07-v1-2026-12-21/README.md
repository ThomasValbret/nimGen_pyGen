# Lost Humanity — P04/P04x — EXP-07 v1

**A · Bloqué avant essai. R2 reste ouvert pour la classe d’intervention à établir.** Le détail reste la représentation admissible à cette frontière. G4 classe l’ouverture comme `BLOCKS_ACTIVATION` et `BLOCKS_VALIDATION`. P11 peut sélectionner le mécanisme et les ancres dans leurs dispositions actuelles. La compaction reste différée.

## Mandat et liaisons

P04/P04x et les propriétaires du mécanisme doivent comparer la référence détaillée et deux micro-états à marges égales soumis à la même action, avec promotion, démotion et coupure. P10 cite comme exemple un mandat et une compétence qui conditionnent le même service pendant un transfert. Le choix de la classe requise et la liaison de l’instance restent à établir. [G4 v1 et ligne EXP-07](https://github.com/ThomasValbret/nimGen_pyGen/blob/61d00c0d6e946a4047dae414fa35951419aeda2a/audit/evidence/lh-run-P10-v1-2026-12-21/unresolved_experiments.csv) · [Mandat exact](sources/G4-EXP-07-mandat.md)

| UID G2 | Ancre | Ports historiques de la matrice G4 |
| --- | --- | --- |
| `p02:0e51afcfd1890036` | `commun.engagements` | `F.delivery`, `F.reserve` |
| `p02:fb958233a4dcb932` | `extension.registre_localisation_garde[objet]` | `H.advance`, `H.dispatch` |
| `p02:4480fbe28c4f44fd` | `individu.competence_effective[competence]`, UID protégé P01-D02 | `B.learning` |
| `p02:ae008fee71b920e4` | `commun.mandats` | `G.right` |
| `p02:64f91b4de9186f2a` | `35h:instrument:I10`, audit sans autorité d’écriture sur le monde | Instrumentation |

Les ports du discriminant sont **projection, raffinement, transfert, ancres et I10**. G1R exige une seule autorité logique de commit et une seule représentation comptée par clé et intervalle, des liaisons versionnées et un transfert atomique d’autorité et de résidu disjoint. Le checkpoint préserve les ancres, faits engagés, obligations, échéances, bilans et occurrences ainsi que les versions et l’état résiduel des hazards applicables. L’instrument I10 du catalogue observe la fidélité R0/R1/R2. L’invariant I10 de G1R porte sur la compatibilité des réalisations latentes avec leur domaine, les contraintes jointes et les engagements. Les ancrages de fixture ne lient aucune autorité d’instance. [Matrice G4](sources/G4-UIDs.json) · [Contrats G2](sources/G2-contrats-UID.jsonl) · [Contrat de résolution G1R](https://github.com/ThomasValbret/nimGen_pyGen/blob/6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa/audit/P03_reconciliation/v1/contracts/resolution_handoff.json)

## Prémisses et arbitrage

Les sources consultées laissent ouverts la classe effectivement requise et ses bornes, la version du profil exploitable et les autorités d’instance, la loi d’action et la politique de promotion/démotion, les observables joints et les marges justifiées d’équivalence. Le DAG de P11 place EXP-07 après `P11-ENGINE-01`. Le lot est déclaré non exécuté dans P11 v1 et sa branche d’implémentation n’apparaît pas dans les têtes distantes consultées. La préférence métier éventuelle à sourcer est la règle du mécanisme choisi, par exemple la garde d’admission et la continuité d’un service pendant le transfert. Aucune des préférences numérotées PREF-01 à PREF-03 n’est rattachée à EXP-07 par G4. [Prémisses](evidence/prerequisites.json) · [DAG P11](sources/P11-EXP-07-DAG.json)

## Témoins et résultats historiques

- **Positif et contre-exemple P04.** La partition DTMC conserve exactement la probabilité de B dans le régime de base. Après un pas, sous la même intervention, deux états du même bloc donnent respectivement 1/4 et 1/5, avec un contraste par rapport à la base de 0,05 et 0. Le brut est la preuve épinglée par P10. [Résultats bruts](evidence/historical/P04-lumpability.json)
- **Transfert P04.** Le témoin multiclés de référence conserve les engagements et les quantités. Les contrôles négatifs couvrent notamment une clé absente, une version périmée et l’ancien chemin qui accepte un rattachement incompatible. La trace du pilote v1 et son incident conservent le cas de borne de validité nulle, rejeté par G1R malgré les contrôles internes réussis. [Témoin multiclés](evidence/historical/P04-multi_key_receipt.json) · [Incident v1](evidence/historical/P04-v1-pilot-incident.md)
- **Reconstruction P04x.** Les bruts X01r–X15r et le reçu sont conservés avec leurs empreintes. X15r compare des trajectoires détaillées, des comptes joints et des marges sur sa chaîne de test. Les écarts incluent du bruit de Monte-Carlo et ne fournissent aucun budget R2. Le premier échec de chemin d’entrée reste lié au script historique publié. [Bruts](evidence/historical/P04x-all_results_reconstruction.json) · [Reçu](evidence/historical/P04x-execution_receipt.json) · [Script de la tentative échouée](https://github.com/ThomasValbret/nimGen_pyGen/blob/432b6629727075314d3c171910e23dd19ebcdd40/audit/P04x/reconstruction_G1R_2026-12-15/evidence/run_campaign_initial_failed.py)
- **Ouverture P09.** La seconde preuve P10 fixe la condition de clôture et garde les projections exactes historiques dans leur périmètre. [Ouvertures transmises à P10](evidence/historical/P09-unresolved.md)

Le [préenregistrement](preregistration.md) fixe le discriminant et ses critères structurels de rejet. Les marges quantitatives et l’oracle d’instance restent à verrouiller avant ouverture des résultats. Le [reçu](gate_receipt.json) consigne zéro essai et zéro résultat brut nouveau. La [décision](decision_register.jsonl) conserve G1R, P04-V2-D01/D02 et la portée éprouvée de G4-D03. Les relais [P10](handoffs/P10.json) et [P11](handoffs/P11.json) portent l’état du complément.
