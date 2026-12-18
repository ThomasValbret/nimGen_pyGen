# Lost Humanity — P04x — récupération et publication

**PARTIAL.** Le manifeste de la campagne de reconstruction G1R et cinq de ses 32 pièces ont été retrouvés à l’octet près. Les copies conservent leurs chemins internes sous `reconstruction_G1R_2026-12-15/`. Le README et le reçu du 15 décembre sont conservés à la racine.

- [Manifeste historique et empreintes des 32 pièces](reconstruction_G1R_2026-12-15/run_manifest.json)
- [Décision de reconstruction](reconstruction_G1R_2026-12-15/decision_P04x.md)
- [Reçu du raccord G2](reconstruction_G1R_2026-12-15/evidence/G2_binding_receipt.json), [reçu d’exécution](reconstruction_G1R_2026-12-15/evidence/execution_receipt.json) et [reçu de rejeu](reconstruction_G1R_2026-12-15/evidence/replay_receipt.json)
- [ZIP G2 v2 exact](reconstruction_G1R_2026-12-15/sources/inputs/G2_v2_nimGen_pyGen_94fd654.zip). SHA-256 conforme au manifeste P04x, CRC valide pour les 385 entrées et concordance des 332 fichiers avec Git. G2 v2 reste épinglé à `94fd654febe73f0c54c094fbd17e37aec80f8662`.
- [Verrou des sources, provenance et liste des pièces manquantes](input_lock.json). G1R reste épinglé à `6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa`. Ses quatre parties de manifeste et ses 47 fichiers sont vérifiés.

## Pièces à transférer

Le ZIP de reconstruction `Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip` (9 812 118 octets, SHA-256 `6690eb4e81c3b85cfbb9e4fb3de36df2068aa488e2b069fe95cac897462d60f6`) est référencé dans le fil producteur P04x. Le reçu historique atteste le CRC et les 32 empreintes de ce ZIP. Dans cette session, le ZIP est inaccessible et ces contrôles n’ont donc pas été répétés.

Un seul transfert de ce ZIP donne accès aux 27 membres encore manquants, notamment les scripts, les données, les résultats bruts de reconstruction et le rapport de recherche exact (`sources/P04x_research_original_report.md`, 19 869 octets, SHA-256 `539a719c1cf814426e707be3f0d4daf4352c64f56bdbc4ef121882e866cba491`). Les deux copies de remise du rapport, dont `analysis_pass1.md`, dépendent de ce transfert.

Le ZIP brut de la campagne originale, SHA-256 annoncé `f19d2e61a53ef0e8231a3effba56d8026e06420b63da0ae9123b0a1be3519f71`, reste introuvable. Les résultats documentés de la reconstruction et les limites R2/D3, seuils et budgets, ports d’instance, calibration empirique et jouabilité conservent leur qualification historique. L’opération a porté sur les pièces et leur intégrité, sans nouvelle campagne.

[Reçu de porte](gate_receipt.json) · [Relais](handoff.json) · [Note Notion](notion_update.md)
