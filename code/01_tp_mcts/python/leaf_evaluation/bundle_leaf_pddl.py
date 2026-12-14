"""샘플링한 논문 벤치마크의 leaf를 결정론적 PDDL로 표현한다."""
from itertools import product

from ..benchmark_export.export_offline_paper import render_domain, render_instance
from .leaf_pddl import sec
from .leaf_task import compatible, literals
from ..model_input.pddl_adapter import InputError


class BundleLeafPddl:
    def __init__(self, task, bundle):
        self.task = task
        self.bundle = bundle
        self.available = all(a['kind'] == 'durative' for a in bundle.actions.values())
        if not self.available:
            return
        by_label = {bundle.restore('actions', name): name for name in bundle.actions}
        self.names = {}
        ends, owners = {}, {}
        for i, (a, label) in enumerate(zip(task.actions, bundle.snap_labels)):
            if a[0] not in (1, 2):
                continue
            name = by_label[label.split('_', 1)[1]]
            self.names[i] = name
            if a[0] == 1:
                owners[a[2]] = name
                ends[name] = a[1]
        self.guards = {stage: {} for stage in ('start', 'end')}
        for i, name in self.names.items():
            a = task.actions[i]
            stage = 'start' if a[0] == 1 else 'end'
            self.guards[stage][name] = sorted(owners[f] for f in a[7] if f in owners)

        def terms(assignments):
            return frozenset(task.bundle_facts[tuple(t['atom'])] if t['value']
                             else ~task.bundle_facts[tuple(t['atom'])] for t in assignments)

        self.cases = {}
        self.variants = {}
        for name in bundle.actions:
            groups = bundle.config.get('actions', {}).get(name, {}).get('probabilistic_effects', [])
            end = ends[name]
            variants = []
            for g, group in enumerate(groups):
                alternatives = []
                for case in group['cases']:
                    guard = terms(case['when'])
                    alternatives.append(guard)
                    rows = []
                    for c, (pos, neg, outcomes) in enumerate(task.actions[end][10][g]):
                        if compatible(guard, literals(pos, neg)):
                            rows.append((c, [literals(plus, minus) for _, plus, minus in outcomes]))
                    if not rows:
                        raise InputError(f'No native outcome row for {name}, group {g}, guard {case["when"]}')
                    choices = {terms(o['effects']): o for o in case['outcomes']}
                    self.cases[name, g, id(case)] = (end, rows, choices)
                variants.append(alternatives)
            self.variants[name] = [frozenset().union(*guards) for guards in product(*variants)]

    def project(self, scenario, request, history):
        if not self.available:
            return None
        sampled = {}
        for key, (end, rows, choices) in self.cases.items():
            g = key[1]
            outcomes = {effects[scenario[end][g][c]] for c, effects in rows}
            if len(outcomes) != 1:
                # C++ 입력에서 원본 조건을 여러 경우로 나눌 수 있다.
                # 객체를 대입한 효과를 사용해 이미 샘플링된 outcome을 보존한다.
                return None
            outcome, = outcomes
            if outcome not in choices:
                raise InputError(f'Sampled native writes differ from the source effects of {key[0]}')
            sampled[key] = choices[outcome]

        def choose(name, g, case):
            return sampled[name, g, id(case)]

        # 완료된 각 action에는 실제로 성립한 종료 조건과 샘플링된 outcome을 사용한다.
        # prefix를 다시 만들 때 이미 발생한 효과를 새로 뽑으면 다른 상태에 도달할 수 있다.
        state = set(self.task.signed_state(self.task.installed_initial_state()))
        occurrences, opened, steps = [], {}, []
        for index, (i, at, event) in enumerate(history):
            if i not in self.names:
                return None
            name = self.names[i]
            if any(scenario[i][g][c] != k for g, (c, k) in enumerate(request['pddl_prefix'][index][2])):
                return None
            if self.task.actions[i][0] == 1:
                opened[name] = len(occurrences)
                occurrences.append([name, at, 0 if len(self.variants[name]) == 1 else None])
                steps.append((opened[name], at, 'start'))
            else:
                start = opened.pop(name)
                matches = [j for j, guard in enumerate(self.variants[name]) if guard <= state]
                if len(matches) != 1:
                    raise InputError(f'Expected one realized guard for {name} at {at}')
                occurrences[start][2] = matches[0]
                steps.append((start, at, 'end'))
            state.difference_update(~f for f in event.effects)
            state.update(event.effects)
        if any(j is None for _, _, j in occurrences):
            # 종료 시점에 조건을 확인하므로 진행 중인 action에는 여러 outcome이 남아 있을 수 있다.
            return None
        names, rows = [], []
        for name, at, j in occurrences:
            op = self.bundle.actions[name]
            label = name if len(self.variants[name]) == 1 else f'{name}__case{j+1}'
            label = '(' + ' '.join((label, *op['arguments'])) + ')'
            names.append(label)
            rows.append(f'{sec(at)}: {label} [{op["duration"]}]\n')
        expected = [(f'{names[j]} {stage}', at) for j, at, stage in steps]
        predicates, actions, problem, _ = render_instance(
            self.bundle, self.guards, self.bundle.actions, 'forecast', 'leaf', choose)
        domain = render_domain('forecast', predicates, self.bundle.actions, actions)
        return domain, problem, ''.join(rows), expected
