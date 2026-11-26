"""Bounded runs of the six canonical PO benchmarks with one POMCP backend."""
import argparse
import codecs
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile
import time

CODE = Path(__file__).resolve().parents[1]
ROOT = CODE.parent
sys.path.insert(0, str(CODE))
from benchmark_catalog import PO_BENCHMARKS, canonical_name, benchmark_inputs, instance_names


def stream_process(command, log_path, timeout):
    """Tee child output immediately, keeping the watchdog and group cleanup."""
    started = time.monotonic()
    with log_path.open('w', buffering=1) as log:
        process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        decoder = codecs.getincrementaldecoder('utf-8')(errors='replace')

        def emit(data, final=False):
            text = decoder.decode(data, final=final)
            if text:
                log.write(text)
                log.flush()
                print(text, end='', flush=True)

        try:
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                while True:
                    remaining = timeout - (time.monotonic() - started)
                    if remaining <= 0:
                        raise subprocess.TimeoutExpired(command, timeout)
                    if not selector.select(min(remaining, 0.2)):
                        continue
                    chunk = os.read(process.stdout.fileno(), 65536)
                    if not chunk:
                        break
                    emit(chunk)
            return process.wait(timeout=max(0, timeout - (time.monotonic() - started)))
        except BaseException:
            # A native child can outlive the Python runner; clean up the whole
            # process group on cancellation, timeout or an output error.
            try: os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            process.wait()
            raise
        finally:
            emit(b'', final=True)
            process.stdout.close()


def partial_result(destination, status, reason):
    """Record accepted execution progress when the native runner is stopped."""
    result = {'status': status, 'reason': reason, 'partial': True,
              'decisions': 0, 'total_reward': 0, 'model_time': 0}
    trace = destination / 'trace.jsonl'
    if trace.is_file():
        incomplete = 0
        for line in trace.read_text().splitlines():
            try: event = json.loads(line)
            except json.JSONDecodeError:
                # Cancellation can interrupt the final JSON write. Keep the
                # completed records and explicitly report incomplete evidence.
                incomplete += 1
                continue
            if event.get('event') == 'step':
                result.update(decisions=event['decision'], total_reward=event['total_reward'],
                              model_time=event['model_time'])
        if incomplete: result['incomplete_trace_records'] = incomplete
    return result


def run(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--benchmarks', nargs='+', default=list(PO_BENCHMARKS))
    parser.add_argument('--instances', nargs='+', default=['p1'])
    parser.add_argument('--check-input', action='store_true')
    parser.add_argument('--replay', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--seed', default='0')
    parser.add_argument('--env-seed', type=int)
    parser.add_argument('--sims', type=int, default=512)
    parser.add_argument('--planning-time', type=float, default=-1)
    parser.add_argument('--depth', type=int, default=40)
    parser.add_argument('--steps', type=int, default=300)
    parser.add_argument('--particles', type=int, default=1024)
    parser.add_argument('--rollout', choices=['random', 'tomato'], default='random')
    parser.add_argument('--belief-update', choices=['tree', 'factorized', 'reachable'], default=None)
    parser.add_argument('--discount', type=float, default=1)
    parser.add_argument('--exploration', type=float, default=10)
    parser.add_argument('--decision-limit', type=float, default=5)
    parser.add_argument('--episode-limit', type=float, default=300)
    parser.add_argument('--cpus', type=int, default=2)
    parser.add_argument('--memory-gib', type=float, default=12)
    parser.add_argument('--trace-search', action='store_true')
    parser.add_argument('--ptrpg-stn', action='store_true')
    parser.add_argument('--heuristic', help='Temporal leaf evaluator (replaces rollout)')
    args = parser.parse_args(arguments)
    if args.heuristic and (args.ptrpg_stn or args.rollout != 'random' or args.replay):
        parser.error('--heuristic requires planning without a rule rollout or --ptrpg-stn')
    if args.belief_update is None:
        args.belief_update = 'reachable' if args.ptrpg_stn else 'tree'
    try:
        numbered = {str(i): name for i, name in enumerate(PO_BENCHMARKS, 1)}
        names = (list(PO_BENCHMARKS) if args.benchmarks == ['all']
                 else [canonical_name(numbered.get(n, n)) for n in args.benchmarks])
        if len(set(names)) != len(names) or any(n not in PO_BENCHMARKS for n in names):
            raise ValueError('Choose unique PO benchmarks: ' + ', '.join(PO_BENCHMARKS))
        if args.ptrpg_stn and (names != ['tomato_po'] or args.rollout != 'random'):
            raise ValueError('First sequential PTRPG/STN mode selects tomato_po with rule rollout disabled')
        if any(n != 'tomato_po' for n in names) and (args.rollout != 'random' or args.belief_update != 'tree'):
            raise ValueError('The common six-domain baseline requires --rollout random --belief-update tree; Tomato extensions are Tomato-only')
        if args.seed != 'random' and not 0 <= int(args.seed) < 2**64:
            raise ValueError('Seed must be uint64 or random')
        if (args.sims <= 0 and args.planning_time <= 0) or min(args.depth, args.steps, args.particles, args.decision_limit,
               args.episode_limit, args.cpus, args.memory_gib) <= 0:
            raise ValueError('Search and resource limits must be positive')
        inputs = []
        for name in names:
            instances = instance_names(name) if args.instances == ['all'] else args.instances
            if not instances or len(set(instances)) != len(instances):
                raise ValueError('Instances must be a unique nonempty list or all')
            for instance in instances:
                inputs.append((name, instance, benchmark_inputs(name, instance)))
        if args.replay and (len(inputs) != 1 or args.check_input):
            raise ValueError('Replay selects exactly one benchmark/instance and cannot use --check-input')
    except (ValueError, OSError) as error:
        parser.error(str(error))
    base = ROOT / 'results/po'
    base.mkdir(parents=True, exist_ok=True)
    output = args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix='po_', dir=base))
    output.mkdir(parents=True, exist_ok=True)
    if (output / 'summary.json').exists() or any((output / n / i).exists() for n, i, _ in inputs):
        parser.error('Choose an unused output directory; existing results are not overwritten')
    mode = 'input_check' if args.check_input else ('environment_replay' if args.replay else 'pomcp')
    if args.ptrpg_stn and not args.check_input and not args.replay: mode = 'ptrpg_stn_sequential_po'
    rollout_label = 'disabled; PTRPG leaf evaluation' if args.ptrpg_stn else args.rollout
    if args.heuristic:
        mode = 'pomcp_temporal_leaf' if not args.check_input else mode
        rollout_label = f'disabled; {args.heuristic} leaf evaluation'
    summary = {'heuristic': args.heuristic, 'mode': mode, 'rollout': rollout_label, 'belief_update': args.belief_update, 'runs': []}
    print(f'대상: {", ".join(names)} / {", ".join(args.instances)}', flush=True)
    print(f'모드: {mode}, rollout={rollout_label}, belief={args.belief_update}', flush=True)
    print(f'제한: 결정 {args.decision_limit:g}초 / 문제 {args.episode_limit:g}초, 최대 {args.steps}회 결정', flush=True)
    print(f'결과: {output}', flush=True)
    interrupted = False
    flags = ['seed', 'sims', 'planning_time', 'depth', 'steps', 'particles', 'rollout', 'belief_update',
             'discount', 'exploration', 'decision_limit', 'episode_limit', 'cpus', 'memory_gib']
    for name, instance, (domain, problem) in inputs:
        destination = output / name / instance
        destination.mkdir(parents=True)
        command = [sys.executable, '-B', str(CODE/'09_POMCP_cpp/main.py'),
                   '--domain', str(domain), '--problem', str(problem), '--output', str(destination)]
        for flag in flags:
            command += ['--' + flag.replace('_', '-'), str(getattr(args, flag))]
        if args.env_seed is not None: command += ['--env-seed', str(args.env_seed)]
        if args.check_input: command.append('--check-input')
        if args.trace_search: command.append('--trace-search')
        if args.ptrpg_stn: command.append('--ptrpg-stn')
        if args.heuristic: command += ['--heuristic', args.heuristic]
        if args.replay: command += ['--replay', str(args.replay.resolve())]
        print(f'[{name}/{instance}] 시작', flush=True)
        try:
            returncode = stream_process(command, destination/'console.log', args.episode_limit + 30)
            result_path = destination / 'result.json'
            result = json.loads(result_path.read_text()) if result_path.is_file() else {
                'status': 'execution_error', 'reason': 'Runner produced no result; see console.log'}
        except subprocess.TimeoutExpired:
            returncode = None
            result = partial_result(destination, 'episode_time_limit', 'Batch runner response watchdog expired')
        except KeyboardInterrupt:
            interrupted = True
            returncode = None
            result = partial_result(destination, 'interrupted', 'Stopped by user (Ctrl+C)')
            print('\n사용자 중단: 하위 프로세스를 종료했어. 다음 문제는 실행하지 않아.', flush=True)
        if result.get('partial') and not (destination/'result.json').exists():
            (destination/'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
        row = {**result, 'benchmark': name, 'instance': instance,
               'model_instance': result.get('instance'), 'returncode': returncode,
               'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (domain, problem)},
               'result_directory': str(destination)}
        summary['runs'].append(row)
        (output/'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n')
        print(f'[{name}/{instance}] {row["status"]}, 결정 {row.get("decisions", 0)}회', flush=True)
        if interrupted:
            summary['interrupted'] = True
            summary['unstarted'] = [{'benchmark': n, 'instance': i} for n, i, _ in inputs[len(summary['runs']):]]
            (output/'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n')
            break
    lines = ['| 도메인 | 문제 | 상태 | 결정 수 | 보상 |', '|---|---|---|---:|---:|']
    for row in summary['runs']:
        lines.append(f'| {row["benchmark"]} | {row["instance"]} | {row["status"]} | {row.get("decisions", 0)} | {row.get("total_reward", "")} |')
    (output/'summary.md').write_text('\n'.join(lines)+'\n')
    print(f'요약: {output/"summary.md"}', flush=True)
    if interrupted:
        return 130
    expected = {'input_valid'} if args.check_input else ({'replay_complete', 'solved'} if args.replay else {'solved'})
    return int(any(r['status'] not in expected for r in summary['runs']))


if __name__ == '__main__':
    raise SystemExit(run())
