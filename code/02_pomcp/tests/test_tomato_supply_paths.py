"""Whole-task feasibility witnesses, including harvest-before-basket recovery.

Uses declared test-world truth to construct witnesses and nominal transitions;
this does not measure POMCP success or pass private truth into its particles.
"""
from pathlib import Path
import sys
import unittest
import yaml

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
sys.path.insert(0, str(BASE))
from temporal_test_support import compile_nominal
from test_temporal_adapter import NativeEnv

BENCH = ROOT/'benchmark/03_pomdp/01_tomato'


class TomatoSupplyPathsTest(unittest.TestCase):
    def test_all_five_actual_worlds_finish_after_harvesting_before_loading(self):
        for i in range(1, 6):
            with self.subTest(instance=i):
                problem = yaml.safe_load((BENCH/f'instance/p{i}.yaml').read_text())
                payload, _ = compile_nominal(BENCH/'domain.yaml', BENCH/f'instance/p{i}.yaml')
                env = NativeEnv(payload)
                try:
                    hidden = set(problem['initial_state']['hidden_facts'])
                    public = problem['initial_state']['public_facts']
                    numeric = problem['initial_state']['numeric_values']
                    tomatoes = [f.split()[1][:-1] for f in public if f.startswith('(tomato ')]
                    locations = {f.split()[1]: f.split()[2][:-1] for f in hidden if f.startswith('(tomato-at ')}
                    good = [t for t in tomatoes if f'(ripe {t})' in hidden and f'(fresh {t})' in hidden]
                    rotten = [t for t in tomatoes if f'(rotten {t})' in hidden]
                    boxes = [f.split()[1][:-1] for f in public if f.startswith('(box ')]
                    stems = {f.split()[1]: f.split()[2][:-1] for f in public if f.startswith('(stem-at ')}
                    current = 'depot'
                    def go(destination):
                        nonlocal current
                        if current != destination:
                            env.perform(f'navigate {current} {destination}')
                            current = destination
                    env.perform('open_hive hive1 depot')
                    # Water quotas use the actual 1800-second post-success cooldown.
                    remaining = {s: int(numeric[f'(water-target {s})']/numeric[f'(water-dose {s})']) for s in stems}
                    while any(remaining.values()):
                        for stem, location in stems.items():
                            if remaining[stem]:
                                go(location); env.perform(f'press_water_switch {stem} {location}')
                                remaining[stem] -= 1
                    # Harvest first, return to a ground basket, insert, then load.
                    first = good[0]
                    go(locations[first]); env.perform(f'inspect_ripeness {first} {current}')
                    env.perform(f'pick_tomato {first} {current}')
                    env.perform(f'scan_quality {first} {current}')
                    go('depot'); env.perform(f'place_in_ground_basket {first} basket1 depot')
                    env.perform('load_basket basket1 depot')
                    capacity = int(numeric['(basket-capacity basket1)'])
                    held = [first]; box_index = 0
                    for index, tomato in enumerate(good[1:], start=1):
                        go(locations[tomato]); env.perform(f'inspect_ripeness {tomato} {current}')
                        env.perform(f'pick_tomato {tomato} {current}')
                        env.perform(f'scan_quality {tomato} {current}')
                        env.perform(f'place_in_basket {tomato} basket1'); held.append(tomato)
                        if len(held) == capacity:
                            go('packing'); env.perform('unload_basket basket1')
                            env.perform('place_basket basket1 packing')
                            box = boxes[box_index]; box_index += 1
                            for packed in held: env.perform(f'pack_tomato {packed} basket1 {box} packing')
                            env.perform(f'send_box_to_conveyor {box} packing'); held = []
                            if index < len(good)-1: env.perform('load_basket basket1 packing')
                    self.assertEqual(held, [])
                    self.assertEqual(box_index, len(boxes))
                    for tomato in rotten:
                        go(locations[tomato]); env.perform(f'inspect_ripeness {tomato} {current}')
                        env.perform(f'pick_tomato {tomato} {current}')
                        env.perform(f'scan_quality {tomato} {current}')
                        env.perform(f'discard_tomato {tomato}')
                    go('depot')
                    self.assertLess(env.events[-1]['model_time'], 12600)
                    final = env.perform('close_hive hive1 depot')
                    self.assertEqual(final['environment_status'], 'solved')
                    self.assertLessEqual(final['model_time'], 13200)
                    self.assertEqual(sum(e.get('reward', 0) for e in env.events), 10*len(good)+20*len(rotten))
                finally:
                    env.close()


if __name__ == '__main__': unittest.main()
