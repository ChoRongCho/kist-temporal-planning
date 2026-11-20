"""Endpoint interference for the deterministic FO PDDL input adapter.

The released compiler treats opposite effects anywhere in two durative actions
as a whole-interval mutex. PDDL allows those writes at distinct endpoints, e.g.
an envelope produces a pending flag which a contained action consumes.

Reuse the original start/end split, but protect each over-all condition against
opposite writes at *either* endpoint while its owner is executing. Endpoint
conditions are still checked by the original split actions; the existing STN
gap separates happenings. No search, reward, heuristic or STN rule is changed.
"""
from collections import defaultdict


def endpoint_converter(base):
    class FOEndpointConverter(base):
        def _mutex_actions(self):
            snaps = {a.name: a for a in self._converted_problem.actions}
            execution = {}
            protected = {True: defaultdict(set), False: defaultdict(set)}
            for action in self._original_problem.actions:
                start = snaps['start_' + action.name]
                running = next(f for f in start.add_effects
                               if f.fluent() == self._inExecution)
                execution[action.name] = running
                for condition in action.preconditions.get('OVERALL', []):
                    protected[condition.value.constant_value()][condition.fluent].add(running)

            for snap in snaps.values():
                # Only an opposite write threatens an invariant. Opposite
                # effects at two different endpoints are not themselves mutex.
                guards = set()
                for fact in snap.del_effects:
                    guards.update(protected[True].get(fact, ()))
                for fact in snap.add_effects:
                    guards.update(protected[False].get(fact, ()))
                # The owner's end may change its own invariant at that endpoint.
                # Self-start contradictions are excluded by FiniteInput.
                guards.discard(execution[snap.name.split('_', 1)[1]])
                snap._neg_preconditions.update(guards)

    return FOEndpointConverter
