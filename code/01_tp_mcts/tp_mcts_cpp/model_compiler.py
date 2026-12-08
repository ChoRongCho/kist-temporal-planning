"""Local, frozen TP-MCTS model conversion and stable native fact ordering."""
import sys


def load_model_compiler():
    # The preserved model package has a legacy import-time CLI parser.
    previous = sys.argv
    try:
        sys.argv = [previous[0]]
        import tp_mcts_cpp.vendor_model as model
        import tp_mcts_cpp.vendor_model.shortcuts
        from tp_mcts_cpp.vendor_model.engines.convert_problem import Convert_problem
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
        for effect in action.probabilistic_effects:facts.update(effect.fluents)
    ordered = sorted(facts, key=str)
    return ordered, {fact: index for index, fact in enumerate(ordered)}
