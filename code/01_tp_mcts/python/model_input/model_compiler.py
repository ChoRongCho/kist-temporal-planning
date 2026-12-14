"""보관된 원본 TP-MCTS 모델 변환기를 호출하고 C++ 입력의 fact 순서를 정한다."""
import sys


def load_model_compiler():
    # 보관된 원본 모델은 import할 때 명령행을 해석하므로 인수를 잠시 격리한다.
    previous = sys.argv
    try:
        sys.argv = [previous[0]]
        import python.vendor_model as model
        import python.vendor_model.shortcuts
        from python.vendor_model.engines.convert_problem import Convert_problem
    finally:
        sys.argv = previous
    return model, Convert_problem


def compile_problem(benchmark, deadline):
    _, convert = load_model_compiler()
    return convert(benchmark.to_tp_mcts(deadline)).converted_problem


def fact_index(problem):
    facts = set(problem.initial_values) | set(problem.goals)
    for action in problem.actions:
        facts.update(action.pos_preconditions | action.neg_preconditions | action.add_effects | action.del_effects)
        for effect in action.probabilistic_effects:
            facts.update(effect.fluents)
    ordered = sorted(facts, key=str)
    return ordered, {fact: index for index, fact in enumerate(ordered)}
