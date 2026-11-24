"""Regression checks for the imported FO arm resources and mandatory overlap."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'code/tools'))
from check_dual_arm_fo import check
from validate_fo_plan import parse, section


class DualArmFOTest(unittest.TestCase):
    def cafe_plan(self, instance):
        fast, held, slow = {1: ('cup1', 'cup1', 'cup1'),
                            2: ('cup1', 'cup1', 'cup2'),
                            3: ('cup1', 'cup2', 'cup3')}[instance]
        # Integer timestamps are a witness schedule, not a new timing grid.
        return '\n'.join([
            '0: (pick-spoon left spoon1) [1]',
            f'2: (stir-fast left spoon1 {fast}) [2]',
            f'5: (hold-cup right {held}) [8]',
            f'6: (stir-fast-held left spoon1 {held}) [2]',
            f'9: (stir-slow left spoon1 {slow}) [6]',
            f'16: (stir-slow-task left spoon1 {slow}) [6]',
            f'17: (prepare-napkin right {slow}) [3]',
            '23: (return-spoon left spoon1) [1]',
        ]) + '\n'

    def validate_cafe(self, instance, text):
        folder = ROOT / 'benchmark/01_offline/04_cafe'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.txt'
            path.write_text(text)
            return check(folder / 'domain.pddl', folder / f'instance/p{instance}.pddl', path)

    def test_three_cafe_instances_require_and_accept_overlap(self):
        for instance in (1, 2, 3):
            with self.subTest(instance=instance):
                result = self.validate_cafe(instance, self.cafe_plan(instance))
                self.assertTrue(result['concurrency_observed'])
                self.assertEqual(result['action_count'], 8)

    def test_cup_support_cannot_end_before_fast_held(self):
        text = self.cafe_plan(1).replace('6: (stir-fast-held', '14: (stir-fast-held')
        with self.assertRaises(AssertionError):
            self.validate_cafe(1, text)

    def test_napkin_can_finish_after_slow_task(self):
        text = self.cafe_plan(1).replace('17: (prepare-napkin', '21: (prepare-napkin')
        self.assertEqual(self.validate_cafe(1,text)['status'],'replayed')

    def test_napkin_can_be_prepared_before_any_stirring(self):
        text=self.cafe_plan(1).replace('17: (prepare-napkin','0: (prepare-napkin')
        self.assertEqual(self.validate_cafe(1,text)['status'],'replayed')

    def test_spoon_can_be_put_down_and_picked_up_mid_work(self):
        text='\n'.join(['0: (pick-spoon left spoon1) [1]',
            '2: (stir-fast left spoon1 cup1) [2]',
            '5: (hold-cup right cup1) [8]',
            '6: (stir-fast-held left spoon1 cup1) [2]',
            '9: (return-spoon left spoon1) [1]',
            '11: (pick-spoon left spoon1) [1]',
            '13: (stir-slow left spoon1 cup1) [6]',
            '20: (stir-slow-task left spoon1 cup1) [6]',
            '0: (prepare-napkin right cup1) [3]',
            '27: (return-spoon left spoon1) [1]'])+'\n'
        self.assertEqual(self.validate_cafe(1,text)['status'],'replayed')

    def test_barman_can_regrasp_a_shot_before_making_the_drink(self):
        operations=[('grasp left shot1',2),('leave left shot1',2),('grasp left shot1',2),
            ('fill-shot left right shot1 gin',3),('pour-first left shot1 shaker1 gin drink1',2),
            ('clean-shot left right shot1',3),('fill-shot left right shot1 tonic',3),
            ('pour-second left shot1 shaker1 tonic drink1',2),('clean-shot left right shot1',3),
            ('leave left shot1',2),('grasp left shaker1',2),('shake left right shaker1 drink1',4),
            ('handover left right shaker1',2),('serve right left shaker1 shot1 drink1',2),
            ('leave right shaker1',2)]
        now=0;lines=[]
        for action,duration in operations:
            lines.append(f'{now}: ({action}) [{duration}]');now+=duration+1
        folder=ROOT/'benchmark/01_offline/03_barman'
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'plan.txt';path.write_text('\n'.join(lines)+'\n')
            self.assertEqual(check(folder/'domain.pddl',folder/'instance/p3.pddl',path)['status'],'replayed')

    def test_busy_stirring_hand_cannot_prepare_napkin(self):
        text = self.cafe_plan(1).replace('prepare-napkin right', 'prepare-napkin left')
        with self.assertRaises(AssertionError):
            self.validate_cafe(1, text)

    def test_shared_spoon_does_not_allow_two_stirs(self):
        text = self.cafe_plan(1).replace('9: (stir-slow', '7: (stir-slow')
        with self.assertRaises(AssertionError):
            self.validate_cafe(1, text)

    def test_category_guards_replace_all_parameter_types(self):
        categories = {'hand', 'container', 'beverage', 'shot', 'shaker',
                      'ingredient', 'cocktail', 'cup', 'spoon'}
        for name in ('05_barman_fo', '06_cafe_fo'):
            folder = ROOT / 'benchmark/01_offline' / {'05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[name]
            domain = parse(folder / 'domain.pddl')
            self.assertFalse(any(x[0] == ':types' for x in domain[2:]))
            for action in domain[2:]:
                if action[0] != ':durative-action':
                    continue
                fields = dict(zip(action[2::2], action[3::2]))
                self.assertNotIn('-', fields[':parameters'])
                guarded = {c[2][1] for c in fields[':condition'][1:]
                           if c[:2] == ['at', 'start'] and c[2][0] in categories}
                self.assertEqual(guarded, set(fields[':parameters']))
            for problem in (folder / 'instance').glob('*.pddl'):
                self.assertNotIn('-', section(parse(problem), ':objects')[1:])


if __name__ == '__main__':
    unittest.main()
