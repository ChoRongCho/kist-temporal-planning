import argparse
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from python.execution import experiment_selection as selection, yaml_runner


class ExperimentSelectionTest(unittest.TestCase):
    def test_each_active_mdp_heuristic_has_one_source_file(self):
        folder = Path(__file__).resolve().parents[2] / "src/heuristic"
        expected = [name.removeprefix("variant:") for name in selection.REGISTERED["mdp"]]
        sources = {name: f"{index:02d}_{name}" for index, name in enumerate(expected, 1)}
        self.assertEqual({source.stem for source in folder.glob("*.cc")}, {*sources.values(), "heuristic"})
        self.assertTrue((folder / "README.md").is_file())
        self.assertFalse((folder / "heuristic.h").exists())
        self.assertTrue(all(entry.is_file() and (entry.suffix in {".cc", ".h"} or entry.name == "README.md")
                            for entry in folder.iterdir()))
        for name, stem in sources.items():
            with self.subTest(name=name):
                source = (folder / f"{stem}.cc").read_text()
                self.assertNotRegex(source, r"(?m)^\s*#\s*include\b")
                self.assertNotRegex(source, r"ReferencePlanner|optic-reference/|til-reference/")
                siblings = "|".join(re.escape(other) for other in expected if other != name)
                self.assertNotRegex(source, rf"\b(?:{siblings})\s*::")
        manager = (folder / "heuristic.cc").read_text()
        self.assertCountEqual(re.findall(r'^#include "([^"/]+)\.cc"$', manager, re.MULTILINE), sources.values())
        main = (folder.parent / "main.cc").read_text()
        self.assertEqual(re.findall(r'^#include "heuristic/([^"]+)"$', main, re.MULTILINE), ["heuristic.cc"])

    def test_ranges_and_stage_catalogs(self):
        parser = argparse.ArgumentParser()
        self.assertEqual(selection.selected_seeds(parser, ["1-10"]), list(range(1, 11)))
        self.assertEqual(selection.selected_seeds(parser, ["0", "2-10", "13"]), [0, *range(2, 11), 13])
        self.assertEqual(selection.selected_seeds(parser, ["1", "2", "3"]), [1, 2, 3])
        for stage in selection.REGISTERED:
            result = selection.selected_heuristics(parser, stage, ["all"])
            self.assertEqual(result, list(selection.STANDARD_HEURISTICS))
            self.assertEqual(len(result), len(set(result)))
            self.assertEqual(selection.selected_heuristics(parser, stage, ["til_relaxed", "til_relaxed_mod"]),
                             ["til_relaxed", "til_relaxed_mod"])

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
