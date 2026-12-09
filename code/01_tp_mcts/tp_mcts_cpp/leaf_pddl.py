"""PDDL for one sampled future, retaining the actual transitions in the prefix."""
from collections import defaultdict, deque
from dataclasses import replace
from fractions import Fraction

from .leaf_task import End
from .pddl_adapter import UnsupportedModel


def sec(value):
    # PDDL accepts decimal durations, not rational literals.
    n = value.denominator
    for p in (2, 5):
        while n % p == 0:
            n //= p
    if n != 1:
        raise UnsupportedModel(f'Nonterminating decimal PDDL timestamp {value}')
    from decimal import Decimal, localcontext
    with localcontext() as c:
        c.prec = len(str(abs(value.numerator))) + len(str(value.denominator))*4 + 4
        return format(Decimal(value.numerator)/Decimal(value.denominator), 'f')


def atom(f):
    return f'(f{f})' if f >= 0 else f'(n{~f})'


def stage(terms, where, *, effect=False, negated=frozenset(), counters=frozenset()):
    result = []
    for f in sorted(terms):
        base = f if f >= 0 else ~f
        if base in counters:
            if effect:
                op = 'increase' if f >= 0 else 'decrease'
                values = [f'({op} (running{base}) 1)']
            else:
                relation = '>' if f >= 0 else '='
                values = [f'({relation} (running{base}) 0)']
        else:
            values = [atom(f)] if f >= 0 or ~f in negated else []
            if effect and (f < 0 or f in negated):
                values.append(f'(not {atom(~f)})')
        for value in values:
            result.append(f'({where} {value})' if where else value)
    return result


def render_operator(op, negated, used=None, installed=None, horizon=False, counters=frozenset()):
    if op.end_id < 0:
        pre = stage(op.start.pre, None, negated=negated, counters=counters)
        eff = stage(op.start.effects, None, effect=True, negated=negated, counters=counters)
        stages = None
    else:
        pre = stage(op.start.pre, 'at start', negated=negated, counters=counters)
        pre += stage(op.invariant, 'over all', negated=negated, counters=counters)
        pre += stage(op.end.pre, 'at end', negated=negated, counters=counters)
        eff = stage(op.start.effects, 'at start', effect=True, negated=negated, counters=counters)
        eff += stage(op.end.effects, 'at end', effect=True, negated=negated, counters=counters)
        stages = f'(= ?duration {sec(op.lo)})' if op.lo == op.hi else (
            f'(and (>= ?duration {sec(op.lo)}) (<= ?duration {sec(op.hi)}))')
    if horizon:
        pre.append('(over all (before-deadline))' if stages else '(before-deadline)')
    if used:
        pre.append(f'(at start ({used}))' if stages else f'({used})')
        eff.append(f'(at start (not ({used})))' if stages else f'(not ({used}))')
    if installed:
        eff.append(f'(at start ({installed}))' if stages else f'({installed})')
    if stages:
        return (f'(:durative-action {op.name} :parameters () :duration {stages} '
                f':condition (and {" ".join(pre)}) :effect (and {" ".join(eff)}))')
    return f'(:action {op.name} :parameters () :precondition (and {" ".join(pre)}) :effect (and {" ".join(eff)}))'


def fold_start_outcomes(task, ops, prefix):
    """Restore the single physical durative action for a stochastic at-start outcome."""
    holds = task.start_outcome_holds
    if not holds:
        return ops, prefix, {}
    by_start = {op.start_id: op for op in ops}
    groups = defaultdict(list)
    for trigger, (instant, hold) in holds.items():
        groups[instant].append((trigger, by_start[hold]))
    by_hold = {op.start_id for group in groups.values() for _, op in group}
    end_ids = {op.end_id: group[0][1].end_id for group in groups.values() for _, op in group}

    def merge(start_id, start):
        group = groups[start_id]
        matches = [(t, op) for t, op in group if t in start.effects]
        if not matches:
            return None
        if len(matches) != 1:
            raise UnsupportedModel('One start outcome activated several hold durations')
        trigger, helper = matches[0]
        canonical = group[0][1]
        if (helper.lo, helper.hi, helper.invariant) != (canonical.lo, canonical.hi, canonical.invariant):
            raise UnsupportedModel('Outcome-dependent hold duration or invariant in PDDL replay')
        effects = (start.effects - {trigger}) | (helper.start.effects - {~trigger})
        return replace(helper, start_id=canonical.start_id, end_id=canonical.end_id,
                       start=End(start.pre, effects))

    future = []
    for op in ops:
        if op.start_id in by_hold:
            continue
        merged = merge(op.start_id, op.start) if op.start_id in groups else None
        future.append(replace(merged, name=op.name) if merged else op)
    history = []
    past = {}
    for i, at, event in prefix:
        if i in by_hold:
            continue
        merged = merge(i, event) if i in groups else None
        if merged:
            past[len(history)] = merged
            history.append((merged.start_id, at, merged.start))
        else:
            history.append((end_ids.get(i, i), at, event))
    return future, history, past


def physical_graph_leaf(task, ops, prefix, request):
    """Present one physical durative action to a graph, including observed pending ends."""
    if not task.start_outcome_holds:
        return ops, prefix, request, {}
    future, history, starts = fold_start_outcomes(task, ops, prefix)
    active = {}
    for k, (i, at, _) in enumerate(history):
        if k in starts:
            op = starts[k]
            active[op.end_id] = at, op
        else:
            active.pop(i, None)
    helper_ends = {task.actions[hold][1] for _, hold in task.start_outcome_holds.values()}
    pending = [(i, at) for i, at in request['pending'] if i not in helper_ends]
    # The at-start outcome is already observed, even at the leaf immediately
    # before the engine installs its mandatory duration at the same timestamp.
    for i, (at, op) in active.items():
        pending.append((i, at + op.lo))
    return future, history, dict(request, pending=pending), {i: op for i, (_, op) in active.items()}


def project(task, ops, calendar, prefix):
    """Replay committed occurrences, then evaluate the sampled operators at the leaf."""
    ops, prefix, actual_starts = fold_start_outcomes(task, ops, prefix)
    by_id = defaultdict(list)
    for op in ops:
        by_id[op.start_id].append(op)
    pending = defaultdict(deque)
    occurrences = {}
    timed = {end: (t, event) for t, end, event in calendar}
    names = {}
    for k, (i, t, event) in enumerate(prefix):
        if i in timed:
            continue
        a = task.actions[i]
        if a[0] in (0, 1):
            occurrences[k] = [i, t, event, None, None]
            if a[0] == 1:
                pending[a[1]].append(k)
        else:
            index = pending[i].popleft()
            occurrences[index][3:] = [t, event]
            names[k] = index
    copies = []
    rows = []
    for k, (i, t, start, ended, end) in occurrences.items():
        candidates = by_id[i]
        actual = actual_starts.get(k)
        if actual and end is None:
            # The observed start determines which completion is still pending.
            end = actual.end
        if not candidates and actual is None:
            raise UnsupportedModel(f'No future operator for recorded action {i}')
        exact = [a for a in candidates if a.start == start and (end is None or a.end == end)]
        if exact and (end is not None or len({a.end for a in exact}) == 1):
            op = exact[0]
        else:
            # An already completed occurrence keeps its realized end effects.
            ends = {a.end for a in candidates if a.start.pre == start.pre}
            if end is None and len(ends) > 1:
                raise UnsupportedModel(f'Pending action {i} has conditional end effects with several possible guards in reference replay')
            template = actual if actual is not None else candidates[0]
            op = replace(template, start=start,
                         end=end if end is not None else next(iter(ends), template.end))
        # A failed or now-irrelevant action may be pruned from the forecast.
        # A unique occurrence records that its start already happened. In the
        # state we evaluate the record is true and its operator is spent.
        op = replace(op, name=f'past{k}')
        copies.append((op, f'once{k}', f'began{k}'))
        names[k] = op.name
        duration = ended - t if ended is not None else op.lo
        if op.end_id < 0:
            rows.append(f'{sec(t)}: ({op.name})\n')
        else:
            rows.append(f'{sec(t)}: ({op.name}) [{sec(duration)}]\n')
    replay_ops = [op for op, _, _ in copies]
    negated = {~f for op in [*ops, *replay_ops] for f in (op.start.pre|op.end.pre|op.invariant) if f < 0}
    negated.update(~f for _, _, e in calendar for f in e.pre if f < 0)
    counters = task.execution_counters
    predicates = [atom(i) for i in range(task.n) if i not in counters]
    predicates += [atom(~i) for i in sorted(negated - counters)]
    ordinary_initial = (f for f in task.signed_state(task.initial) if (f if f >= 0 else ~f) not in counters)
    init = set(stage(ordinary_initial, None, negated=negated))
    init.update(f'(= (running{i}) {int(i in task.initial)})' for i in counters)
    for i in task.timed:
        a = task.actions[i]
        init.update(atom(f) for f in a[8] if f not in task.ignore)
        init.difference_update(atom(~f) for f in a[8])
    goals = [atom(f) for f in sorted(task.goals)]
    bounded = task.pddl_deadline is not None
    actions = [render_operator(op, negated, horizon=bounded, counters=counters) for op in ops]
    for op, once, began in copies:
        init.add(f'({once})')
        predicates.extend((f'({once})', f'({began})'))
        goals.append(f'({began})')
        actions.append(render_operator(op, negated, once, began, horizon=bounded, counters=counters))
    # Timed effects are exogenous. A fixed-time endpoint with conditions needs
    # a mandatory active durative action so the author planner sees its end guards.
    monitors = []
    til_times = []
    if bounded:
        predicates.append('(before-deadline)')
        init.add('(before-deadline)')
        init.add(f'(at {sec(task.pddl_deadline)} (not (before-deadline)))')
        til_times.append(task.pddl_deadline)
    for t, end_id, e in sorted(calendar):
        if e.pre:
            from .leaf_task import Operator
            marker = f'watch{end_id}'
            predicates.append(f'({marker})')
            init.add(f'({marker})')
            name = f'due{end_id}'
            op = Operator(name, -1, end_id, End(frozenset(),frozenset()), e, frozenset(),t,t)
            installed=f'active{end_id}'
            predicates.append(f'({installed})')
            goals.append(f'({installed})')
            actions.append(render_operator(op, negated, marker,installed))
            rows.insert(len(monitors), f'0: ({name}) [{sec(t)}]\n')
            monitors.append((name, end_id))
        else:
            changes = stage(e.effects, None, effect=True, negated=negated)
            if changes:
                til_times.append(t)
                init.update(f'(at {sec(t)} {literal})' for literal in changes)
    expected = [(f'({name}) start', Fraction(0)) for name, _ in monitors]
    monitor_name = {i: name for name,i in monitors}
    for k, (i,t,_) in enumerate(prefix):
        if i in monitor_name:
            expected.append((f'({monitor_name[i]}) end', t))
        elif i in timed:
            if t in til_times:
                expected.append((f'TIL {sorted(set(til_times)).index(t)}', t))
        else:
            kind = task.actions[i][0]
            label = names[names[k]] if kind == 2 else names[k]
            suffix = ' end' if kind == 2 else ' start'
            expected.append((f'({label}){suffix}',t))
    numeric = ' :fluents' if counters else ''
    functions = '(:functions ' + ' '.join(f'(running{i})' for i in sorted(counters)) + ')\n' if counters else ''
    domain = ('(define (domain forecast) (:requirements :strips :durative-actions :timed-initial-literals '
              ':duration-inequalities'+numeric+') (:predicates '+ ' '.join(predicates)+')\n'+functions+'\n'.join(actions)+')\n')
    problem = ('(define (problem forecast-leaf) (:domain forecast) (:init '+ ' '.join(sorted(init))+
               ') (:goal (and '+' '.join(goals)+')) (:metric minimize (total-time)))\n')
    return domain, problem, ''.join(rows), expected
