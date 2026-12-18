# P03-R v1 — G1R and P04–P11 interfaces

Gate: PARTIAL (scoped logical ratification and structural reconciliation delivered, not a production certificate).

Read `reconciliation_report.md`, `decision_register.jsonl`, `G1R/KEEP.json`, `gate_receipt.json`, `source_manifest.json`, `handoff.json` and the manifest. Each original source commit remains independently addressable. No main merge. Archive-specific unmatched files are documented, not imputed.

## Reproduction
With Node.js, run from repository root:

```sh
node audit/P03_reconciliation/v1/scripts/reference_boundary.mjs /path/to/immutable/interface_probe_receipt.json
```
The fixture is `audit/P03_b/b2_2/interface_probe_receipt.json` at commit 080ee489282d1237e1f4dea136e9004da2dd7564. The 54 tests are synthetic boundary checks. The extra revalidation flag is an explicit reference extension: flagged pending reads cannot be executed before scheduler revalidation; no runtime scheduler is implemented here. Historical b2 schemas are not retroactively edited.

Read `scripts/reconcile_structural.mjs` for the structural reconciliation algorithm and exact input paths; `structural_reconciliation_receipt.json` records the execution. `source_manifest.json` and `evidence_refs.json` pin the original evidence. P04–P11 consume the handoff documents. Do not equate numeric phase with phase name; do not silently migrate RNG. Respect open authority, adaptation, selection, D3, R2 and human validation gates.
