#!/usr/bin/env python3
"""Validate PO YAML definitions against FO PDDL; historical command name retained.

Read-only definition checks. Does not execute a PO planner or print hidden truth.
"""
from fractions import Fraction
from collections import Counter
from math import factorial, prod
from pathlib import Path
import json
import re
import yaml
from validate_fo_plan import parse, section

BASE = Path(__file__).resolve().parents[2] / 'benchmark'
WATER_AUX = {'water-cycle-free', 'water-cycle-active', 'water-button-pending', 'water-button-completed', 'cooldown-pending'}
WATER_HELPERS = {'water-cycle-repeat', 'water-cycle-final', 'automatic-cooldown'}
TOMATO_ENCODING_AUX = WATER_AUX | {'basket-not-in-hand'}
BUTLER_FIXED_STAGES = {
    'start_cooking', 'cooking_cycle', 'start_dishwasher', 'dishwashing_cycle',
    'start_washer', 'washing_cycle', 'start_dryer', 'drying_cycle', 'mop_floor', 'floor_drying',
}
BUTLER_REMOVED_WRAPPERS = {
    'cooking_process', 'dishwasher_process', 'washer_process', 'dryer_process', 'floor_cleaning_process',
}
BUTLER_AUTOMATIC = {'cooking_cycle', 'dishwashing_cycle', 'washing_cycle', 'drying_cycle', 'floor_drying'}
BUTLER_REVISED = BUTLER_AUTOMATIC | {
    'start_cooking', 'start_dishwasher', 'start_washer', 'start_dryer', 'mop_floor',
    'plate_meal', 'unload_dishwasher',
}
BUTLER_REMOVED_PREDICATES = {
    'cooking-setup-pending', 'dishwashing-setup-pending', 'washing-setup-pending',
    'drying-setup-pending', 'floor-mop-pending',
}


PAIRS = [('01_tomato_fo', 'tomato_po'), ('02_butler_fo', 'butler_po')]


def expression(text):
    stack, roots = [], []
    for token in re.findall(r'\(|\)|[^\s()]+', text):
        if token == '(':
            node = []
            (stack[-1] if stack else roots).append(node)
            stack.append(node)
        elif token == ')':
            assert stack, ('unexpected closing parenthesis', text)
            stack.pop()
        elif stack:
            stack[-1].append(token)
        else:
            roots.append(token)
    assert not stack and len(roots) == 1, ('invalid expression', text)
    return roots[0]


def canonical(value):
    if isinstance(value, list):
        return tuple(canonical(v) for v in value)
    try:
        return Fraction(str(value))
    except ValueError:
        return str(value)


def phases(node):
    result = {'at_start': [], 'over_all': [], 'at_end': []}
    for term in node[1:]:
        result[{'start': 'at_start', 'end': 'at_end', 'all': 'over_all'}[term[1]]].append(canonical(term[2]))
    return {k: v for k, v in result.items() if v}


def yaml_phases(value):
    return {k: [canonical(expression(v)) for v in values] for k, values in value.items()}


def atom_check(node, domain, objects=None, parameters=()):
    assert isinstance(node, list) and node and node[0] in domain['predicates'], ('predicate', node)
    assert len(node) - 1 == len(domain['predicates'][node[0]]), ('arity', node)
    for arg in node[1:]:
        if arg.startswith('?'):
            assert arg in parameters, ('unbound parameter', arg)
        elif objects is not None:
            assert arg in objects, ('unknown object', arg)


def load(path):
    return yaml.safe_load(path.read_text())


def check():
    results = {}
    for fo_name, po_name in PAIRS:
        fo_dir, po_dir = BASE / '01_offline' / {'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler','05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[fo_name], BASE / {'tomato_po': '03_pomdp/01_tomato', 'butler_po': '03_pomdp/02_butler'}[po_name]
        assert {p.name for p in po_dir.iterdir()} == {'domain.yaml', 'instance'}
        assert {p.name for p in (po_dir / 'instance').iterdir()} == {f'p{i}.yaml' for i in range(1, 6)}
        domain, fo_domain = load(po_dir / 'domain.yaml'), parse(fo_dir / 'domain.pddl')
        assert domain['format'] == 'temporal-po-v1'
        assert domain['transition_model'] == 'categorical' and domain['time_unit'] == 'second'
        assert 'types' not in domain and 'landmarks' not in domain
        expected_predicates = {n[0]: n[1:] for n in section(fo_domain, ':predicates')[1:]}
        if fo_name == '01_tomato_fo':
            expected_predicates = {k: v for k, v in expected_predicates.items() if k not in TOMATO_ENCODING_AUX}
            expected_predicates['ripeness-detected'] = ['?t']
            expected_predicates['basket-in-hand'] = []
            expected_predicates['tomato-on-table'] = ['?t', '?l']
            assert set(domain['reward_model']) == {'default', 'failure_penalty'}
            assert domain['reward_model']['default'] == 0
            assert Fraction(str(domain['reward_model']['failure_penalty'])) <= 0
            semantics = domain['execution_semantics']
            assert semantics['endpoint_policy'] == 'finish_then_start'
            assert 'dependent_event_separation' not in semantics
            assert semantics['independent_events'] == 'simultaneous'
        if fo_name == '02_butler_fo':
            expected_predicates = {k: v for k, v in expected_predicates.items() if k not in BUTLER_REMOVED_PREDICATES}
        assert domain['predicates'] == expected_predicates
        assert domain['numeric_fluents'] == {n[0]: n[1:] for n in section(fo_domain, ':functions')[1:]}
        actions = domain['actions']
        if fo_name == '02_butler_fo':
            assert {name for name, a in actions.items() if a.get('automatic')} == BUTLER_AUTOMATIC
            assert not BUTLER_REMOVED_WRAPPERS.intersection(actions)
            assert all(Fraction(str(a['duration'])).denominator == 1 for a in actions.values()
                       if not str(a['duration']).startswith('(')), 'No artificial epsilon durations'
            assert '(not (dish-washed ?d))' not in actions['unload_dishwasher']['effects']['at_start']
            assert '(not (dish-washed ?p))' in actions['plate_meal']['transition']['outcomes'][0]['effects']
        for name, action in actions.items():
            transition = action['transition']
            assert transition['timing'] == 'at_end'
            assert sum(Fraction(str(o['probability'])) for o in transition['outcomes']) == 1
            assert all(Fraction(str(o['probability'])) >= 0 for o in transition['outcomes'])
        fo_actions = {n[1]: dict(zip(n[2::2], n[3::2])) for n in fo_domain
                      if isinstance(n, list) and n and n[0] == ':durative-action'}
        for name, original in fo_actions.items():
            if fo_name == '02_butler_fo' and name in BUTLER_REMOVED_WRAPPERS:
                continue
            if fo_name == '01_tomato_fo' and name in WATER_HELPERS:
                assert name not in actions
                continue
            current = actions[name]
            if fo_name == '02_butler_fo' and name == 'start_cooking':
                assert current['parameters'] == ['?m', '?p', '?l']
            else:
                assert current['parameters'] == original[':parameters'], (po_name, name, 'parameters')
            duration = current['duration']
            if isinstance(duration, str):
                duration = expression(duration)
            assert canonical(duration) == canonical(original[':duration'][2]), (po_name, name, 'duration')
            if fo_name == '02_butler_fo' and name in BUTLER_REVISED:
                # These corrected process/phase definitions intentionally differ
                # from the archived offline encoding. Native intent and full-goal
                # tests validate the automatic workflow, not false FO equality.
                outcomes = current['transition']['outcomes']
                if name in BUTLER_FIXED_STAGES:
                    assert [o['probability'] for o in outcomes] == [1]
                else:
                    assert [Fraction(str(o['probability'])) for o in outcomes] == [
                        Fraction(str(outcomes[0]['probability'])), 1-Fraction(str(outcomes[0]['probability']))]
                continue
            expected_conditions = phases(original[':condition'])
            if fo_name == '01_tomato_fo' and name == 'navigate':
                # Normalize the offline Boolean complement to its PO literal.
                expected_conditions['at_start'] = [
                    canonical(expression('(not (basket-in-hand))')) if c == canonical(expression('(basket-not-in-hand)')) else c
                    for c in phases(original[':condition'])['at_start']]
            if fo_name == '01_tomato_fo' and name in {'pick_tomato','pick_up_tomato'}:
                expected_conditions['at_start'].append(canonical(expression('(ripeness-detected ?t)')))
            if fo_name == '01_tomato_fo' and name == 'press_water_switch':
                expected_conditions['at_start'] = [c for c in expected_conditions['at_start'] if c[0] not in WATER_AUX]
                expected_conditions['at_start'].append(canonical(expression('(water-ready ?s)')))
                expected_conditions['over_all'] = [c for c in expected_conditions['over_all'] if c[0] not in WATER_AUX]
            assert yaml_phases(current['conditions']) == expected_conditions, (po_name, name, 'conditions')
            nominal_effects = {k: list(v) for k, v in current['effects'].items()}
            nominal_effects.setdefault('at_end', []).extend(current['transition']['outcomes'][0]['effects'])
            if fo_name == '01_tomato_fo' and name == 'press_water_switch':
                assert current['effects'] == {'at_start': ['(not (robot-idle))'], 'at_end': []}
                assert Counter(current['transition']['outcomes'][0]['effects']) == Counter([
                    '(robot-idle)', '(increase (water-delivered ?s) (water-dose ?s))', '(not (water-ready ?s))',
                    '(when (= (+ (water-delivered ?s) (water-dose ?s)) (water-target ?s)) (water-complete ?s))'])
                assert current['transition']['outcomes'][0]['delayed_effects'] == [
                    {'after': 1800, 'effects': ['(water-ready ?s)']}]
            else:
                expected_effects=phases(original[':effect'])
                if fo_name=='01_tomato_fo':
                    expected_effects={phase:[e for e in terms if
                        (e[1][0] if e[0]=='not' else e[0])!='basket-not-in-hand']
                        for phase,terms in expected_effects.items()}
                assert {k: Counter(v) for k, v in yaml_phases(nominal_effects).items() if v} == {
                    k: Counter(v) for k, v in expected_effects.items() if v}, (po_name, name, 'nominal effects')
            if fo_name == '01_tomato_fo' and name == 'navigate':
                assert current['observation'] == [
                    {'timing': 'at_end', 'model': 'exact_boolean_values',
                     'quantified_parameters': {'?where': 'location'}, 'fluents': ['(at ?where)']},
                    {'timing': 'at_end', 'model': 'exact_boolean_values',
                     'quantified_parameters': {'?t': 'tomato', '?where': 'location'},
                     'filter': '(and (on-vine ?t) (at ?where))', 'fluents': ['(tomato-at ?t ?where)']}]
                assert current['transition']['outcomes'][0]['probability'] == .9
                assert current['transition']['outcomes'][1]['probability'] == .1
            elif fo_name == '01_tomato_fo' and name == 'pick_tomato':
                assert current['observation'] == {'timing': 'at_end', 'model': 'exact_boolean_values',
                                                  'fluents': ['(holding-tomato ?t)']}
                assert current['transition']['outcomes'][0]['probability'] == .9
                assert current['transition']['outcomes'][1] == {
                    'name': 'failed', 'probability': .1, 'restore_start': True, 'effects': [], 'reward': 0}
            elif fo_name == '02_butler_fo' and name == 'navigate':
                assert current['observation'] == {
                    'timing': 'at_end', 'model': 'exact_boolean_values',
                    'quantified_parameters': {'?where': 'location'}, 'fluents': ['(at ?where)']}
                failure = current['transition']['outcomes'][1]
                assert failure['parameters'] == {'?actual': 'location'}
                assert failure['where'] == ['(not (= ?actual ?to))', '(or (= ?actual ?from) (connected ?from ?actual))']
                assert failure['effects'] == ['(at ?actual)']
                assert current['effects']['at_end'] == ['(robot-idle)']
            else:
                assert 'observation' not in current
            physical = not name.endswith('_process')
            outcomes = current['transition']['outcomes']
            if fo_name == '02_butler_fo' and name in BUTLER_FIXED_STAGES:
                assert [o['probability'] for o in outcomes] == [1]
                assert current['transition']['observe_outcome'] is True
                assert outcomes[0]['reward'] == 0
            elif physical:
                rate = Fraction(str(.9 if fo_name == '01_tomato_fo' else outcomes[0]['probability']))
                assert 0 < rate <= 1
                assert [Fraction(str(o['probability'])) for o in outcomes] == [rate, 1-rate], (po_name, name, 'probabilities')
                assert current['transition']['observe_outcome'] is True
                if name != 'navigate':
                    assert outcomes[1] == {'name': 'failed', 'probability': float(1-rate),
                                           'restore_start': True, 'effects': [], 'reward': 0}
                assert 'reward' not in current
                if fo_name == '01_tomato_fo':
                    assert outcomes[0].get('reward', 0) == (10 if name in {'pick_tomato', 'discard_tomato'} else 0)
            else:
                assert [o['probability'] for o in outcomes] == [1]
        expected = {'inspect_ripeness': 2, 'scan_quality': 3} if fo_name.startswith('01') else {'inspect_room': 5}
        physical_extensions = {'place_in_ground_basket', 'place_tomato_on_table', 'pick_up_tomato'} if fo_name == '01_tomato_fo' else set()
        assert set(actions) - set(fo_actions) == set(expected)
        if physical_extensions:
            placed, loaded = actions['place_in_ground_basket'], actions['place_in_basket']
            assert placed['duration'] == loaded['duration']
            assert placed['transition'] == loaded['transition'] and placed['effects'] == loaded['effects']
            assert '(basket-at ?b ?l)' in placed['conditions']['over_all']
            assert '(at ?l)' in placed['conditions']['over_all']
            assert '(basket-loaded ?b)' not in placed['conditions']['over_all']
            for action_name in physical_extensions:
                extra = actions[action_name]
                assert extra['transition']['outcomes'][0]['reward'] == 0
                assert [o['probability'] for o in extra['transition']['outcomes']] == [.9, .1]
        assert set(fo_actions) - set(actions) == (WATER_HELPERS if fo_name == '01_tomato_fo' else BUTLER_REMOVED_WRAPPERS)
        for name, duration in expected.items():
            sensor = actions[name]
            assert sensor['duration'] == duration
            assert sensor['observation']['timing'] == 'at_end'
            assert sensor['observation']['model'] == 'exact_boolean_values'
            expected_effects = {'at_start': ['(not (robot-idle))'], 'at_end': ['(robot-idle)']}
            if name == 'inspect_ripeness':
                expected_effects['at_end'].append('(ripeness-detected ?t)')
            assert sensor['effects'] == expected_effects
            assert 'reward' not in sensor
            for atom in sensor['observation']['fluents']:
                atom_check(expression(atom), domain, parameters=sensor['parameters'])
        summaries = []
        for index in range(1, 6):
            problem = load(po_dir / 'instance' / f'p{index}.yaml')
            original = parse(fo_dir / 'instance' / f'p{index}.pddl')
            assert problem['domain'] == domain['name']
            assert problem['objects'] == section(original, ':objects')[1:]
            objects = set(problem['objects'])
            assert len(objects) == len(problem['objects'])
            init = section(original, ':init')[1:]
            fo_facts = {tuple(f) for f in init if f[0] != '=' and not (f[0] == 'at' and len(f) == 3)}
            public = {tuple(expression(f)) for f in problem['initial_state']['public_facts']}
            hidden = {tuple(expression(f)) for f in problem['initial_state']['hidden_facts']}
            if fo_name == '01_tomato_fo':
                fo_facts = {f for f in fo_facts if f[0] not in TOMATO_ENCODING_AUX}
            assert not public & hidden and public | hidden == fo_facts, (po_name, index, 'initial world')
            for atom in public | hidden:
                atom_check(list(atom), domain, objects=objects)
            numeric = {canonical(expression(k)): Fraction(str(v)) for k, v in problem['initial_state']['numeric_values'].items()}
            assert numeric == {canonical(f[1]): Fraction(f[2]) for f in init if f[0] == '='}
            assert [(Fraction(str(f['time'])), canonical(expression(f['effect']))) for f in problem['timed_initial_literals']] == [
                (Fraction(f[1]), canonical(f[2])) for f in init if f[0] == 'at' and len(f) == 3]
            assert [canonical(expression(f)) for f in problem['goal']] == [canonical(f) for f in section(original, ':goal')[1][1:]]
            covered, possible_worlds = set(), 1
            belief_groups = [(g, False) for g in problem['initial_belief']['independent_groups']]
            belief_groups += [({**g, 'alternatives': [
                {'probability': Fraction(1,len(g['classes'])), 'true_fluents': c['true_fluents']}
                for c in g['classes']]}, True) for g in problem['initial_belief'].get('population_groups', [])]
            for group, counted in belief_groups:
                parameter = group['parameter']
                assert sum(Fraction(str(a['probability'])) for a in group['alternatives']) == 1
                assert all(Fraction(str(a['probability'])) > 0 for a in group['alternatives'])
                templates = {tuple(expression(f)) for f in group['fluents']}
                alternatives = [{tuple(expression(f)) for f in a['true_fluents']} for a in group['alternatives']]
                assert len({frozenset(a) for a in alternatives}) == len(alternatives)
                assert all(a <= templates for a in alternatives)
                for atom in templates:
                    atom_check(list(atom), domain, parameters=[parameter])
                actual_counts = [0]*len(alternatives)
                for entity in group['objects']:
                    assert entity in objects
                    def ground(atoms):
                        return {tuple(entity if word == parameter else word for word in atom) for atom in atoms}
                    footprint = ground(templates)
                    assert not footprint & public, (po_name, index, 'hidden fluent disclosed')
                    assert not footprint & covered, (po_name, index, 'overlapping belief groups')
                    covered |= footprint
                    assert hidden & footprint in [ground(a) for a in alternatives], (po_name, index, 'world outside prior')
                    actual_counts[[ground(a) for a in alternatives].index(hidden & footprint)] += 1
                if counted:
                    counts = [c['count'] for c in group['classes']]
                    assert actual_counts == counts and sum(counts) == len(group['objects'])
                    possible_worlds *= factorial(sum(counts)) // prod(factorial(n) for n in counts)
                    capacity = sum(v for k,v in numeric.items() if k[0]=='box-capacity')
                    assert counts[0] == capacity, 'All prior worlds must match the packing supply'
                else:
                    possible_worlds *= len(alternatives) ** len(group['objects'])
            assert hidden <= covered, (po_name, index, 'hidden truth without belief model')
            if fo_name == '01_tomato_fo':
                assert not any(f[0] == 'ripeness-detected' for f in public | hidden)
                # A physically ripe fruit is not pickable before sensing. A
                # negative sensing result also must not make unripe fruit pickable.
                guard = {tuple(expression(f)) for f in actions['pick_tomato']['conditions']['at_start']}
                ready = guard - {('ripeness-detected', '?t')}
                assert not guard <= ready
                assert guard <= ready | {('ripeness-detected', '?t')}
                assert not guard <= (ready - {('ripe', '?t')}) | {('ripeness-detected', '?t')}
                tomatoes = {f[1] for f in public if f[0] == 'tomato'}
                stems = {f[1] for f in public if f[0] == 'stem'}
                stem_locations = {f[1]: f[2] for f in public if f[0] == 'stem-at'}
                assert not any(f[0] in {'tomato-at', 'on-stem'} for f in public), 'Location leaked through public facts'
                groups = problem['initial_belief']['independent_groups']
                assert len(groups) == 2
                assert not problem['initial_belief'].get('population_groups')
                location_group = groups[0]
                quality_group = groups[1]
                assert set(quality_group['objects']) == tomatoes
                assert len(quality_group['alternatives']) == 3
                assert all(Fraction(str(a['probability'])) == Fraction(1, 3)
                           for a in quality_group['alternatives'])
                assert set(location_group['objects']) == tomatoes
                assert len(location_group['alternatives']) == len(stems)
                expected_assignments = {
                    frozenset({('on-stem', '?t', stem), ('tomato-at', '?t', stem_locations[stem])})
                    for stem in stems}
                assert {frozenset(tuple(expression(f)) for f in a['true_fluents'])
                        for a in location_group['alternatives']} == expected_assignments
                for atom in location_group['fluents']:
                    atom_check(expression(atom), domain, objects=objects, parameters=['?t'])
                # Arrival reveals only local presence, including absence; held/packed fruit is excluded.
                all_facts = public | hidden
                for destination in set(stem_locations.values()):
                    local_truth = {t for t in tomatoes if ('on-vine', t) in all_facts
                                   and ('tomato-at', t, destination) in all_facts}
                    assert local_truth
                    for observed in (False, True):
                        survivors = [a for a in location_group['alternatives']
                                     if (('(tomato-at ?t ' + destination + ')') in a['true_fluents']) == observed]
                        assert survivors, 'Local observation has no compatible location alternative'
                        if observed:
                            assert all('(tomato-at ?t ' + destination + ')' in a['true_fluents'] for a in survivors)
                        else:
                            assert all('(tomato-at ?t ' + destination + ')' not in a['true_fluents'] for a in survivors)
                    selected = next(iter(local_truth))
                    after_pick = all_facts - {('on-vine', selected)}
                    assert selected not in {t for t in tomatoes if ('on-vine', t) in after_pick
                                            and ('tomato-at', t, destination) in after_pick}
            predicates = [f[0] for f in fo_facts]
            row = {'instance': f'p{index}', 'initial_belief_worlds': possible_worlds}
            for pred in ['stem', 'tomato', 'box', 'room', 'garment']:
                if pred in predicates:
                    row[pred] = predicates.count(pred)
            summaries.append(row)
        results[po_name] = {'passed': True, 'archived_actions_compared': len(fo_actions) - (len(WATER_HELPERS) if fo_name == '01_tomato_fo' else len(BUTLER_REMOVED_WRAPPERS | BUTLER_REVISED)),
                            'physical_action_extensions': ['pick_tomato requires ripeness-detected',
                                'navigation allows held tomatoes, but not hand-held baskets; unload/place maintain basket-in-hand',
                                'all physical actions: 0.9 success, 0.1 failure with observed completion',
                                'failed watering retries immediately; successful watering completion schedules 1800-second cooldown'] if fo_name == '01_tomato_fo' else ['20 stochastic physical actions with action-dependent success rates; automatic deterministic equipment cycles replace offline envelopes', 'navigation failure mass uniform across valid non-target destinations; exact pose observed', 'full-duration no-work failure restores start reservations; native execution is checked separately'],
                            'sensing_actions': sorted(expected), 'instances': summaries}
    return {'status': 'passed', 'benchmarks': results,
            'limitations': ['definition checks only; no PO planner or simulator executed',
                           'Tomato quality classes and locations are independent priors; class counts are unknown to the robot',
                           'FO physical initial worlds/goals retained; obsolete Tomato water helper facts removed',
                           'unrevised actions match archived FO; corrected Butler setup/cycles/dish state and Tomato watering/carrying are validated by native regressions',
                           'feasibility of all other prior worlds is not assumed']}


if __name__ == '__main__':
    print(json.dumps(check(), ensure_ascii=False, indent=2))
