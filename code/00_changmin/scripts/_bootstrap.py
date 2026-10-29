"""Load the bundled modified UP package independently of sibling repositories."""

import sys
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
VENDOR_ROOT = PROJECT_ROOT / "vendor"
backend = os.environ.get("KIST_TP_BACKEND", "modular")
if backend not in {"modular", "reference"}:
    raise ImportError("KIST_TP_BACKEND must be modular or reference")
UP_ROOT = PROJECT_ROOT.parent / "01_TP_MCTS" if backend == "reference" else VENDOR_ROOT
UP_PACKAGE = UP_ROOT / "unified_planning"
sys.path.insert(0, str(UP_ROOT))

# The upstream package imports its experiment parser on import. Its arguments
# are unrelated to our CLI, so import it once with an empty argument list.
saved_argv = sys.argv
try:
    sys.argv = [sys.argv[0]]
    import unified_planning as up
finally:
    sys.argv = saved_argv

if not Path(up.__file__).resolve().is_relative_to(UP_PACKAGE.resolve()):
    raise ImportError("A different unified_planning package was already imported; start a fresh process")
