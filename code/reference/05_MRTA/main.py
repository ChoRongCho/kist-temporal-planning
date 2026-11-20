"""Python MRTA: common temporal input, or --native for the original JSON schema."""
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT.parent.parent))
from baseline_common.cli import main as common_main
from mrta_native import main as native_main
from mrta_native.temporal_adapter import execute
from mrta_python.cli import main as python_main

if __name__ == "__main__":
    if '--reference' in sys.argv:
        sys.argv.remove('--reference')
        raise SystemExit(native_main())
    if '--native' in sys.argv:
        sys.argv.remove('--native')
        raise SystemExit(python_main())
    raise SystemExit(common_main('mrta', PROJECT, executor=execute))
