"""Regression contracts for sensing input and separation of private fixed labels."""
import argparse
import copy
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(CODE))
from baseline_common.inputs import load, record
from baseline_common.sensing import ObservationRequired, SensingWorld, load_environment
from baseline_runtime.model import Decision

FOLDER = CODE.parent/'benchmark/fixtures/01_tomato_harvesting'


def public():
    return load(argparse.Namespace(instance='benchmarks/fixtures/01_tomato_harvesting',domain=None,
                                   problem=None,config=None,scenario=None))


class SensingTests(unittest.TestCase):
    def test_public_input_load_never_reads_private_environment(self):
        original = Path.read_text
        def read(path,*args,**kwargs):
            if path.name == 'environment.json':
                raise AssertionError('Private labels leaked into input loading')
            return original(path,*args,**kwargs)
        with patch.object(Path,'read_text',read):
            parsed,files,hashes = public()
        self.assertEqual(set(files),{'domain','problem','config'})
        self.assertFalse(any('observed-' in fact or 'truth-' in fact for fact in parsed[0].initial.facts))

    def test_fixed_hidden_label_changes_only_the_end_observation(self):
        parsed,_,_ = public()
        model = parsed[0]
        first = load_environment(FOLDER/'environment.json',model)
        second = copy.deepcopy(first)
        second['tomatoes']['t1']['detect'] = 'unripe'
        worlds = [SensingWorld(model,env) for env in (first,second)]
        for world in worlds:
            world.apply(Decision('start','navigate_depot_row'))
            while world.state.time < 3:
                world.apply(Decision('wait'))
            world.apply(Decision('start','detect_stem1'))
            world.apply(Decision('wait'))
        self.assertEqual(worlds[0].state,worlds[1].state)
        self.assertFalse(any(w.observations for w in worlds))
        for world in worlds:
            world.apply(Decision('wait'))
        self.assertEqual([w.observations[0].result for w in worlds],['ripe','unripe'])
        self.assertTrue(all(len(w.observations) == 3 for w in worlds))
        self.assertTrue(all({o.time for o in w.observations} == {5} for w in worlds))
        self.assertTrue(all({o.target for o in w.observations} == {'t1','t2','t3'} for w in worlds))
        self.assertFalse(any('truth-' in f for w in worlds for f in w.state.facts))

    def test_public_rollout_requires_an_observation_branch(self):
        parsed,_,_ = public()
        model = parsed[0]
        environment = load_environment(FOLDER/'environment.json',model)
        world = SensingWorld(model,environment)
        world.apply(Decision('start','navigate_depot_row'))
        while world.state.time < 3:
            world.apply(Decision('wait'))
        world.apply(Decision('start','detect_stem1'))
        with self.assertRaises(ObservationRequired):
            model.advance(world.state,5,random.Random(0))

    def test_scan_requires_completed_pick_and_is_limited_to_held_tomato(self):
        model = public()[0][0]
        world = SensingWorld(model,load_environment(FOLDER/'environment.json',model))
        world.apply(Decision('start','navigate_depot_row'))
        while world.state.time < 3:
            world.apply(Decision('wait'))
        world.apply(Decision('start','detect_stem1'))
        while world.state.time < 5:
            world.apply(Decision('wait'))
        self.assertNotIn(Decision('start','scan_t1'),model.legal(world.state))
        self.assertNotIn('observed-fresh t1',world.state.facts)
        self.assertIn(Decision('start','pick_t1'),model.legal(world.state))
        world.apply(Decision('start','pick_t1'))
        self.assertNotIn(Decision('start','scan_t1'),model.legal(world.state))
        while world.state.time < 7:
            world.apply(Decision('wait'))
        self.assertIn(Decision('start','scan_t1'),model.legal(world.state))
        self.assertNotIn(Decision('start','scan_t3'),model.legal(world.state))

    def test_rotten_fruit_resolves_only_after_discard_into_onboard_trash(self):
        model = public()[0][0]
        world = SensingWorld(model,load_environment(FOLDER/'environment.json',model))
        world.apply(Decision('start','navigate_depot_row'))
        while world.state.time < 3:
            world.apply(Decision('wait'))
        world.apply(Decision('start','detect_stem1'))
        while world.state.time < 5:
            world.apply(Decision('wait'))
        world.apply(Decision('start','pick_t3'))
        while world.state.time < 7:
            world.apply(Decision('wait'))
        world.apply(Decision('start','scan_t3'))
        while world.state.time < 10:
            world.apply(Decision('wait'))
        self.assertIn('observed-rotten t3',world.state.facts)
        self.assertIn(Decision('start','discard_t3'),model.legal(world.state))
        self.assertNotIn('resolved t3',world.state.facts)
        world.apply(Decision('start','discard_t3'))
        world.apply(Decision('wait'))
        self.assertIn('resolved t3',world.state.facts)
        self.assertIn('discarded t3',world.state.facts)
        self.assertIn('hand-empty',world.state.facts)

    def test_brl_navigation_requires_discarding_the_held_rotten_tomato_first(self):
        model = public()[0][0]
        world = SensingWorld(model,load_environment(FOLDER/'environment.json',model))
        world.apply(Decision('start','navigate_depot_row'))
        while world.state.time < 3:
            world.apply(Decision('wait'))
        world.apply(Decision('start','detect_stem1'))
        while world.state.time < 5:
            world.apply(Decision('wait'))
        world.apply(Decision('start','pick_t3'))
        while world.state.time < 7:
            world.apply(Decision('wait'))
        world.apply(Decision('start','scan_t3'))
        while world.state.time < 10:
            world.apply(Decision('wait'))
        self.assertNotIn(Decision('start','navigate_row_depot'),model.legal(world.state))
        self.assertNotIn(Decision('start','place_t3'),model.legal(world.state))
        self.assertIn(Decision('start','discard_t3'),model.legal(world.state))
        self.assertFalse(any(f.startswith('container-at internal-trash ') for f in world.state.facts))
        world.apply(Decision('start','discard_t3'))
        self.assertNotIn(Decision('start','navigate_row_depot'),model.legal(world.state))
        self.assertNotIn('robot-idle',world.state.facts)
        world.apply(Decision('wait'))
        self.assertIn('hand-empty',world.state.facts)
        self.assertIn('discarded t3',world.state.facts)
        self.assertIn('robot-idle',world.state.facts)
        self.assertIn(Decision('start','navigate_row_depot'),model.legal(world.state))

    def test_unknown_and_fresh_fruit_cannot_be_discarded(self):
        model = public()[0][0]
        world = SensingWorld(model,load_environment(FOLDER/'environment.json',model))
        world.apply(Decision('start','navigate_depot_row'))
        while world.state.time < 3:
            world.apply(Decision('wait'))
        world.apply(Decision('start','detect_stem1'))
        while world.state.time < 5:
            world.apply(Decision('wait'))
        world.apply(Decision('start','pick_t1'))
        while world.state.time < 7:
            world.apply(Decision('wait'))
        self.assertNotIn(Decision('start','discard_t1'),model.legal(world.state))
        world.apply(Decision('start','scan_t1'))
        while world.state.time < 10:
            world.apply(Decision('wait'))
        self.assertIn('observed-fresh t1',world.state.facts)
        self.assertNotIn(Decision('start','discard_t1'),model.legal(world.state))
        self.assertNotIn(Decision('start','navigate_row_depot'),model.legal(world.state))
        self.assertIn(Decision('start','place_t1'),model.legal(world.state))
        world.apply(Decision('start','place_t1'))
        world.apply(Decision('wait'))
        self.assertIn('at row',world.state.facts)
        self.assertIn('loaded t1',world.state.facts)
        self.assertIn('hand-empty',world.state.facts)
        self.assertIn(Decision('start','navigate_row_depot'),model.legal(world.state))

    def test_existing_adapters_do_not_silently_run_a_deterministic_projection(self):
        parsed,files,hashes = public()
        for name in ('tp_mcts','hops','onplan','rae_upom','mrta','pdts_ipdts'):
            with self.subTest(name=name):
                result = record(name,parsed,files,hashes)
                self.assertEqual(result['support'],'unsupported')
                self.assertIsNone(result['success'])
                self.assertEqual(result['observation_model'],'partial-fixed-state-perfect-sensing')

    def test_impossible_private_result_is_rejected(self):
        parsed,_,_ = public()
        data = json.loads((FOLDER/'environment.json').read_text())
        data['tomatoes']['t1']['detect'] = 'fresh'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'environment.json'
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'Unknown observation result'):
                load_environment(path,parsed[0])


if __name__ == '__main__':
    unittest.main()
