"""Differential audit: original Python generators versus PDDL/config -> C++.

Each worker builds two independent models. The runtime bundle reader never
imports the original generators. Timeouts and matching failures are reported
separately from successful goal-reaching traces.
"""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import signal
import subprocess
import sys
import tempfile
import time

import compare_tp_mcts_upstream as upstream

ROOT = upstream.ROOT


def structure(problem):
    actions = []
    for action in problem.actions:
        start = (action if type(action).__name__ == 'InstantaneousStartAction' else
                 action.start_action if type(action).__name__ == 'InstantaneousEndAction' else None)
        actions.append(dict(name=action.name, kind=type(action).__name__,
            duration=[str(start.duration.lower), str(start.duration.upper)] if start else None,
            **{key: sorted(map(str, getattr(action, key))) for key in
               ('pos_preconditions', 'neg_preconditions', 'add_effects', 'del_effects')},
            probability_fluents=[list(map(str, effect.fluents)) for effect in action.probabilistic_effects]))
    return dict(deadline=str(problem.deadline),
        initial=sorted((str(f), str(v)) for f, v in problem.initial_values.items()),
        goals=sorted(map(str, problem.goals)), actions=actions)


def compare_models(source, target):
    from python.model_input.model_compiler import fact_index
    from python.model_input.probability_compiler import compile_probability
    a, b = structure(source), structure(target)
    if a != b:
        for key in a:
            if a[key] != b[key]:
                raise AssertionError(f'Model mismatch in {key}: {a[key]} != {b[key]}')
    source_facts, source_ids = fact_index(source)
    target_facts, target_ids = fact_index(target)
    assert list(map(str, source_facts)) == list(map(str, target_facts)), 'Native fact ordering differs'
    checks, tables = 0, []
    for sa, ta in zip(source.actions, target.actions):
        for se, te in zip(sa.probabilistic_effects, ta.probabilistic_effects):
            sr, tr = compile_probability(se, source_ids), compile_probability(te, target_ids)
            def numbered(rows, ids):
                return [(set(ids[f] for f in positive), set(ids[f] for f in negative),
                         [(p, sorted(ids[f] for f in add), sorted(ids[f] for f in delete))
                          for p, add, delete in outcomes]) for positive, negative, outcomes in rows]
            sr, tr = numbered(sr, source_ids), numbered(tr, target_ids)
            variables = sorted(set().union(*(positive | negative for positive, negative, _ in sr + tr)))
            assert len(variables) <= 16, 'Probability comparison exceeds finite guard limit'
            others = set(range(len(source_facts))) - set(variables)
            rng = random.Random(2026)
            backgrounds = [set(), others, {f for f in sorted(others) if rng.random() < .5},
                           {f for f in sorted(others) if rng.random() < .5}]
            table = []
            def distribution(rows, facts):
                matches = [outcomes for positive, negative, outcomes in rows
                           if positive <= facts and not negative & facts]
                assert len(matches) == 1, 'Guard partition is not exclusive/exhaustive'
                return matches[0]
            for bits in itertools.product((False, True), repeat=len(variables)):
                selected = {f for f, value in zip(variables, bits) if value}
                for background in backgrounds:
                    x, y = distribution(sr, selected | background), distribution(tr, selected | background)
                    assert upstream.equivalent(x, y), f'Probability mismatch: {sa.name}, {bits}'
                    checks += 1
                table.append([bits, distribution(sr, selected)])
            tables.append([sa.name, variables, table])
    payload = json.dumps([a, tables], sort_keys=True)
    return dict(structural_sha256=hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest(),
                semantic_sha256=hashlib.sha256(payload.encode()).hexdigest(), probability_checks=checks,
                native_fact_count=len(source_facts), compiled_actions=len(source.actions))


def prepare(row, reference):
    from python.model_input.bundle_adapter import Bundle
    from python.model_input.model_compiler import load_model_compiler
    source, original = upstream.generate(row, reference)
    folder = ROOT / 'code/data/paper' / row['id']
    paths = [folder / name for name in ('domain.pddl', 'problem.pddl', 'config.json')]
    bundle = Bundle(*paths)
    model = bundle.to_tp_mcts()
    assert len(model.actions) == row['source_actions'], 'Ground action count differs'
    assert len(model.initial_values) == row['source_propositions'], 'Ground proposition count differs'
    _, convert = load_model_compiler()
    target = convert(model).converted_problem
    comparison = compare_models(source, target)
    comparison.update(input_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
                      ground_actions=len(model.actions), ground_propositions=len(model.initial_values),
                      probability_groups=sum(len(a.probabilistic_effects) for a in target.actions),
                      instantaneous_actions=sum(type(a).__name__ == 'InstantaneousAction' for a in target.actions))
    return source, target, comparison


def worker(args):
    begin = time.monotonic()
    report = dict(instance=args.instance, selection=args.selection, seed=args.seed,
                  iterations=args.iterations, depth=args.depth, oracle=args.oracle, status='checking', trace=[])
    def checkpoint():
        report['matched_transitions'] = len(report['trace'])
        report['elapsed_s'] = time.monotonic() - begin
        target = Path(args.output)
        temporary = target.with_suffix('.tmp')
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
        temporary.replace(target)
    try:
        reference = upstream.load_upstream()
        from tests.support.reference_support import PythonPlanner
        from python.execution.native_session import CppPlanner
        import numpy as np
        row = next(r for r in json.loads(upstream.MANIFEST.read_text())['instances'] if r['id'] == args.instance)
        source, target, report['model'] = prepare(row, reference)
        checkpoint()
        random.seed(args.seed)
        np.random.seed(args.seed % 2**32)
        constant = 30 if row['domain'] == 'machine_shop' else 10
        oracle = PythonPlanner(source, reference) if args.oracle == 'python' else CppPlanner(source, seed=args.seed)
        with oracle as py, CppPlanner(target, seed=args.seed) as cpp:
            report['native_build'] = cpp.build_info
            for step in range(args.max_steps + 1):
                a, b = py.snapshot(), cpp.snapshot()
                assert upstream.equivalent(a, b), f'State/legality/STN mismatch at {step}: {a} != {b}'
                if a['terminal']:
                    report.update(status='matched_goal', makespan=a['end_time'])
                    break
                if step == args.max_steps:
                    report['status'] = 'matched_prefix'
                    break
                a = py.decide(iterations=args.iterations, depth=args.depth, constant=constant,
                              selection=args.selection, details=True)
                b = cpp.decide(iterations=args.iterations, depth=args.depth, constant=constant,
                               selection=args.selection, details=True)
                for key in ('action', 'iterations', 'root_visits', 'actions'):
                    assert upstream.equivalent(a[key], b[key]), f'Search {key} mismatch at {step}: {a} != {b}'
                if a['action'] < 0:
                    report['status'] = 'matched_search_failure'
                    break
                applied_a, applied_b = py.apply(a['action']), cpp.apply(b['action'])
                assert upstream.equivalent(applied_a, applied_b), f'Transition mismatch at {step}'
                report['trace'].append(dict(action=cpp.actions[b['action']].name,
                                           decision=b, transition=applied_b, state=cpp.snapshot()))
                if step == 0 or (step + 1) % 10 == 0:
                    checkpoint()
    except Exception as error:
        import traceback
        report.update(status='error', reason=f'{type(error).__name__}: {error}', traceback=traceback.format_exc())
    report['matched_transitions'] = len(report['trace'])
    report['elapsed_s'] = time.monotonic() - begin
    checkpoint()
    print(args.instance, args.selection, report['status'], report['matched_transitions'], flush=True)
    return 0 if report['status'].startswith('matched_') else 1


def write_report(out, settings, runs):
    counts = {status: sum(r['status'] == status for r in runs) for status in
              ('matched_goal', 'matched_search_failure', 'matched_prefix', 'timeout', 'error')}
    summary = dict(settings=settings, counts=counts, runs=runs,
        matched_transitions=sum(r.get('matched_transitions', 0) for r in runs),
        upstream_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239')
    (out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    labels = dict(matched_goal='목표 도달 일치', matched_search_failure='같은 탐색 실패',
                  matched_prefix='접두부 일치', timeout='외부 시간 한도', error='불일치/오류')
    oracle = 'Python C_MCTS' if settings['oracle'] == 'python' else 'C++'
    lines = ['# 원본 생성기 → PDDL/config → C++ 차등 검증', '',
        f'원본 생성기로 만든 모델은 {oracle}에, 세 입력 파일을 별도로 읽은 모델은 C++에 전달했다.', '',
        f"결정당 {settings['iterations']}회, 깊이 {settings['depth']}, seed {settings['seed']}. "
        f"각 실행 최대 {settings['max_steps']}개 전이, 외부 시간 한도 {settings['wall_limit']}초.", '',
        '초기값·목표·행동 순서·지속시간·컴파일된 조건/효과·확률 효과 선언을 비교했다. '
        '확률 결과는 조건 변수의 전체 참/거짓 조합과 배경 상태 네 종류에서 순서까지 대조했다. '
        '실행에서는 상태·합법 행동·방문 수·가치·시간 구간·확률 분기·선택 행동·실행 시각을 대조했다.', '',
        '원본처럼 목표가 참이면 진행 중 행동이 있어도 종료하며 사후 retiming하지 않는다. '
        '일치에는 양쪽이 같은 탐색 실패에 도달한 경우도 포함된다. '
        '단일 seed·고정 반복 비교이며 논문의 성공률이나 최적 계획을 재현했다는 뜻은 아니다.', '',
        '| 입력 | 선택 방식 | 결과 | 일치 전이 |', '|---|---|---|---:|']
    for r in runs:
        filename = f"{r['instance']}_{r['selection']}.json"
        lines.append(f"| {r['instance']} | {r['selection']} | [{labels[r['status']]}]({filename}) | {r.get('matched_transitions', 0)} |")
    lines.extend(['', f"합계: {counts}; 일치한 전이 {summary['matched_transitions']}개."])
    (out / 'REPORT.md').write_text('\n'.join(lines) + '\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--worker', action='store_true')
    p.add_argument('--oracle', choices=['python', 'native'], default='python',
                   help='python: original C_MCTS; native: same C++ core with independently generated source model')
    p.add_argument('--instance')
    p.add_argument('--instances', nargs='+', default=['all'])
    p.add_argument('--selection', choices=['rootInterval', 'avg', 'max'], default='rootInterval')
    p.add_argument('--modes', nargs='+', choices=['rootInterval', 'avg', 'max'], default=['rootInterval', 'avg', 'max'])
    p.add_argument('--iterations', type=int, default=8)
    p.add_argument('--depth', type=int, default=20)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--max-steps', type=int, default=200)
    p.add_argument('--wall-limit', type=float, default=60)
    p.add_argument('--output')
    args = p.parse_args()
    if min(args.iterations, args.depth, args.max_steps, args.wall_limit) <= 0 or args.seed < 0:
        p.error('Limits must be positive; seed must be nonnegative')
    if args.worker:
        return worker(args)
    rows = json.loads(upstream.MANIFEST.read_text())['instances']
    if args.instances != ['all']:
        unknown = set(args.instances) - {r['id'] for r in rows}
        if unknown:
            p.error(f'Unknown instances: {sorted(unknown)}')
        rows = [r for r in rows if r['id'] in args.instances]
    results = ROOT / 'results/tp_mcts_pddl'
    results.mkdir(parents=True, exist_ok=True)
    out = Path(args.output).resolve() if args.output else Path(tempfile.mkdtemp(prefix='audit_', dir=results))
    out.mkdir(parents=True, exist_ok=True)
    print('Results:', out, flush=True)
    runs = []
    for row in rows:
        for mode in args.modes:
            destination = out / f"{row['id']}_{mode}.json"
            command = [sys.executable, '-B', __file__, '--worker', '--instance', row['id'],
                       '--selection', mode, '--oracle', args.oracle, '--iterations', str(args.iterations), '--depth', str(args.depth),
                       '--seed', str(args.seed), '--max-steps', str(args.max_steps), '--output', str(destination)]
            with destination.with_suffix('.log').open('w') as log:
                process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                try:
                    process.wait(timeout=args.wall_limit)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
            if destination.exists():
                report = json.loads(destination.read_text())
                if process.returncode == -signal.SIGKILL:
                    report.update(status='timeout', verified_prefix_transitions=report.get('matched_transitions', 0))
                    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
                elif report['status'] == 'checking':
                    report.update(status='error', reason=f'Worker exited before completion: {process.returncode}')
            else:
                report = dict(instance=row['id'], selection=mode,
                              status='timeout' if process.returncode == -signal.SIGKILL else 'error')
                destination.write_text(json.dumps(report, indent=2) + '\n')
            # Detailed per-decision matrices stay in the individual JSON files.
            runs.append({key: value for key, value in report.items() if key != 'trace'})
            print(row['id'], mode, report['status'], report.get('matched_transitions', 0), flush=True)
            write_report(out, vars(args), runs)
    return int(any(r['status'] in ('error', 'timeout') for r in runs))


if __name__ == '__main__':
    raise SystemExit(main())
