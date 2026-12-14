"""C++이 고른 action들의 시각을 PDDL 규칙에 맞춰 재배치하고 실행을 검증한다."""
from collections import defaultdict
from fractions import Fraction

from ..model_input.pddl_adapter import InputError

RETIMING_POLICY = "causal_order_with_independent_native_ties_v1"


def holds(terms, state):
    return all((fact in state) == value for fact, value in terms)


def reads(event, benchmark):
    action = benchmark.actions[event["action"]]
    return {f for f, _ in action.conditions[event["stage"]] + action.conditions["overall"]}


def writes(event, benchmark):
    return dict(benchmark.actions[event["action"]].effects[event["stage"]])


def conflict(first, second, benchmark):
    a, b = writes(first, benchmark), writes(second, benchmark)
    return bool(reads(first, benchmark) & b.keys() or reads(second, benchmark) & a.keys()
                or any(a[f] != b[f] for f in a.keys() & b.keys()))


def retime(events, benchmark, deadline, epsilon=Fraction(1, 1000)):
    """action의 인과 순서와 duration을 유지하면서 endpoint를 PDDL 시각에 배치한다.

    원본 STN은 같은 시각에 의존하는 두 endpoint를 배치할 수 있다.
    PDDL의 no-moving-target 규칙은 이런 endpoint 사이에 양의 간격을 요구한다.
    서로 다른 원본 시각의 순서는 유지하고 같은 시각의 독립 endpoint는 재배치할 수 있다.
    원본 시각을 받지 않으면 입력의 전체 순서를 유지한다."""
    edges, opened, pairs = [], {}, []
    native_times = ([Fraction(str(e["native_time"])) for e in events]
                    if events and all("native_time" in e for e in events) else None)
    if native_times is not None and any(a > b for a, b in zip(native_times, native_times[1:])):
        raise InputError("Native event times must be nondecreasing")
    for i, event in enumerate(events):
        if i and native_times is None:
            edges.append((i - 1, i, Fraction(0)))
        key = event["action"]
        if event["stage"] == "start":
            if key in opened:
                raise InputError("Repeated start before completion")
            opened[key] = i
        else:
            if key not in opened:
                raise InputError("End without start")
            start = opened.pop(key)
            duration = Fraction(benchmark.actions[key].duration)
            edges.extend([(start, i, duration), (i, start, -duration)])
            pairs.append((start, i, key))
        for j in range(i):
            if conflict(events[j], event, benchmark):
                edges.append((j, i, epsilon))
            elif native_times is not None and native_times[j] < native_times[i]:
                edges.append((j, i, Fraction(0)))
    if opened:
        raise InputError("Unfinished actions in candidate plan")
    times = [Fraction(0) for _ in events]
    for _ in range(len(events)):
        changed = False
        for source, target, lower in edges:
            if times[target] < times[source] + lower:
                times[target] = times[source] + lower
                changed = True
        if not changed:
            break
    else:
        if events:
            raise InputError("Candidate event order has no epsilon-separated fixed-duration schedule")
    if times and max(times) > deadline:
        raise InputError("Retimed candidate exceeds the original deadline")
    schedule = []
    for start, end, key in sorted(pairs, key=lambda pair: (times[pair[0]], pair[0])):
        action = benchmark.actions[key]
        schedule.append({"action": action.schema, "arguments": list(action.arguments),
                         "start": float(times[start]), "duration": action.duration,
                         "end": float(times[end]), "ground_action": key})
    timed_events = [dict(event, time=float(time)) for event, time in zip(events, times)]
    return schedule, timed_events


def validate(events, benchmark):
    """같은 시각의 효과를 묶어 재생하면서 전제조건, 유지 조건, 간섭을 검사한다."""
    state, active, happenings = set(benchmark.initial), {}, defaultdict(list)
    for event in events:
        happenings[Fraction(str(event["time"]))].append(event)
    for time, group in sorted(happenings.items()):
        if not all(holds(benchmark.actions[key].conditions["overall"], state) for key in active):
            return {"valid": False, "reason": f"Invariant false before time {time}"}
        for event in group:
            key, stage = event["action"], event["stage"]
            action = benchmark.actions[key]
            if not holds(action.conditions[stage], state):
                return {"valid": False, "reason": f"{action.schema} {stage} precondition false at {time}"}
            if stage == "start" and key in active:
                return {"valid": False, "reason": "Duplicate start"}
            if stage == "end" and (key not in active or time - active[key] != action.duration):
                return {"valid": False, "reason": "Unmatched end or incorrect duration"}
        for i, event in enumerate(group):
            if any(conflict(event, other, benchmark) for other in group[:i]):
                return {"valid": False, "reason": f"Interfering endpoints at {time}"}
        updates = {}
        for event in group:
            updates.update(writes(event, benchmark))
            if event["stage"] == "start":
                active[event["action"]] = time
            else:
                del active[event["action"]]
        for fact, value in updates.items():
            if value:
                state.add(fact)
            else:
                state.discard(fact)
        if not all(holds(benchmark.actions[key].conditions["overall"], state) for key in active):
            return {"valid": False, "reason": f"Invariant false after time {time}"}
    valid = not active and benchmark.goals.issubset(state)
    return {"valid": valid, "reason": None if valid else "Unfinished action or final goal not satisfied",
            "validator": "project Boolean temporal replay (not external VAL)"}
