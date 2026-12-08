"""Replay the tray-serving benchmark in both initial tissue-location worlds."""
from pathlib import Path
import tempfile
import unittest

import yaml

from test_temporal_adapter import NativeEnv
from temporal_test_support import compile_nominal


BENCHMARK = Path(__file__).resolve().parents[3] / 'benchmark/03_pomdp/04_cafe'
PICK_FROM_BOX = 'start:pick left napkin1 tissuebox1'
PICK_FROM_COUNTER = 'start:pick right napkin1 counter1'


class CafeTrayPOTest(unittest.TestCase):
    def env(self, instance, tissue_site):
        problem = yaml.safe_load((BENCHMARK / f'instance/{instance}.yaml').read_text())
        problem['initial_state']['hidden_facts'] = [f'(item-at napkin1 {tissue_site})']
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'problem.yaml'
            path.write_text(yaml.safe_dump(problem))
            payload, _ = compile_nominal(BENCHMARK / 'domain.yaml', path)
        env = NativeEnv(payload)
        self.addCleanup(env.close)
        return env

    def test_inspection_reveals_location_without_leaking_before_observation(self):
        box = self.env('p1', 'tissuebox1')
        counter = self.env('p1', 'counter1')
        self.assertEqual(box.available(), counter.available())
        for env in (box, counter):
            self.assertNotIn(PICK_FROM_BOX, env.available())
            self.assertNotIn(PICK_FROM_COUNTER, env.available())

        for env, found, applicable, absent in (
            (box, True, PICK_FROM_BOX, PICK_FROM_COUNTER),
            (counter, False, PICK_FROM_COUNTER, PICK_FROM_BOX),
        ):
            event = env.perform('inspect-tissue left napkin1 tissuebox1')
            self.assertEqual(event['model_time'], 1)
            self.assertEqual(dict(event['observation']['values']),
                             {'(item-at napkin1 tissuebox1)': found})
            self.assertIn(applicable, env.available())
            self.assertNotIn(absent, env.available())

    def test_serves_every_order_with_the_same_hand_and_cup_constraints_as_mdp(self):
        orders = {'p1': (1, 1), 'p2': (1, 3), 'p3': (2, 2)}
        for instance, (cups, cookies) in orders.items():
            with self.subTest(instance=instance):
                env = self.env(instance, 'tissuebox1')
                inspection = env.step('start:inspect-tissue left napkin1 tissuebox1')
                cookie = env.step('start:pick right cookie1 cookieplate1')
                self.assertEqual(inspection['model_time'], cookie['model_time'])
                env.step('__advance__')
                env.perform('pick left napkin1 tissuebox1')
                env.step('start:place left napkin1 counter1')
                env.perform('place right cookie1 tray1')
                env.perform('pick right napkin1 counter1')
                env.perform('place right napkin1 tray1')
                for i in range(2, cookies + 1):
                    env.perform(f'pick right cookie{i} cookieplate1')
                    env.perform(f'place right cookie{i} tray1')
                env.perform('pick-spoon right spoon1')
                for i in range(1, cups + 1):
                    cup = f'cup{i}'
                    fast = f'stir-fast-held right spoon1 {cup}'
                    self.assertNotIn(f'start:{fast}', env.available())
                    hold = env.step(f'start:hold-cup left {cup}')
                    self.assertEqual(env.perform(fast)['model_time'], hold['model_time'] + 2)
                    self.assertEqual(env.perform(f'stir-slow-task right spoon1 {cup}')['model_time'],
                                     hold['model_time'] + 8)
                env.perform('return-spoon right spoon1')
                for i in range(1, cups + 1):
                    env.perform(f'pick-cup right cup{i}')
                    final = env.perform(f'place right cup{i} tray1')
                self.assertEqual(final['environment_status'], 'solved')
                self.assertEqual(sum(e['reward'] for e in env.events if e['event'] == 'step'),
                                 (cups + cookies + 1) * 10)


if __name__ == '__main__':
    unittest.main()
