"""Whole-stage selection, per-domain result isolation, and failure continuation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'code/tools'))
from run_optic_fo import select_inputs


class OpticBatchTest(unittest.TestCase):
    def test_real_stage_selects_six_p3s_and_all_twenty_four_inputs(self):
        rows=select_inputs(ROOT,'01_offline',['p3'])
        self.assertEqual([n for n,_,_ in rows],
            ['01_tomato','02_butler','03_barman','04_cafe','05_machine_shop','06_prob_match_cellar'])
        self.assertTrue(all(p.stem=='p3' for _,_,p in rows))
        self.assertEqual(len(select_inputs(ROOT,'01_offline',['all'])),24)
        self.assertEqual(select_inputs(ROOT,'03_barman',['p3']),
                         select_inputs(ROOT,'01_offline/03_barman',['p3']))

    def test_stage_validates_missing_and_duplicate_instances_before_launch(self):
        with self.assertRaisesRegex(ValueError,'03_barman'):
            select_inputs(ROOT,'01_offline',['p5'])
        with self.assertRaisesRegex(ValueError,'중복'):
            select_inputs(ROOT,'01_offline',['p3','p3'])

    def test_batch_isolates_same_instance_names_and_continues_after_failure(self):
        # A controlled executable tests subprocess orchestration, not OPTIC solving.
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ('01_first','02_second'):
                folder=root/'benchmark/01_offline'/name
                (folder/'instance').mkdir(parents=True)
                (folder/'domain.pddl').write_text(name)
                (folder/'instance/p3.pddl').write_text('p3')
            (root/'benchmark/01_offline/notes').mkdir()
            planner=root/'probe.py'
            planner.write_text('''#!/usr/bin/env python3
import pathlib,sys
name=pathlib.Path(sys.argv[-2]).parent.name
print(name,flush=True)
if name=='01_first':raise SystemExit(7)
print(';;;; Solution Found')
print('; Time 0.01')
print('0.000: (probe) [1.000]')
''')
            planner.chmod(0o755)
            result=subprocess.run([sys.executable,str(ROOT/'code/tools/run_optic_fo.py'),
                str(root),'01_offline',str(planner),'1','1','5','results','1','p3','-N'],
                cwd='/tmp',text=True,capture_output=True,timeout=10)
            self.assertEqual(result.returncode,1,result.stdout+result.stderr)
            summaries=list((root/'results').glob('*/summary.json'))
            self.assertEqual(len(summaries),1)
            summary=json.loads(summaries[0].read_text())
            self.assertEqual(summary['benchmarks'],['01_first','02_second'])
            self.assertEqual([(r['benchmark'],r['instance'],r['status']) for r in summary['runs']],
                             [('01_first','p3','planner_failed'),('02_second','p3','solved')])
            folder=summaries[0].parent
            self.assertIn('01_first',(folder/'01_first/p3.log').read_text())
            self.assertIn('02_second',(folder/'02_second/p3.log').read_text())
            self.assertTrue((folder/'02_second/p3.plan').is_file())


if __name__=='__main__':unittest.main()
