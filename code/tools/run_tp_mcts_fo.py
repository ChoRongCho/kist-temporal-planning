"""Sequential bounded FO online-extension experiments, with independent replay."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_fo_plan import replay
sys.path.insert(0, str(ROOT / 'code/01_TP_MCTS_CPP'))
from tp_mcts_cpp.native_binary import probe_online_binary
from tp_mcts_cpp.pddl_adapter import InputError


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--benchmarks', nargs='+', default=['01_tomato_fo', '02_butler_fo'])
    p.add_argument('--instances', nargs='+', default=['p1'])
    p.add_argument('--search-time', type=float, default=1)
    p.add_argument('--search-iterations', type=int, default=0)
    p.add_argument('--native-trace', action='store_true', help='Log every explored C++ branch and PTRPG layer')
    p.add_argument('--search-depth', type=int, default=40)
    p.add_argument('--decision-limit', type=float, default=5)
    p.add_argument('--cpu-cores', type=int, default=2)
    p.add_argument('--memory-gb', type=int, default=12)
    p.add_argument('--time-limit', type=float, default=60)
    p.add_argument('--max-steps', type=int, default=300)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--results-dir', default='code/results/tp_mcts_fo')
    args = p.parse_args()
    if any(x not in ('01_tomato_fo', '02_butler_fo') for x in args.benchmarks):
        p.error('Choose the two registered FO domains: 01_tomato_fo / 02_butler_fo')
    if min(args.search_time, args.decision_limit, args.time_limit, args.cpu_cores,
           args.memory_gb, args.max_steps, args.search_depth) <= 0 or args.search_iterations < 0:
        p.error('All resource/search limits must be positive')
    inputs = []
    for benchmark in args.benchmarks:
        folder = ROOT / 'benchmark/01_offline' / {'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler','05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[benchmark]
        names = [f'p{i}' for i in range(1, 6)] if args.instances == ['all'] else args.instances
        for name in names:
            if name not in [f'p{i}' for i in range(1, 6)]:
                p.error('Instance must be p1–p5 or all')
            paths = (folder / 'domain.pddl', folder / 'instance' / (name + '.pddl'))
            if not all(x.is_file() for x in paths):
                p.error(f'Missing input: {paths}')
            inputs.append((benchmark, name, paths))
    if len({(b, n) for b, n, _ in inputs}) != len(inputs):
        p.error('Duplicate benchmark/instance')
    try:
        binary = probe_online_binary()
    except InputError as error:
        print(str(error), file=sys.stderr)
        return 1
    print(f'C++ 실행기 사전 검사 통과: {binary}', flush=True)
    results = ROOT / args.results_dir
    results.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix='fo_online_', dir=results))
    summary = dict(backend='C++ reference TP-MCTS: snap actions, STN, PTRPG, root-interval',
                   observability='full', unexpected_events=False, durations='fixed',
                   settings=vars(args), runs=[])
    print(f'결과: {output}', flush=True)
    print(f'제한: CPU {args.cpu_cores}개, native 가상 메모리 {args.memory_gb}GiB, '
          f'결정 {args.decision_limit}초 / 인스턴스 {args.time_limit}초', flush=True)
    failed = False
    for benchmark, name, (domain, problem) in inputs:
        destination = output / benchmark / name
        destination.mkdir(parents=True)
        command = [sys.executable, '-B', str(ROOT / 'code/01_TP_MCTS_CPP/main.py'),
                   '--online', '--domain', str(domain), '--problem', str(problem),
                   '--output', str(destination)]
        if args.native_trace:
            command.append('--native-trace')
        for option in ('search_time', 'search_iterations', 'search_depth', 'decision_limit',
                       'cpu_cores', 'memory_gb', 'time_limit', 'max_steps', 'seed'):
            if option == 'search_iterations' and args.search_iterations == 0:
                continue
            command.extend(['--' + option.replace('_', '-'), str(getattr(args, option))])
        print(f'[{benchmark}/{name}] 시작', flush=True)
        if args.native_trace:
            print(f'  C++ 전체 분기 로그: {destination / "native_trace.jsonl"}', flush=True)
        begin = time.monotonic()
        interrupted = False
        with (destination / 'stdout.log').open('w') as log:
            process = subprocess.Popen(command, cwd=ROOT, stdout=log,
                                       stderr=subprocess.STDOUT, start_new_session=True)
            try:
                process.wait(timeout=args.time_limit + 15)
            except (subprocess.TimeoutExpired, KeyboardInterrupt) as error:
                interrupted = isinstance(error, KeyboardInterrupt)
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
        path = destination / 'result.json'
        report = json.loads(path.read_text()) if path.is_file() else {}
        record = dict(benchmark=benchmark, instance=name, status=report.get('status', 'process_failed'),
                      input_adapter_sha256=report.get('input_adapter_sha256'),
                      returncode=process.returncode, elapsed_seconds=time.monotonic()-begin,
                      decisions=len(report.get('decisions', [])),
                      max_decision_seconds=report.get('max_decision_seconds'),
                      makespan=report.get('makespan'), output=str(destination.relative_to(ROOT)),
                      command=command, source_sha256={str(x.relative_to(ROOT)):
                          hashlib.sha256(x.read_bytes()).hexdigest() for x in (domain, problem)})
        if report.get('reason'):
            record['reason'] = report['reason']
        if record['status'] == 'solved':
            try:
                validation = replay(domain, problem, destination / 'plan.txt')
                record['independent_replay'] = validation
                (destination / 'fo_replay.json').write_text(json.dumps(validation, ensure_ascii=False, indent=2)+'\n')
            except Exception as error:
                record.update(status='independent_replay_failed', replay_error=str(error))
        if interrupted:
            record['status'] = 'interrupted'
        failed |= record['status'] != 'solved'
        summary['runs'].append(record)
        (output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n')
        print(f'[{benchmark}/{name}] {record["status"]}, '
              f'{record["elapsed_seconds"]:.2f}초' +
              f', 결정 {record["decisions"]}회', flush=True)
        if report.get('reason'):
            print(f'  원인: {report["reason"]}', flush=True)
        if interrupted:
            return 130
    print(f'실행 정보: {output / "summary.json"}', flush=True)
    return 2 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
