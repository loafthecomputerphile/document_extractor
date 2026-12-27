"""Thin entrypoint for the quick start."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))  # ponytail: src layout without a build backend

from quickstart.app import run  # noqa: E402

if __name__ == "__main__":
    run(ROOT, os.environ.get("VITE_DEV_URL"))
