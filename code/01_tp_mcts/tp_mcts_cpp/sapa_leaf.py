"""Encode the sampled leaf as Sapa's marked facts, operators and pending event queue."""


def _ids(facts):
    return {2*f if f >= 0 else -2*f-1 for f in facts}


def sapa_input(task, operators, calendar, now, request, observed_ends=None):
    from fractions import Fraction
    count = 2 * task.n
    initial = _ids(task.signed_state(request['state']))
    goals = _ids(task.goals)
    horizon = task.deadline - now if task.deadline is not None else -1
    due = {g: horizon for g in goals} if task.deadline is not None else {}
    pending = {end: Fraction(at) - now for end, at in request['pending']}
    actions = []
    queue = []

    def token():
        nonlocal count
        count += 1
        return count - 1

    def scheduled(at, pre, effects):
        if not effects:
            return
        if not pre:
            queue.append((at, effects))
            return
        # The native endpoint is already fixed. Its end guards must hold
        # when it fires, rather than at some later time.
        enabled = token()
        queue.append((at, {enabled}))
        actions.append((pre | {enabled}, effects, set(), 0, at))

    ends = set()
    for op in operators:
        start = _ids(op.start.pre | (op.invariant - op.start.effects))
        immediate, delayed = _ids(op.start.effects), _ids(op.end.effects)
        # Sapa checks facts that hold from the start when it marks the action.
        # A guard specific to the native end is represented by a separate
        # positive operator gated by a token available after the duration.
        end_only = _ids(op.end.pre) - start - immediate
        if delayed and end_only:
            enabled = token()
            actions.append((start, immediate, {enabled}, op.lo, -1))
            actions.append((end_only | {enabled}, delayed, set(), 0, -1))
        else:
            actions.append((start, immediate, delayed, op.lo, -1))
        if op.end_id in pending and op.end_id not in (observed_ends or {}):
            ends.add((op.end_id, op.end.pre | op.invariant, op.end.effects))
    for i, op in (observed_ends or {}).items():
        ends.add((i, op.end.pre | op.invariant, op.end.effects))
    for end, pre, effects in sorted(ends, key=lambda x: (x[0], sorted(x[1]), sorted(x[2]))):
        scheduled(pending[end], _ids(pre), _ids(effects))

    for _, end, event in calendar:
        if end not in pending:
            continue
        at = pending[end]
        required = _ids(event.pre)
        goals.update(required)
        for f in required:
            due[f] = min(at, due.get(f, at))
        scheduled(at, required, _ids(event.effects))

    fields = [str(count)]
    def facts(values):
        fields.extend(map(str, [len(values), *sorted(values)]))

    facts(initial)
    facts(goals)
    fields.extend(map(str, (horizon, len(due))))
    for f, at in sorted(due.items()):
        fields.extend(map(str, (f, at)))
    fields.append(str(len(actions)))
    for pre, immediate, delayed, duration, latest in actions:
        facts(pre)
        facts(immediate)
        facts(delayed)
        fields.extend(map(str, (duration, latest)))
    fields.append(str(len(queue)))
    for at, effects in queue:
        fields.append(str(at))
        facts(effects)
    return ' '.join(fields), bool(due)
