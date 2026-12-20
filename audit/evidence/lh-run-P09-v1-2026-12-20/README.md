# Lost Humanity — P09 — Expériences intégrées et réfutation — v1 — 2026-12-20

**G3 PARTIAL · exécution technique PASS_SCOPED.** Onze groupes totalisent 3 005 contrôles de fixture. Le relais P10 associe chaque décision à son domaine, à une preuve et à un critère de révision. [Mandat §12](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3) · [Porte G3](gate_receipt.json) · [Relais P10](handoffs/P10.json)

| Dépôt | Contenu |
|---|---|
| [Passe 1](analysis_pass1.md) et [provenance](analysis_pass1.provenance.json) | Texte intégral tel que transmis par l’utilisateur, deux noms et une même empreinte. Les tables conservent leur restitution à plat. |
| [Préenregistrement](preregistration.json), [verrou](input_lock.json) et [manifeste d’expérience](experiment_manifest.json) | Graines, contrats, critères, programme et entrées détachées par SHA. |
| [Résultats bruts](evidence/raw), [rejeux des lots](evidence/owner_replays), [métriques](campaign_metrics.csv) et [reçus d’invariants](invariant_receipts.json) | États et traces, bases SQLite contrôlables, mesures horodatées et oracles qui détectent les mutations. Le [rejeu P07 v2](evidence/p07-v2-addendum) est compté séparément. |
| [Couverture par UID](coverage_by_item.csv) et [par couche](coverage_by_layer.csv) | 3 632 UID dont 158 fiches protégées. 19 ancrages de ports de fixture. |
| [Résultats](benchmark_summary.md), [contre-exemples](counterexamples.jsonl), [ouvertures](unresolved.md) et [tentatives](evidence/attempts) | Comparateurs, limites, échecs et conditions de reprise. |

## Reproduire sur un checkout neuf

Depuis un répertoire neuf en Bash, le script ci-dessous récupère le paquet et la CLI à des références distinctes. Le bundle Git fournit les commits du harnais, y compris le préenregistrement antérieur aux mesures. Le reçu de publication indique le SHA exact du paquet à employer pour une reproduction épinglée. Les preuves de vérification distante sont sous `audit/orchestrator-receipts/P09-v1-2026-12-20/` sur la branche dédiée.

```bash
git init -q checkout
git -C checkout remote add origin https://github.com/ThomasValbret/nimGen_pyGen.git
git -C checkout fetch --depth=1 origin audit/lh-run-P09-v1-2026-12-20
git -C checkout checkout --detach FETCH_HEAD
package="$PWD/checkout/audit/evidence/lh-run-P09-v1-2026-12-20"
git -C checkout fetch --depth=1 origin ba70ba3ffc697fbdaaebcec69f54d598b99a8665
git -C checkout worktree add --detach "$PWD/orchestrator" FETCH_HEAD
git -C orchestrator fetch "$package/evidence/harness.bundle" refs/heads/p09-campaign-source
replay="$PWD/replay"
replay_p07="$PWD/replay-p07"
approval="$(sha256sum "$package/evidence/recipe.json" | cut -d ' ' -f1)"
p07_recipe="$package/evidence/p07-v2-addendum/recipe.json"
p07_approval="$(sha256sum "$p07_recipe" | cut -d ' ' -f1)"
(
    cd orchestrator
    python -B audit/orchestrator/lh.py run "$package/evidence/recipe.json" "$approval" "$replay"
    python -B audit/orchestrator/lh.py run "$p07_recipe" "$p07_approval" "$replay_p07"
)
python -B "$package/scripts/verify_campaign.py" "$package" "$replay/work/evidence" "$replay_p07/work"
```

Le contrôle indépendant compare les résultats normalisés, les bases SQLite au niveau logique, les traces et les pièces de rejeu amont. Les durées et mesures mémoire sont propres à chaque exécution.
