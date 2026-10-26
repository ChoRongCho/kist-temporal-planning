"""Load the bundled modified UP package independently of sibling repositories."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
VENDOR_ROOT = PROJECT_ROOT / "vendor"
UP_PACKAGE = VENDOR_ROOT / "unified_planning"
sys.path.insert(0, str(VENDOR_ROOT))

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
