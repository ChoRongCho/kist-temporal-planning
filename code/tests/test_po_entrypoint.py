"""The root benchmark catalog and the shared shell/Python PO entry point."""
import json
import io
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

CODE = Path(__file__).resolve().parents[1]
ROOT = CODE.parent
sys.path.insert(0, str(CODE))
from benchmark_catalog import PO_BENCHMARKS, FO_BENCHMARKS, BENCHMARK_FOLDERS, benchmark_directory, benchmark_inputs, instance_names
sys.path.insert(0, str(CODE/'tools'))
from run_po import stream_process


class POEntryPointTest(unittest.TestCase):
    def test_new_fo_pairs_and_paper_po_are_registered(self):
        self.assertEqual(len(PO_BENCHMARKS),6)
        self.assertEqual(len(FO_BENCHMARKS),6)
        for name,count in [('machine_shop_po',3),('prob_match_cellar_po',5),
                           ('tomato_fo',5),('butler_fo',5),('barman_fo',3),('cafe_fo',3)]:
            self.assertEqual(len(instance_names(name)),count)
            self.assertEqual(benchmark_inputs(name,'p1')[0].name,'domain.yaml')
            self.assertEqual(benchmark_inputs(name,'p1'),benchmark_inputs(BENCHMARK_FOLDERS[name],'p1'))
    def test_paper_fo_uses_original_pddl_and_stochastic_config(self):
        for name,count in [('machine_shop_fo',3),('prob_match_cellar_fo',5)]:
            self.assertEqual(len(instance_names(name)),count)
            domain,problem=benchmark_inputs(name,'p1')
            self.assertEqual(domain.name,'domain.pddl')
            self.assertTrue(problem.with_suffix('.config.json').is_file())

    def test_four_canonical_directories_and_old_number_aliases(self):
        self.assertEqual(benchmark_directory('01_offline/01_tomato').parent.name,'01_offline')
        self.assertEqual(benchmark_directory('02_mdp/01_tomato').parent.name,'02_mdp')
        self.assertEqual(benchmark_directory('03_pomdp/01_tomato').parent.name,'03_pomdp')
        self.assertEqual(benchmark_inputs("reference/01_tomato_fo", "p1")[0].suffix, ".pddl")
        self.assertEqual(benchmark_inputs("01_tomato_fo", "p1")[0].suffix, ".yaml")
        for name, alias, count in zip(PO_BENCHMARKS,
                ('03_tomato_po', '04_butler_po', '09_barman_po', '10_cafe_po'), (5, 5, 3, 3)):
            self.assertEqual(benchmark_directory(name), ROOT/'benchmark'/BENCHMARK_FOLDERS[name])
            self.assertEqual(benchmark_inputs(name, 'p1'), benchmark_inputs(alias, 'p1'))
            self.assertEqual(len(instance_names(name)), count)

    def test_unknown_inputs_and_traversal_are_rejected(self):
        for name, instance in [('tomato_po', '../p1'), ('butler_po', 'p99'),
                               ('cafe_po/..', 'p1'), ('cafe_po', 'p5')]:
            with self.subTest(name=name, instance=instance), self.assertRaises(ValueError):
                benchmark_inputs(name, instance)

    def test_common_shell_checks_butler_and_keeps_canonical_summary_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(['bash', str(ROOT/'run/run_pomdp.sh'), 'butler_po', 'p1',
                                     '--check-input', '--output', tmp],
                                    cwd='/tmp', text=True, capture_output=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
            summary = json.loads((Path(tmp)/'summary.json').read_text())
            self.assertEqual(summary['mode'], 'input_check')
            row, = summary['runs']
            self.assertEqual((row['benchmark'], row['instance'], row['status']),
                             ('butler_po', 'p1', 'input_valid'))
            self.assertEqual(row['model_instance'], 'butler-po-p1')
            self.assertTrue((Path(tmp)/'butler_po/p1/console.log').is_file())

    def test_common_batch_rejects_domain_specific_extensions_before_running(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(CODE/'tools/run_po.py'),
                                     '--benchmarks', 'butler_po', '--rollout', 'tomato',
                                     '--output', tmp], text=True, capture_output=True, timeout=5)
            self.assertEqual(result.returncode, 2)
            self.assertIn('Tomato-only', result.stderr)
            self.assertFalse((Path(tmp)/'summary.json').exists())

    def test_live_output_precedes_exit_and_ctrl_c_records_progress_and_stops_children(self):
        # This is a subprocess/console test, not a simulated planner result.
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            child = f'''
import json, os, subprocess, sys, time
from pathlib import Path
grandchild = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])
Path({str(output/'pids.json')!r}).write_text(json.dumps([os.getpid(), grandchild.pid]))
Path({str(output/'tomato_po/p1/trace.jsonl')!r}).write_text(json.dumps({{
    'event': 'step', 'decision': 3, 'total_reward': 10, 'model_time': 25}})+'\\n')
print('TEST_LIVE_PROGRESS', flush=True)
time.sleep(60)
'''
            probe = f'''
import sys
from unittest.mock import patch
sys.path.insert(0, {str(CODE/'tools')!r})
import run_po
original = run_po.subprocess.Popen
def child(command, **kwargs):
    return original([sys.executable, '-u', '-c', {child!r}], **kwargs)
with patch.object(run_po.subprocess, 'Popen', side_effect=child):
    raise SystemExit(run_po.run(['--benchmarks', 'tomato_po', 'butler_po', '--output', {tmp!r}]))
'''
            process = subprocess.Popen([sys.executable, '-u', '-c', probe], stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT)
            captured = b''
            try:
                deadline = time.monotonic() + 10
                while b'TEST_LIVE_PROGRESS' not in captured and time.monotonic() < deadline:
                    if select.select([process.stdout], [], [], .1)[0]:
                        chunk = os.read(process.stdout.fileno(), 65536)
                        if not chunk: break
                        captured += chunk
                self.assertIn(b'TEST_LIVE_PROGRESS', captured)
                self.assertIsNone(process.poll(), 'Progress must be visible while the child is still running')
                self.assertIn('TEST_LIVE_PROGRESS', (output/'tomato_po/p1/console.log').read_text())
                process.send_signal(signal.SIGINT)
                captured += process.communicate(timeout=5)[0]
            finally:
                if process.poll() is None:
                    process.kill(); process.communicate(timeout=5)
                process.stdout.close()
            self.assertEqual(process.returncode, 130, captured.decode())
            self.assertNotIn(b'Traceback', captured)
            summary = json.loads((output/'summary.json').read_text())
            self.assertTrue(summary['interrupted'])
            row, = summary['runs']
            self.assertEqual((row['status'], row['decisions'], row['model_time'], row['total_reward']),
                             ('interrupted', 3, 25, 10))
            self.assertEqual(json.loads((output/'tomato_po/p1/result.json').read_text())['status'], 'interrupted')
            self.assertFalse((output/'butler_po').exists())
            self.assertTrue((output/'summary.md').is_file())
            for pid in json.loads((output/'pids.json').read_text()):
                stat = Path(f'/proc/{pid}/stat')
                if stat.exists():
                    self.assertIn(stat.read_text().rsplit(')', 1)[1].split()[0], ('Z', 'X'),
                                  f'Child process {pid} is still executing')

    def test_live_output_still_obeys_parent_watchdog(self):
        with tempfile.TemporaryDirectory() as tmp, patch('sys.stdout', new_callable=io.StringIO) as console:
            path = Path(tmp)/'console.log'
            started = time.monotonic()
            with self.assertRaises(subprocess.TimeoutExpired):
                stream_process([sys.executable, '-u', '-c',
                                "import time; print('RUNNING', flush=True); time.sleep(60)"], path, 1)
            self.assertLess(time.monotonic() - started, 5)
            self.assertIn('RUNNING', path.read_text())
            self.assertIn('RUNNING', console.getvalue())


if __name__ == '__main__':
    unittest.main()
