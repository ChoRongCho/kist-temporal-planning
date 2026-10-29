"""Strict JSON scenarios and the existing three-file PDDL/JSON input subset."""
from __future__ import annotations
import importlib
import itertools
import json
import math
from pathlib import Path
import sys
import types
from .model import Action, Case, Cleanup, Event, Goal, Group, Model, Outcome


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate JSON key: ' + key)
            result[key] = value
        return result
    return json.loads(Path(path).read_text(), object_pairs_hook=unique)


def fields(value, allowed, required=()):
    if not isinstance(value, dict) or set(value) - set(allowed) or set(required) - set(value):
        raise ValueError('Invalid fields; allowed=' + str(sorted(allowed)) + ', required=' + str(sorted(required)))


def number(value, *, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError('Expected finite ' + ('positive' if positive else 'nonnegative') + ' number')
    return float(value)


def literal(item):
    if isinstance(item, str) and item and item != '!':
        return (item[1:], False) if item.startswith('!') else (item, True)
    fields(item, {'atom', 'value'}, {'atom', 'value'})
    if type(item['value']) is not bool or not isinstance(item['atom'], list) or not item['atom'] or not all(isinstance(t, str) for t in item['atom']):
        raise ValueError('Malformed Boolean literal')
    return ' '.join(item['atom']), item['value']


def literals(items):
    if not isinstance(items, list):
        raise ValueError('Literals must be a list')
    result = tuple(literal(x) for x in items)
    if len({name for name, _ in result}) != len(result):
        raise ValueError('Duplicate literal assignments')
    return result


def groups(definitions):
    result = []
    for definition in definitions:
        fields(definition, {'fluents', 'cases'}, {'cases'})
        cases = []
        for c in definition['cases']:
            fields(c, {'when', 'outcomes'}, {'when', 'outcomes'})
            outcomes = []
            for out in c['outcomes']:
                fields(out, {'probability', 'effects'}, {'probability', 'effects'})
                p = number(out['probability'])
                if p > 1:
                    raise ValueError('Probability exceeds 1')
                outcomes.append(Outcome(p, literals(out['effects'])))
            if not outcomes or not math.isclose(sum(x.probability for x in outcomes), 1.0, abs_tol=1e-9):
                raise ValueError('Outcome probabilities must sum to 1')
            cases.append(Case(literals(c['when']), tuple(outcomes)))
        variables = sorted({name for c in cases for name, _ in c.when})
        if not cases or len(variables) > 16:
            raise ValueError('Probability cases empty or more than 16 guard facts')
        from .model import holds
        for bits in itertools.product((False, True), repeat=len(variables)):
            facts = {v for v, b in zip(variables, bits) if b}
            if sum(holds(facts, c.when) for c in cases) != 1:
                raise ValueError('Probability guards must be exclusive and exhaustive')
        result.append(Group(tuple(cases)))
    return tuple(result)


def goal(definition, deadline):
    if isinstance(definition, str):
        return Goal(definition, literals([definition]), deadline)
    fields(definition, {'name', 'conditions', 'deadline'}, {'name', 'conditions'})
    if not isinstance(definition['name'], str) or not definition['name']:
        raise ValueError('Goal name must be a nonempty string')
    return Goal(definition['name'], literals(definition['conditions']), number(definition.get('deadline', deadline)))


def load_scenario(path):
    spec = read_json(path)
    fields(spec, {'format', 'name', 'deadline', 'initial', 'goals', 'actions', 'events',
                  'safety', 'tick', 'finish_at_deadline', 'methods', 'root_task'},
           {'format', 'name', 'deadline', 'initial', 'goals', 'actions'})
    if spec['format'] != 'temporal-baseline-1':
        raise ValueError('Expected temporal-baseline-1')
    return build(spec)


def build(spec):
    deadline = number(spec['deadline'], positive=True)
    actions = []
    for a in spec['actions']:
        fields(a, {'name', 'duration', 'conditions', 'effects', 'probabilistic_effects', 'resources',
                   'interrupt', 'earliest', 'latest_end'}, {'name', 'duration'})
        c, e = a.get('conditions', {}), a.get('effects', {})
        fields(c, {'start', 'overall', 'end'}); fields(e, {'start', 'end'})
        pg = a.get('probabilistic_effects', {})
        fields(pg, {'start', 'end'})
        cleanup = None
        if a.get('interrupt') is not None:
            x = a['interrupt']
            fields(x, {'conditions', 'duration', 'effects', 'invariants'}, {'duration'})
            cleanup = Cleanup(literals(x.get('conditions', [])), number(x['duration']),
                              literals(x.get('effects', [])), literals(x.get('invariants', [])))
        resources = a.get('resources', [])
        if not isinstance(a['name'], str) or not a['name'] or len(resources) != len(set(resources)):
            raise ValueError('Invalid action name/resources')
        actions.append(Action(a['name'], number(a['duration']), literals(c.get('start', [])),
            literals(c.get('overall', [])), literals(c.get('end', [])),
            literals(e.get('start', [])), literals(e.get('end', [])),
            groups(pg.get('start', [])), groups(pg.get('end', [])), tuple(resources), cleanup,
            number(a.get('earliest', 0)), number(a.get('latest_end', deadline))))
    initial = {name for name, value in literals(spec['initial']) if value}
    goals = tuple(goal(g, deadline) for g in spec['goals'])
    names = {g.name for g in goals}
    if len(names) != len(goals) or any(g.deadline > deadline for g in goals):
        raise ValueError('Duplicate goals or goal deadline outside episode')
    finish = spec.get('finish_at_deadline', False)
    if type(finish) is not bool:
        raise ValueError('finish_at_deadline must be Boolean')
    model = Model(actions, initial, goals, deadline, safety=literals(spec.get('safety', [])),
                  tick=number(spec.get('tick', 1), positive=True), finish_at_deadline=finish)
    events = []
    for i, e in enumerate(spec.get('events', [])):
        fields(e, {'time', 'name', 'effects', 'goals'}, {'time'})
        t = number(e['time'])
        new_goals = tuple(goal(g, deadline) for g in e.get('goals', []))
        if t > deadline or any(g.deadline < t or g.deadline > deadline or g.name in names for g in new_goals):
            raise ValueError('Event time/deadline/goal name invalid')
        if len({g.name for g in new_goals}) != len(new_goals):
            raise ValueError('Duplicate event goal names')
        names.update(g.name for g in new_goals)
        events.append(Event(t, e.get('name', 'event-' + str(i)), literals(e.get('effects', [])), new_goals))
    if events and not finish:
        raise ValueError('Event scenarios require finish_at_deadline=true to evaluate the whole episode')
    return model, tuple(events), spec.get('methods', []), spec.get('root_task', 'mission'), spec['name']


def load_bundle(domain, problem, config):
    # Import only the existing dependency-free input reader. Do not import UP,
    # its global argument parser, or the other project's generic `scripts` package.
    package = '_baseline_pddl'
    if package not in sys.modules:
        mod = types.ModuleType(package)
        mod.__path__ = [str(Path(__file__).resolve().parents[1] / 'scripts' / 'input')]
        sys.modules[package] = mod
    parse = importlib.import_module(package + '.pddl').pddl_spec
    cfg = read_json(config)
    fields(cfg, {'format', 'deadline', 'actions', 'groundings', 'symbols', 'experiment'}, {'format', 'deadline'})
    if cfg['format'] not in {'tp-mcts-extensions-1', 'tp-mcts-extensions-2'}:
        raise ValueError('Unsupported config format')
    spec = parse(domain, problem, cfg['deadline'], cfg.get('groundings'))
    overrides = cfg.get('actions', {})
    names = {a['name'] for a in spec['actions']}
    if set(overrides) - names:
        raise ValueError('Unknown action override')
    converted = []
    for a in spec['actions']:
        a = dict(a)
        a.pop('kind', None)
        a.setdefault('duration', 0)
        ext = overrides.get(a['name'], {})
        if cfg['format'] == 'tp-mcts-extensions-1' and ext:
            fields(ext, {'end_outcomes'}, {'end_outcomes'})
            a['effects']['end'] = []
            a['probabilistic_effects'] = {'end': [{'cases': [{'when': [], 'outcomes': ext['end_outcomes']}]}]}
        elif ext:
            fields(ext, {'probabilistic_effects'}, {'probabilistic_effects'})
            # Existing UP input attaches groups at END for duratives, START for instants.
            phase = 'end' if a['duration'] else 'start'
            a['probabilistic_effects'] = {phase: ext['probabilistic_effects']}
        converted.append(a)
    model, events, methods, task, name = build({'name': spec['name'], 'deadline': spec['deadline'],
        'actions': converted, 'initial': spec['initial'],
        'goals': [{'name': ' '.join(g), 'conditions': [{'atom': g, 'value': True}]} for g in spec['goals']]})
    return model, events, methods, task, name
