"""The C++ folder must run without the original Python planner folder."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PLANNER = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PLANNER))
from python.execution.native_session import binary_info

override = os.environ.get("TP_MCTS_CPP_BINARY")
AVAILABLE = any(os.access(path, os.X_OK) for path in (
    (Path(override),) if override else (PLANNER / "build/portable/tp_mcts", PLANNER / "build/tp_mcts")
))


@unittest.skipUnless(AVAILABLE, "Build the C++ executable with CMake first")
class IndependenceTests(unittest.TestCase):
    def test_folder_copy_runs_with_no_original_planner_and_no_pythonpath(self):
        binary, _ = binary_info()
        with tempfile.TemporaryDirectory(prefix="tp-mcts-independent-") as directory:
            root = Path(directory)
            copied = root / "code" / PLANNER.name
            shutil.copytree(PLANNER, copied, ignore=shutil.ignore_patterns("build*", "__pycache__", "tests", "-"))
            (copied / "build").mkdir()
            shutil.copyfile(binary, copied / "build/tp_mcts")
            (copied / "build/tp_mcts").chmod(0o755)
            relative = Path("benchmark/02_mdp/06_prob_match_cellar")
            shutil.copytree(PLANNER.parents[1] / relative, root / relative)
            self.assertEqual(list((root / "code").iterdir()), [copied])
            environment = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "TP_MCTS_CPP_BINARY")}
            code = '''
import pathlib, sys
sys.path.insert(0, str(pathlib.Path.cwd()))
from python.execution.yaml_runner import main
status = main(["--benchmarks", "6", "--instances", "p1", "--check-input", "--output", "result"])
for module in tuple(sys.modules.values()):
    path = getattr(module, "__file__", "") or ""
    assert not any(part in pathlib.Path(path).parts for part in ("02_pomcp", "reference")), path
raise SystemExit(status)
'''
            result = subprocess.run([sys.executable, "-B", "-c", code], cwd=copied,
                                    env=environment, capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads((copied / "result/prob_match_cellar_fo/p1/result.json").read_text())
            self.assertEqual(report["status"], "input_checked")
