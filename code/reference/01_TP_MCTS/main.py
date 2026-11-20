"""Read the shared code/data PDDL bundle and execute the original TP-MCTS.

Only the input CLI and measurement wrapper are shared with 00_changmin.
Compilation, MDP, MCTS, PTRPG, STN and online planning come from this folder's
unmodified unified_planning package, selected before any UP imports occur.
"""
import importlib.util
import os
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parent
MODULAR = PROJECT.parent / '00_changmin'
sys.path.insert(0, str(PROJECT.parent.parent))
if __name__ == '__main__' and any(flag in sys.argv for flag in ('--check-input', '--scenario')):
    from baseline_common.cli import main as check_main
    raise SystemExit(check_main('tp_mcts', PROJECT))
os.environ['KIST_TP_BACKEND'] = 'reference'
sys.path.insert(0, str(MODULAR))
spec = importlib.util.spec_from_file_location('_kist_reference_input_cli', MODULAR/'main.py')
entry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(entry)

if __name__ == '__main__':
    raise SystemExit(entry.main(reference=True))
