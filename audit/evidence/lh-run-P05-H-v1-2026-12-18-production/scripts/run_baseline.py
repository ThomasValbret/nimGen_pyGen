"""Run the pinned worldfit test suite from the checked-out input directory."""
import subprocess
import sys
from pathlib import Path


if __name__ == "__main__":
    baseline = Path(sys.argv[1]).resolve(strict=True)
    raise SystemExit(subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-v", "-s", "tests"],
        cwd=baseline, check=False,
    ).returncode)
