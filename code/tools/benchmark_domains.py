"""Run all shared paper instances in isolated processes and preserve partial plans.

This is an integration smoke benchmark, not a paper reproduction. The worker's
observers only record accepted execution transitions; they do not change search.
"""
import argparse
from dataclasses import asdict
import hashlib
import json
import math
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time

CODE = Path(__file__).resolve().parents[1]
PROJECTS = {'changmin': 'reference/00_changmin', 'tp_mcts': 'reference/01_TP_MCTS',
            'hops': 'reference/02_HOPS', 'onplan': 'reference/03_OnPlan', 'rae_upom': 'reference/04_RAE_UPOM'}


def write_json(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    tmp.replace(path)


def worker(args):
    """Keep durable execution evidence even if the parent kills a slow search."""
    sys.path.insert(0, str(CODE/'reference/00_changmin'))
    stream = (args.run_dir/'accepted.jsonl').open('w', buffering=1)

    def record(value):
        stream.write(json.dumps(value, ensure_ascii=False, allow_nan=False) + '\n')

    if args.worker == 'tp_mcts':
        os.environ['KIST_TP_BACKEND'] = 'reference'
        from scripts import _bootstrap
        import unified_planning.shortcuts
        from unified_planning.engines.solvers import mcts
        original_update = mcts.update_stn

        def observed_update(stn, action, *pos, **kw):
            node = original_update(stn, action, *pos, **kw)
            record({'event': action.name, 'execution_time': float(stn.get_current_time(node)),
                    'plan_time': float(stn.get_current_end_time())})
            return node
        mcts.update_stn = observed_update
    elif args.worker not in {'changmin', 'tp_mcts'}:
        from baseline_runtime.model import World, holds
        original_init, original_apply = World.__init__, World.apply

        def state_summary(world):
            state = world.state
            return {'time': state.time, 'facts': sorted(state.facts),
                    'running': [asdict(r) for r in state.running],
                    'goals_remaining': [g.name for g in state.goals if not holds(state.facts, g.conditions)],
                    'failure': state.failure}

        def observed_init(world, *pos, **kw):
            original_init(world, *pos, **kw)
            record({'initial': state_summary(world)})

        def observed_apply(world, choice):
            before = state_summary(world)
            transition = original_apply(world, choice)
            record({'choice': choice.label, 'before': before, 'after': state_summary(world),
                    'events': list(transition.events), 'outcomes': [asdict(o) for o in transition.outcomes]})
            return transition
        World.__init__, World.apply = observed_init, observed_apply

    target = CODE/PROJECTS[args.worker]/'main.py'
    sys.path.insert(0, str(target.parent))
    sys.argv = [str(target), '--instance', 'paper/'+args.instance, '--seed', str(args.seed),
                '--search-time', str(args.search_time), '--output', str(args.run_dir/'result.json')]
    if args.worker in {'changmin', 'tp_mcts'}:
        sys.argv += ['--solve', '--search-depth', str(args.depth), '--log-dir', str(args.run_dir/'native')]
    else:
        sys.argv += ['--iterations', str(args.iterations), '--depth', str(args.depth),
                     '--max-decisions', str(args.max_decisions)]
    try:
        runpy.run_path(str(target), run_name='__main__')
    finally:
        stream.close()


def inspect_inputs(entries, output):
    sys.path.insert(0, str(CODE/'reference/00_changmin'))
    from baseline_runtime.input import load_bundle
    inventory = []
    for entry in entries:
        folder = CODE/'data/paper'/entry['id']
        hashes = {role: hashlib.sha256((folder/file).read_bytes()).hexdigest()
                  for role, file in [('domain', 'domain.pddl'), ('problem', 'problem.pddl'), ('config', 'config.json')]}
        for role, file in [('domain', 'domain.pddl'), ('problem', 'problem.pddl'), ('config', 'config.json')]:
            assert hashes[role] == entry['files'][file], (entry['id'], file)
        model, events, _, _, _ = load_bundle(folder/'domain.pddl', folder/'problem.pddl', folder/'config.json')
        assert len(model.actions) == entry['source_actions'], entry['id']
        inventory.append({**entry, 'input_sha256': hashes, 'adapter_loaded': True,
                          'adapter_actions': len(model.actions),
                          'goals': [asdict(g) for g in model.initial.goals],
                          'initial_facts': sorted(model.initial.facts),
                          'durations': {name: action.duration for name, action in model.actions.items()},
                          'events': len(events)})
    write_json(output/'inventory.json', inventory)
    return inventory


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir', type=Path, default=CODE.parent/'results/benchmark_20261027_all')
    p.add_argument('--search-time', type=float, default=.1)
    p.add_argument('--iterations', type=int, default=200)
    p.add_argument('--depth', type=int, default=30)
    p.add_argument('--max-decisions', type=int, default=200)
    p.add_argument('--run-timeout', type=float, default=20)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--instances', nargs='+')
    p.add_argument('--baselines', nargs='+', choices=PROJECTS, default=list(PROJECTS))
    p.add_argument('--worker', choices=PROJECTS, help=argparse.SUPPRESS)
    p.add_argument('--instance', help=argparse.SUPPRESS)
    p.add_argument('--run-dir', type=Path, help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.worker:
        worker(args)
        return
    if (not math.isfinite(args.search_time) or not math.isfinite(args.run_timeout)
            or min(args.search_time, args.run_timeout, args.iterations, args.depth, args.max_decisions) <= 0):
        p.error('Search and process limits must be finite and positive')
    if (args.output_dir/'summary.json').exists():
        p.error('Output already contains a benchmark; choose a fresh --output-dir')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((CODE/'data/paper/manifest.json').read_text())
    entries = manifest['instances']
    if args.instances:
        entries = [e for e in entries if e['id'] in args.instances]
        if len(entries) != len(args.instances): p.error('Unknown or repeated instance')
    inventory = inspect_inputs(entries, args.output_dir)
    settings = {k: getattr(args, k) for k in ['search_time','iterations','depth','max_decisions','run_timeout','seed']}
    write_json(args.output_dir/'settings.json', settings)
    rows = []
    for entry in inventory:
        for baseline in args.baselines:
            run = args.output_dir/entry['id']/baseline
            run.mkdir(parents=True, exist_ok=True)
            command = [sys.executable, '-u', str(Path(__file__).resolve()), '--worker', baseline,
                       '--instance', entry['id'], '--run-dir', str(run.resolve())]
            for key, value in settings.items():
                command += ['--'+key.replace('_','-'), str(value)]
            write_json(run/'command.json', command)
            started = time.perf_counter()
            status, returncode = None, None
            with (run/'stdout.log').open('w') as stdout, (run/'stderr.log').open('w') as stderr:
                try:
                    process = subprocess.run(command, stdout=stdout, stderr=stderr, timeout=args.run_timeout)
                    returncode = process.returncode
                except subprocess.TimeoutExpired:
                    status = 'timeout'
            row = {'instance': entry['id'], 'baseline': baseline,
                   'wall_seconds': time.perf_counter()-started, 'returncode': returncode,
                   'input_sha256_expected': entry['input_sha256'], 'command': command}
            result_path = run/'result.json'
            result = json.loads(result_path.read_text()) if result_path.exists() else None
            if result:
                assert result['input_sha256'] == entry['input_sha256'], (entry['id'], baseline)
                status = status or ('success' if result['success'] else 'plan_failed')
                if returncode not in (0,1):status = 'error'
                row.update({k:v for k,v in result.items() if k != 'trace'})
                row['input_hash_verified'] = True
            else:
                status = status or 'error'
                metadata = list((run/'native').glob('*/metadata.json'))
                row['input_hash_verified'] = False
                if metadata:
                    meta = json.loads(metadata[0].read_text())
                    captured = {k:v['sha256'] for k,v in meta.get('inputs',{}).items()}
                    if captured:
                        assert captured == entry['input_sha256']
                        row['input_hash_verified'] = True
                    row['native_compiled'] = 'problem' in meta
            row['status'] = status
            write_json(run/'run.json', row)
            rows.append(row)
            write_json(args.output_dir/'summary.json', {'settings': settings, 'runs': rows})
            print(entry['id'], baseline, status, 'wall='+str(round(row['wall_seconds'],2)), flush=True)
    print('Completed', len(rows), 'runs.', flush=True)


if __name__ == '__main__':
    main()
