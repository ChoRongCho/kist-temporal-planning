"""Partially observed temporal environment entry point; no planner is selected."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '02_pomcp'))
from pomcp_cpp.env_runner import main

if __name__ == '__main__':
    sys.exit(main('partial'))
