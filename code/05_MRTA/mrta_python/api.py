"""Checked Python solver result, shared by JSON and temporal-input entry points."""
import time
from mrta_native.runner import assess_plan, validate_scenario, verify_upstream
from .allocator import AllocationFailure, PlanningTimeout
from .execution import run


def assess(raw, data):
    result = assess_plan(raw,data)
    # Check continuous relay coverage independently, even if edge records are
    # absent or corrupted. Upstream bridge checks only the supplied relay edges.
    for task,native in zip(data['tasks'][1:],raw['tasks'][1:]):
        if not task['Relayability'] or native['nf'] <= 1:
            continue
        slots = [s for s in result['schedule'] if s['task'] == task['name']]
        boundaries = sorted({s[k] for s in slots for k in ('start','end')})
        if not boundaries:
            continue  # Base assessment already reports missing coverage.
        bad = abs((boundaries[-1]-boundaries[0])-task['Te']) > 1e-5
        for left,right in zip(boundaries,boundaries[1:]):
            if right-left <= 1e-6:
                continue
            middle = (left+right)/2
            count = sum(s['start'] < middle < s['end'] for s in slots)
            bad = bad or count != native['na']
        if bad:
            result['violations'].append('task '+task['name']+': discontinuous relay coverage')
    result['valid'] = not result['violations']
    return result


def solve(data, version=9, seed=0, seconds=60, delays=(), replan_on_failure=False):
    started = time.perf_counter()
    validate_scenario(data)
    manifest = verify_upstream()
    result = dict(algorithm='MRTA-Python-v'+str(version),source_repository=manifest['repository'],
                  source_commit=manifest['commit'],implementation='Python interpretation of pinned MATLAB source',
                  runtime='Python standard library',execution_model='mrta-python-allocation',
                  adaptation=False,upstream_numerical_equivalence_verified=False,
                  stochastic_effects_supported=False)
    try:
        raw = run(data,version,seed,seconds,delays,replan_on_failure)
    except PlanningTimeout as error:
        result.update(status='timeout',success=None,failure=str(error))
    except AllocationFailure as error:
        result.update(status='plan_failed',success=False,
                      failure='Heuristic could not construct a valid plan: '+str(error))
    else:
        try:
            checked = assess(raw,data)
        except (ValueError,KeyError,TypeError) as error:
            checked = dict(valid=False,violations=['Generated schedule failed structural validation: '+str(error)],
                           schedule=[],makespan=None)
        success = checked['valid'] and raw['status'] == 'planned'
        result.update(checked)
        result.update(status='success' if success else 'plan_failed',success=success,native=raw,
                      failure='' if success else (checked['violations'] or [raw['status']]),
                      time=checked['makespan'],decisions=len([s for s in checked['schedule'] if s['task']!='t_R']),
                      interruptions=0,repairs=raw['repairs'])
    result['search_seconds'] = time.perf_counter()-started
    return result
