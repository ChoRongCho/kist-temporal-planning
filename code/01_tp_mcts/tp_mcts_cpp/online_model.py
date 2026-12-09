"""Ground the project's conjunctive numeric temporal PDDL for online execution.

No changes to input PDDL and no conversion of numeric goals to weaker goals.
The native event executor, not the planner, schedules declared timing envelopes.
"""
from dataclasses import dataclass
from itertools import product
import math
from .pddl_adapter import InputError, UnsupportedModel, sexpr, conjunction


def section(tree, name):
    return next(x for x in tree if isinstance(x, list) and x[0] == name)


@dataclass
class Action:
    schema: str
    arguments: tuple
    duration: object
    conditions: dict
    effects: dict
    robot: bool
    envelope: int = -1
    cooldown: int = -1


class OnlineModel:
    def __init__(self, domain_path, problem_path, max_groundings=200000, reference_horizon=None, *, reference=False):
        d, p = sexpr(domain_path), sexpr(problem_path)
        self.domain, self.name = d[1][1], p[1][1]
        if any(s[0] not in (':requirements', ':predicates', ':functions', ':durative-action') for s in d[2:]):
            raise InputError('Unsupported online domain section')
        for entry in p[2:]:
            if entry[0] not in (':domain', ':objects', ':init', ':goal', ':metric'):
                form = entry[1][0] if len(entry) > 1 and isinstance(entry[1], list) and entry[1] else ''
                error = UnsupportedModel if entry[0] == ':constraints' else InputError
                raise error(f"Unsupported online problem section: {entry[0]} {form}".rstrip())
        if section(p, ':domain')[1] != self.domain:
            raise InputError('Problem domain mismatch')
        supported = {':strips', ':durative-actions', ':fluents', ':numeric-fluents',
                     ':timed-initial-literals', ':negative-preconditions'}
        if set(section(d, ':requirements')[1:]) - supported:
            raise InputError('Online mode supports the untyped conjunctive numeric temporal subset')
        if any(x[0] in (':types', ':constants', ':constraints') for x in d[2:]):
            raise InputError('Online subset uses category predicates, not types/constraints')
        self.objects = next((s[1:] for s in p[2:] if s[0] == ':objects'), [])
        if any(not isinstance(x, str) or x == '-' for x in self.objects):
            raise InputError('Online subset requires untyped objects')
        self.facts, self.fact_ids, self.numbers, self.number_ids = [], {}, [], {}
        initial_facts, initial_numbers, self.calendar = set(), {}, []
        for f in section(p, ':init')[1:]:
            if f[0] == '=':
                initial_numbers[tuple(f[1])] = float(f[2])
            elif f[0] == 'at' and len(f) == 3 and isinstance(f[2], list):
                self.calendar.append((float(f[1]), conjunction(f[2])))
            else:
                initial_facts.add(tuple(f))
        self.initial_numbers = initial_numbers
        self.initial_facts = initial_facts
        schemas = [a for a in d[2:] if a[0] == ':durative-action']
        dynamic = set()
        for a in schemas:
            fields = dict(zip(a[2::2], a[3::2]))
            for e in conjunction(fields[':effect']):
                term = e[2]
                dynamic.add(term[1][0] if term[0] in ('not', 'increase', 'decrease') else term[0])
        for _, effects in self.calendar:
            for e in effects:
                dynamic.add(e[1][0] if e[0] == 'not' else e[0])
        static = {f for f in initial_facts if f[0] not in dynamic}
        self.actions = []
        candidates = 0
        for a in schemas:
            fields = dict(zip(a[2::2], a[3::2]))
            params = fields[':parameters']
            if any(not x.startswith('?') for x in params):
                raise InputError('Online subset requires untyped action parameters')
            duration = fields[':duration']
            if duration[:2] != ['=', '?duration'] or len(duration) != 3:
                raise InputError('Expected fixed duration expression')
            timed_conditions = conjunction(fields[':condition'])
            # Join static relations first. This avoids the untyped Cartesian
            # explosion while retaining all bindings admitted by the PDDL.
            joins = [c[2] for c in timed_conditions if c[:2] == ['at', 'start']
                     and c[2][0] not in dynamic
                     and c[2][0] not in ('not', '=', '<', '<=', '>', '>=')]
            bindings = [{}]
            for atom in joins:
                next_bindings = []
                for binding in bindings:
                    for fact in sorted(static):
                        if len(fact) != len(atom) or fact[0] != atom[0]:
                            continue
                        new = dict(binding)
                        for variable, value in zip(atom[1:], fact[1:]):
                            if variable.startswith('?') and new.get(variable, value) == value:
                                new[variable] = value
                            elif new.get(variable, variable) != value:
                                break
                        else:
                            next_bindings.append(new)
                bindings = next_bindings
            seen = set()
            for partial in bindings:
                missing = [x for x in params if x not in partial]
                for values in product(self.objects, repeat=len(missing)):
                    binding = {**partial, **dict(zip(missing, values))}
                    arguments = tuple(binding[x] for x in params)
                    if arguments in seen:
                        continue
                    seen.add(arguments)
                    candidates += 1
                    if candidates > max_groundings:
                        raise InputError('Online grounding budget exceeded')
                    def sub(x):
                        return [sub(v) for v in x] if isinstance(x, list) else binding.get(x, x)
                    conditions = {'start': [], 'overall': [], 'end': []}
                    feasible = True
                    for c in timed_conditions:
                        if c[:2] == ['over', 'all']:
                            stage = 'overall'
                        elif c[:2] in (['at', 'start'], ['at', 'end']):
                            stage = c[1]
                        else:
                            raise InputError(f'Unsupported online condition {c}')
                        term = sub(c[2])
                        atom = term[1] if term[0] == 'not' else term
                        if atom[0] not in dynamic and atom[0] not in ('=', '<', '<=', '>', '>='):
                            feasible &= (tuple(atom) in static) == (term[0] != 'not')
                        else:
                            conditions[stage].append(term)
                    if not feasible:
                        continue
                    effects = {'start': [], 'end': []}
                    for e in conjunction(fields[':effect']):
                        if e[:2] not in (['at', 'start'], ['at', 'end']):
                            raise InputError(f'Unsupported online effect {e}')
                        effects[e[1]].extend(conjunction(sub(e[2])))
                    robot = ['not', ['robot-idle']] in effects['start']
                    self.actions.append(Action(a[1], arguments, sub(duration[2]), conditions, effects, robot))
        if not self.actions:
            raise InputError('No online actions after grounding')
        self.grounding_candidates = candidates
        self.goals = conjunction(section(p, ':goal')[1])
        closing = [t for t, effects in self.calendar if ['not', ['shift-open']] in effects]
        self.has_shift_deadline = bool(closing)
        if reference or reference_horizon is not None:
            if len(closing) > 1:
                raise InputError('Multiple shift closing times in the reference PDDL model')
            self.horizon = closing[0] if closing else reference_horizon
            if self.horizon is not None and (not math.isfinite(self.horizon) or self.horizon <= 0):
                raise InputError('The PDDL search horizon must be finite and positive')
            # FiniteInput encodes every grounded start/end directly. The
            # dispatch metadata below is used by the historical numeric runner.
            return
        # Explicit adaptation of tomato's existing PDDL timing envelopes.
        # They are not new decision points or freely postponable end actions.
        by_key = {(a.schema, a.arguments): i for i, a in enumerate(self.actions)}
        for a in self.actions:
            if a.schema == 'press_water_switch':
                stem = a.arguments[0]
                a.envelope = by_key.get(('water-cycle-final', (stem,)), -1)
                a.cooldown = by_key.get(('automatic-cooldown', (stem,)), -1)
                # Repeat selection is done from numeric guards at dispatch.
                if a.envelope < 0:
                    raise InputError('Missing final watering envelope')
            elif a.schema in ('start_cooking', 'start_dishwasher', 'start_washer', 'start_dryer', 'mop_floor'):
                families = {
                    'start_cooking': ('cooking_process', 'cooking_cycle'),
                    'start_dishwasher': ('dishwasher_process', 'dishwashing_cycle'),
                    'start_washer': ('washer_process', 'washing_cycle'),
                    'start_dryer': ('dryer_process', 'drying_cycle'),
                    'mop_floor': ('floor_cleaning_process', 'floor_drying')}
                wrapper, cycle = families[a.schema]
                candidates = [(i, x) for i, x in enumerate(self.actions) if x.schema == wrapper
                    and (x.arguments == a.arguments if a.schema != 'start_cooking'
                         else (x.arguments[0], x.arguments[2]) == a.arguments)]
                if len(candidates) != 1:
                    raise InputError(f'Expected one envelope for {a.schema}{a.arguments}')
                a.envelope = candidates[0][0]
                cycle_args = a.arguments if a.schema == 'start_cooking' else a.arguments[:1]
                a.cooldown = by_key.get((cycle, cycle_args), -1)
                if a.cooldown < 0:
                    raise InputError(f'Missing automatic cycle for {a.schema}')
        allowed_background = {'water-cycle-final', 'water-cycle-repeat', 'automatic-cooldown',
            'cooking_process', 'cooking_cycle', 'dishwasher_process', 'dishwashing_cycle',
            'washer_process', 'washing_cycle', 'dryer_process', 'drying_cycle',
            'floor_cleaning_process', 'floor_drying'}
        unsupported = {a.schema for a in self.actions if not a.robot and a.schema not in allowed_background}
        if unsupported:
            raise InputError(f'Online automatic process rules not registered: {sorted(unsupported)}')
        if len(closing) != 1 or not math.isfinite(closing[0]) or closing[0] <= 0:
            raise InputError('Online model requires one fixed positive shift closing time')
        self.horizon = closing[0]

    def fact(self, key):
        key = tuple(key)
        if key not in self.fact_ids:
            self.fact_ids[key] = len(self.facts)
            self.facts.append(key)
        return self.fact_ids[key]

    def number(self, key):
        key = tuple(key)
        if key not in self.initial_numbers:
            raise InputError(f'Undefined numeric fluent {key}')
        if key not in self.number_ids:
            self.number_ids[key] = len(self.numbers)
            self.numbers.append(key)
        return self.number_ids[key]

    def expr(self, x):
        if not isinstance(x, list):
            value = float(x)
            if not math.isfinite(value):
                raise InputError('Non-finite numeric expression')
            return f'C {value:.17g}'
        if x[0] in ('+', '-') and len(x) == 3:
            return f'{x[0]} {self.expr(x[1])} {self.expr(x[2])}'
        if any(isinstance(y, list) for y in x):
            raise InputError(f'Unsupported online arithmetic {x}')
        return f'V {self.number(x)}'

    def condition(self, x):
        if x[0] in ('=', '<', '<=', '>', '>='):
            return f'N {x[0]} {self.expr(x[1])} {self.expr(x[2])}'
        atom, value = (x[1], 0) if x[0] == 'not' else (x, 1)
        return f'B {self.fact(atom)} {value}'

    def effect(self, x):
        if x[0] in ('increase', 'decrease'):
            return f'N {self.number(x[1])} {1 if x[0] == "increase" else -1} {self.expr(x[2])}'
        atom, value = (x[1], 0) if x[0] == 'not' else (x, 1)
        return f'B {self.fact(atom)} {value}'

    def serialize(self):
        def seq(items, convert):
            return str(len(items)) + '\n' + '\n'.join(convert(x) for x in items) + '\n'
        for fact in sorted(self.initial_facts):
            self.fact(fact)
        for key in sorted(self.initial_numbers):
            self.number(key)
        body = seq(self.goals, self.condition)
        repeats = {a.arguments[0]: i for i, a in enumerate(self.actions) if a.schema == 'water-cycle-repeat'}
        for a in self.actions:
            repeat = repeats.get(a.arguments[0], -1) if a.envelope >= 0 else -1
            body += f'{int(a.robot)} {a.envelope} {repeat} {a.cooldown}\n{self.expr(a.duration)}\n'
            for stage in ('start', 'overall', 'end'):
                body += seq(a.conditions[stage], self.condition)
            for stage in ('start', 'end'):
                body += seq(a.effects[stage], self.effect)
        for timestamp, effects in sorted(self.calendar):
            body += f'{timestamp:.17g}\n' + seq(effects, self.effect)
        body += self.butler_features() if self.domain == 'butler-fo' else self.tomato_features()
        header = f'TPONLINE1 {len(self.facts)} {len(self.numbers)} {len(self.actions)} {len(self.calendar)} {self.horizon:.17g}\n'
        initial = ' '.join(str(int(f in self.initial_facts)) for f in self.facts) + '\n'
        initial += ' '.join(f'{self.initial_numbers[k]:.17g}' for k in self.numbers) + '\n'
        return header + initial + body

    def tomato_features(self):
        """Public task-stage heuristic metadata, never an action sequence.

        The one-basket tomato family has this rollout heuristic.
        Numeric action applicability and final scoring remain the PDDL's.
        """
        facts = self.initial_facts
        objects = lambda pred: sorted(f[1] for f in facts if f[0] == pred)
        baskets, boxes, hives = objects('basket'), objects('box'), objects('hive')
        if not self.domain.startswith('tomato-') or len(baskets) != 1 or not boxes or len(hives) != 1:
            return 'NONE\n'
        locations = objects('location'); index = {x:i for i,x in enumerate(locations)}
        basket, hive = baskets[0], hives[0]
        packing = next(f[1] for f in facts if f[0] == 'packing-station')
        depot = next(f[2] for f in facts if f[0] == 'hive-at')
        goods = [t for t in objects('tomato') if ('ripe',t) in facts and ('fresh',t) in facts]
        bad = [t for t in objects('tomato') if ('ripe',t) in facts and ('rotten',t) in facts]
        stems = objects('stem')
        n = len(locations); distance = [[0 if i==j else 1e9 for j in range(n)] for i in range(n)]
        for a in self.actions:
            if a.schema == 'navigate':
                value = float(a.duration) if not isinstance(a.duration,list) else self.initial_numbers[tuple(a.duration)]
                distance[index[a.arguments[0]]][index[a.arguments[1]]] = value
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    distance[i][j] = min(distance[i][j], distance[i][k]+distance[k][j])
        f = lambda pred,*args: self.fact((pred,*args))
        num = lambda pred,*args: self.number((pred,*args))
        location_of = lambda pred,obj: index[next(x[2] for x in facts if x[:2] == (pred,obj))]
        lines = [f'TOMATO2 {n} {len(goods)} {len(bad)} {len(stems)} {index[packing]} {index[depot]} {len(boxes)}',
                 ' '.join(str(f('at',l)) for l in locations),
                 ' '.join(str(x) for row in distance for x in row)]
        for t in goods:
            lines.append(' '.join(map(str,[f('on-vine',t),f('holding-tomato',t),f('in-basket',t,basket),f('resolved',t),location_of('tomato-at',t)])))
        for t in bad:
            lines.append(' '.join(map(str,[f('on-vine',t),f('holding-tomato',t),f('resolved',t),location_of('tomato-at',t)])))
        for s in stems:
            lines.append(' '.join(map(str,[num('water-delivered',s),num('water-target',s),num('water-dose',s),f('water-complete',s),location_of('stem-at',s)])))
        lines.append(' '.join(map(str,[f('basket-loaded',basket),f('holding-basket',basket),num('basket-count',basket),num('basket-capacity',basket)])))
        lines.append(' '.join(str(f('basket-at',basket,l)) for l in locations))
        for box in boxes:
            lines.append(' '.join(map(str,[num('box-count',box),num('box-capacity',box),f('box-on-conveyor',box)])))
        lines.append(' '.join(map(str,[f('hive-closed',hive),f('hive-open',hive),f('hive-serviced',hive),f('hive-open-window',hive),f('hive-close-window',hive)])))
        return '\n'.join(lines)+'\n'

    def butler_features(self):
        """Public milestone agenda used only for rollout cost, not dispatch.

        This is explicit domain knowledge: breakfast, restocking, pot reuse,
        laundry, non-kitchen rooms, dinner, final dishes and kitchen cleanup.
        No timed action sequence or offline solver output is supplied.
        """
        facts = self.initial_facts
        objects = lambda pred: sorted(x[1] for x in facts if x[0] == pred)
        tasks = []
        f = lambda pred, *args: self.fact((pred, *args))
        def task(goals, bypass=(), window=-1):
            tasks.append((list(goals), list(bypass), window))
        task([f('plated', 'breakfast')], window=f('meal-window', 'breakfast'))
        kitchen = objects('kitchen')[0]
        shop = objects('shop')[0]
        bag = objects('shopping-bag')[0]
        for g in objects('grocery-list'):
            # Relaxing deletes otherwise overlooks transporting the same bag
            # both ways: its initial kitchen location is not a second bag.
            later = [f('groceries-collected', g), f('groceries-paid', g), f('groceries-stored', g)]
            task([f('object-at', bag, shop)], later)
            task([f('groceries-collected', g)], later[1:])
            task([f('groceries-paid', g)], later[2:])
            task([f('object-at', bag, kitchen)], later[2:])
            task([f('groceries-stored', g)])
        # Reusing the shared pot requires a wash before dinner. Once dinner
        # starts, this prerequisite must not become a new unfinished task.
        for d in objects('dish'):
            task([f('dish-stored', d)], [f('meal-in-pot', 'dinner', d), f('plated', 'dinner')])
        for g in objects('garment'):
            batch = next(x[2] for x in facts if x[:2] == ('member-of', g))
            wardrobe = next(x[1] for x in facts if x[0] == 'wardrobe')
            task([f('garment-collected', g, batch)], [f('stored-in', g, wardrobe)])
        for b in objects('laundry-batch'):
            basket = next(x[1] for x in facts if x[0] == 'basket-for' and x[2] == b)
            task([f('object-at', basket, objects('laundry-room')[0])], [f('washed', b)])
            task([f('washed', b)])
            task([f('dried', b)])
        for g in objects('garment'):
            task([f('folded', g)])
        for g in objects('garment'):
            wardrobe = next(x[1] for x in facts if x[0] == 'wardrobe')
            task([f('stored-in', g, wardrobe)])
        kitchens = objects('kitchen')
        for room in objects('room'):
            if room not in kitchens:
                task([f('clean', room), f('floor-dry', room), f('floor-process-ready', room)])
        task([f('plated', 'dinner')], window=f('meal-window', 'dinner'))
        for d in objects('dish'):
            task([f('dish-stored', d)])
        for room in kitchens:
            task([f('clean', room), f('floor-dry', room), f('floor-process-ready', room)])
        lines = [f'BUTLER1 {len(tasks)}']
        for goals, bypass, window in tasks:
            lines.append(' '.join(map(str, [window, len(goals), *goals, len(bypass), *bypass])))
        return '\n'.join(lines) + '\n'
