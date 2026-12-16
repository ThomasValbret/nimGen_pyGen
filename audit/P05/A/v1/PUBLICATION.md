# Publication P05-A v1

This is a partial transfer of the local executed evidence. All source scripts, preregistration, exact pass-1 report, decision register, production and composition reports, gate receipt and local model comparison are present. The complete local ZIP includes the original generated raw results, per-item scope, per-port mappings, source manifest and model receipts. Do not equate any regenerated proof with the local original.

To regenerate in a fresh directory, clone this private branch, then run:
```sh
BASE="$(pwd)"
cd audit/P05/A/v1
mkdir -p results fixtures recipes
python -m pip install -r requirements.txt
python -B src/scope.py "$BASE"
python -B src/campaign.py "$BASE"
python -B tests/test_composition.py "$BASE"
python -B src/finalize.py "$BASE"
python -B src/make_manifest.py
python -B src/verify_manifest.py --input manifest.json
```
The P04x original/reconstruction archives were not available. No main modifications, empirical certification, or final item selection.
