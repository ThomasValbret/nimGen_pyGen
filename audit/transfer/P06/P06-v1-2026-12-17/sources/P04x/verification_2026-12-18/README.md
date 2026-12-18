# P04x — vérification de la publication du 18 décembre 2026

Le rapport original compte 19 869 octets. Ses deux copies Git et les exemplaires des ZIP G1R et d’entrées P04 portent le même SHA-256 `539a719c1cf814426e707be3f0d4daf4352c64f56bdbc4ef121882e866cba491`. [Rapport exact](../analysis_pass1.md) · [Rapport sous son nom de remise](../LH_P04x_contre-expertise-multiscalaire_analysis_pass1_v1_2026-12-15.md)

La reconstruction G1R X01r–X15r est intégralement disponible à son chemin historique. Le clone authentifié confirme le SHA-256 du ZIP, les CRC des 33 entrées, les 32 empreintes du manifeste et l’identité des 33 fichiers publiés. Les contrôles incluent les cinq archives imbriquées, les 332 fichiers G2 v2 comparés à Git, les quatre parties et les 47 pièces du manifeste G1R, ainsi que les deux reçus de publication successifs. [ZIP G1R](../archives/Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip) · [Scripts et preuves brutes G1R](../reconstruction_G1R_2026-12-15/) · [Journal d’intégrité](logs/integrity.json)

Le ZIP brut X01–X15 `Lost_Humanity_P04x_2026-12-15.zip` reste irrécupéré. Son SHA-256 attendu est `f19d2e61a53ef0e8231a3effba56d8026e06420b63da0ae9123b0a1be3519f71`. Les fichiers accessibles et l’historique Git n’ont livré aucun exemplaire. L’accès au fil producteur a échoué depuis le navigateur Cloud. Si le téléchargement fonctionne dans le fil d’origine, ce ZIP est la seule pièce à transférer. [Recherche du ZIP](logs/original_archive_search.json) · [Accès aux sources](logs/source_access.json)

Qualification scientifique historique **PARTIAL**. R2 et D3 restent ouverts. Le contrôle concerne l’intégrité documentaire et la publication. Le verrou et le handoff documentent les références KEEP pour la simulation et le jeu. [Verrou](input_lock.json) · [Reçu de contrôle](gate_receipt.json) · [Handoff](handoff.json) · [Reçu de publication](publication_receipt.json)

## Vérification des octets

Depuis la racine d’un clone authentifié contenant les commits du verrou, extraire le commit de contrôle de l’orchestrateur dans un worktree séparé. Exécuter le vérificateur avec Python 3.11+.

```sh
parent=audit/P04x/verification_2026-12-18
python -B "$parent/scripts/verify_p04x.py" "$parent/input_lock.json" \
  --orchestrator /chemin/du/worktree/audit/orchestrator
```
