"""Independent mandatory jobs; execute the source-interpreted Python allocator."""
import time
from baseline_common.inputs import independent_jobs
from baseline_runtime.model import holds
from . import runner
from mrta_python.api import solve


def convert(model, events):
    projected, reasons = independent_jobs(model, events)
    if reasons:
        raise ValueError('; '.join(reasons))
    actions, deadlines, count = projected
    # Colocated virtual agents introduce neither travel nor binding batteries.
    capacity = 10 * (model.deadline + sum(a.duration for a in actions) + 1)
    point = dict(x=0., y=0., z=0.)
    agents = [dict(name='resource_' + str(i), type=1, Ft=capacity, Ft_0=0., ts=1., P0=dict(point))
              for i in range(count)]
    def job(name, duration, deadline, recharge=False):
        return dict(name=name, Hr=[1], Te=duration, tmax=deadline, N=0 if recharge else 1,
                    N_hardness=0 if recharge else 1, Relayability=0, Fragmentability=0,
                    Fl=0, wp=dict(point))
    tasks = [job('t_R', 1., 0., True)] + [job(a.name, a.duration, deadlines[a.name]) for a in actions]
    return runner.validate_scenario(dict(format='mrta-native-1', name='common_independent_jobs', agents=agents, tasks=tasks))


def execute(parsed, args):
    started = time.perf_counter()
    model, events, _, _, _ = parsed
    converted = convert(model, events)
    solved = solve(converted,seed=args.seed,seconds=args.search_time)
    result = dict(solved,search_seconds=time.perf_counter()-started,adaptation=True,
                  execution_model='mrta-python-independent-jobs')
    if 'schedule' in solved:
        schedule = solved['schedule']
        jobs = [s for s in schedule if s['task'] != 't_R']
        found = {s['task'] for s in jobs}
        # Schedule assessment checks assignment, durations, deadlines and coordination.
        # Recheck the independent-job contract against the source goals/resources.
        valid = found == set(model.actions)
        if len(jobs) != len(model.actions):
            valid = False
        facts = set(model.initial.facts)
        for s in jobs:
            a = model.actions[s['task']]
            if s['start'] < -1e-8 or abs((s['end']-s['start'])-a.duration) > 1e-5:
                valid = False
            facts.update(n for n, v in a.end_effects if v)
        valid = valid and all(holds(facts, g.conditions) for g in model.initial.goals)
        if any(a.resources for a in model.actions.values()):
            ordered = sorted(jobs, key=lambda s:s['start'])
            valid = valid and all(a['end'] <= b['start']+1e-5 for a,b in zip(ordered,ordered[1:]))
        result.update(time=max((s['end'] for s in jobs), default=0), decisions=len(jobs),
                      interruptions=0, schedule=jobs, common_model_verified=valid)
        if not valid:
            result.update(status='plan_failed', success=False, failure='Python schedule failed source-model verification')
    return result
