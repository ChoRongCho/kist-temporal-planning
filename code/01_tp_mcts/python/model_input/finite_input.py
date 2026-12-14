"""유한한 수치 상태를 갖는 PDDL을 C++ TP-MCTS에 전달할 Boolean 모델로 변환한다.

명시된 용량과 목표에서 각 수치의 범위를 구하고 가능한 값을 열거한다.
원본 모델 컴파일러에는 duration을 공통 정수 단위로 전달한다.
C++ 입력에는 유리수 시각을 보존하고 PTRPG 평가에는 초 단위를 사용한다.
"""
from dataclasses import dataclass
from itertools import product
from fractions import Fraction
import hashlib
from pathlib import Path

from .pddl_adapter import InputError, UnsupportedModel, PDDL_ENDPOINT_SEPARATION
from .online_model import OnlineModel
from .model_compiler import load_model_compiler, fact_index
from .native_format import export_model
from .fo_temporal_compiler import endpoint_converter


def fo_input_fingerprint():
    """C++을 재빌드하지 않아도 입력 인코딩이 달라지면 기존 FO 결과를 다시 계산할 수 있게 한다."""
    digest = hashlib.sha256()
    for name in ('finite_input.py', 'fo_temporal_compiler.py', 'online_model.py',
                 'model_compiler.py', 'native_format.py'):
        digest.update(name.encode())
        digest.update(Path(__file__).with_name(name).read_bytes())
    return digest.hexdigest()


@dataclass
class Variant:
    name: str
    original: int
    duration: int
    conditions: dict
    effects: dict
    calendar: bool = False


class FiniteInput:
    def __init__(self, domain, problem, max_groundings=200000, reference_horizon=None):
        self.pddl_paths = (Path(domain).resolve(), Path(problem).resolve())
        self.physical = m = OnlineModel(domain, problem, max_groundings, reference_horizon, reference=True)
        self.scale = 1000
        self.bounds = {}
        changed = {tuple(e[1]) for a in m.actions for effects in a.effects.values()
                   for e in effects if e[0] in ('increase', 'decrease')}
        def number_reads(x):
            if not isinstance(x,list):
                return set()
            if all(isinstance(y,str) for y in x) and tuple(x) in changed:
                return {tuple(x)}
            return set().union(*(number_reads(y) for y in x))
        read = set()
        for a in m.actions:
            read.update(number_reads(a.duration))
            for terms in a.conditions.values():
                for term in terms:
                    read.update(number_reads(term))
            for terms in a.effects.values():
                for term in terms:
                    if term[0] in ('increase','decrease'):
                        read.update(number_reads(term[2]))
        for goal in m.goals:
            read.update(number_reads(goal))
        # 다른 전제조건, 효과식, duration, 목표 어느 곳에서도 읽지 않는 카운터를 계획 모델에서 제외한다.
        # 원본 PDDL을 재생할 때는 해당 카운터도 기록한다.
        self.bookkeeping = changed - read
        changed = read
        for key in sorted(changed):
            initial = m.initial_numbers[key]
            if key[0] in ('basket-count', 'box-count'):
                upper = m.initial_numbers[(key[0].replace('count', 'capacity'), *key[1:])]
            elif key[0] == 'water-delivered':
                upper = m.initial_numbers[('water-target', *key[1:])]
            elif key == ('ingredient-portions',):
                upper = initial + sum(v for k,v in m.initial_numbers.items() if k[0] == 'grocery-portions')
            else:
                raise InputError(f'No finite bound registered for numeric fluent {key}')
            if initial != int(initial) or upper != int(upper) or not 0 <= initial <= upper:
                raise InputError(f'Expected bounded nonnegative integer quantity: {key}')
            self.bounds[key] = range(int(upper)+1)
        self.initial = set(m.initial_facts)
        self.initial.update(self.number_fact(k, int(m.initial_numbers[k])) for k in self.bounds)
        self.goals = {tuple(g) for g in m.goals if g[0] not in ('not', '=', '<', '<=', '>', '>=')}
        if len(self.goals) != len(m.goals):
            raise InputError('Reference adapter currently requires positive Boolean final goals')
        self.variants = []
        for gid, a in enumerate(m.actions):
            refs = set()
            def collect(x):
                if isinstance(x, list):
                    if x and all(isinstance(v,str) for v in x) and tuple(x) in changed:
                        refs.add(tuple(x))
                    else:
                        for child in x:
                            collect(child)
            for terms in a.conditions.values():
                for term in terms:
                    collect(term)
            for effects in a.effects.values():
                for term in effects:
                    if term[0] in ('increase', 'decrease'):
                        if tuple(term[1]) not in self.bookkeeping:
                            refs.add(tuple(term[1]))
                            collect(term[2])
            keys = sorted(refs)
            idle = ('@idle', str(gid))
            self.initial.add(idle)
            self.goals.add(idle)
            for values in product(*(self.bounds[k] for k in keys)):
                binding = dict(zip(keys, values))
                conditions = {s: [] for s in ('start', 'overall', 'end')}
                effects = {s: [] for s in ('start', 'end')}
                valid = True
                stages = dict(binding)
                for stage in ('start', 'overall', 'end'):
                    for term in a.conditions[stage]:
                        if term[0] in ('=', '<', '<=', '>', '>='):
                            valid &= self.compare(term, stages)
                            read = self.references(term)
                            conditions[stage].extend((self.number_fact(k, stages[k]), True) for k in read)
                        else:
                            conditions[stage].append((tuple(term[1]), False) if term[0]=='not' else (tuple(term), True))
                    if stage in effects:
                        before = dict(stages)
                        updates = {}
                        for term in a.effects[stage]:
                            if term[0] in ('increase', 'decrease'):
                                k = tuple(term[1])
                                delta = self.value(term[2], before) * (1 if term[0]=='increase' else -1)
                                if k in self.bookkeeping:
                                    continue
                                updates[k] = updates.get(k, before[k]) + delta
                            else:
                                effects[stage].append((tuple(term[1]), False) if term[0]=='not' else (tuple(term), True))
                        for key, value in updates.items():
                            if value != int(value):
                                raise InputError(f'Finite quantity adapter requires integral updates: {key}')
                            valid &= value in self.bounds[key]
                            effects[stage].extend([(self.number_fact(key, before[key]), False),
                                                   (self.number_fact(key, int(value)), True)])
                            stages[key] = int(value)
                        # 수치 효과를 Boolean 전이로 만들려면 기존 값이 필요하다.
                        # 원래 조건이 부등식만 검사하거나 값을 검사하지 않는 경우에도 기존 값을 명시한다.
                        conditions[stage].extend((self.number_fact(k, before[k]), True) for k in updates)
                # 유지 조건은 시작 효과 직후에 성립해야 한다.
                # 원본 분리기는 시작에서 그 조건을 만드는 경우를 맡으므로 여기서는 그 조건을 깨는 조합을 제외한다.
                start_values = dict(effects['start'])
                valid &= all(f not in start_values or start_values[f] == value
                             for f, value in conditions['overall'])
                if not valid:
                    continue
                conditions['start'].append((idle, True))
                effects['start'].append((idle, False))
                effects['end'].append((idle, True))
                name = f'g{gid}v{len(self.variants)}'
                duration = Fraction(str(self.value(a.duration, binding))) * self.scale
                if duration.denominator != 1:
                    factor=duration.denominator
                    for previous in self.variants:
                        previous.duration*=factor
                    self.scale*=factor
                    duration*=factor
                self.variants.append(Variant(name, gid, int(duration), conditions, effects))
                if len(self.variants) > max_groundings:
                    raise InputError('Finite numeric expansion budget exceeded')
        calendar = {}
        for t, terms in m.calendar:
            calendar.setdefault(t, []).extend(terms)
        for i, (t, terms) in enumerate(sorted(calendar.items())):
            marker = ('@calendar-started', str(i))
            effects = [(tuple(e[1]), False) if e[0]=='not' else (tuple(e), True) for e in terms]
            duration = Fraction(str(t)) * self.scale
            if duration.denominator != 1:
                factor=duration.denominator
                for previous in self.variants:
                    previous.duration*=factor
                self.scale*=factor
                duration*=factor
            self.variants.append(Variant(f'calendar{i}', -1, int(duration),
                {'start':[(marker,False)],'overall':[],'end':[]},
                {'start':[(marker,True)],'end':effects}, True))
        self.by_name = {v.name:v for v in self.variants}
        self.exact_deadline = None
        if m.horizon is not None:
            deadline = Fraction(str(m.horizon)) * self.scale
            if deadline.denominator != 1:
                factor = deadline.denominator
                self.scale *= factor
                for variant in self.variants:
                    variant.duration *= factor
                deadline *= factor
            self.exact_deadline = int(deadline)

    @staticmethod
    def number_fact(key, value):
        return ('@quantity', *key, str(value))

    def references(self, x):
        if not isinstance(x, list):
            return set()
        if all(isinstance(y,str) for y in x) and tuple(x) in self.bounds:
            return {tuple(x)}
        return set().union(*(self.references(y) for y in x))

    def value(self, x, binding):
        if not isinstance(x, list):
            return float(x)
        if x[0]=='+':
            return self.value(x[1],binding)+self.value(x[2],binding)
        if x[0]=='-':
            return self.value(x[1],binding)-self.value(x[2],binding)
        key = tuple(x)
        return binding[key] if key in binding else self.physical.initial_numbers[key]

    def compare(self, x, binding):
        a,b = self.value(x[1],binding),self.value(x[2],binding)
        return {'=':a==b,'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b}[x[0]]

    def fluent_symbols(self):
        """정적 fluent를 포함해 결정론적 컴파일러가 쓰는 고정된 이름 순서를 반환한다."""
        facts = set(self.initial) | self.goals
        for variant in self.variants:
            for stages in (variant.conditions, variant.effects):
                for terms in stages.values():
                    facts.update(f for f, _ in terms)
        return {f: f'fact{i}' for i, f in enumerate(sorted(facts))}

    def compile(self, package=None):
        if package is None:
            up, converter = load_model_compiler()
        else:
            up, converter = package
        sh = up.shortcuts
        problem = up.model.Problem('finite_'+self.physical.name)
        self.fluents = {f: up.model.Fluent(symbol, sh.BoolType()) for f, symbol in self.fluent_symbols().items()}
        for f,fluent in self.fluents.items():
            problem.add_fluent(fluent, default_initial_value=False)
            if f in self.initial:
                problem.set_initial_value(fluent,True)
        timings={'start':sh.StartPreconditionTiming,'overall':sh.OverallPreconditionTiming,'end':sh.EndPreconditionTiming}
        for v in self.variants:
            a=up.model.DurativeAction(v.name)
            a.set_fixed_duration(v.duration)
            for stage, terms in v.conditions.items():
                for f,value in dict(terms).items():
                    # 이 action이 값을 바꾸지 않는 fact는 유지 조건이 이미 시작·종료 조건을 포함한다.
                    # 원본 모델이 중복 항목을 받지 않으므로 유지 조건만 전달한다.
                    if stage != 'overall' and (f,value) in v.conditions['overall']:
                        continue
                    a.add_precondition(timings[stage](),self.fluents[f],value)
            for stage,terms in v.effects.items():
                add = a.add_start_effect if stage=='start' else a.add_effect
                for f,value in terms:
                    add(self.fluents[f],value)
            problem.add_action(a)
        for f in self.goals:
            problem.add_goal(self.fluents[f])
        if self.exact_deadline is not None:
            problem.set_deadline(sh.Timing(delay=self.exact_deadline,timepoint=sh.Timepoint(sh.TimepointKind.START)))
        # 결정론적 FO PDDL에서는 action 전체의 효과 대신 서로 간섭하는 endpoint와 유지 조건으로 mutex를 계산한다.
        # 논문 벤치마크는 자체 컴파일 경로에서 원본 mutex를 사용한다.
        self.converted=endpoint_converter(converter)(problem).converted_problem
        self.actions=list(self.converted.actions)
        self.fact_order,self.fact_ids=fact_index(self.converted)
        self.decode_ids={self.fact_ids[fluent()]:f for f,fluent in self.fluents.items()}
        return self.converted

    def serialize(self):
        if not hasattr(self,'converted'):
            self.compile()
        return export_model(self.converted, time_scale=self.scale, epsilon=PDDL_ENDPOINT_SEPARATION,
            initial_starts=[f'start_{v.name}' for v in self.variants if v.calendar])

    def sapa_pddl_facts(self):
        # Sapa의 명제 RTPG는 시작에서 조건을 확인하고 지연 효과를 예약한다.
        # 원래 조건과 효과를 확인한 뒤 컴파일러가 추가한 관리용 fact를 식별한다.
        if self.physical.calendar:
            raise UnsupportedModel("Sapa's propositional RTPG does not model exogenous timed initial literals")
        for action in self.physical.actions:
            if action.conditions['end'] or action.conditions['overall']:
                raise UnsupportedModel("Sapa's propositional RTPG requires start-only preconditions")
            if any(term[0] in ('not', '=', '<', '<=', '>', '>=')
                   for term in action.conditions['start']):
                raise UnsupportedModel("Sapa's propositional RTPG requires positive fact preconditions")
            if any(term[0] in ('increase', 'decrease') for terms in action.effects.values() for term in terms):
                raise UnsupportedModel("Numeric action effects require Sapa's resource model")
        return sorted(i for i, fact in self.decode_ids.items() if not fact[0].startswith('@'))

    def decode(self, state):
        fs={self.decode_ids[i] for i in state if i in self.decode_ids}
        numbers=dict(self.physical.initial_numbers)
        for f in fs:
            if f[0]=='@quantity':
                numbers[f[1:-1]]=int(f[-1])
        return sorted(f for f in fs if not f[0].startswith('@')),numbers
