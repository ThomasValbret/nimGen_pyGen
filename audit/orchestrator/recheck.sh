#!/bin/sh
# Reprise documentaire uniquement. Les tests de run utilisent des fixtures.
set -eu
cd "$(dirname "$0")"
scratch=$(mktemp -d)
echo "Dossier de reprise $scratch"
python -V
nim -v
python -B -m unittest -v
python -B lh.py recover "$scratch/recovery"
cmp controle/recovery.json "$scratch/recovery/recovery.json"
cmp controle/replay.txt "$scratch/recovery/replay.txt"
python -B lh.py prepare example.json "$scratch/technical02" > "$scratch/prepare.json"
cmp controle/prepare.json "$scratch/prepare.json"
cmp controle/transfer_manifest.json "$scratch/technical02/LH_P05-A_input_manifest_v1.json"
cmp controle/input_lock.json "$scratch/technical02/LH_P05-A_input_lock_v1.json"
python -B lh.py verify-inputs "$scratch/technical02"
python -B lh.py plan P05-B > "$scratch/plan.json"
cmp controle/plan_P05-B.json "$scratch/plan.json"
echo "Reprise conforme"
