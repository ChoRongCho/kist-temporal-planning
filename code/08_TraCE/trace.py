#!/usr/bin/env python3
"""Paper-based TraCE prototype; NOT the authors' solver.

Algorithms 1--3 of arXiv:2207.09709: OPTIC extreme-outcome seed plans,
longer seed selection, state/time history, and offline sensing-branch expansion.
See README.md for deliberate implementation differences and unsupported syntax.
"""
import argparse
import copy
from dataclasses import dataclass, field
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import time

EPS = 1e-7


class Unsupported(ValueError):
    pass


class NoPlan(RuntimeError):
    pass


def parse(text):
    roots, stack = [], []
    for token in re.findall(r'\(|\)|[^\s()]+', re.sub(r';[^\n]*', '', text).lower()):
        if token == '(':
            node = []
            (stack[-1] if stack else roots).append(node)
            stack.append(node)
        elif token == ')':
            if not stack:
                raise Unsupported('Unbalanced PDDL parentheses')
            stack.pop()
        else:
            if not stack:
                raise Unsupported('PDDL token outside a list')
            stack[-1].append(token)
    if stack or len(roots) != 1:
        raise Unsupported('Unbalanced PDDL or multiple roots')
    return roots[0]


def sexp(x):
    return '(' + ' '.join(sexp(v) for v in x) + ')' if isinstance(x, list) else str(x)


def section(tree, key, default=None):
    return next((n for n in tree if isinstance(n, list) and n and n[0] == key), default)


def conj(x):
    return [leaf for v in x[1:] for leaf in conj(v)] if x and x[0] == 'and' else [x]


def substitute(x, binding):
    return [substitute(v, binding) for v in x] if isinstance(x, list) else binding.get(x, x)


def typed(tokens):
    result, pending = [], []
    it = iter(tokens)
    for token in it:
        if token == '-':
            kind = next(it)
            result.extend((name, kind) for name in pending)
            pending = []
        else:
            pending.append(token)
    return result + [(name, 'object') for name in pending]


def literals(x):
    result = {}
    for item in conj(x):
        neg = item[0] == 'not'
        atom = item[1] if neg else item
        if any(isinstance(v, list) for v in atom) or atom[0] in ('oneof', 'when'):
            raise Unsupported('Only conjunctive Boolean observation outcomes are supported')
        result[tuple(atom)] = not neg
    return result


def literal(atom, value):
    return list(atom) if value else ['not', list(atom)]


def unknown_atom(atom):
    return ('trace-unknown-' + atom[0], *atom[1:])


def stamp(value):
    return round(value, 6)


@dataclass
class State:
    facts: set = field(default_factory=set)
    nums: dict = field(default_factory=dict)

    def clone(self):
        return State(set(self.facts), dict(self.nums))


class Model:
    def __init__(self, domain, problem, knowledge):
        self.domain_path, self.problem_path, self.knowledge_path = map(Path, (domain, problem, knowledge))
        self.d = parse(self.domain_path.read_text())
        self.p = parse(self.problem_path.read_text())
        self.k = parse(self.knowledge_path.read_text())
        self.repairs = []
        name = section(self.d, 'domain')
        if len(name) > 2:
            self.repairs.append('Join whitespace in invalid domain name with underscore (vm upstream)')
            name[:] = ['domain', '_'.join(name[1:])]
            section(self.p, ':domain')[:] = [':domain', name[1]]
        self.name = name[1]
        self.groups = []
        for entry in section(self.k, ':knowledge-updates', [':knowledge-updates'])[1:]:
            if entry[0] != 'oneof':
                raise Unsupported('Expected oneof observation outcomes')
            self.groups.append([literals(x) for x in entry[1:]])
        if any(len(g) < 2 for g in self.groups):
            raise Unsupported('Each observation must have at least two outcomes')
        self.unknown = {tuple(x) for x in section(self.k, ':unknown-literals', [':unknown-literals'])[1:]}
        self.group_atoms = [set().union(*(set(o) for o in g)) for g in self.groups]
        # Mark derived outcome facts unknown too: absence is not negative knowledge.
        for atoms in self.group_atoms:
            self.unknown.update(atoms)
        if any(self.group_atoms[i] & self.group_atoms[j]
               for i in range(len(self.groups)) for j in range(i)):
            raise Unsupported('Overlapping knowledge-update groups need correlated belief semantics')
        self.atom_group = {a: i for i, atoms in enumerate(self.group_atoms) for a in atoms}
        self.actions = {}
        for a in self.d:
            if isinstance(a, list) and a and a[0] == ':durative-action':
                self.actions[a[1]] = dict(zip(a[2::2], a[3::2]))
        if section(self.d, ':action'):
            raise Unsupported('Instantaneous actions are not implemented in this prototype')
        self.initial = State()
        self.tils = []
        for item in section(self.p, ':init')[1:]:
            if item[0] == '=':
                self.initial.nums[tuple(item[1])] = float(item[2])
            elif item[:1] == ['at'] and len(item) == 3 and not isinstance(item[1], list) and re.fullmatch(r'[\d.]+', item[1]):
                self.tils.append((float(item[1]), item[2]))
            elif item[0] == 'not':
                continue
            else:
                self.initial.facts.add(tuple(item))
        if self.unknown & self.initial.facts:
            raise Unsupported('An unknown literal also appears as a known initial fact')
        self.initial.facts.update(unknown_atom(a) for a in self.unknown)
        self.goal = section(self.p, ':goal')[1]
        self.templates = self.make_templates()

    def guard(self, x):
        """Require knowledge for either polarity; never interpret unknown as false."""
        if x[0] in ('and', 'or'):
            return [x[0], *(self.guard(v) for v in x[1:])]
        if x[0] in ('>=', '<=', '<', '>', '='):
            return copy.deepcopy(x)
        atom = x[1] if x[0] == 'not' else x
        if atom[0] in {a[0] for a in self.unknown}:
            return ['and', copy.deepcopy(x), ['not', list(unknown_atom(atom))]]
        return copy.deepcopy(x)

    def make_templates(self):
        # Only sensing parameters identifying unknown literals are grounded.
        # Other parameters remain lifted for OPTIC (e.g. sensor/robot/waypoint).
        templates = {}
        for name, action in self.actions.items():
            if ':observe' not in action:
                templates[name] = (name, {}, None)
                continue
            observed = conj(action[':observe'])
            if len(observed) != 1 or observed[0][:2] != ['at', 'end']:
                raise Unsupported(f'{name}: only one at-end observed literal is supported')
            atom = observed[0][2]
            params = dict(typed(action[':parameters']))
            if any(v.startswith('?') and v not in params for v in atom):
                raise Unsupported(f'{name}: :observe has unbound variables (upstream mp sense-flow)')
            for group, atoms in enumerate(self.group_atoms):
                matches = []
                for candidate in sorted(atoms):
                    if len(candidate) != len(atom) or candidate[0] != atom[0]:
                        continue
                    binding = {}
                    for variable, value in zip(atom[1:], candidate[1:]):
                        if variable.startswith('?'):
                            if variable in binding and binding[variable] != value:
                                break
                            binding[variable] = value
                        elif variable != value:
                            break
                    else:
                        matches.append(binding)
                for binding in matches:
                    key = name + '-trace-g' + str(group) + '-' + '-'.join(binding.values())
                    if key in templates:
                        continue
                    templates[key] = (name, binding, group)
        return templates

    def compile(self, state, base, active, assumptions):
        d = [copy.deepcopy(x) for x in self.d if not (isinstance(x, list) and x and x[0] in (':durative-action', ':action', ':derived'))]
        req = section(d, ':requirements')
        for flag in (':negative-preconditions', ':disjunctive-preconditions', ':timed-initial-literals'):
            if flag not in req:
                req.append(flag)
        predicates = section(d, ':predicates')
        predicates.append(['trace-dispatch-ready'])
        unknown_names = {a[0] for a in self.unknown}
        for pred in list(predicates[1:]):
            if pred[0] in unknown_names:
                predicates.append(['trace-unknown-' + pred[0], *pred[1:]])
        # Observed arguments were grounded: declare their names as constants in
        # this generated domain, preserving upstream files verbatim.
        objects = typed(section(self.p, ':objects', [':objects'])[1:])
        constants = section(d, ':constants')
        if constants is None:
            constants = [':constants']
            d.append(constants)
        constants.extend(v for name, kind in objects for v in (name, '-', kind))
        tils = [(t - base, e) for t, e in self.tils if t > base + EPS]
        # Separate the first new action from the observation endpoint, so it
        # cannot read a fact being changed at that same PDDL happening.
        tils.append((0.001, ['trace-dispatch-ready']))
        protection = []
        for index, row in enumerate(active):
            action = row['action']
            if self.phase(action[':condition'], 'end'):
                raise Unsupported('Ongoing actions with at-end conditions need native OPTIC state injection')
            inv = self.phase(action[':condition'], 'all')
            for x in inv:
                if x[0] in ('>=', '<=', '<', '>', '=', 'or'):
                    raise Unsupported('Numeric/disjunctive ongoing invariants need native OPTIC state injection')
            flag = ('trace-finished-' + str(index),)
            predicates.append(list(flag))
            remaining = stamp(row['end'] - base)
            tils.append((remaining, list(flag)))
            for effect in self.phase(action[':effect'], 'end'):
                if effect[0] in ('increase', 'decrease', 'assign', 'when', 'forall'):
                    raise Unsupported('Ongoing numeric/conditional end effects need native OPTIC state injection')
                tils.append((remaining, effect))
            protection.append((inv, flag))
        for key, (original, binding, group) in self.templates.items():
            a = {
                k: substitute(v, binding) for k, v in self.actions[original].items()}
            a.pop(':observe', None)
            params = [(n, t) for n, t in typed(self.actions[original][':parameters']) if n not in binding]
            a[':parameters'] = [v for n, t in params for v in (n, '-', t)]
            cond = ['and', ['at', 'start', ['trace-dispatch-ready']]]
            for timed in conj(a[':condition']):
                if timed[:2] not in (['at', 'start'], ['at', 'end'], ['over', 'all']):
                    raise Unsupported('Unsupported untimed durative condition')
                for x in conj(self.guard(timed[2])):
                    cond.append([*timed[:2], x])
            effects = conj(a[':effect'])
            if group is not None:
                observed_atom = substitute(conj(self.actions[original][':observe'])[0][2], binding)
                cond.append(['at', 'start', list(unknown_atom(observed_atom))])
                for atom, value in self.groups[group][assumptions[group]].items():
                    effects.append(['at', 'end', literal(atom, value)])
                effects.extend(['at', 'end', ['not', list(unknown_atom(atom))]] for atom in self.group_atoms[group])
            for effect in list(effects):
                x = effect[2]
                if x[0] in ('when', 'forall'):
                    raise Unsupported('Conditional/quantified effects are not supported')
                atom = x[1] if x[0] == 'not' else x
                if atom[0] in unknown_names:
                    effects.append([*effect[:2], ['not', list(unknown_atom(atom))]])
                # Preserve ongoing Boolean invariants across branch re-solving.
                # Constants/variables unify conservatively; replay validates all leaves.
                for inv, flag in protection:
                    for invariant in inv:
                        neg = invariant[0] == 'not'
                        target = invariant[1] if neg else invariant
                        effneg = x[0] == 'not'
                        if neg != effneg and len(atom) == len(target) and atom[0] == target[0] and all(
                            u == v or str(u).startswith('?') for u, v in zip(atom[1:], target[1:])):
                            cond.append([*effect[:2], list(flag)])
            d.append([':durative-action', key, ':parameters', a[':parameters'],
                      ':duration', a[':duration'], ':condition', cond, ':effect', ['and', *effects]])
        init = [':init', *(list(f) for f in sorted(state.facts)),
                *(['=', list(k), format(v, '.12g')] for k, v in sorted(state.nums.items())),
                *(['at', format(t, '.6f'), e] for t, e in tils)]
        p = ['define', ['problem', 'trace-subproblem'], [':domain', self.name], init,
             [':goal', ['and', *conj(self.guard(self.goal))]], [':metric', 'minimize', ['total-time']]]
        self.dual_rail(d, p)
        return sexp(d), sexp(p)

    @staticmethod
    def dual_rail(domain, problem):
        """This OPTIC build rejects negative conditions; compile explicit complements.

        Complement predicates use CWA only for the compiled epistemic state;
        original unknown literals still require their explicit knowledge guard.
        """
        negative = set()
        def collect(x):
            if not isinstance(x, list) or not x:
                return
            if x[0] == 'not':
                negative.add(x[1][0])
            else:
                for v in x:
                    collect(v)
        actions = [a for a in domain if isinstance(a, list) and a and a[0] == ':durative-action']
        for a in actions:
            collect(a[a.index(':condition')+1])
        collect(section(problem, ':goal')[1])
        def complement(atom):
            return ['trace-not-' + atom[0], *atom[1:]]
        def rewrite(x):
            if not isinstance(x, list) or not x:
                return x
            if x[0] == 'not':
                return complement(x[1])
            return [rewrite(v) for v in x]
        predicates = section(domain, ':predicates')
        definitions = {p[0]: p for p in predicates[1:]}
        constants = typed(section(domain, ':constants', [':constants'])[1:])
        init = section(problem, ':init')
        initial_facts = {tuple(x) for x in init[1:] if x[0] not in ('=', 'at', 'not') or (x[0]=='at' and len(x)!=3)}
        # A predicate literally named 'at' is not a timed literal unless the
        # second field is numeric; include ordinary location facts explicitly.
        initial_facts.update(tuple(x) for x in init[1:] if x[0]=='at' and not re.fullmatch(r'[\d.]+', str(x[1])))
        for name in sorted(negative):
            pred = definitions[name]
            predicates.append(complement(pred))
            domains = [[n for n, t in constants if kind == 'object' or t == kind]
                       for _, kind in typed(pred[1:])]
            for args in itertools.product(*domains):
                atom = (name, *args)
                if atom not in initial_facts:
                    init.append(complement(atom))
        for a in actions:
            i = a.index(':condition')+1
            a[i] = rewrite(a[i])
            effects = a[a.index(':effect')+1]
            for timed in list(effects[1:]):
                effect = timed[2]
                atom = effect[1] if effect[0]=='not' else effect
                if atom[0] in negative:
                    extra = complement(atom) if effect[0]=='not' else ['not', complement(atom)]
                    effects.append([*timed[:2], extra])
        for item in list(init[1:]):
            if item[0]=='at' and len(item)==3 and re.fullmatch(r'[\d.]+', str(item[1])):
                effect = item[2]
                atom = effect[1] if effect[0]=='not' else effect
                if atom[0] in negative:
                    extra = complement(atom) if effect[0]=='not' else ['not', complement(atom)]
                    init.append(['at', item[1], extra])
        section(problem, ':goal')[1] = rewrite(section(problem, ':goal')[1])

    @staticmethod
    def phase(expr, phase):
        tag = ['over', 'all'] if phase == 'all' else ['at', phase]
        return [x[2] for x in conj(expr) if x[:2] == tag]

    def ground(self, key, args, assumptions, start, duration):
        original, fixed, group = self.templates[key]
        params = [n for n, _ in typed(self.actions[original][':parameters']) if n not in fixed]
        if len(params) != len(args):
            raise Unsupported('Unexpected grounded OPTIC arguments')
        binding = {**fixed, **dict(zip(params, args))}
        action = {k: substitute(v, binding) for k, v in self.actions[original].items()}
        return {'name': original, 'args': [binding[n] for n, _ in typed(self.actions[original][':parameters'])],
                'start': stamp(start), 'end': stamp(start + duration), 'duration': duration,
                'action': action, 'group': group, 'outcome': assumptions[group] if group is not None else None}

    def number(self, x, state, duration=0):
        if not isinstance(x, list):
            return duration if x == '?duration' else float(x)
        if x[0] in ('+', '-', '*', '/'):
            a, b = (self.number(v, state, duration) for v in x[1:])
            return {'+': lambda: a+b, '-': lambda: a-b, '*': lambda: a*b, '/': lambda: a/b}[x[0]]()
        return state.nums[tuple(x)]

    def holds(self, x, state, knowledge=True):
        if x[0] == 'and':
            return all(self.holds(v, state, knowledge) for v in x[1:])
        if x[0] == 'or':
            return any(self.holds(v, state, knowledge) for v in x[1:])
        if x[0] in ('>=', '<=', '<', '>', '='):
            a, b = (self.number(v, state) for v in x[1:])
            return {'>=': a >= b-EPS, '<=': a <= b+EPS, '<': a < b-EPS,
                    '>': a > b+EPS, '=': abs(a-b) <= EPS}[x[0]]
        neg = x[0] == 'not'
        atom = tuple(x[1] if neg else x)
        if knowledge and unknown_atom(atom) in state.facts:
            return False
        return (atom not in state.facts) if neg else (atom in state.facts)

    def apply(self, effects, state, duration=0):
        add, delete, numeric = set(), set(), []
        for e in effects:
            if e[0] == 'not':
                delete.add(tuple(e[1]))
                delete.add(unknown_atom(tuple(e[1])))
            elif e[0] in ('increase', 'decrease', 'assign'):
                numeric.append((e[0], tuple(e[1]), self.number(e[2], state, duration)))
            else:
                add.add(tuple(e))
                delete.add(unknown_atom(tuple(e)))
        state.facts.difference_update(delete)
        state.facts.update(add)
        for op, key, value in numeric:
            state.nums[key] = value if op == 'assign' else state.nums[key] + value * (-1 if op == 'decrease' else 1)

    def replay(self, rows, state=None, base=0, active=(), until=None, verify=True):
        state = (state or self.initial).clone()
        running = list(active)
        events = {}
        def event(t):
            return events.setdefault(stamp(t), {'start': [], 'end': [], 'til': []})
        for row in rows:
            event(row['start'])['start'].append(row)
            event(row['end'])['end'].append(row)
        for row in active:
            event(row['end'])['end'].append(row)
        end = until if until is not None else max([base] + [r['end'] for r in rows] + [r['end'] for r in active])
        for t, effect in self.tils:
            if base + EPS < t <= end + EPS:
                event(t)['til'].append(effect)
        for now, ev in sorted(events.items()):
            if now > end + EPS:
                break
            if now < base-EPS:
                raise Unsupported('Replayed action precedes branch time')
            if verify:
                for row in running:
                    for c in self.phase(row['action'][':condition'], 'all'):
                        assert self.holds(c, state), ('ongoing invariant', now, row['name'], c)
                for phase in ('start', 'end'):
                    for row in ev[phase]:
                        for c in self.phase(row['action'][':condition'], phase):
                            assert self.holds(c, state), ('precondition', now, row['name'], phase, c)
                        if phase == 'start':
                            expected = self.number(row['action'][':duration'][2], state)
                            assert abs(row['duration']-expected) <= 0.001+EPS, ('duration', row['name'], row['duration'], expected)
            for row in ev['end']:
                self.apply(self.phase(row['action'][':effect'], 'end'), state, row['duration'])
                if row['group'] is not None:
                    outcome = self.groups[row['group']][row['outcome']]
                    self.apply([literal(a, v) for a, v in outcome.items()], state)
                    state.facts.difference_update(unknown_atom(a) for a in self.group_atoms[row['group']])
                running.remove(row)
            for row in ev['start']:
                self.apply(self.phase(row['action'][':effect'], 'start'), state, row['duration'])
                running.append(row)
            self.apply(ev['til'], state)
            if verify:
                for row in running:
                    for c in self.phase(row['action'][':condition'], 'all'):
                        assert self.holds(c, state), ('new invariant', now, row['name'], c)
        return state, running


class TraCE:
    def __init__(self, model, optic, output, seconds=60, call_seconds=10, max_nodes=4096):
        self.m = model
        self.optic = str(Path(optic).resolve())
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=True)
        self.started = time.monotonic()
        self.deadline = self.started + seconds
        self.call_seconds = call_seconds
        self.max_nodes = max_nodes
        self.calls = []
        self.nodes = 0

    def find_plan(self, state, base, active, assumptions):
        remaining = self.deadline-time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Total offline planning time limit')
        directory = self.output / ('call_%05d' % len(self.calls))
        directory.mkdir()
        domain, problem = self.m.compile(state, base, active, assumptions)
        (directory / 'domain.pddl').write_text(domain + '\n')
        (directory / 'problem.pddl').write_text(problem + '\n')
        started = time.monotonic()
        cmd = [self.optic, '-N', str(directory / 'domain.pddl'), str(directory / 'problem.pddl')]
        record = {'call': len(self.calls), 'base_time': base, 'active_actions': len(active),
                  'assumptions': list(assumptions), 'command': cmd}
        self.calls.append(record)
        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  timeout=min(remaining, self.call_seconds), text=True)
            log = proc.stdout
            record['returncode'] = proc.returncode
        except subprocess.TimeoutExpired as exc:
            log = (exc.stdout or b'').decode(errors='replace') if isinstance(exc.stdout, bytes) else (exc.stdout or '')
            record['status'] = 'timeout'
            (directory / 'optic.log').write_text(log)
            raise TimeoutError('OPTIC call time limit (not proof of infeasibility)')
        finally:
            record['wall_seconds'] = round(time.monotonic()-started, 6)
        (directory / 'optic.log').write_text(log)
        if proc.returncode != 0 or 'Solution Found' not in log:
            record['status'] = 'no_plan_reported'
            raise NoPlan(f'OPTIC returned no plan; inspect {directory}/optic.log')
        rows = []
        for match in re.finditer(r'^(\d+(?:\.\d+)?):\s*\(([^()]+)\)\s*\[(\d+(?:\.\d+)?)\]', log.lower(), re.M):
            key, *args = match[2].split()
            rows.append(self.m.ground(key, args, assumptions, base+float(match[1]), float(match[3])))
        if not rows and not self.m.holds(self.m.goal, state):
            raise NoPlan('OPTIC output has no parsed actions and goal is false')
        record.update(status='solved', action_count=len(rows))
        return sorted(rows, key=lambda r: (r['start'], r['end'], r['name'], r['args']))

    def largest_plan(self, state, base, active):
        if self.m.holds(self.m.goal, state) and not active:
            return []
        assumptions = [[0]*len(self.m.groups), [len(g)-1 for g in self.m.groups]]
        candidates = []
        for choice in assumptions:
            try:
                candidates.append(self.find_plan(state, base, active, choice))
            except NoPlan:
                pass
        if not candidates:
            raise NoPlan('Neither extreme outcome seed has a plan (not a complete PO search)')
        return max(candidates, key=len)

    def build(self, plan, state, base=0, active=()):
        self.nodes += 1
        if time.monotonic() >= self.deadline:
            raise TimeoutError('Total offline planning time limit')
        if self.nodes > self.max_nodes:
            raise TimeoutError('Offline policy node limit')
        sensing = [r for r in plan if r['group'] is not None]
        if not sensing:
            final, running = self.m.replay(plan, state, base, active)
            assert not running and self.m.holds(self.m.goal, final), 'Leaf does not reach all goals'
            return {'time': base, 'segment': plan, 'children': {}, 'goal': True}
        sense = min(sensing, key=lambda r: r['end'])
        cut, group = sense['end'], sense['group']
        if sum(abs(r['end']-cut)<EPS for r in sensing) != 1:
            raise Unsupported('Simultaneous observations need a joint-outcome branch')
        # All starts before receiving this observation are irrevocably committed.
        prefix = [r for r in plan if r['start'] <= cut + EPS]
        suffix = [r for r in plan if r['start'] > cut + EPS]
        after, running = self.m.replay(prefix, state, base, active, until=cut)
        node = {'time': base, 'segment': prefix, 'observation_time': cut,
                'group': group, 'children': {}}
        for outcome in range(len(self.m.groups[group])):
            branch = after.clone()
            # The same committed prefix, changed observation only.
            # Fill absent members as false (outcomes may omit auxiliaries).
            for atom in self.m.group_atoms[group]:
                branch.facts.discard(atom)
            self.m.apply([literal(a, v) for a, v in self.m.groups[group][outcome].items()], branch)
            branch.facts.difference_update(unknown_atom(a) for a in self.m.group_atoms[group])
            future = suffix if outcome == sense['outcome'] else self.largest_plan(branch, cut, running)
            node['children'][str(outcome)] = self.build(future, branch, cut, running)
        return node

    def run(self):
        return self.build(self.largest_plan(self.m.initial, 0, ()), self.m.initial)


def public_row(row):
    return {k: v for k, v in row.items() if k != 'action'}


def serialize_policy(node):
    return {**{k: v for k, v in node.items() if k not in ('segment', 'children')},
            'segment': [public_row(r) for r in node['segment']],
            'children': {k: serialize_policy(v) for k, v in node['children'].items()}}


def verify_policy(model, root):
    """Traverse every policy leaf, then replay from time zero with knowledge guards.

    Validation is separate from OPTIC: no branch solve calls here, and no access
    to a private scenario. Every observation edge is checked for coverage and
    pre-observation segments are identical by construction.
    """
    leaves, worst, overlap, ongoing = 0, 0, False, 0
    def visit(node, prefix, observations):
        nonlocal leaves, worst, overlap, ongoing
        segment = [copy.deepcopy(r) for r in node['segment']]
        rows = prefix + segment
        if node['children']:
            group, cut = node['group'], node['observation_time']
            assert set(node['children']) == {str(i) for i in range(len(model.groups[group]))}
            assert group not in observations, 'Repeated unknown observation'
            assert all(r['start'] <= cut+EPS for r in segment)
            ongoing += sum(r['start'] < cut-EPS < r['end']-EPS for r in rows)
            for choice, child in node['children'].items():
                branch_rows = copy.deepcopy(rows)
                sensors = [r for r in branch_rows if r['group'] == group and abs(r['end']-cut)<EPS]
                assert len(sensors) == 1
                sensors[0]['outcome'] = int(choice)
                visit(child, branch_rows, observations | {group})
        else:
            state, active = model.replay(rows)
            assert not active and model.holds(model.goal, state)
            leaves += 1
            worst = max(worst, max([0] + [r['end'] for r in rows]))
            overlap |= any(a['start'] < b['end']-EPS and b['start'] < a['end']-EPS
                           for i, a in enumerate(rows) for b in rows[:i])
    visit(root, [], set())
    return {'status': 'all_policy_leaves_replayed', 'leaves': leaves, 'worst_makespan': worst,
            'concurrent_actions_present': overlap, 'ongoing_actions_at_branch_points': ongoing,
            'checks': ['all outcome edges', 'identical committed pre-observation segment',
                       'unknown is neither true nor false knowledge', 'start/end conditions',
                       'over-all invariants at happenings', 'durations', 'original absolute TILs',
                       'all final goals'],
            'limitations': ['custom replay, not VAL certification',
                            'no general PDDL no-moving-target/numeric interference certification',
                            'unobserved worlds represented symbolically; no explicit world enumeration']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('domain', 'problem', 'knowledge', 'output'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--optic', default='planners/optic-cplex')
    parser.add_argument('--seconds', type=float, default=60)
    parser.add_argument('--call-seconds', type=float, default=10)
    parser.add_argument('--max-nodes', type=int, default=4096)
    args = parser.parse_args()
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    result = {'implementation': 'independent paper-based prototype, not author TraCE', 'status': 'starting'}
    started = time.monotonic()
    solver = None
    try:
        model = Model(args.domain, args.problem, args.knowledge)
        solver = TraCE(model, args.optic, output, args.seconds, args.call_seconds, args.max_nodes)
        policy = solver.run()
        result.update(status='solved', validation=verify_policy(model, policy), input_repairs=model.repairs)
        (output / 'policy.json').write_text(json.dumps(serialize_policy(policy), indent=2) + '\n')
    except Unsupported as exc:
        result.update(status='unsupported', reason=str(exc))
    except TimeoutError as exc:
        result.update(status='timeout', reason=str(exc))
    except NoPlan as exc:
        result.update(status='no_plan_found', reason=str(exc))
    except (AssertionError, KeyError, ValueError) as exc:
        result.update(status='validation_or_input_failure', reason=str(exc))
    result.update(wall_seconds=round(time.monotonic()-started, 6),
                  calls=solver.calls if solver else [], policy_nodes=solver.nodes if solver else 0,
                  input_sha256={str(p): hashlib.sha256(Path(p).read_bytes()).hexdigest()
                                for p in (args.domain, args.problem, args.knowledge)},
                  limits={'total_seconds': args.seconds, 'call_seconds': args.call_seconds, 'nodes': args.max_nodes})
    (output / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('calls', 'input_sha256')}, indent=2), flush=True)
    return 0 if result['status'] == 'solved' else 1


if __name__ == '__main__':
    raise SystemExit(main())
