"""Run this baseline on the common temporal execution model."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT.parent / "00_changmin"))
sys.path.insert(0, str(PROJECT.parent.parent))
from baseline_common.cli import main
from rae_upom import RAEUPOMPlanner

if __name__ == "__main__":
    raise SystemExit(main('rae_upom', PROJECT, RAEUPOMPlanner))
