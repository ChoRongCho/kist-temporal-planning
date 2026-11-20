"""Bridge contracts using hand-constructed plans, not native algorithm results."""
import copy
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from mrta_native import runner


def fixture():
    scenario = json.loads((runner.DATA / runner.DEFAULT_INSTANCE).read_text())
    tasks = copy.deepcopy(scenario["tasks"])
    for i, task in enumerate(tasks):
        task.update(nf=1, na=0 if i == 0 else task["N"])
    agents = copy.deepcopy(scenario["agents"])
    agents[0].update(Ft_saf=0, queue=[0,2,4], tfin_s=[0,8,12], Td_s=[0,0],
                     Tw_s=[0,0], Te_s=[8,4], ac_Ft_s=[0,8,12])
    agents[1].update(Ft_saf=0, queue=[0,3,4], tfin_s=[0,2,12], Td_s=[0,0],
                     Tw_s=[0,6], Te_s=[2,4], ac_Ft_s=[0,2,12])
    raw = {"status":"planned", "agents":agents, "tasks":tasks,
           "synchronizations":[1,2,2,2], "relays":[], "repairs":[]}
    return scenario, raw


class NativeBridgeTests(unittest.TestCase):
    def test_valid_schedule_preserves_concurrency(self):
        scenario, raw = fixture()
        self.assertIs(runner.validate_scenario(scenario), scenario)
        result = runner.assess_plan(raw, scenario)
        self.assertTrue(result["valid"],result["violations"])
        self.assertEqual(result["makespan"],12)
        coalition = [s for s in result["schedule"] if s["task"]=="cooperative_job"]
        self.assertEqual([(s["start"],s["end"]) for s in coalition],[(8,12),(8,12)])

    def test_deadline_is_a_hard_evaluation_condition(self):
        scenario, raw = fixture()
        scenario["tasks"][1]["tmax"] = 7
        self.assertTrue(any("deadline" in x for x in runner.assess_plan(raw,scenario)["violations"]))

    def test_battery_violation_is_not_success(self):
        scenario, raw = fixture()
        scenario["agents"][0]["Ft"] = 10
        self.assertTrue(any("battery" in x for x in runner.assess_plan(raw,scenario)["violations"]))

    def test_coalition_must_run_simultaneously_even_without_native_links(self):
        scenario, raw = fixture()
        raw["synchronizations"] = []
        raw["agents"][1]["Tw_s"][1] = 7
        raw["agents"][1]["tfin_s"][2] = 13
        self.assertTrue(any("not simultaneous" in x for x in runner.assess_plan(raw,scenario)["violations"]))

    def test_missing_task_fragment_is_detected(self):
        scenario, raw = fixture()
        raw["agents"][1]["queue"] = [0,3]
        self.assertTrue(any("fragment coverage" in x for x in runner.assess_plan(raw,scenario)["violations"]))

    def test_travel_is_checked_against_input_positions(self):
        scenario, raw = fixture()
        scenario["agents"][0]["P0"]["x"] = 1
        self.assertTrue(any("travel mismatch" in x for x in runner.assess_plan(raw,scenario)["violations"]))

    def test_delay_occupancy_is_counted(self):
        scenario, raw = fixture()
        raw["agents"][0]["delay_s"] = [2,0]
        self.assertTrue(any("timing" in x for x in runner.assess_plan(raw,scenario)["violations"]))

    def test_native_source_matches_pinned_git_files(self):
        manifest = runner.verify_upstream()
        self.assertEqual(manifest["commit"],"c69509e8d2370f55824519dda0a13252e1817415")
        self.assertEqual(len(manifest["files"]),25)

    def test_common_symbolic_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError,"Expected mrta-native-1"):
            runner.validate_scenario({"format":"temporal-baseline-1","events":[]})

    def test_events_cannot_be_silently_ignored(self):
        scenario, _ = fixture()
        scenario["events"] = [{"time":1,"name":"urgent"}]
        with self.assertRaisesRegex(ValueError,"silently ignored"):
            runner.validate_scenario(scenario)

    def test_invalid_coalition_input_is_rejected(self):
        scenario, _ = fixture()
        scenario["tasks"][-1]["N"] = 3
        with self.assertRaisesRegex(ValueError,"Not enough compatible"):
            runner.validate_scenario(scenario)

    def test_check_input_works_from_other_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable,str(PROJECT/"main.py"),"--native","--check-input"],
                                    cwd=tmp,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('"success": null',result.stdout)

    def test_launcher_failure_is_saved_as_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/"failed.json"
            with patch.object(runner,"executable",return_value="docker"), \
                 patch.object(runner.subprocess,"run",return_value=subprocess.CompletedProcess([],1,"","permission denied")), \
                 contextlib.redirect_stdout(io.StringIO()):
                code = runner.main(["--docker","--output",str(output)])
            report=json.loads(output.read_text())
        self.assertEqual(code,2)
        self.assertEqual(report["status"],"runtime_error")
        self.assertFalse(report["success"])

    def test_success_flag_is_not_taken_from_backend_alone(self):
        scenario, raw = fixture()
        scenario["tasks"][1]["tmax"] = 7
        def fake_backend(command, **kwargs):
            # Only the transport is mocked; no MATLAB or Docker is executed.
            job = Path(kwargs["cwd"])
            (job/"native.json").write_text(json.dumps(raw))
            return subprocess.CompletedProcess(command,0,"","")
        with tempfile.TemporaryDirectory() as tmp:
            scenario_path=Path(tmp)/"scenario.json"
            scenario_path.write_text(json.dumps(scenario))
            output=Path(tmp)/"result.json"
            with patch.object(runner,"executable",return_value="matlab"), \
                 patch.object(runner.subprocess,"run",side_effect=fake_backend), \
                 contextlib.redirect_stdout(io.StringIO()):
                code=runner.main(["--scenario",str(scenario_path),"--output",str(output)])
            report=json.loads(output.read_text())
        self.assertEqual(code,1)
        self.assertEqual(report["status"],"plan_failed")
        self.assertTrue(any("deadline" in x for x in report["failure"]))


if __name__ == "__main__":
    unittest.main()
