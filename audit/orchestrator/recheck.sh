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
python -B - "$scratch/recovery/recovery.json" <<'PYTHON'
import sys
from pathlib import Path
import core

historical = core.read(Path("controle/recovery.json"))
current = core.read(Path(sys.argv[1]))
for key in ("A", "P04v2"):
    core.require(current[key] == historical[key], key)
core.require(current["B"]["sha"] == core.B, "SHA P05-B")
core.require(current["B"]["verified"] == core.B_RECEIPT["verified_manifest_entries"],
             "Nombre de fichiers P05-B")
PYTHON
cmp controle/replay.txt "$scratch/recovery/replay.txt"
python -B lh.py prepare example.json "$scratch/technical02" > "$scratch/prepare.json"
cmp controle/prepare.json "$scratch/prepare.json"
cmp controle/transfer_manifest.json "$scratch/technical02/LH_P05-A_input_manifest_v1.json"
cmp controle/input_lock.json "$scratch/technical02/LH_P05-A_input_lock_v1.json"
python -B lh.py verify-inputs "$scratch/technical02"
python -B lh.py plan P05-B > "$scratch/plan.json"
test "$(cat "$scratch/plan.json")" = "{}"
echo "Reprise conforme"
