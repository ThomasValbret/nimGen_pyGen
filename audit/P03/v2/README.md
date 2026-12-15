# Lost Humanity — P03 v2 (isolated candidate)
Inputs: G1 0588e041a21edd2d6e39085c030ea6800ec1dd18, G2 94fd654febe73f0c54c094fbd17e37aec80f8662; main observed 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29. **PARTIAL**. No production changes. Read decision_P03.md then research_P03.md; machine contracts numeric_rng_protocol.json, mechanism_scheduler_matrix.json and interfaces/. No ratification.

Reproduce from repository checkout, with Python 3.12+ and jsonschema 4.26 (only build_contracts.py needs it).
```sh
cd audit/P03/v2
sha256sum -c preregistration.sha256
sha256sum -c preexecution_code.sha256
sha256sum -c vector_preexecution.sha256
python run_campaign.py
python run_vectors.py
python build_contracts.py
```
Run in a new worktree or copy if preserving published measurement output. Timings nondeterministic; state/trace hashes should match for same profile. Runtime vector test obtains legacy runtime.py by relative path; build verifies exact G1 schema and M40 IDs from branch parents. To reproduce using external scratch with downloaded files, keep sibling inputs/ as in original campaign. Baseline default parameters and source fingerprints in source_manifest.json. Results in out/, logs at root. The test_vectors.json mirrors out/vectors.json at delivery. D1/D2 scoped, D3 open. Preregistered metrics and limitations in preregistration.json. Requirements of consumers detailed in interfaces; no schema migration of historical data. Measured values not a production speed guarantee.
