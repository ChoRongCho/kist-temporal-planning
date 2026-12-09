import argparse
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tp_mcts_cpp import experiment_selection as selection, yaml_runner


class ExperimentSelectionTest(unittest.TestCase):
    def test_ranges_and_stage_catalogs(self):
        parser = argparse.ArgumentParser()
        self.assertEqual(selection.selected_seeds(parser, ["1-10"]), list(range(1, 11)))
        self.assertEqual(selection.selected_seeds(parser, ["0", "2-10", "13"]), [0, *range(2, 11), 13])
        self.assertEqual(selection.selected_seeds(parser, ["1", "2", "3"]), [1, 2, 3])
        for stage, names in selection.REGISTERED.items():
            result = selection.selected_heuristics(parser, stage, ["all"])
            self.assertEqual(result, list(names))
            self.assertEqual(len(result), len(set(result)))

    def test_bad_seeds_are_rejected_before_execution(self):
        parser = argparse.ArgumentParser()
        for tokens in (["3-1"], ["-1"], [""], ["1--3"], ["1-3", "2"], [str(2**64)]):
            with self.subTest(tokens=tokens), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                selection.selected_seeds(parser, tokens)

    def test_random_draw_and_per_combination_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = root / "benchmark/02_mdp/01_tomato/instance"
            inputs.mkdir(parents=True)
            (inputs / "p1.yaml").touch()
            output = root / "result"
            with patch.object(yaml_runner, "ROOT", root), redirect_stdout(io.StringIO()), \
                 patch.object(selection.secrets, "randbits", side_effect=[2, 42]) as draw, \
                 patch.object(yaml_runner, "run_one", return_value={"status": "input_checked"}) as run_one:
                status = yaml_runner.main(["--benchmarks", "1", "--check-input", "--output", str(output),
                                          "--heuristics", "ptrpg", "legacy:optic", "--seeds", "random", "2-3"])
            self.assertEqual(status, 0)
            self.assertEqual(draw.call_count, 2)  # The first draw collides with an explicit seed.
            expected = [(h, s, output / f"seed{s}" / h / "tomato_fo/p1")
                        for h in ("ptrpg", "legacy:optic") for s in (42, 2, 3)]
            actual = [(call.args[0].heuristic, call.args[0].seed, call.args[3]) for call in run_one.call_args_list]
            self.assertEqual(actual, expected)
            settings = json.loads((output / "summary.json").read_text())["settings"]
            self.assertEqual(settings["seeds"], [42, 2, 3])
