"""현재 leaf의 상태와 샘플링한 미래를 C++ 휴리스틱 입력으로 변환한다."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
import time

from .leaf_pddl import physical_graph_leaf
from .leaf_task import GroundTask, literals
from .landmark_prefix import fixed_landmark_prefix
from ..model_input.pddl_adapter import PDDL_ENDPOINT_SEPARATION, UnsupportedModel
from .sapa_leaf import sapa_input
from .yaml_leaf_pddl import YamlLeafPddl


# --list, 옵션 검사와 구형 scalar 프로토콜의 구성 요소 목록이다.
# 현행 실행기는 PAPER_LEAF 요청에 자신이 사용한 구성 요소 목록을 반환한다.
COMPONENTS = {
    'variant:sapa_goal_time_sum': ('variant:sapa_goal_time_sum',),
    'variant:optic_length_control': ('optic',),
    'variant:optic_length_x_sapa_slack': ('optic','sapa_min_slack'),
    'variant:optic_length_x_lpg_threats': ('optic','lpg_time_threats'),
    'variant:optic_length_x_til_relaxed': ('optic','til_relaxed'),
}
SAPA = {'sapa_maxspan', 'sapa_sumduration', 'sapa_min_slack', 'variant:sapa_goal_time_sum'}


def literal_ids(facts, order):
    out = []
    for literal in facts:
        i = literal if literal >= 0 else ~literal
        out.append(2 * order.get(i, i) + (literal < 0))
    return sorted(out)


@dataclass
class GraphEvent:
    mate: int
    stage: int
    lo: Fraction
    hi: Fraction
    fixed: Fraction
    earliest: Fraction
    pre: frozenset
    effects: frozenset
    invariant: frozenset


def graph_input(task, ops, calendar, now, request, history=None, observed_ends=None, order=None,
                precedence_gap=None):
    # landmark 계산은 이미 발생한 event를 지원 근거로 사용할 수 있다.
    # LPG는 현재 leaf의 시각을 기준으로 남은 계획의 action 삽입을 평가한다.
    origin = now if history is None else 0
    leaf_time = now - origin
    order = order or {}
    current = task.signed_state(request['state'])
    initial = current
    fact_count = task.n
    goals = set(task.goals)
    checkpoints = []
    pending = defaultdict(list)
    for i, t in request['pending']:
        pending[i].append(Fraction(t) - origin)
    events = []
    always_true = {~literal for literal in task.impossible}
    def add(mate, stage, lo, hi, fixed, event, inv=(), earliest=0):
        first = len(events)
        if stage == 1 and mate < 0:
            mate = first + 1
        events.append(GraphEvent(mate, stage, lo, hi, fixed, earliest,
                                 event.pre - always_true, event.effects, set(inv) - always_true))
        return first

    unpaired = pending
    if history is not None:
        initial, fact_count, unpaired = fixed_landmark_prefix(task, history, pending, ops, add, observed_ends, order)
    fixed_ends = defaultdict(set)
    for op in ops:
        if op.end_id < 0:
            add(-1, 0, 0, 0, -1, op.start, earliest=leaf_time)
        else:
            first = add(-1, 1, op.lo, op.hi, -1, op.start, op.invariant, leaf_time)
            add(first, 2, op.lo, op.hi, -1, op.end, op.invariant, leaf_time)
            if op.end_id in unpaired:
                fixed_ends[op.end_id].add((op.end, op.invariant))
    for i, op in (observed_ends or {}).items():
        fixed_ends[i] = {(op.end, op.invariant)}
    for i, at_times in unpaired.items():
        for end, inv in sorted(fixed_ends[i], key=lambda pair: (
                sorted(pair[0].pre), sorted(pair[0].effects), sorted(pair[1]))):
            for at in at_times:
                add(-1, 2, 0, 0, at, end, inv)
    timeline = defaultdict(list)
    mutable = {f if f>=0 else ~f for op in ops for e in (op.start,op.end) for f in e.effects}
    for t,end_id,event in calendar:
        for f in event.effects:
            base=f if f>=0 else ~f
            if base not in mutable:
                timeline[base].append((t-origin,f>=0,end_id in pending))
        if end_id in pending:
            added=set(event.pre)
            for f in added:
                checkpoints.append((f, t-origin))
            goals.update(added)
            add(-1,0,0,0,t-origin,event)
    windows={}
    for f, changes in timeline.items():
        for literal in (f,~f):
            intervals=[]
            start=leaf_time if literal in current else None
            for at,sign,future in sorted(changes):
                if not future:
                    continue
                positive=(literal==f)==sign
                if positive and start is None:
                    start=at
                if not positive and start is not None:
                    intervals.append((start,at))
                    start=None
            if start is not None:
                intervals.append((start,-1))
            windows[literal]=intervals
    # 결정론적 휴리스틱 그래프는 인과 순서를 양의 시간 간격으로 표현한다.
    # 실행 STN의 동시각 endpoint 허용 규칙과는 별도의 계산이다.
    if precedence_gap is None:
        precedence_gap = max(task.gap, PDDL_ENDPOINT_SEPARATION)
    fields=[str(2*fact_count),str(float(precedence_gap)),str(float(leaf_time))]
    def values(lits):
        encoded=literal_ids(lits, order)
        fields.extend(map(str,[len(encoded),*encoded]))
    values(initial)
    values(goals)
    values(task.goals)
    finish = max([leaf_time] + [at for i in task.required_ends for at in pending.get(i, ())])
    fields.extend((str(float(task.deadline-origin) if task.deadline is not None else -1), str(float(finish)),
                   str(len(checkpoints))))
    for f, at in sorted(checkpoints):
        fields.extend([str(literal_ids([f], order)[0]),str(float(at))])
    fields.append(str(len(events)))
    for event in events:
        fields.extend(map(str,(event.mate,event.stage,float(event.lo),float(event.hi),
                               float(event.fixed),float(event.earliest))))
        for terms in (event.pre, event.effects, event.invariant):
            values(terms)
    fields.append(str(len(windows)))
    for f,intervals in windows.items():
        fields.extend([str(literal_ids([f], order)[0]),str(len(intervals))])
        for lo,hi in intervals:
            fields.extend([str(float(lo)),str(float(hi))])
    return ' '.join(fields)


class PaperLeaf:
    def __init__(self, native, name, model, source=None, components=None):
        self.native = native
        self.task = GroundTask(model, source)
        self.component_reply = components is not None
        self.parts = tuple(part['name'] for part in components) if self.component_reply else COMPONENTS.get(name, (name,))
        self.yaml_pddl = YamlLeafPddl(source) if hasattr(source, 'metadata') else None
        self.last = {}
        if 'sapa_min_slack' in self.parts and self.task.deadline is None:
            # 목표에 대한 deadline은 목표가 성립해야 하는 시각이다. TIL로 fact가 바뀌는 것과 구분한다.
            def requires_goal(i):
                end = self.task.actions[i][1]
                a = self.task.actions[end]
                guards = self.task.stage_pre.get(end, literals(a[6], a[7]))
                return guards - self.task.ignore - {a[2]}
            if not any(requires_goal(i) for i in self.task.timed):
                raise UnsupportedModel('Sapa Minimum Slack requires a finite goal deadline')

    def evaluate_components(self, request, deadline):
        task = self.task
        # 미래 시나리오와 실행 기록을 별도로 읽고, 해당 leaf에서 성립하는 fact를 계산한다.
        scenario = task.sample(request['scenario_seed'])
        ops = task.operators(scenario)
        calendar = task.calendar(scenario)
        history = task.prefix(request)
        now = Fraction(request['now'])
        future, past, leaf, observed = physical_graph_leaf(task, ops, history, request)
        components = {}
        for part in self.parts:
            ordered = self.yaml_pddl and part in ('temporal_landmark', 'lpg_time_threats', 'sapa_sumduration')
            order = self.yaml_pddl.graph_order(scenario) if ordered else None
            actions = future
            if order:
                def action_order(op):
                    j = self.yaml_pddl.source.metadata[op.start_id]['source']
                    label = self.yaml_pddl.data['grounded'][j]['name']
                    return order[1].get(label, len(order[1]))
                actions = sorted(future, key=action_order)
            if part in SAPA:
                graph, has_deadline = sapa_input(task, actions, calendar, now, leaf, observed)
                if part == 'sapa_min_slack' and not has_deadline:
                    raise UnsupportedModel('Sapa Minimum Slack requires a remaining goal deadline')
            else:
                graph = graph_input(task, actions, calendar, now, leaf,
                                    past if part == 'temporal_landmark' else None,
                                    observed, order[0] if order else None,
                                    precedence_gap=task.gap if part == 'temporal_merge_and_shrink' else None)
            # 입력은 Python에서 구성하고 raw cost 계산은 C++에 요청한다.
            result = self.native.request(f'LEAF_COST {part} {graph}\n', deadline)['leaf_cost']
            components[part] = None if result == 'dead_end' else float(result)
        self.last = {'components': components, 'scenario_seed': request['scenario_seed'],
                     'heuristic_backend': 'cpp_leaf'}
        return components


def install(native, name, source=None, original=None, include_elapsed=False):
    data = native.request('LEAF_MODEL\n', time.monotonic() + 10)
    # elapsed는 남은 시간 h에 root부터 leaf까지 흐른 model time을 더한다.
    option = ' elapsed' if include_elapsed else ''
    selected = native.request(f'PAPER_LEAF {name}{option}\n', time.monotonic() + 5)
    native.paper_leaf = PaperLeaf(native, name, data, source, selected.get('components'))
    return selected
