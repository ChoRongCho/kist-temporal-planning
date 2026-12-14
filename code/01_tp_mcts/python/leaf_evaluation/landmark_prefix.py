"""탐색 경로에서 이미 발생한 action과 fact의 유효 구간을 landmark STP에 반영한다."""
from collections import defaultdict, deque
from fractions import Fraction

from .leaf_task import End
from ..model_input.pddl_adapter import InputError


def fixed_landmark_prefix(task, history, pending, future_ops, add_event, observed_ends=None, order=None):
    """과거 fact의 achiever를 STP에 남기고, 만료된 fact는 미래 action의 전제조건에서 분리한다."""
    initial = task.signed_state(task.installed_initial_state())
    state = set(initial)
    changes = []
    for _, _, endpoint in history:
        changes.append(endpoint.effects - state)
        state.difference_update(~literal for literal in endpoint.effects)
        state.update(endpoint.effects)

    # 가장 최근 유효 구간은 fact의 원래 ID를 쓴다. 이전 구간에는 별도 ID를 붙인다.
    # 이렇게 해야 이미 꺼진 성냥의 빛을 이후 수리의 전제조건으로 쓸 수 없다.
    versions = {}
    count = task.n

    def version(literal):
        fact = literal if literal >= 0 else ~literal
        result = versions.get(fact, fact)
        return result if literal >= 0 else ~result

    order = order or {}
    def literal_order(f):
        return order.get(f, f) if f >= 0 else ~order.get(~f, ~f)

    phases = []
    for (i, at, endpoint), flipped in zip(reversed(history), reversed(changes)):
        effects = {version(f) for f in endpoint.effects}
        invariant = task.invariants.get(i, ())
        after = {version(f) for f in invariant}
        for f in sorted(flipped, key=literal_order):
            versions[f if f >= 0 else ~f] = count
            count += 1
            # 이 시각에 fact를 바꾸면 이전 유효 구간도 끝난다.
            effects.add(version(f))
        pre = {version(f) for f in endpoint.pre}
        inv = after if task.actions[i][0] == 1 else {version(f) for f in invariant}
        phases.append((i, at, End(pre, effects), inv))
    phases.reverse()

    # 같은 ground action을 여러 번 시작할 수 있으므로 각 발생의 시작과 종료를 짝짓는다.
    open_starts = defaultdict(deque)
    ends = {}
    for k, (i, _, _, _) in enumerate(phases):
        if i in task.timed or task.actions[i][0] == 0:
            continue
        if task.actions[i][0] == 1:
            open_starts[task.actions[i][1]].append(k)
        elif open_starts[i]:
            ends[open_starts[i].popleft()] = k

    sampled_ends = defaultdict(set)
    for op in future_ops:
        if op.end_id >= 0:
            sampled_ends[op.end_id].add(op.end)
    for i, op in (observed_ends or {}).items():
        sampled_ends[i] = {op.end}

    paired_ends = set(ends.values())
    pending_dates = {i: deque(dates) for i, dates in pending.items()}
    for k, (i, at, start, invariant) in enumerate(phases):
        if k in paired_ends:
            continue
        a = task.actions[i]
        if a[0] != 1:
            add_event(-1, 0, 0, 0, at, start)
            continue
        if k in ends:
            _, finish, endpoint, _ = phases[ends[k]]
            outcomes = [endpoint]
            lo = hi = finish - at
            end_fixed = finish
        else:
            if not pending_dates.get(a[1]):
                raise InputError(f'No fixed end for realized start {i} in the landmark prefix')
            end_fixed = pending_dates[a[1]].popleft()
            # 진행 중인 action의 조건은 종료 시점에 적용한다.
            # outcome 후보들은 실제 시작과 예약된 종료 시각을 공유한다.
            outcomes = sorted(sampled_ends[a[1]], key=lambda e: (sorted(e.pre), sorted(e.effects)))
            lo, hi = Fraction(a[3]), Fraction(a[4])
        for endpoint in outcomes:
            first = add_event(-1, 1, lo, hi, at, start, invariant)
            add_event(first, 2, lo, hi, end_fixed, endpoint, invariant)
    return {version(f) for f in initial}, count, pending_dates
