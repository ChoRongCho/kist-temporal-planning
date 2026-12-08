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
        cups = {1: ('cup1',), 2: ('cup1', 'cup2'), 3: ('cup2', 'cup3')}[instance]
        actions = ['0: (pick-spoon left spoon1) [1]']
        for i, cup in enumerate(cups):
            actions.extend([f'{4+9*i}: (hold-cup right {cup}) [8]',
                            f'{5+9*i}: (stir left spoon1 {cup}) [6]'])
        actions.extend([f'{13+9*(len(cups)-1)}: (prepare-napkin right {cups[-1]}) [3]',
                        f'{13+9*(len(cups)-1)}: (return-spoon left spoon1) [1]'])
        return '\n'.join(actions) + '\n'

    def validate_cafe(self, instance, text):
        folder = ROOT / 'benchmark/reference/cafe_stir_offline'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.txt'
            path.write_text(text)
            return check(folder / 'domain.pddl', folder / f'instance/p{instance}.pddl', path)

    def test_three_cafe_instances_require_and_accept_overlap(self):
        for instance in (1, 2, 3):
            with self.subTest(instance=instance):
                result = self.validate_cafe(instance, self.cafe_plan(instance))
                self.assertTrue(result['concurrency_observed'])
                self.assertEqual(result['action_count'], 5 if instance == 1 else 7)

    def test_cup_support_cannot_end_before_stir(self):
        text = self.cafe_plan(1).replace('5: (stir', '8: (stir')
        with self.assertRaises(AssertionError):
            self.validate_cafe(1, text)

    def test_napkin_can_finish_after_stir(self):
        text = self.cafe_plan(1).replace('13: (prepare-napkin', '16: (prepare-napkin')
        self.assertEqual(self.validate_cafe(1,text)['status'],'replayed')

    def test_napkin_can_be_prepared_before_any_stirring(self):
        text = self.cafe_plan(1).replace('13: (prepare-napkin', '0: (prepare-napkin')
        self.assertEqual(self.validate_cafe(1,text)['status'],'replayed')

    def test_spoon_can_be_put_down_and_picked_up_mid_work(self):
        text='\n'.join(['0: (pick-spoon left spoon1) [1]',
            '2: (return-spoon left spoon1) [1]',
            '4: (pick-spoon left spoon1) [1]',
            '4: (hold-cup right cup1) [8]',
            '6: (stir left spoon1 cup1) [6]',
            '0: (prepare-napkin right cup1) [3]',
            '19: (return-spoon left spoon1) [1]'])+'\n'
        self.assertEqual(self.validate_cafe(1,text)['status'],'replayed')

    def test_barman_can_measure_in_another_shot_in_either_recipe_order(self):
        # Right hand grasps the shaker while the left releases the measuring shot.
        plan = """0: (grasp left shot2) [2]
3: (leave left shot2) [2]
6: (grasp left shot2) [2]
9: (fill-shot shot2 tonic left right tonic-dispenser) [3]
13: (pour-shot-to-clean-shaker shot2 tonic shaker1 left l0 l1) [2]
16: (clean-shot shot2 tonic left right) [3]
20: (fill-shot shot2 gin left right gin-dispenser) [3]
24: (pour-shot-to-used-shaker shot2 gin shaker1 left l1 l2) [2]
27: (leave left shot2) [2]
27: (grasp right shaker1) [2]
30: (shake drink1 gin tonic shaker1 right left) [4]
35: (pour-shaker-to-shot drink1 shot1 right shaker1 l2 l1) [2]
"""
        folder = ROOT / 'benchmark/reference/barman_ipc_offline'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.txt'
            path.write_text(plan)
            result = check(folder/'domain.pddl', folder/'instance/p1.pddl', path)
            self.assertTrue(result['concurrency_observed'])

    def test_busy_stirring_hand_cannot_prepare_napkin(self):
        text = self.cafe_plan(1).replace('13: (prepare-napkin right', '7: (prepare-napkin left')
        with self.assertRaises(AssertionError):
            self.validate_cafe(1, text)

    def test_shared_spoon_does_not_allow_two_stirs(self):
        text = self.cafe_plan(2).replace('14: (stir left spoon1 cup2)', '6: (stir left spoon1 cup2)')
        with self.assertRaises(AssertionError):
            self.validate_cafe(2, text)

    def test_category_guards_replace_all_parameter_types(self):
        categories = {'hand', 'container', 'beverage', 'shot', 'shaker',
                      'ingredient', 'cocktail', 'cup', 'spoon', 'level', 'dispenser',
                      'servable-item', 'surface', 'jigger', 'glass', 'rinser', 'plate'}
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
