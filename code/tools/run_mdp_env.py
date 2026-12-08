"""Fully observed temporal environment entry point; settings live in run/."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '02_pomcp'))
from pomcp_cpp.env_runner import main

if __name__ == '__main__':
    sys.exit(main('full'))
