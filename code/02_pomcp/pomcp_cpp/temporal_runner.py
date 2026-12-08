"""YAML preparation, native process watchdog and result logging. No Python search."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import select
import resource
import secrets
import subprocess
import tempfile
import time
from .cpp_backend import ROOT, binary_path
from .temporal_input import compile_yaml


LEGACY_HEURISTICS = (
    'temporal_landmark', 'optic', 'sapa_min_slack', 'lpg_time_threats',
    'til_relaxed', 'sapa_maxspan', 'sapa_sumspan', 'window_work', 'duration_work',
    'work_slack', 'work_threats', 'work_til',
)
HEURISTICS = ('ptrpg', 'sapa_maxspan', 'sapa_sumduration', 'sapa_min_slack', *(f'legacy:{name}' for name in LEGACY_HEURISTICS))


def run(arguments):
    parser = argparse.ArgumentParser(description='Native POMCP on supported temporal PO YAML')
    parser.add_argument('--domain', type=Path, required=True)
    parser.add_argument('--problem', type=Path, required=True)
    parser.add_argument('--sims', type=int, default=512)
    parser.add_argument('--depth', type=int, default=40)
    parser.add_argument('--steps', type=int, default=300)
    parser.add_argument('--particles', type=int, default=1024)
    parser.add_argument('--seed', default='0', help='0 이상의 64비트 정수 또는 random')
    parser.add_argument('--env-seed', type=int, help='별도 환경 seed. 생략하면 실험 seed에서 SHA-256으로 파생')
    parser.add_argument('--rollout', choices=['random', 'tomato'], default='random')
    parser.add_argument('--guide-prior-visits', type=int, default=0)
    parser.add_argument('--belief-update', choices=['tree', 'factorized', 'reachable'], default=None,
                        help='tree: original POMCP update; factorized: deterministic initial-factor filter; reachable: weighted model-based filter')
    parser.add_argument('--discount', type=float, default=1)
    parser.add_argument('--exploration', type=float, default=10)
    parser.add_argument('--planning-time', type=float, default=-1,
                        help='Search time limit per decision (seconds); use --sims -1')
    parser.add_argument('--decision-limit', type=float, default=5,
                        help='Watchdog for the complete native response (seconds)')
    parser.add_argument('--episode-limit', type=float, default=300,
                        help='Episode wall-clock time limit (seconds); 0 disables it')
    parser.add_argument('--cpus', type=int, default=2)
    parser.add_argument('--memory-gib', type=float, default=12)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--check-input', action='store_true')
    parser.add_argument('--trace-search', action='store_true', help='Record root Q/visits and generative simulation counters')
    parser.add_argument('--ptrpg-stn', action='store_true', help='Sequential Tomato PO: original TP PTRPG leaf values and STN expansion filter')
    parser.add_argument('--replay', type=Path, help='JSON list of STEP action strings or ACTIONS')
    parser.add_argument('--heuristic', choices=HEURISTICS, help='Temporal leaf evaluator (replaces rollout)')
    args = parser.parse_args(arguments)
    if args.heuristic and (args.ptrpg_stn or args.rollout != 'random' or args.replay):
        parser.error('--heuristic requires planning without a rule rollout or --ptrpg-stn')
    if args.belief_update is None:
        args.belief_update = 'reachable' if args.ptrpg_stn else 'tree'
    seed_request = args.seed
    if seed_request == 'random':
        args.seed = secrets.randbits(64)
    else:
        try:
            args.seed = int(seed_request)
        except ValueError:
            parser.error('--seed에는 0 이상의 정수 또는 random을 지정하세요.')
        if not 0 <= args.seed < 2**64:
            parser.error('--seed는 0 이상 2^64 미만이어야 합니다.')
    if args.env_seed is None:
        args.env_seed = int.from_bytes(hashlib.sha256(f'{args.seed}:environment'.encode()).digest()[:8], 'big')
    if not 0 <= args.env_seed < 2**64:
        parser.error('--env-seed는 0 이상 2^64 미만이어야 합니다.')
    prepared = time.monotonic()
    payload, metadata = compile_yaml(args.domain, args.problem)
    if args.ptrpg_stn and (metadata['domain'] != 'tomato-po' or args.rollout != 'random' or args.guide_prior_visits):
        parser.error('--ptrpg-stn currently selects sequential Tomato PO with no rule rollout or prior')
    if metadata['domain'] != 'tomato-po':
        if args.rollout != 'random':
            parser.error('Butler/Barman/Cafe PO use the reference random rollout; tomato is domain-specific')
        if args.belief_update != 'tree':
            parser.error('Butler/Barman/Cafe PO require tree update; initial-factor filters do not support general changing hidden facts')
    if args.replay:
        commands = json.loads(args.replay.read_text())
        if not isinstance(commands, list) or any(not isinstance(c, str) for c in commands):
            raise ValueError('Replay must be a JSON list of action strings')
        payload += ''.join('ACTIONS\n' if c == 'ACTIONS' else 'STEP ' + json.dumps(c) + '\n' for c in commands)
    binary = binary_path()
    base = ROOT / 'results/pomcp_po'
    base.mkdir(parents=True, exist_ok=True)
    output = args.output or Path(tempfile.mkdtemp(prefix=metadata['instance'] + '_', dir=base))
    output.mkdir(parents=True, exist_ok=True)
    if (output / 'trace.jsonl').exists() or (output / 'result.json').exists():
        raise ValueError('Result directory already contains a run; choose a new --output')
    command = [str(binary), '--temporal-replay' if args.replay else '--temporal', '--rollout', args.rollout,
               '--guide-prior-visits', str(args.guide_prior_visits), '--belief-update', args.belief_update,
               '--env-seed', str(args.env_seed)]
    for name in ['sims', 'depth', 'steps', 'particles', 'seed', 'discount', 'exploration', 'planning_time', 'decision_limit']:
        command.extend(['--' + name.replace('_', '-'), str(getattr(args, name))])
    if args.check_input: command.append('--check-input')
    if args.trace_search: command.append('--trace-search')
    if args.ptrpg_stn: command.append('--ptrpg-stn')
    if args.heuristic: command.extend(['--heuristic', args.heuristic])
    settings = {name: str(value) if isinstance(value, Path) else value for name, value in vars(args).items()}
    settings['seed_request'] = seed_request
    effective_prior = args.guide_prior_visits if args.rollout == 'tomato' else 0
    settings['experiment'] = ('reference' if args.rollout == 'random' else 'rule_rollout_only') \
        if args.belief_update == 'tree' and effective_prior == 0 else 'custom_extension'
    if args.belief_update == 'reachable' and effective_prior == 0:
        settings['experiment'] = 'reachable_filter_rule_rollout' if args.rollout == 'tomato' else 'reachable_filter_random_rollout'
    settings['effective_prior_visits'] = effective_prior
    if args.ptrpg_stn:
        settings['experiment'] = 'ptrpg_stn_sequential_po'
        settings['leaf_evaluation'] = 'original_tp_mcts_ptrpg'
        settings['tree_value'] = 'ptrpg_only'
        settings['environment_rewards'] = 'record_only'
        settings['concurrency'] = 'sequential'
        settings['rollout'] = 'disabled'
        settings['ptrpg_rng'] = 'separate_tp_numpy_compatible_stream'
    if args.heuristic:
        settings.update(experiment='temporal_leaf', leaf_evaluation=args.heuristic,
                        tree_value='leaf_only', environment_rewards='record_only', rollout='disabled')
    settings['tree_action_order'] = 'model'
    settings['tree_rejuvenation'] = 'none'
    settings['extra_search_batches'] = False
    settings['input_sha256'] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in [args.domain, args.problem]}
    settings['binary_sha256'] = hashlib.sha256(binary.read_bytes()).hexdigest()
    settings['metadata'] = metadata
    settings['preparation_seconds'] = time.monotonic() - prepared
    (output / 'settings.json').write_text(json.dumps(settings, indent=2, ensure_ascii=False) + '\n')
    print(f'대상: {metadata["instance"]}, C++ 생성 모델 / POMCP', flush=True)
    print(f'Seed: {args.seed}' + (' (random)' if seed_request == 'random' else ''), flush=True)
    print(f'환경 Seed: {args.env_seed}', flush=True)
    print(f'Belief 갱신: {args.belief_update}', flush=True)
    print(f'실험: {settings["experiment"]}, rollout={settings["rollout"]}, prior={effective_prior}', flush=True)
    print(f'결과: {output}', flush=True)
    started = time.monotonic()
    def native_limits():
        if args.memory_gib > 0:
            requested = int(args.memory_gib * 1024**3)
            _, existing_hard = resource.getrlimit(resource.RLIMIT_AS)
            if existing_hard != resource.RLIM_INFINITY: requested = min(requested, existing_hard)
            resource.setrlimit(resource.RLIMIT_AS, (requested, requested))
        if args.cpus > 0 and hasattr(os, 'sched_getaffinity'):
            allowed = sorted(os.sched_getaffinity(0))
            os.sched_setaffinity(0, allowed[:args.cpus])
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            preexec_fn=native_limits)
    # Native input is consumed before planning starts; no Python callback is made in search.
    proc.stdin.write(payload.encode())
    proc.stdin.close()
    buffer = b''
    decision_started = None
    result = None
    last = {'decisions': 0, 'total_reward': 0, 'model_time': 0}
    watchdog = None
    try:
        with (output / 'trace.jsonl').open('w') as trace:
            while True:
                now = time.monotonic()
                if args.episode_limit > 0 and now - started > args.episode_limit:
                    watchdog = ('episode_time_limit', 'Episode wall-time budget exhausted'); break
                if decision_started is not None and args.decision_limit > 0 and now - decision_started > args.decision_limit:
                    watchdog = ('decision_time_limit', 'Native decision response deadline exceeded'); break
                if not select.select([proc.stdout], [], [], .05)[0]:
                    if proc.poll() is not None: break
                    continue
                chunk = os.read(proc.stdout.fileno(), 65536)
                if not chunk: break
                buffer += chunk
                while b'\n' in buffer:
                    line, buffer = buffer.split(b'\n', 1)
                    if not line: continue
                    event = json.loads(line)
                    trace.write(json.dumps(event, ensure_ascii=False) + '\n'); trace.flush()
                    kind = event['event']
                    if kind == 'decision_started': decision_started = time.monotonic()
                    elif kind == 'decision_finished': decision_started = None
                    elif kind == 'step':
                        last = {'decisions': event['decision'], 'total_reward': event['total_reward'], 'model_time': event['model_time']}
                        outcomes = event.get('observation', {}).get('outcomes', [])
                        completion = (' 결과=' + ', '.join(f'{action}: {outcome}' for action, outcome in outcomes)) if outcomes else ''
                        print(f'[{event["decision"]}] t={event["model_time"]:.3f} {event["action"]} '
                              f'r={event["reward"]:g} total={event["total_reward"]:g} '
                              f'({event["planning_seconds"]:.3f}s){completion}', flush=True)
                    elif kind == 'belief_updated' and event.get('mode') == 'reachable':
                        print(f'    belief: 이전 {event["source_particles"]}개 전파 '
                              f'→ 유효 후보 {event["retained_candidates"]}개 '
                              f'→ {event["particles"]}개 (서로 다른 상태 {event["unique_states"]}개)', flush=True)
                    elif kind == 'result': result = event; decision_started = None
            if watchdog:
                proc.kill()
                result = {'event': 'result', 'status': watchdog[0], 'reason': watchdog[1], **last}
                trace.write(json.dumps(result, ensure_ascii=False) + '\n')
        returncode = proc.wait(timeout=5)
        stderr = proc.stderr.read().decode(errors='replace')
        (output / 'stderr.txt').write_text(stderr)
        if result is None:
            result = {'status': 'execution_error', 'reason': stderr.strip() or 'Native result missing', **last}
        result.update({'wall_seconds': time.monotonic() - started, 'native_exit_code': returncode,
                       'instance': metadata['instance'], 'seed': args.seed, 'result_directory': str(output)})
        pending_result = output / 'result.json.tmp'
        pending_result.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
        pending_result.replace(output / 'result.json')
        print(f'결과: {result["status"]}, 보상 {result.get("total_reward", 0):g}, '
              f'결정 {result.get("decisions", 0)}회', flush=True)
        if result.get('reason'): print('원인: ' + result['reason'], flush=True)
        return 0 if result['status'] in ('solved', 'input_valid', 'replay_complete') else 1
    finally:
        if proc.poll() is None: proc.kill(); proc.wait()
        proc.stdout.close(); proc.stderr.close()
