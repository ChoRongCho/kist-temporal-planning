#!/usr/bin/env python3
"""Check draft knowledge/observation contracts; this is not an online planner.

Run from anywhere: python3 run/check_po_drafts.py
Reads private truth only as a test environment and never prints hidden labels.
"""
from pathlib import Path
import json
import re
from validate_fo_plan import parse, section

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'code/data/benchmarks'


def initial_facts(problem):
    return {tuple(f) for f in section(problem, ':init')[1:]
            if f[0] != '=' and not (f[0] == 'at' and len(f) == 3)}


def atom(text, value):
    text = text.replace('?t', value).replace('?l', value)
    name, args = re.fullmatch(r'([\w-]+)\(([^()]*)\)', text).groups()
    return (name, *[v.strip() for v in args.split(',') if v.strip()])


def tomato_observe(facts, private, trigger, tomato):
    rule = next(r for r in private['observation_rules'] if r['trigger'] == trigger)
    pending = 'ripeness-observation-pending' if trigger.startswith('inspect_ripeness') else 'quality-observation-pending'
    assert (pending, tomato) in facts, 'Observation requested before sensor completion'
    field = rule['read_private'].rsplit('.', 1)[1]
    outcome = private['initial_hidden_state']['tomato_labels'][tomato][field]
    branch = rule['branches'][outcome]
    if branch.get('requires_actual'):
        assert atom(branch['requires_actual'], tomato) in facts
    before = facts.copy()
    for item in rule['remove']:
        facts.discard(atom(item, tomato))
    for item in branch['add']:
        facts.add(atom(item, tomato))
    assert all(len(f) == 2 and f[1] == tomato for f in before ^ facts), 'Observation leaked another object'
    return outcome


def room_observe(facts, vector, room):
    assert ('room-observation-pending', room) in facts, 'Observation requested before sensor completion'
    before = facts.copy()
    for pred, value in vector.items():
        facts.discard(('known-' + pred, room))
        if value:
            facts.add(('known-' + pred, room))
    facts.discard(('room-unknown', room))
    facts.discard(('room-observation-pending', room))
    facts.add(('room-inspected', room))
    assert all(len(f) == 2 and f[1] == room for f in before ^ facts), 'Observation leaked another room'


def check():
    results = {}
    for name, relative in [('tomato_po', 'drafts/01_tomato_po'), ('butler_po', 'drafts/02_butler_po')]:
        folder = BASE / relative
        assert {p.name for p in folder.iterdir()} == {'domain.pddl', 'problem.pddl', 'scenario.robot.json', 'scenarion.private.json'}
        d, p = parse(folder / 'domain.pddl'), parse(folder / 'problem.pddl')
        public = json.loads((folder / 'scenario.robot.json').read_text())
        private = json.loads((folder / 'scenarion.private.json').read_text())
        assert public['scope']['durations'] == 'fixed deterministic seconds'
        assert not public['scope']['unexpected_events'] and not public['scope']['goal_arrivals']
        assert private['unexpected_events'] == [] and private['goal_arrivals'] == []
        assert not any(x[0] == ':types' for x in d if isinstance(x, list))
        assert section(p, ':domain')[1] == section(d, 'domain')[1]
        actions = {a[1]: dict(zip(a[2::2], a[3::2])) for a in d if isinstance(a, list) and a[0] == ':durative-action'}
        fo_dir = BASE / private['source_fo_instance'].split('/')[0]
        fo_actions = {a[1]: dict(zip(a[2::2], a[3::2])) for a in parse(fo_dir / 'domain.pddl') if isinstance(a, list) and a[0] == ':durative-action'}
        assert all(actions[n][':duration'] == a[':duration'] for n, a in fo_actions.items())
        for sensor, specification in public['observation_actions'].items():
            assert float(actions[sensor][':duration'][2]) == specification['duration_seconds']
        assert private['evaluation']['physical_goal'] == section(parse(BASE / private['source_fo_instance']), ':goal')[1]
        source_problem = parse(BASE / private['source_fo_instance'])
        def calendar(problem):
            return [f for f in section(problem, ':init')[1:] if f[0] == 'at' and len(f) == 3]
        assert calendar(source_problem) == calendar(p), 'FO time windows changed'
        assert 'base_fo_instance' not in public, 'Private world provenance leaked into planner input'
        facts = initial_facts(p)
        if name == 'tomato_po':
            tomatoes = {f[1] for f in facts if f[0] == 'tomato'}
            assert not any(f[0] in ['ripe', 'unripe', 'fresh', 'rotten', 'known-ripe', 'known-unripe', 'known-fresh', 'known-rotten', 'resolved'] for f in facts)
            assert all(('unknown-ripeness', t) in facts and ('unknown-quality', t) in facts for t in tomatoes)
            assert ['at', 'start', ['known-ripe', '?t']] in actions['pick_tomato'][':condition']
            assert ['at', 'start', ['known-fresh', '?t']] in actions['place_in_basket'][':condition']
            labels = private['initial_hidden_state']['tomato_labels']
            assert all(v in public['initial_possibilities']['per_tomato_label_classes'] for v in labels.values())
            cases = 0
            for label in ['unripe', 'fresh', 'rotten']:
                t = next(t for t, v in labels.items() if v['ripeness'] == label or v['quality'] == label)
                state = facts.copy()
                try:
                    tomato_observe(state, private, 'inspect_ripeness.end', t)
                except AssertionError:
                    pass
                else:
                    raise AssertionError('Premature observation accepted')
                assert ('known-ripe', t) not in state and ('known-fresh', t) not in state
                state.add(('ripeness-observation-pending', t))
                tomato_observe(state, private, 'inspect_ripeness.end', t)
                if label == 'unripe':
                    assert ('resolved', t) in state and ('on-vine', t) in state
                    assert ('known-unripe', t) in state and ('known-ripe', t) not in state
                else:
                    assert ('known-ripe', t) in state and ('known-fresh', t) not in state
                    state.add(('quality-observation-pending', t))
                    tomato_observe(state, private, 'scan_quality.end', t)
                    assert ('known-' + label, t) in state
                    if label == 'rotten':
                        assert ('known-fresh', t) not in state
                cases += 1
            results[name] = {'passed': True, 'observation_branch_cases': cases, 'unknown_not_false': True, 'inherited_durations_preserved': True}
        else:
            assert ['at', 'start', ['known-untidy', '?l']] in actions['tidy_room'][':condition']
            modes = list(public['room_mode_definitions'].values())
            assert len(modes) == 2 and {v['clean'] for v in modes} == {True, False}
            cases = 0
            for room in public['initial_possibilities']:
                assert ('room-unknown', room) in facts and ('known-clean', room) not in facts
                for vector in modes:
                    state = facts.copy()
                    try:
                        room_observe(state, vector, room)
                    except AssertionError:
                        pass
                    else:
                        raise AssertionError('Premature observation accepted')
                    state.add(('room-observation-pending', room))
                    room_observe(state, vector, room)
                    assert (('known-clean', room) in state) == vector['clean']
                    assert (('known-untidy', room) in state) == vector['untidy']
                    assert ('room-unknown', room) not in state
                    cases += 1
            results[name] = {'passed': True, 'observation_branch_cases': cases, 'unknown_not_false': True, 'inherited_durations_preserved': True}
    return {'status': 'passed', 'drafts': results, 'limitations': ['specification/observation contract tests only', 'no executable online planner or full PO execution adapter', 'not VAL certification']}


if __name__ == '__main__':
    print(json.dumps(check(), ensure_ascii=False, indent=2))
