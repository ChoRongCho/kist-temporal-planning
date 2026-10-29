"""One input/measurement contract, with explicit unsupported/unimplemented results."""
import argparse
from dataclasses import asdict
import json
import math
from pathlib import Path
import time
from .inputs import add_inputs, load, record
from baseline_runtime.model import World


def save(result, output):
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('trace', 'native')}, ensure_ascii=False))
    if output:
        print('Saved:', output)


def main(name, project, planner_class=None, argv=None, executor=None):
    parser = argparse.ArgumentParser(description='Common code/data input for ' + name)
    add_inputs(parser)
    parser.add_argument('--search-time', type=float, default=.5)
    parser.add_argument('--iterations', type=int, default=1000)
    parser.add_argument('--depth', type=int, default=60)
    parser.add_argument('--exploration', type=float, default=1.41421356237)
    parser.add_argument('--epsilon', type=float, default=.5)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--max-decisions', type=int, default=1000)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args(argv)
    try:
        if (not math.isfinite(args.search_time) or args.search_time <= 0 or
                min(args.iterations, args.depth, args.max_decisions) <= 0):
            raise ValueError('Search limits must be positive and finite')
        parsed, files, hashes = load(args)
        result = record(name, parsed, files, hashes)
        result['seed'] = args.seed
        if args.check_input or result['support'] != 'supported':
            save(result, args.output)
            return 0 if result['support'] == 'supported' else 3
        if executor:
            result.update(executor(parsed, args))
        else:
            model, events, methods, task, _ = parsed
            planner = planner_class(model, seed=args.seed + 104729, search_time=args.search_time,
                                    iterations=args.iterations, depth=args.depth, exploration=args.exploration,
                                    epsilon=args.epsilon, methods=methods, root_task=task)
            world = World(model, events, seed=args.seed)
            trace = []
            for i in range(args.max_decisions):
                if model.terminal(world.state):
                    break
                before = world.state
                started = time.perf_counter()
                decision = planner.choose(before)
                elapsed = time.perf_counter() - started
                if decision not in model.legal(before):
                    raise RuntimeError('Illegal decision: ' + repr(decision))
                transition = world.apply(decision)
                planner.observe(before, decision, transition)
                trace.append(dict(step=i, time_before=before.time, time_after=world.state.time,
                                  choice=decision.label, search_seconds=elapsed,
                                  statistics=dict(planner.stats), events=list(transition.events),
                                  outcomes=[asdict(o) for o in transition.outcomes],
                                  facts=sorted(world.state.facts), running=[asdict(r) for r in world.state.running],
                                  goals=[g.name for g in world.state.goals], failure=world.state.failure))
            success = model.success(world.state)
            result.update(algorithm=planner.name, status='success' if success else 'plan_failed',
                          success=success, failure=world.state.failure or ('' if success else 'decision_limit_or_unsatisfied_goals'),
                          time=world.state.time, trace=trace, decisions=len(trace),
                          interruptions=sum(t['choice'].startswith('interrupt:') for t in trace),
                          search_seconds=sum(t['search_seconds'] for t in trace),
                          facts=sorted(world.state.facts), goals=[asdict(g) for g in world.state.goals],
                          adaptation=True, execution_model='explicit-event',
                          clock='search time measured but not charged to simulated time')
            if hasattr(planner, 'implementation'):
                result['implementation'] = planner.implementation
        output = args.output or Path(project) / 'logs' / ('run_' + str(time.time_ns()) + '.json')
        save(result, output)
        if result['status'] in ('runtime_error', 'runtime_unavailable', 'timeout'):
            return 2
        return 0 if result['success'] else 1
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
