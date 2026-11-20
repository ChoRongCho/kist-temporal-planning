"""Common temporal input by default; --native selects the paper's ATS/NBA JSON."""
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT.parent.parent))
from baseline_common.cli import main as common_main
from pdts_ipdts.cli import main as native_main
from pdts_ipdts.temporal_adapter import PDTSGraphPlanner

if __name__ == "__main__":
    if '--native' in sys.argv:
        sys.argv.remove('--native')
        raise SystemExit(native_main())
    raise SystemExit(common_main('pdts_ipdts', PROJECT, PDTSGraphPlanner))
