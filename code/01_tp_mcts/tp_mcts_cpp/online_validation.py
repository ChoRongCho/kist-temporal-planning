"""Independent Python replay of the irrevocably committed numeric PDDL trace.

Uses original grounded conditions/effects, not C++ transitions or search values.
This focused conjunctive temporal checker is not external VAL certification.
"""
from collections import defaultdict


def validate(model, trace):
    facts = set(model.initial_facts)
    numbers = dict(model.initial_numbers)
    events = defaultdict(lambda: {'start': [], 'end': [], 'calendar': []})
    rows = []
    def tick(t):
        return round(t * 1_000_000)
    for n, row in enumerate(trace):
        row = dict(row, index=n)
        rows.append(row)
        events[tick(row['start'])]['start'].append(row)
        events[tick(row['end'])]['end'].append(row)
    for timestamp, effects in model.calendar:
        events[tick(timestamp)]['calendar'].extend(effects)
    active = {}

    def value(x):
        if not isinstance(x, list):
            return float(x)
        if x[0] == '+':
            return value(x[1]) + value(x[2])
        if x[0] == '-':
            return value(x[1]) - value(x[2])
        return numbers[tuple(x)]

    def holds(x):
        if x[0] == 'not':
            return not holds(x[1])
        if x[0] in ('=', '<', '<=', '>', '>='):
            a, b = value(x[1]), value(x[2]); eps = 1e-8
            return {'=': abs(a-b) < eps, '<': a < b-eps, '>': a > b+eps,
                    '<=': a <= b+eps, '>=': a >= b-eps}[x[0]]
        return tuple(x) in facts

    def expr_reads(x):
        if not isinstance(x, list):
            return set()
        if x[0] in ('+', '-'):
            return expr_reads(x[1]) | expr_reads(x[2])
        return {('number', *x)}

    def reads(x):
        if x[0] == 'not':
            return reads(x[1])
        if x[0] in ('=', '<', '<=', '>', '>='):
            return expr_reads(x[1]) | expr_reads(x[2])
        return {('fact', *x)}

    def invariants():
        assert sum(model.actions[r['id']].robot for r in active.values()) <= 1, 'Concurrent robot work'
        for r in active.values():
            assert all(holds(c) for c in model.actions[r['id']].conditions['overall']), ('invariant', r)

    try:
        finish = max((tick(r['end']) for r in rows), default=0)
        if model.has_shift_deadline:
            assert finish < tick(model.horizon), 'Shift deadline'
        elif model.horizon is not None:
            assert finish <= tick(model.horizon), 'Search horizon'
        for now, event in sorted(events.items()):
            if now > finish:
                break
            invariants()
            updates = []
            def update(conditions, effects):
                assert all(holds(c) for c in conditions), ('condition', now, conditions)
                read = set().union(*(reads(c) for c in conditions)) if conditions else set()
                write = set()
                for e in effects:
                    if e[0] in ('increase', 'decrease'):
                        write.add(('number', *e[1])); read |= expr_reads(e[2])
                    else:
                        write |= reads(e)
                updates.append((read, write, effects))
            for phase in ('start', 'end'):
                for r in event[phase]:
                    a = model.actions[r['id']]
                    if phase == 'start':
                        assert abs(r['end']-r['start']-value(a.duration)) <= 1e-6, 'Changed fixed duration'
                    update(a.conditions[phase], a.effects[phase])
            if event['calendar']:
                update([], event['calendar'])
            for i, (r, w, _) in enumerate(updates):
                for rr, ww, _ in updates[:i]:
                    assert not (r & ww or rr & w or w & ww), ('simultaneous conflict', now)
            deltas, add, remove = [], set(), set()
            for _, _, effects in updates:
                for e in effects:
                    if e[0] in ('increase', 'decrease'):
                        deltas.append((tuple(e[1]), value(e[2]) * (1 if e[0] == 'increase' else -1)))
                    elif e[0] == 'not':
                        remove.add(tuple(e[1]))
                    else:
                        add.add(tuple(e))
            facts.difference_update(remove); facts.update(add)
            for key, delta in deltas:
                numbers[key] += delta
            for r in event['end']:
                del active[r['index']]
            for r in event['start']:
                active[r['index']] = r
            invariants()
            for key, n in numbers.items():
                if key[0] in ('basket-count', 'box-count'):
                    cap = (key[0].replace('count', 'capacity'), *key[1:])
                    assert 0 <= n <= numbers[cap], ('capacity', key, n)
                if key[0] == 'water-delivered':
                    assert 0 <= n <= numbers[('water-target', *key[1:])], ('water quantity', key, n)
        assert not active, 'Unfinished actions'
        assert all(holds(g) for g in model.goals), 'Final physical goals'
        assert all(n == 0 for k, n in numbers.items() if k[0] == 'basket-count'), 'Basket not empty'
        for k, n in numbers.items():
            if k[0] == 'water-delivered':
                assert n == numbers[('water-target', *k[1:])], 'Water target incomplete'
        presses = defaultdict(list)
        for r in rows:
            a = model.actions[r['id']]
            if a.schema == 'press_water_switch':
                presses[a.arguments[0]].append(r)
        for stem, seq in presses.items():
            seq.sort(key=lambda r: r['start'])
            assert all(b['start'] - a['end'] >= 1800-1e-6 for a, b in zip(seq, seq[1:])), ('cooldown', stem)
        return {'valid': True, 'validator': 'independent Python numeric committed-trace replay (not VAL)',
                'action_count': len(rows), 'goal_count': len(model.goals),
                'makespan': finish/1_000_000, 'final_numbers': {' '.join(k): n for k, n in numbers.items()}}
    except (AssertionError, KeyError, ValueError) as error:
        return {'valid': False, 'reason': str(error), 'validator': 'independent Python numeric replay (not VAL)'}
