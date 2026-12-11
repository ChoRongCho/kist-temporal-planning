"""Replay fixed MDP states and inspect one native TP-MCTS decision per heuristic."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
import csv
from functools import lru_cache
import hashlib
import json
from math import isclose, isfinite
from multiprocessing import get_context
import os
from pathlib import Path
from statistics import fmean
import sys
import tempfile
from time import monotonic
from types import SimpleNamespace

PLANNER = Path(__file__).resolve().parents[1]
ROOT = PLANNER.parents[1]
sys.path.insert(0, str(PLANNER))

from tp_mcts_cpp.bundle_adapter import Bundle
from tp_mcts_cpp.experiment_selection import selected_heuristics
from tp_mcts_cpp.leaf_evaluation import install
from tp_mcts_cpp.native_binary import probe_online_binary
from tp_mcts_cpp.online_runner import DecisionTimeout, NativeOnline
from tp_mcts_cpp.paper_fo_input import read_native_model, source_paths
from tp_mcts_cpp.pddl_adapter import InputError, UnsupportedModel
from tp_mcts_cpp.yaml_compiler import YamlInput
from tp_mcts_cpp.yaml_validation import Replay

FIXTURES = Path(__file__).with_name('decision_cases.json')
MODES = {'avg': 0, 'rootInterval': 1, 'rootIntervalConditional': 3}
PROTOCOL_OPTIONS = {'server': '--server', 'protocol': 'TPMCTS_PROCESS1', 'trace_mode': 'decision'}


def read_records(path):
    with path.open(encoding='utf-8') as stream:
        yield from map(json.loads, stream)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def digest(payload):
    return hashlib.sha256(payload.encode()).hexdigest()


class Benchmark:
    def __init__(self, name, fixture, discount):
        folder = ROOT / 'benchmark/02_mdp' / name
        instance = fixture['instance']
        for path, expected in fixture['source_sha256'].items():
            if hashlib.sha256((folder / path).read_bytes()).hexdigest() != expected:
                raise ValueError(f'{name}/{instance}: refresh the debug prefix after changing {path}')
        self.bundle_inputs = None
        self.yaml = (folder / 'domain.yaml').is_file()
        if self.yaml:
            inputs = folder / 'domain.yaml', folder / 'instance' / f'{instance}.yaml'
            self.model = YamlInput(*inputs, discount=discount)
            self.symbols = self.model.symbols()
            self.labels = [self.label(a) for a in self.model.metadata]
        else:
            self.bundle_inputs = source_paths(folder, instance)
            data, payload, _ = read_native_model(self.bundle_inputs, discount)
            self.model = SimpleNamespace(serialize=lambda: payload)
            self.labels = data['actions']
            self.symbols = {'actions': self.labels}
        self.prefix = fixture['prefix']

    @staticmethod
    def label(action):
        name = action.get('action') or action.get('name') or action['kind']
        if action['kind'] == 'cooldown':
            name += ' ' + ' '.join('(' + ' '.join(effect) + ')' for effect in action['effects'])
        return f"{action['stage']}:{name}"

    def evaluator_source(self):
        if self.yaml:
            return self.model
        bundle = Bundle(*self.bundle_inputs)
        bundle.snap_labels = self.labels
        return bundle

    def apply(self, native, event):
        action, time, seed = event
        deadline = monotonic() + 10
        native.request(f'CONFIG {seed} 10\n', deadline)
        applied = native.request(f'APPLY {action} 1 {time}\n', deadline)
        if applied['native_time'] != time:
            raise ValueError(f'{self.labels[action]} replayed at {applied["native_time"]}, expected {time}')
        return applied


def decision_root(row):
    keys = ('state', 'stn', 'previous_event')
    if any(key not in row for key in keys):
        missing = ', '.join(key for key in keys if key not in row)
        raise ValueError(f'Decision trace의 필수 필드가 없습니다 ({missing}). '
                         './code/01_tp_mcts/tools/build_tp_mcts_cpp.sh로 다시 빌드하세요.')
    return {key: row[key] for key in keys}


def prepare_cases(benchmark, fixture, folder, indices):
    folder.mkdir(parents=True)
    write_json(folder / 'symbols.json', benchmark.symbols)
    trace = folder / 'case_setup.jsonl'
    cases = []
    with NativeOnline(benchmark.model, cpu_cores=1, trace_path=trace, **PROTOCOL_OPTIONS) as native:
        applied_events = 0
        validator = Replay(benchmark.model) if benchmark.yaml else None
        for number, (end, description) in enumerate(fixture['checkpoints'], 1):
            if indices is not None and number not in indices:
                continue
            for event in benchmark.prefix[applied_events:end]:
                applied = benchmark.apply(native, event)
                if validator:
                    snapshot = native.request('SNAPSHOT 0\n', monotonic() + 10)
                    validator.step({'time': applied['native_time'], 'terminal': snapshot['terminal'],
                                    'state': snapshot['state'], 'action': benchmark.model.metadata[event[0]]})
            applied_events = end
            snapshot = native.request('SNAPSHOT 0\n', monotonic() + 10)
            if snapshot['terminal']:
                raise ValueError(f'Case {number} is terminal')
            if benchmark.yaml and any(benchmark.model.actions[a]['automatic'] for a in snapshot['mdp_legal']):
                raise ValueError(f'Case {number} starts before a required automatic event')
            # Enumerate STN-consistent root candidates without sampling a path.
            probe = native.request('DECIDE 40 10 1 0 0 1\n', monotonic() + 10)
            if not probe['actions']:
                raise ValueError(f'Case {number} has no STN-consistent root candidate')
            cases.append(dict(number=number, description=description, prefix_length=end,
                              time=benchmark.prefix[end - 1][1] if end else 0,
                              root_candidates=[row['id'] for row in probe['actions']]))
    roots = [decision_root(row) for row in read_records(trace) if row['event'] == 'decision_begin']
    for case, root in zip(cases, roots, strict=True):
        case['root'] = root
    if len({digest(json.dumps(root)) for root in roots}) != len(cases):
        raise ValueError('Duplicate state/STN checkpoints')
    manifest = {'instance': fixture['instance'], 'input_sha256': digest(benchmark.model.serialize()),
                'source_sha256': fixture['source_sha256'], 'prefix': [
        dict(action=benchmark.labels[action], id=action, time=time, replay_seed=seed)
        for action, time, seed in benchmark.prefix[:applied_events]], 'cases': cases}
    write_json(folder / 'cases.json', manifest)
    return cases


def native_evaluation(row):
    event = row['event']
    if event.endswith('_replay_end') or event in {
        'ptrpg_end', 'optic_relaxed_plan_end', 'sapa_heuristic_end',
        'temporal_landmark_end', 'deadline_heuristic_end',
    }:
        return {key: value for key, value in row.items()
                if key not in {'seq', 'decision', 'iteration', 'evaluation'}}
    return None


def summarize_trace(path, case, choice, mode, discount):
    """Associate actual evaluator outputs and native backups by iteration."""
    paths = defaultdict(list)
    evaluations = {}
    leaves = {}
    root_evaluation = None
    native_candidates = None
    root_seen = False
    for row in read_records(path):
        event, iteration = row['event'], row['iteration']
        if event == 'decision_begin':
            if root_seen or decision_root(row) != case['root']:
                raise ValueError('Replayed state or STN differs from case manifest')
            root_seen = True
        details = native_evaluation(row)
        if details is not None:
            if iteration < 0:
                root_evaluation = details
            else:
                evaluations[row['evaluation']] = details
        elif event == 'leaf_score':
            leaves[iteration] = {'type': 'heuristic', 'depth': row['depth'], 'node': row['node'],
                                 'state_sha256': digest(json.dumps(row['state'])),
                                 'score': row['score'], 'evaluation': evaluations.pop(row['evaluation'], None)}
        elif event in ('leaf_dead_end', 'terminal_branch'):
            leaves[iteration] = {'type': event, 'score': row['reward']}
        elif event == 'backup':
            paths[iteration].append(row)
        elif event == 'decision_end':
            native_candidates = {item['action']: item for item in row['candidates']}

    if not root_seen or native_candidates is None:
        raise ValueError('No compact decision trace. Rebuild with ./code/01_tp_mcts/tools/build_tp_mcts_cpp.sh')
    if list(native_candidates) != case['root_candidates'] or len(paths) != choice['iterations']:
        raise ValueError('Root candidates or backup count differ from the native decision')
    returns = defaultdict(list)
    for iteration, backups in sorted(paths.items()):
        leaf = leaves[iteration]
        value = leaf['score']
        for index, row in enumerate(backups):
            if index != 0 or leaf['type'] != 'terminal_branch':
                value *= discount
            if not isclose(value, row['backed_reward'], rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f'Unexpected discounted return at iteration {iteration}, node {row["node"]}')
        root = backups[-1]
        if root['node'] != 1:
            raise ValueError(f'Iteration {iteration} did not back up to the root')
        returns[root['action']].append({
            'iteration': iteration + 1, 'leaf': leaf,
            'discount_steps': len(backups) - (leaf['type'] == 'terminal_branch'),
            'root_return': root['backed_reward'],
            'root_time_bounds': [root['lower'], root['upper']],
        })

    candidates = []
    for candidate in choice['actions']:
        action_id = candidate['id']
        observed = returns[action_id]
        if len(observed) != candidate['visits']:
            raise ValueError(f'Visit count mismatch for action {action_id}')
        stats = native_candidates[action_id]
        mean_return = fmean(row['root_return'] for row in observed) if observed else None
        numerator, denominator = stats.get('numerator'), stats.get('denominator')
        if mode == 'avg':
            numerator = sum(row['root_return'] for row in observed)
            denominator = len(observed) + 1 if observed else None
        final_score = candidate['value']
        if final_score != stats['stats']['value']:
            raise ValueError(f'Final value mismatch for action {action_id}')
        if final_score is not None and not (
            numerator is not None and denominator and
            isclose(numerator / denominator, final_score, rel_tol=1e-12, abs_tol=1e-12)
        ):
            raise ValueError(f'Score reconstruction failed for action {action_id}')
        scores = [r['leaf']['score'] for r in observed if r['leaf']['type'] == 'heuristic']
        candidates.append(dict(id=action_id, selected=action_id == choice['action'],
                               visits=candidate['visits'], first_sample=observed[0] if observed else None,
                               leaf_evaluations=len(scores), leaf_score_mean=fmean(scores) if scores else None,
                               root_return_mean=mean_return, numerator=numerator, denominator=denominator,
                               final_score=final_score, best_lower=candidate['lower'], best_upper=candidate['upper'],
                               intervals=stats['intervals']))
    return root_evaluation, candidates


def debug_case(benchmark, case, heuristic, folder, args):
    folder.mkdir(parents=True)
    trace = folder / 'trace.jsonl'
    report = {'heuristic': heuristic}
    phase = 'setup'
    try:
        with NativeOnline(benchmark.model, cpu_cores=1, trace_path=trace, **PROTOCOL_OPTIONS) as native:
            if heuristic == 'ptrpg' or heuristic.startswith('legacy:'):
                native.request(f'HEURISTIC {heuristic}\n', monotonic() + 10)
            else:
                install(native, heuristic, benchmark.evaluator_source())
            for event in benchmark.prefix[:case['prefix_length']]:
                benchmark.apply(native, event)
            native.request(f'CONFIG {args.seed} 10\n', monotonic() + 10)
            if not args.skip_root_evaluation:
                phase = 'root_evaluation'
                evaluation = 'EVALUATE_SCORE' if heuristic.startswith('legacy:') else 'EVALUATE'
                report['root_evaluation'] = native.request(evaluation + '\n', monotonic() + args.timeout)
            phase = 'decision'
            choice = native.request(
                f'DECIDE {args.depth} {args.exploration} {MODES[args.selection]} {args.iterations} 0 1\n',
                monotonic() + args.timeout)
        phase = 'trace_validation'
        root_details, candidates = summarize_trace(trace, case, choice, args.selection, args.discount)
        if 'root_evaluation' in report:
            report['root_evaluation']['trace_details'] = root_details
        for row in candidates:
            row['action'] = benchmark.labels[row['id']]
        selected = next((row for row in candidates if row['selected']), None)
        report.update(status='selected' if selected else 'no_action_selected', selected=selected,
                      iterations=choice['iterations'], native_search_seconds=choice['decision_s'],
                      candidates=candidates)
    except UnsupportedModel as error:
        report.update(status='unsupported_input', phase=phase, reason=str(error))
    except DecisionTimeout as error:
        report.update(status='response_timeout', phase=phase, reason=str(error))
    except InputError as error:
        report.update(status='evaluator_input_error', phase=phase, reason=str(error))
    except (RuntimeError, OSError, ValueError) as error:
        report.update(status='debug_error', phase=phase, reason=f'{type(error).__name__}: {error}')
    write_json(folder / 'decision.json', report)
    return report


def pin_worker(cpu_ids):
    os.sched_setaffinity(0, {cpu_ids.get()})


@lru_cache(maxsize=1)
def worker_benchmark(name, discount):
    fixtures = json.loads(FIXTURES.read_text(encoding='utf-8'))
    return Benchmark(name, fixtures[name], discount)


def worker_decision(name, case, heuristic, folder, args):
    return debug_case(worker_benchmark(name, args.discount), case, heuristic, folder, args)


def fmt(value):
    return '—' if value is None else f'{value:.6g}'


def case_report(path, case, reports, args):
    calculation = {
        'rootInterval': '시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수',
        'rootIntervalConditional': '시작 시각별 (반환값 합계 / 해당 시각과 양립하는 방문 수)의 최댓값',
        'avg': '반환값 합계 / (후보의 방문 수 + 1)',
    }[args.selection]
    lines = [f"# {case['number']:02d}. {case['description']}", '',
             f"모델 시각 {case['time']}초 · prefix 이벤트 {case['prefix_length']}개", '',
             f"Decision당 {args.iterations} MCTS iterations · `{args.selection}` · 할인율 {args.discount:g}",
             f"최종 점수는 {calculation}입니다.",
             '현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. '
             '탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. '
             'leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. '
             '확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.', '',
             '| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |',
             '| --- | ---: | ---: | --- | ---: |']
    for report in reports:
        root = report.get('root_evaluation', {})
        selected = report.get('selected') or {}
        details = root.get('trace_details') or {}
        if details.get('event') == 'ptrpg_end':
            raw = fmt(details.get('time')) + ' s' if details.get('time') is not None else '—'
        else:
            raw_value = root.get('raw')
            raw = fmt(details.get('length') if raw_value is None else raw_value)
        lines.append(f"| {report['heuristic']} | {raw} | {fmt(root.get('score'))} | "
                     f"{selected.get('action', report['status'])} | {fmt(selected.get('final_score'))} |")
    for report in reports:
        heuristic = report['heuristic']
        lines += ['', f"## {heuristic}", '',
                  f"[leaf 평가와 backup 로그]({heuristic.replace(':', '_')}/trace.jsonl) · "
                  f"[decision.json]({heuristic.replace(':', '_')}/decision.json)", '']
        if 'reason' in report:
            lines.append(f"`{report['phase']}` · {report['reason']}")
            continue
        lines += ['| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |',
                  '| --- | --- | ---: | ---: | ---: | ---: | ---: |']
        for row in report['candidates']:
            first = row['first_sample']
            discount = (f"{fmt(first['leaf']['score'])} × γ^{first['discount_steps']} → "
                        f"{fmt(first['root_return'])}") if first else '—'
            action = f"**{row['action']}**" if row['selected'] else row['action']
            calculation = f"{fmt(row['numerator'])} / {fmt(row['denominator'])}"
            lines.append(f"| {action} | {discount} | {fmt(row['leaf_score_mean'])} | "
                         f"{fmt(row['root_return_mean'])} | {row['visits']} | {calculation} | {fmt(row['final_score'])} |")
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    fixtures = json.loads(FIXTURES.read_text(encoding='utf-8'))
    by_index = {str(i): name for i, name in enumerate(fixtures, 1)}
    parser = argparse.ArgumentParser(prog='./run/run_debug_60.sh', description=__doc__)
    parser.add_argument('--benchmarks', nargs='+', default=['all'], choices=['all', *by_index, *fixtures])
    parser.add_argument('--cases', nargs='+', type=int, choices=range(1, 11), help='Case indices within each benchmark')
    parser.add_argument('--heuristic', '--heuristics', nargs='+', default=['all'], dest='heuristics')
    parser.add_argument('--iterations', type=int, default=128,
                        help='MCTS iterations per decision (default: %(default)s)')
    parser.add_argument('--depth', type=int, default=40)
    parser.add_argument('--exploration', type=float, default=10)
    parser.add_argument('--discount', type=float, default=.95)
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--selection', choices=MODES, default='rootInterval')
    parser.add_argument('--timeout', type=float, default=120, help='Response timeout per request, in seconds')
<<<<<<< HEAD
    parser.add_argument('--jobs', type=int, default=20, help='Maximum concurrent decisions (default: %(default)s)')
=======
    parser.add_argument('--skip-root-evaluation', action='store_true',
                        help='Run the decision without the separate root-only diagnostic')
>>>>>>> main
    parser.add_argument('--cases-only', action='store_true', help='Replay and write the state/STN cases only')
    parser.add_argument('--results-dir', type=Path, default=ROOT/'results/tp_mcts_decision_debug')
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error('--jobs must be at least 1')
    heuristics = selected_heuristics(parser, 'mdp', args.heuristics)
    names = list(fixtures) if args.benchmarks == ['all'] else [by_index.get(n, n) for n in args.benchmarks]
    if 'all' in names or len(set(names)) != len(names):
        parser.error('Specify all on its own or choose distinct benchmarks')
    if (min(args.iterations, args.depth) < 1 or not 0 <= args.seed < 2**64 or not 0 <= args.discount <= 1 or
        not isfinite(args.exploration) or args.exploration < 0 or not isfinite(args.timeout) or args.timeout <= 0):
        parser.error('Invalid search iterations, depth, seed, discount, exploration or response timeout')
    binary = probe_online_binary(decision_trace=True)
    cpu_ids = sorted(os.sched_getaffinity(0))
    decisions_per_domain = len(set(args.cases or range(1, 11))) * len(heuristics)
    workers = 0 if args.cases_only else min(args.jobs, len(cpu_ids), decisions_per_domain)
    args.results_dir.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix='decision_', dir=args.results_dir))
    write_json(output / 'settings.json', {**vars(args), 'heuristics': heuristics, 'benchmarks': names,
                                         'workers': workers,
                                         'results_dir': str(output), 'native_binary': str(binary),
                                         'native_binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest()})
    print(f'결과: {output}', flush=True)
    if workers:
        print(f'병렬 decision 작업 수: {workers}', flush=True)
    executor = nullcontext()
    if workers > 1:
        context = get_context('spawn')
        worker_cpus = context.SimpleQueue()
        for cpu in cpu_ids[:workers]:
            worker_cpus.put(cpu)
        executor = ProcessPoolExecutor(max_workers=workers, mp_context=context,
                                       initializer=pin_worker, initargs=(worker_cpus,))
    counts = Counter()
    index = ['# TP-MCTS decision debug', '', '| 도메인 | Case | 후보 수 | 결과 |',
             '| --- | --- | ---: | --- |']
    with executor as pool, (output / 'candidates.csv').open('w', newline='', encoding='utf-8') as stream:
        columns = ('benchmark', 'instance', 'case', 'heuristic', 'status', 'phase', 'reason', 'root_score',
                   'action', 'selected', 'visits', 'first_leaf_score', 'first_leaf_state_sha256',
                   'first_root_return', 'discount_steps', 'leaf_evaluations', 'leaf_score_mean',
                   'root_return_mean', 'numerator', 'denominator', 'final_score', 'best_lower', 'best_upper',
                   'decision_file')
        csv_out = csv.DictWriter(stream, fieldnames=columns, extrasaction='ignore')
        csv_out.writeheader()
        for name in names:
            fixture = fixtures[name]
            benchmark = Benchmark(name, fixture, args.discount)
            cases = prepare_cases(benchmark, fixture, output / name, args.cases)
            print(f'[{name}] {len(cases)}개 state/STN 재생 완료', flush=True)
            futures = {}
            if pool is not None:
                for case in cases:
                    number = case['number']
                    for heuristic in heuristics:
                        folder = output / name / f'case{number:02d}' / heuristic.replace(':', '_')
                        futures[number, heuristic] = pool.submit(worker_decision, name, case, heuristic, folder, args)
            for case in cases:
                reports = []
                number = case['number']
                case_folder = output / name / f'case{number:02d}'
                for heuristic in (() if args.cases_only else heuristics):
                    folder = case_folder / heuristic.replace(':', '_')
                    if pool is None:
                        report = debug_case(benchmark, case, heuristic, folder, args)
                    else:
                        report = futures.pop((number, heuristic)).result()
                    reports.append(report)
                    counts[report['status']] += 1
                    for row in report.get('candidates') or [{}]:
                        first = row.get('first_sample') or {}
                        leaf = first.get('leaf', {})
                        csv_out.writerow(dict(row, benchmark=name, instance=fixture['instance'], case=number,
                                              heuristic=heuristic, status=report['status'], phase=report.get('phase'),
                                              reason=report.get('reason'), first_leaf_score=leaf.get('score'),
                                              first_leaf_state_sha256=leaf.get('state_sha256'),
                                              first_root_return=first.get('root_return'),
                                              discount_steps=first.get('discount_steps'),
                                              root_score=report.get('root_evaluation', {}).get('score'),
                                              decision_file=(folder / 'decision.json').relative_to(output)))
                    stream.flush()
                if reports:
                    case_report(case_folder / 'report.md', case, reports, args)
                    result = f'[후보별 점수]({case_folder.relative_to(output)}/report.md)'
                    print(f"  case{number:02d} {case['description']} · " +
                          ', '.join(f'{status} {n}' for status, n in Counter(r['status'] for r in reports).items()), flush=True)
                else:
                    result = f'[state/STN]({name}/cases.json)'
                index.append(f"| {name} | {number:02d} {case['description']} | {len(case['root_candidates'])} | {result} |")
                (output / 'report.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
    print(f"보고서: {output/'report.md'}", flush=True)
    return 2 if any(counts[status] for status in ('debug_error', 'response_timeout', 'evaluator_input_error')) else 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (InputError, RuntimeError, OSError, ValueError) as error:
        raise SystemExit(str(error))
    except KeyboardInterrupt:
        raise SystemExit(130)
