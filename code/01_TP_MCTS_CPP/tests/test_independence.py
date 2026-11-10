"""The C++ folder must run without the original Python planner folder."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PLANNER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLANNER))
from tp_mcts_cpp.cpp_backend import binary_info

AVAILABLE = os.access(os.environ.get("TP_MCTS_CPP_BINARY", PLANNER / "build/tp_mcts"), os.X_OK)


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
            problems = root / "benchmark/matchcellar"
            problems.mkdir(parents=True)
            for name in ("domain.pddl", "p1.pddl"):
                shutil.copyfile(PLANNER.parents[1] / "benchmark/matchcellar" / name, problems / name)
            self.assertEqual(list((root / "code").iterdir()), [copied])
            environment = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "TP_MCTS_CPP_BINARY")}
            code = '''
import pathlib, sys
sys.path.insert(0, str(pathlib.Path.cwd()))
from tp_mcts_cpp.pddl_runner import main
status = main(["--problem", "../../benchmark/matchcellar/p1.pddl", "--search-iterations", "64"])
for module in tuple(sys.modules.values()):
    path = getattr(module, "__file__", "") or ""
    assert "01_TP_MCTS" not in path, path
raise SystemExit(status)
'''
            result = subprocess.run([sys.executable, "-B", "-c", code], cwd=copied,
                                    env=environment, capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads((root / "asset/results/tp_mcts/matchcellar/p1/seed_0/result.json").read_text())
            self.assertEqual(report["status"], "solved")
            self.assertEqual(report["makespan"], 6)
