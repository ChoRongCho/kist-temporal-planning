"""Check/replay fully or partially observed temporal models in the C++ Env.

No planner, particles, sensing policy, or rollout is selected by this tool.
Replay input is a JSON list of start:<ground action>, __advance__, or ACTIONS.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import secrets
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
from .cpp_backend import binary_path
from .temporal_input import compile_yaml


def main(observability='full'):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--domain', type=Path, required=True)
    parser.add_argument('--problem', type=Path, required=True)
    parser.add_argument('--seed', default='0')
    parser.add_argument('--replay', type=Path)
    parser.add_argument('--check-input', action='store_true')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--cpus', type=int, default=2)
    parser.add_argument('--memory-gib', type=int, default=12)
    parser.add_argument('--time-limit', type=int, default=300)
    args = parser.parse_args()
    if args.replay and args.check_input:
        parser.error('Choose either input check or environment replay')
    try:
        seed = secrets.randbits(64) if args.seed == 'random' else int(args.seed)
    except ValueError:
        parser.error('Seed must be a uint64 integer or random')
    if not 0 <= seed < 2**64 or min(args.cpus, args.memory_gib, args.time_limit) <= 0:
        parser.error('Seed must be uint64; resource limits must be positive')
    payload, metadata = compile_yaml(args.domain, args.problem)
    expected = ('TEMPORAL_MDP1\n', 'TEMPORAL_MDP2\n', 'TEMPORAL_MDP3\n', 'TEMPORAL_MDP4\n') if observability == 'full' else (
        'TEMPORAL_PO1\n', 'TEMPORAL_PO2\n', 'TEMPORAL_PO3\n', 'TEMPORAL_PO4\n', 'TOMATO_PO5\n')
    if not payload.startswith(expected):
        parser.error(f'This entry point requires {observability} observability')
    commands = [] if not args.replay else json.loads(args.replay.read_text())
    if not isinstance(commands, list) or any(not isinstance(c, str) for c in commands):
        parser.error('Replay must be a JSON list of action strings')
    payload += ''.join('ACTIONS\n' if c == 'ACTIONS' else 'STEP ' + json.dumps(c) + '\n' for c in commands)
    binary = binary_path()
    command = [str(binary), '--temporal-replay', '--particles', '1', '--steps', str(max(1, len(commands) + 1)),
               '--env-seed', str(seed), '--rollout', 'random']
    if not args.replay:
        command.append('--check-input')
    # --temporal-replay dispatches Env commands and never runs the POMCP search/update loop.
    output_root = ROOT / 'code/results' / ('mdp_env' if observability == 'full' else 'po_env')
    output_root.mkdir(parents=True, exist_ok=True)
    output = args.output or Path(tempfile.mkdtemp(prefix=metadata['instance'] + '_', dir=output_root))
    output.mkdir(parents=True, exist_ok=True)
    if (output / 'result.json').exists():
        parser.error('Choose an output directory without an existing result')
    settings = dict(instance=metadata['instance'], observability=observability, planner=None,
                    seed=seed, mode='replay' if args.replay else 'check_input', metadata=metadata,
                    cpu_cores=args.cpus, memory_gib=args.memory_gib, time_limit=args.time_limit,
                    inputs={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (args.domain, args.problem)},
                    binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(), command=command)
    (output / 'settings.json').write_text(json.dumps(settings, ensure_ascii=False, indent=2) + '\n')

    def limits():
        os.sched_setaffinity(0, sorted(os.sched_getaffinity(0))[:args.cpus])
        resource.setrlimit(resource.RLIMIT_AS, (args.memory_gib * 1024**3,) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (args.time_limit, args.time_limit + 1))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    label = '완전관측' if observability == 'full' else '부분관측'
    print(f'대상: {metadata["instance"]}, {label} 확률 전이 / C++ 환경', flush=True)
    print(f'환경 Seed: {seed}', flush=True)
    print(f'결과: {output}', flush=True)
    started = time.monotonic()
    try:
        process = subprocess.run(command, input=payload, text=True, capture_output=True,
                                 timeout=args.time_limit, preexec_fn=limits)
        (output / 'trace.jsonl').write_text(process.stdout)
        (output / 'stderr.txt').write_text(process.stderr)
        events = [json.loads(line) for line in process.stdout.splitlines() if line.strip()]
        result = next((e for e in reversed(events) if e.get('event') == 'result'),
                      dict(status='execution_error', reason=process.stderr.strip()))
        if result.get('rejected', 0):
            result = dict(result, status='invalid_replay')
        for event in events:
            if event.get('event') == 'step':
                print(f'[{event["decision"]}] t={event["model_time"]:g} {event["action"]} '
                      f'결과={event["observation"]["outcomes"]}')
        result.update(native_exit_code=process.returncode)
    except subprocess.TimeoutExpired:
        result = dict(status='time_limit')
    result.update(wall_seconds=time.monotonic() - started, observability=observability, planner=None)
    (output / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print('결과: ' + result['status'])
    if result.get('reason'):
        print('원인: ' + result['reason'])
    return 0 if result['status'] in ('input_valid', 'replay_complete', 'solved') else 1


if __name__ == '__main__':
    sys.exit(main())
