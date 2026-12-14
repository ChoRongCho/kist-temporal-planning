"""Native tracing must preserve fixed-work decisions, probabilities and times."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'code/tools'),str(ROOT/'code/01_tp_mcts')]
import compare_tp_mcts_upstream as original
from python.execution.native_session import CppPlanner


class NativeTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref=original.load_upstream()
        cls.rows=json.loads(original.MANIFEST.read_text())['instances']

    def test_trace_on_off_preserves_all_three_modes_and_stochastic_draws(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ('03_hosting_1','01_stuck_car_1','04_nasa_rover_1'):
                row=next(r for r in self.rows if r['id']==name)
                model,_=original.generate(row,self.ref)
                for mode in ('rootInterval','avg','max'):
                    with self.subTest(instance=name,mode=mode):
                        log=Path(tmp)/f'{name}_{mode}.jsonl'
                        choices=0;applies=0
                        with CppPlanner(model,seed=42) as plain,CppPlanner(model,seed=42,trace_path=log) as traced:
                            for _ in range(4):
                                self.assertEqual(plain.snapshot(),traced.snapshot())
                                if plain.snapshot()['terminal']:break
                                a=plain.decide(iterations=8,depth=8,selection=mode,details=True)
                                b=traced.decide(iterations=8,depth=8,selection=mode,details=True)
                                for field in ('action','iterations','root_visits','actions'):
                                    self.assertTrue(original.equivalent(a[field],b[field]),field)
                                choices+=1
                                if a['action']<0:break
                                self.assertEqual(plain.apply(a['action']),traced.apply(b['action']));applies+=1
                        rows=[json.loads(line) for line in log.read_text().splitlines()]
                        self.assertEqual([r['seq'] for r in rows],list(range(len(rows))))
                        count=lambda event:sum(r['event']==event for r in rows)
                        self.assertEqual(count('decision_end'),choices)
                        self.assertEqual(count('execute_end'),applies)
                        self.assertEqual(count('branch_begin'),count('backup'))
                        self.assertEqual(count('heuristic_request'),count('ptrpg_begin'))
                        self.assertEqual(count('ptrpg_begin'),count('ptrpg_end'))
                        self.assertGreater(count('precondition_rejections'),0)
                        if name=='01_stuck_car_1':self.assertGreater(count('probability_draw'),0)

    def test_temporal_candidate_rejection_is_logged(self):
        up=self.ref[0];sh=up.shortcuts
        model=up.model.Problem('trace_infeasible')
        done=up.model.Fluent('done',sh.BoolType());model.add_fluent(done,default_initial_value=False)
        action=up.model.DurativeAction('long');action.set_fixed_duration(2);action.add_effect(done,True)
        model.add_action(action);model.add_goal(done)
        model.set_deadline(sh.Timing(delay=1,timepoint=sh.Timepoint(sh.TimepointKind.START)))
        model=self.ref[1](model).converted_problem
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'trace.jsonl'
            with CppPlanner(model,trace_path=path) as p:p.decide(iterations=8,depth=4)
            rows=[json.loads(line) for line in path.read_text().splitlines()]
            rejected=[r for r in rows if r['event']=='candidate_stn_rejected']
            self.assertTrue(rejected)
            self.assertTrue(all('edges' in r['stn'] for r in rejected))

    def test_unwritable_trace_path_fails_explicitly(self):
        row=next(r for r in self.rows if r['id']=='03_hosting_1')
        model,_=original.generate(row,self.ref)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(RuntimeError,'Cannot open TP_MCTS_NATIVE_TRACE'):
                CppPlanner(model,trace_path=Path(tmp)/'missing'/'trace.jsonl')


if __name__=='__main__':unittest.main()
