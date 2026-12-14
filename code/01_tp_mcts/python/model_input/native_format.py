"""컴파일된 TP-MCTS 모델을 C++ 실행기가 읽는 입력 형식으로 직렬화한다."""
from fractions import Fraction

from .model_compiler import fact_index
from .probability_compiler import compile_probability


def export_model(problem, discount=.95, time_scale=1, epsilon=0, initial_starts=()):
    """원본 컴파일러가 만든 action을 mutex 전제조건과 함께 직렬화한다."""
    facts, index = fact_index(problem)
    actions = list(problem.actions)
    ids = {a.name: i for i, a in enumerate(actions)}
    bounded = problem.deadline is not None
    version = 'TPMCTS4' if bounded else 'TPMCTS5'
    deadline = float(problem.deadline/time_scale) if bounded else float('inf')
    header = f'{version} {len(facts)} {len(actions)} {deadline:.17g} {discount}'
    def rational(value):
        value=Fraction(value)
        return f'{value.numerator}/{value.denominator}'
    header += f' {float(epsilon):.17g} {len(initial_starts)} ' + ' '.join(str(ids[name]) for name in initial_starts)
    header += f' {rational(problem.deadline if bounded else 0)} {rational(time_scale)} {rational(Fraction(epsilon)*Fraction(time_scale))}'
    if not bounded:
        header += ' 0'
    lines = [header]

    def emit(values):
        numbers = sorted(index[fact] for fact in values)
        lines.append(" ".join(map(str, [len(numbers), *numbers])))

    initial = problem.initial_values
    emit(initial)
    emit(fact for fact, value in initial.items() if value.bool_constant_value())
    emit(problem.goals)
    for action in actions:
        if type(action).__name__ == 'InstantaneousStartAction':
            kind, pair, start = 1, ids[action.end_action.name], action
        elif type(action).__name__ == 'InstantaneousEndAction':
            kind, pair, start = 2, ids[action.start_action.name], action.start_action
        elif type(action).__name__ in ('InstantaneousAction','NoOpAction'):
            kind,pair,start=(3 if type(action).__name__=='NoOpAction' else 0),-1,None
        else:
            raise ValueError(f"Unsupported native action type: {type(action).__name__}")
        execution = next(f for f in start.add_effects if f.fluent().name == "inExecution") if start else None
        duration = start.duration.lower.int_constant_value() if start else 0
        upper=start.duration.upper.int_constant_value() if start else 0
        lines.append(f"{kind} {pair} {float(duration/time_scale):.17g} {index[execution] if execution is not None else -1} {rational(float(duration))} {rational(float(upper))}")
        if not bounded:
            lines[-1] += ' 0 0'
        for terms in (action.pos_preconditions, action.neg_preconditions, action.add_effects, action.del_effects):
            emit(terms)
        emit(f for f in action.add_effects if f.fluent().name != "inExecution")
        lines.append(str(len(action.probabilistic_effects)))
        for effect in action.probabilistic_effects:
            emit(effect.fluents)
            rows=compile_probability(effect,index)
            lines.append(str(len(rows)))
            for positive,negative,outcomes in rows:
                emit(positive)
                emit(negative)
                lines.append(str(len(outcomes)))
                for probability,add,delete in outcomes:
                    lines.append(f'{probability:.17g}')
                    emit(add)
                    emit(delete)
    return "\n".join(lines) + "\n"
