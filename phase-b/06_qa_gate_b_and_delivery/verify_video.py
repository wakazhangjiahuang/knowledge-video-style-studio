#!/usr/bin/env python3
"""Run the shared delivery validator from the Stage B directory."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    main = Path(__file__).resolve().parents[2] / "scripts" / "verify_video.py"
    sys.exit(subprocess.call([sys.executable, str(main), *sys.argv[1:]]))
