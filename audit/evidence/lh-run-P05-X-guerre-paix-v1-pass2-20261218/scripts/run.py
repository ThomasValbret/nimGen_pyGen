"""Point d'entrée de la recette approuvée, sans accès réseau."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
commands = [
    ["-B", "-m", "unittest", "discover", "-v", "-s", "tests"],
    ["-B", "scripts/campaign.py", "../results.json"],
    ["-B", "scripts/campaign.py", "../replay.json"],
]
for args in commands:
    subprocess.run([sys.executable, *args], cwd=root, check=True)
if (root.parent / "results.json").read_bytes() != (root.parent / "replay.json").read_bytes():
    raise RuntimeError("Écart binaire sur le rejeu")
print("Rejeu identique octet pour octet")
