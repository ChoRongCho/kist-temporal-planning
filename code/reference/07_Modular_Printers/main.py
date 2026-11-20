"""Validate the common input, while retaining the explicit implementation hold."""
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT.parent.parent))
from baseline_common.cli import main

if __name__ == '__main__':
    raise SystemExit(main('modular_printers', PROJECT))
