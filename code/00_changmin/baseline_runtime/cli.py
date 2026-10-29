"""Common input and execution logging, not a common planning algorithm."""
import argparse
from dataclasses import asdict
import json
import math
import hashlib
from pathlib import Path
import random
import time
from .input import load_bundle, load_scenario
from .paths import DATA_ROOT, bundle_paths
from .model import World


def main(planner_class, project, argv=None):
    parser = argparse.ArgumentParser(description=planner_class.__doc__)
    parser.add_argument('--scenario', type=Path)
    parser.add_argument('--instance', help='Directory relative to code/data (default: paper/03_hosting_1)')
    parser.add_argument('--domain', type=Path)
    parser.add_argument('--problem', type=Path)
    parser.add_argument('--config', type=Path)
    parser.add_argument('--search-time', type=float, default=0.5)
    parser.add_argument('--iterations', type=int, default=1000)
    parser.add_argument('--depth', type=int, default=60)
    parser.add_argument('--exploration', type=float, default=1.41421356237)
    parser.add_argument('--epsilon', type=float, default=0.5)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--max-decisions', type=int, default=1000)
    parser.add_argument('--output', type=Path, help='Result JSON; default project/logs/run_TIMESTAMP.json')
    args = parser.parse_args(argv)
    try:
        if args.scenario and any([args.domain, args.problem, args.config, args.instance]):
            raise ValueError('Use --scenario OR the three-file input')
        if args.scenario:
            model, events, methods, task, name = load_scenario(args.scenario)
        else:
            args.domain, args.problem, args.config = bundle_paths(
                args.domain, args.problem, args.config, args.instance)
            model, events, methods, task, name = load_bundle(args.domain, args.problem, args.config)
        if args.max_decisions <= 0 or args.depth <= 0 or args.iterations <= 0 or not math.isfinite(args.search_time) or args.search_time <= 0:
            raise ValueError('Limits must be positive')
        planner = planner_class(model, seed=args.seed + 104729, search_time=args.search_time,
            iterations=args.iterations, depth=args.depth, exploration=args.exploration,
            epsilon=args.epsilon, methods=methods, root_task=task)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
    input_files = {'scenario': args.scenario} if args.scenario else {'domain': args.domain, 'problem': args.problem, 'config': args.config}
    input_hashes = {key: hashlib.sha256(Path(path).read_bytes()).hexdigest() for key, path in input_files.items()}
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
            raise RuntimeError('Planner produced illegal decision: ' + repr(decision))
        transition = world.apply(decision)
        planner.observe(before, decision, transition)
        trace.append({'step': i, 'time_before': before.time, 'time_after': world.state.time,
            'choice': decision.label, 'search_seconds': elapsed, 'statistics': dict(planner.stats),
            'events': list(transition.events), 'outcomes': [asdict(o) for o in transition.outcomes],
            'facts': sorted(world.state.facts), 'running': [asdict(r) for r in world.state.running],
            'goals': [g.name for g in world.state.goals], 'failure': world.state.failure})
    success = model.success(world.state)
    result = {'algorithm': planner.name, 'scenario': name, 'seed': args.seed,
        'adaptation': True, 'execution_model': 'explicit-event', 'input_sha256': input_hashes, 'clock': 'search time measured but not charged to simulated time',
        'success': success, 'time': world.state.time,
        'failure': world.state.failure or ('' if success else 'decision_limit_or_unsatisfied_goals'),
        'goals': [asdict(g) for g in world.state.goals], 'facts': sorted(world.state.facts),
        'decisions': len(trace), 'interruptions': sum(t['choice'].startswith('interrupt:') for t in trace),
        'search_seconds': sum(t['search_seconds'] for t in trace), 'trace': trace}
    output = args.output or Path(project) / 'logs' / ('run_' + str(time.time_ns()) + '.json')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'trace'}, ensure_ascii=False))
    print('Saved:', output)
    return 0 if success else 1
