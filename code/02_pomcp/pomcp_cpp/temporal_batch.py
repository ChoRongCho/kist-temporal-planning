"""Run temporal POMCP comparisons, one physical core per seed worker."""

import argparse
from collections import Counter, deque
from contextlib import suppress
import fcntl
import json
import os
from pathlib import Path
import signal
from statistics import mean
import subprocess
import sys
import tempfile
import time

from .cpp_backend import BASE, ROOT, binary_path
from .temporal_runner import HEURISTICS


def physical_cpus():
    cpu_by_core = {}
    for cpu in sorted(os.sched_getaffinity(0)):
        siblings = Path(f'/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list')
        cpu_by_core.setdefault(siblings.read_text().strip(), cpu)
    return list(cpu_by_core.values())


def write_summary(output, args, domains, rows):
    lines = [
        '# Temporal POMCP', '',
        f'완료 {len(rows)}/{len(args.seeds) * len(args.heuristics) * len(domains)} runs.',
        '각 셀은 평균 Elapsed time per run과 Success rate다.',
        '진행 중인 셀은 완료된 run을 분모로 사용한다.', '',
        '| Heuristic | ' + ' | '.join(domains.values()) + ' |',
        '| --- | ' + ' | '.join('---:' for _ in domains) + ' |',
    ]
    for heuristic in args.heuristics:
        cells = []
        for domain in domains.values():
            group = [row for row in rows if row['heuristic'] == heuristic and row['domain'] == domain]
            if not group:
                cells.append('—')
                continue
            solved = sum(row['status'] == 'solved' for row in group)
            cells.append(f"{mean(row['wall_seconds'] for row in group):.1f} s · {solved}/{len(group)}")
        lines.append('| ' + ' | '.join([heuristic, *cells]) + ' |')
    for name, content in (
        ('summary.json', json.dumps({'statuses': Counter(row['status'] for row in rows), 'runs': rows},
                                    indent=2) + '\n'),
        ('summary.md', '\n'.join(lines) + '\n'),
    ):
        temporary = output / (name + '.tmp')
        temporary.write_text(content, encoding='utf-8')
        temporary.replace(output / name)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--domains', nargs='+', type=int, default=[1, 3, 4, 5, 6])
    parser.add_argument('--instance', default='p1')
    parser.add_argument('--seeds', nargs='+', type=int, default=list(range(1, 11)))
    parser.add_argument('--heuristics', nargs='+', choices=HEURISTICS, default=('ptrpg',))
    parser.add_argument('--search-time', type=float, default=5)
    parser.add_argument('--max-decisions', type=int, default=200)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--resume', action='store_true', help='Reuse completed runs in an existing --output')
    args = parser.parse_args()
    if args.search_time <= 0 or args.max_decisions <= 0:
        parser.error('Search time and max decisions must be positive')
    if any(len(values) != len(set(values)) for values in (args.seeds, args.domains, args.heuristics)):
        parser.error('Seeds, domain numbers and heuristics must be unique')
    if args.resume and (not args.output or not (args.output / 'settings.json').is_file()):
        parser.error('--resume requires an existing batch --output')

    benchmark_root = ROOT / 'benchmark/03_pomdp'
    folders = {int(path.name[:2]): path for path in sorted(benchmark_root.glob('[0-9][0-9]_*'))}
    try:
        domains = {number: folders[number].name[3:] for number in args.domains}
        cpus = physical_cpus()
        binary = binary_path()
    except (KeyError, OSError) as error:
        parser.error(str(error))
    if len(cpus) < len(args.seeds):
        parser.error(f'{len(cpus)} physical cores available for {len(args.seeds)} seeds')
    for number in domains:
        if not (folders[number] / 'instance' / f'{args.instance}.yaml').is_file():
            parser.error(f'{args.instance} not found in {folders[number]}')

    parent = ROOT / 'results/po'
    parent.mkdir(parents=True, exist_ok=True)
    output = args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix='temporal_batch_', dir=parent))
    if args.output:
        output.mkdir(parents=True, exist_ok=True)
        if not args.resume and any(output.iterdir()):
            parser.error(f'Output directory is not empty: {output}')
    lock = (output / '.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        parser.error(f'Batch is already running: {output}')
    environment = dict(os.environ, POMCP_CPP_BINARY=str(binary), PYTHONHASHSEED='0')
    cpu_by_seed = dict(zip(args.seeds, cpus))
    common = ['--sims', '-1', '--planning-time', str(args.search_time), '--depth', '40',
              '--steps', str(args.max_decisions), '--particles', '1024', '--belief-update', 'tree',
              '--discount', '0.95', '--exploration', '10', '--cpus', '1', '--memory-gib', '12',
              '--decision-limit', str(max(10, args.search_time + 5)), '--episode-limit', '0']
    settings = {
        'domains': domains, 'instance': args.instance, 'heuristics': args.heuristics,
        'seed_to_cpu': cpu_by_seed, 'native_binary': str(binary), 'runner_arguments': common,
    }
    settings_path = output / 'settings.json'
    encoded = json.dumps(settings, indent=2) + '\n'
    if args.resume:
        if json.loads(settings_path.read_text()) != json.loads(encoded):
            parser.error('Resume settings differ from the existing batch')
    else:
        settings_path.write_text(encoded, encoding='utf-8')
    print(f'결과: {output}', flush=True)
    active, rows = {}, []
    queues = {seed: deque() for seed in args.seeds}

    def relative_run_path(seed, heuristic, number):
        return Path(f'seed{seed}', heuristic, domains[number])

    for seed, queue in queues.items():
        for heuristic in args.heuristics:
            for number in domains:
                path = output / relative_run_path(seed, heuristic, number) / 'result.json'
                if args.resume and path.is_file():
                    rows.append({**json.loads(path.read_text()), 'heuristic': heuristic,
                                 'domain': domains[number], 'seed': seed})
                else:
                    queue.append((heuristic, number))
    write_summary(output, args, domains, rows)

    def launch(seed):
        heuristic, number = queues[seed].popleft()
        folder = folders[number]
        relative = relative_run_path(seed, heuristic, number)
        destination = output / relative
        if destination.exists():
            interrupted = output / 'interrupted' / relative / str(time.time_ns())
            interrupted.parent.mkdir(parents=True, exist_ok=True)
            destination.rename(interrupted)
        destination.mkdir(parents=True)
        command = ['taskset', '-c', str(cpu_by_seed[seed]), sys.executable, '-B', str(BASE / 'main.py'),
                   '--domain', str(folder / 'domain.yaml'), '--problem',
                   str(folder / 'instance' / f'{args.instance}.yaml'), '--output', str(destination),
                   '--seed', str(seed), '--heuristic', heuristic, *common]
        with (destination / 'console.log').open('wb') as log:
            process = subprocess.Popen(command, env=environment, stdout=log, stderr=subprocess.STDOUT,
                                       stdin=subprocess.DEVNULL, start_new_session=True)
        active[seed] = (process, heuristic, number, destination, time.monotonic())
        print(f'시작 seed={seed} {heuristic} {domains[number]}', flush=True)

    try:
        for seed, queue in queues.items():
            if queue:
                launch(seed)
        while active:
            for seed, (process, heuristic, number, destination, started) in list(active.items()):
                if process.poll() is None:
                    continue
                path = destination / 'result.json'
                result = json.loads(path.read_text()) if path.is_file() else {
                    'status': 'execution_error', 'wall_seconds': time.monotonic() - started,
                    'reason': f'Exited with status {process.returncode} without result.json',
                }
                rows.append({**result, 'heuristic': heuristic, 'domain': domains[number], 'seed': seed})
                del active[seed]
                write_summary(output, args, domains, rows)
                print(f"완료 seed={seed} {heuristic} {domains[number]} · {result['status']}", flush=True)
                if queues[seed]:
                    launch(seed)
            if active:
                time.sleep(0.5)
    finally:
        for process, *_ in active.values():
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        lock.close()
    print(f'요약: {output / "summary.md"}', flush=True)
    return int(any(row['status'] == 'execution_error' for row in rows))


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    raise SystemExit(run())
