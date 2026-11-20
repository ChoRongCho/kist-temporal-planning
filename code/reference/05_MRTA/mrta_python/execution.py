"""Allocation, delay repair and v13 replanning using Python only."""
import time
from .allocator import Allocator, AllocationFailure
from .repair import repair


def run(data, version=9, seed=0, seconds=60, delays=(), replan_on_failure=False):
    delays = tuple(delays)
    if len(delays) > 1:
        raise ValueError('Only one delay per run is supported')
    ctx = Allocator(data,seed,seconds)
    ctx.solve(version)
    initial = ctx.export()
    planning_seconds = time.perf_counter()-ctx.started
    repairs = []
    status = 'planned'
    for delay in delays:
        started = time.perf_counter()
        repaired = repair(ctx,delay)
        replanned = False
        if not repaired and replan_on_failure:
            # getConstantScenarioValues is rerun by the MATLAB v13 entry too.
            new = Allocator(data,seed,seconds,started=ctx.started,
                            agents=ctx.agents[1:],tasks=ctx.tasks[1:])
            frozen = {(a,s):new.agents[a]['tfin_s'][s] for a in range(1,new.A+1)
                      for s in range(1,len(new.agents[a]['queue'])) if new.agents[a]['executed_flag_s'][s]}
            new.solve(13)
            if any(abs(new.agents[a]['tfin_s'][s]-value) > 1e-6 for (a,s),value in frozen.items()):
                raise AllocationFailure('Replanning changed an executed slot finish time')
            ctx, replanned = new, True
        repairs.append(dict(delay=list(delay),repaired=repaired,replanned=replanned,
                            seconds=time.perf_counter()-started))
        if not repaired and not replanned:
            status = 'repair_failed'
            break
    return dict(ctx.export(),status=status,runtime='Python standard library',
                implementation='Source-interpreted Python MRTA; not MATLAB execution',
                planning_seconds=planning_seconds,initial_agents=initial['agents'],
                initial_tasks=initial['tasks'],repairs=repairs)
