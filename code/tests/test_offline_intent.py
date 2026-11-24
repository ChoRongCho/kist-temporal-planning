"""Counterexamples for the audited offline intent and execution-guard defects."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'code/tools'))
from validate_fo_plan import parse,replay


def text(node):
    return '('+' '.join(text(v) for v in node)+')' if isinstance(node,list) else str(node)


class OfflineIntentTest(unittest.TestCase):
    def run_plan(self,domain,instance,lines,goal=None,zero_water=False):
        folder=ROOT/'benchmark/01_offline'/domain
        problem=folder/f'instance/{instance}.pddl'
        with tempfile.TemporaryDirectory() as tmp:
            if goal is not None:
                tree=parse(problem)
                for section in tree[2:]:
                    if section[0]==':goal':section[1]=goal
                    if section[0]==':constraints':section[1][2]=goal
                    if zero_water and section[0]==':init':
                        for fact in section[1:]:
                            if fact[0]=='=' and fact[1][0]=='water-target':fact[2]='0'
                problem=Path(tmp)/'problem.pddl';problem.write_text(text(tree))
            plan=Path(tmp)/'plan.txt';plan.write_text('\n'.join(lines)+'\n')
            return replay(folder/'domain.pddl',problem,plan)

    def test_same_ground_operation_cannot_overlap_itself(self):
        lines=['0: (place_x0_m0 x0 m0) [1]',
               '1.001: (grind_x0_m0 x0 m0) [3]',
               '1.003: (grind_x0_m0 x0 m0) [3]']
        with self.assertRaisesRegex(AssertionError,'running-grind_x0_m0'):
            self.run_plan('05_machine_shop','p3',lines)

    def test_original_grind_lathe_exclusion_is_preserved(self):
        lines=['0: (place_x0_m0 x0 m0) [1]',
               '1.001: (grind_x0_m0 x0 m0) [3]',
               '2.002: (lathe_x0_m0 x0 m0) [2]']
        with self.assertRaisesRegex(AssertionError,'running-grind_x0_m0'):
            self.run_plan('05_machine_shop','p3',lines)

    def test_independent_machines_still_run_concurrently(self):
        lines=['0: (place_x0_m0 x0 m0) [1]', '0: (place_x2_m2 x2 m2) [1]',
               '1.001: (grind_x0_m0 x0 m0) [3]', '1.001: (grind_x2_m2 x2 m2) [3]']
        result=self.run_plan('05_machine_shop','p3',lines,
            ['and',['smooth','x0'],['smooth','x2']])
        self.assertEqual(result['status'],'replayed')

    def carrying_plan(self,unsafe=False):
        ops=[('navigate depot row1',25),('pick_tomato t01 row1',15),
             ('navigate row1 packing',25),('place_tomato_on_table t01 packing',10),
             ('pick_up_tomato t01 packing',15),('navigate packing depot',25),
             ('place_in_ground_basket t01 basket1 depot',10),('load_basket basket1 depot',60),
             ('navigate depot packing',25),('unload_basket basket1',30)]
        if unsafe:ops.append(('navigate packing depot',25))
        ops += [('place_basket basket1 packing',30),('pack_tomato t01 basket1 box1 packing',30)]
        lines=[];now=0
        for name,duration in ops:
            lines.append(f'{now}: ({name}) [{duration}]');now+=duration+1
        return lines

    def test_tomato_can_be_carried_stored_recovered_and_packed(self):
        result=self.run_plan('01_tomato','p1',self.carrying_plan(),
            ['and',['resolved','t01'],['hand-empty']],zero_water=True)
        self.assertEqual(result['status'],'replayed')

    def test_handheld_basket_still_prevents_navigation(self):
        with self.assertRaisesRegex(AssertionError,'basket-not-in-hand'):
            self.run_plan('01_tomato','p1',self.carrying_plan(unsafe=True),
                ['and',['resolved','t01'],['hand-empty']],zero_water=True)

    def test_full_tomato_p3_witness_remains_valid(self):
        folder=ROOT/'benchmark/01_offline/01_tomato'
        result=replay(folder/'domain.pddl',folder/'instance/p3.pddl',
                      Path(__file__).parent/'fixtures/tomato_p3_offline_witness.plan')
        self.assertEqual(result['status'],'replayed')
        self.assertEqual(result['final_water_delivered'],{'stem1':2,'stem2':1,'stem3':1})


if __name__=='__main__':unittest.main()
