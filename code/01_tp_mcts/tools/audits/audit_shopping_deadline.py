"""Compare the shopping fixture's exact values with the first native decision."""
import argparse
from fractions import Fraction
from functools import cache
import hashlib
import json
from pathlib import Path
from statistics import fmean
import sys
import tempfile
from time import monotonic

PLANNER = Path(__file__).resolve().parents[2]
ROOT = PLANNER.parents[1]
FIXTURE = ROOT / 'benchmark/fixtures/shopping_deadline'
sys.path.insert(0, str(PLANNER))
from python.execution.native_process import NativeOnline
from python.execution.native_binary import online_binary
from python.model_input.yaml_compiler import YamlInput
from python.validation.yaml_validation import Replay


class ShoppingOracle:
    """Exact endpoint DP for this sequential fixture, using source YAML outcomes."""

    def __init__(self, model):
        self.actions = {action['name']: action for action in model.data['grounded']}
        _, self.closing, self.paid = model.data['deadlines'][0]
        self.replay = Replay(model)
        self.initial = frozenset(model.data['public'])

    @cache
    def best(self, facts, time, discount):
        return max(self.value(facts, time, name, discount) for name in self.actions)

    def value(self, facts, time, name, discount=Fraction(1)):
        action = self.actions[name]
        finish = time + action['duration']
        if finish > self.closing or not all(
            self.replay.holds(condition, facts) for condition in action['conditions']['at_start']
        ):
            return Fraction(0)

        running = set(facts)
        self.replay.apply(action['effects']['at_start'], running, {})
        if not all(self.replay.holds(condition, running) for stage in ('over_all', 'at_end')
                   for condition in action['conditions'][stage]):
            return Fraction(0)

        total = Fraction(0)
        for outcome in action['outcomes']:
            after = set(running)
            self.replay.apply(action['effects']['at_end'] + outcome['effects'], after, {})
            # One start and one end snap. The reward is earned at the end snap.
            if self.replay.holds(self.paid, after):
                value = discount
            elif finish < self.closing:
                value = discount**2 * self.best(frozenset(after), finish, discount)
            else:
                value = Fraction(0)
            total += outcome['probability'] * value
        return total


def request(native, command):
    return native.request(command + '\n', monotonic() + 30)


def apply(native, model, replay, action, time=None):
    response = request(native, f'APPLY {action} {int(time is not None)} {time or 0}')
    snapshot = request(native, 'SNAPSHOT 0')
    replay.step({'time': response['native_time'], 'action': model.metadata[action],
                 'state': snapshot['state'], 'terminal': snapshot['terminal']})
    return snapshot


def check_checkout_boundary(model, oracle):
    ids = {(item['action'], item['stage']): index for index, item in enumerate(model.metadata)
           if item['kind'] == 'physical'}
    result = {}
    for late_by in (0, 60):
        replay = Replay(model)
        with NativeOnline(model, 1, 12, 1, server='--server', protocol='TPMCTS_PROCESS1') as native:
            request(native, 'CONFIG 1 10')
            chain = ('pick_up_bag', 'travel_to_shop', 'pay')
            time = int(oracle.closing - sum(oracle.actions[name]['duration'] for name in chain)) + late_by
            for name in chain:
                apply(native, model, replay, ids[name, 'start'], time)
                time += int(oracle.actions[name]['duration'])
                if name == 'pay' and late_by:
                    try:
                        apply(native, model, replay, ids[name, 'end'], time)
                    except RuntimeError as error:
                        if str(error) != 'Selected action makes the STN inconsistent':
                            raise
                        result['late_checkout'] = {'time': time, 'rejected': True, 'reason': str(error)}
                    else:
                        raise ValueError('Native execution accepted late checkout')
                else:
                    snapshot = apply(native, model, replay, ids[name, 'end'], time)
            if late_by == 0:
                if not snapshot['terminal'] or replay.now != oracle.closing:
                    raise ValueError('Native execution did not finish at the checkout deadline')
                result['at_deadline'] = replay.report()
    return result


def read_first_decision(path, candidates, iterations):
    leaf, first_visit = {}, {}
    returns = {candidate['id']: [] for candidate in candidates}
    with path.open() as records:
        for line in records:
            row = json.loads(line)
            event = row['event']
            if event == 'outcome_branch' and row['node'] == 1:
                first_visit.setdefault(row['action'], row['iteration'])
            elif event == 'ptrpg_end':
                iteration = row['iteration']
                if iteration in first_visit.values():
                    leaf[iteration] = {'value': row['value'], 'relaxed_goal_time': row['time']}
            elif event == 'backup' and row['node'] == 1:
                returns[row['action']].append(row['backed_reward'])
            elif event == 'decision_end':
                intervals = {item['action']: item['intervals'] for item in row['candidates']}
    if sum(map(len, returns.values())) != iterations:
        raise ValueError('Root backup count differs from MCTS iterations')
    output = {}
    for candidate in candidates:
        index = candidate['id']
        if len(returns[index]) != candidate['visits']:
            raise ValueError('Root backup count differs from candidate visits')
        output[index] = {
            'first_leaf': leaf[first_visit[index]],
            'mean_return': fmean(returns[index]),
            'intervals': intervals[index],
        }
    return output


def audit_at(model, oracle, output, seed, iterations, time):
    trace_path = output / f'first_decision_t{time}.jsonl'
    wait_start, wait_end = [index for index, item in enumerate(model.metadata)
                            if item.get('action') == 'wait_one_minute']
    replay = Replay(model)
    with NativeOnline(model, seed, 12, 1, server='--server', protocol='TPMCTS_PROCESS1',
                      trace_path=trace_path) as native:
        request(native, f'CONFIG {seed} 10')
        for start in range(0, time, 60):
            apply(native, model, replay, wait_start, start)
            apply(native, model, replay, wait_end, start + 60)
        if frozenset(replay.facts) != oracle.initial:
            raise ValueError('The waiting prefix must preserve the physical facts')
        choice = request(native, f'DECIDE 40 10 1 {iterations} 0 1')
        if choice['action'] < 0:
            raise ValueError(f'No native decision at t={time}')
        apply(native, model, replay, choice['action'])
        dispatched_at = str(replay.now)

    stats = read_first_decision(trace_path, choice['actions'], choice['iterations'])
    rows = []
    for candidate in choice['actions']:
        index = candidate['id']
        name = model.metadata[index]['action']
        score = oracle.value(oracle.initial, Fraction(time), name)
        rows.append({
            'action': name,
            'q_exact_now': str(score),
            'q_exact_discounted_now': str(oracle.value(oracle.initial, Fraction(time), name, model.discount)),
            'visits': candidate['visits'],
            'root_interval_q': candidate['value'],
            'best_start': candidate['lower'],
            'best_upper': candidate['upper'],
            'selected': index == choice['action'],
            **stats[index],
        })
    selected = next(row for row in rows if row['selected'])
    value = oracle.value(oracle.initial, Fraction(dispatched_at), selected['action'])
    optimum = max(Fraction(row['q_exact_now']) for row in rows)
    if optimum != oracle.best(oracle.initial, Fraction(time), Fraction(1)):
        raise ValueError('Native candidates omitted an optimal action')
    return {'time': time, 'dispatch': dispatched_at, 'q_exact_dispatched': str(value),
            'optimality_gap': str(optimum - value), 'trace': trace_path.name, 'rows': rows}


def clock(seconds):
    if seconds is None:
        return '—'
    absolute = 14 * 3600 + 26 * 60 + float(Fraction(str(seconds)))
    hour, remainder = divmod(absolute, 3600)
    minute, second = divmod(remainder, 60)
    stamp = f'{int(hour):02}:{int(minute):02}'
    if second:
        stamp += f':{second:06.3f}'.rstrip('0').rstrip('.')
    return stamp


LABELS = {'pick_up_bag': '장바구니 들기', 'tidy_entryway': '현관 정리', 'wait_one_minute': '1분 기다리기'}


def markdown(report):
    lines = [
        '# 장보기 MDP 첫 decision 비교', '',
        '환경 시각은 14:26에 시작한다. 14:27·14:28·14:29 상태는 1분씩 기다려 만든다.',
        '현관 정리는 1분이 걸리는 선택 작업이다. 장바구니를 들면 25분 이동 후 5분 동안 결제한다.',
        '15:00 정각 결제 완료도 허용한다. 별도 shift는 15:10에 끝난다.', '',
        f"PTRPG · Root-interval · seed {report['seed']} · {report['iterations']} MCTS iterations "
        'per decision · depth 40 · UCT 10 · discount 0.95.', '',
        '정확한 성공 확률은 YAML의 전이와 deadline으로 계산했다. 정확한 할인 반환값은 start와 end를 각각 한 snap으로 계산한다.',
        '첫 leaf는 각 후보의 Start snap 직후 처음 실행한 PTRPG 평가다. 반환 평균은 해당 후보의 root backup을 모두 평균했다.',
        'Root-interval Q는 엔진이 사용한 최종 시각 집계 점수다. 오른쪽 시각과 표시는 엔진의 start 지정을 보여준다.', '',
        '| Decision 시각 | 후보 | 정확한 성공 확률 | 정확한 할인 반환값 | 첫 leaf 점수 / 완화 목표 시각 | 방문 수 | 경로 반환 평균 | Root-interval Q | 시작 시각 |',
        '| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | --- |',
    ]
    for case in report['decisions']:
        for row in case['rows']:
            leaf = row['first_leaf']
            start = clock(case['dispatch'] if row['selected'] else row['best_start'])
            if row['selected']:
                start = f'**{start} 선택**'
            lines.append(f"| {clock(case['time'])} | {LABELS[row['action']]} | {float(Fraction(row['q_exact_now'])):.0%} | "
                         f"{float(Fraction(row['q_exact_discounted_now'])):.4f} | "
                         f"{leaf['value']:.4f} / {clock(leaf['relaxed_goal_time'])} | {row['visits']} | "
                         f"{row['mean_return']:.4f} | {row['root_interval_q']:.4f} | {start} |")

    early_pick = next(row for row in report['decisions'][0]['rows'] if row['action'] == 'pick_up_bag')
    lines += ['', '## 14:26에 평가한 장바구니의 시작 시각별 점수', '',
              '| 시작 시각 | 정확한 성공 확률 | 14:26 탐색의 Root-interval Q |', '| --- | ---: | ---: |']
    for point, probability in report['pick_by_start'].items():
        matches = [interval for interval in early_pick['intervals']
                   if interval['lower']['value'] <= int(point) <= interval['upper']['value']]
        q = f"{matches[0]['sum'] / early_pick['visits']:.4f}" if matches else '—'
        lines.append(f'| {clock(point)} | {float(Fraction(probability)):.0%} | {q} |')
    boundary = report['checkout_boundary']
    lines += ['', f"실행 검증에서 {clock(boundary['at_deadline']['model_time'])} 결제 완료는 통과했고 "
              f"{clock(boundary['late_checkout']['time'])} 결제 완료는 STN이 거부했다."]
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--iterations', type=int, default=512)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.iterations < 3:
        parser.error('At least 3 iterations are needed to visit all root candidates')

    domain, problem = FIXTURE / 'domain.yaml', FIXTURE / 'instance/p1.yaml'
    model = YamlInput(domain, problem)
    oracle = ShoppingOracle(model)
    if args.output is None:
        parent = ROOT / 'results/mdp_audit'
        parent.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='shopping_deadline_', dir=parent))
    else:
        output = args.output.resolve()
        output.mkdir(parents=True)

    starts = range(0, 181, 60)
    reference = {point: str(oracle.value(oracle.initial, Fraction(point), 'pick_up_bag')) for point in starts}
    if list(reference.values()) != ['99/100', '9/10', '9/10', '0']:
        raise ValueError(f'Unexpected exact fixture values: {reference}')
    report = {'seed': args.seed, 'iterations': args.iterations, 'pick_by_start': reference,
              'native_binary_sha256': hashlib.sha256(online_binary().read_bytes()).hexdigest(),
              'checkout_boundary': check_checkout_boundary(model, oracle),
              'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (domain, problem)},
              'decisions': [audit_at(model, oracle, output, args.seed, args.iterations, point) for point in starts]}
    (output / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    (output / 'summary.md').write_text(markdown(report))
    print(output / 'summary.md')


if __name__ == '__main__':
    main()
