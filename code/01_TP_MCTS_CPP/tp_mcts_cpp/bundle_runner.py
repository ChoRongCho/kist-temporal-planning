"""Run three-file benchmarks with upstream goal and STN semantics."""
import hashlib
import json
import math
from pathlib import Path
import time

from .bundle_adapter import Bundle, InputError
from .model_compiler import load_model_compiler


def run(args):
    args.problem = args.problem.resolve()
    args.domain = (args.domain or args.problem.with_name('domain.pddl')).resolve()
    args.config = args.config.resolve()
    root = Path(__file__).resolve().parents[3]
    output = args.output or root / 'code/results/tp_mcts_pddl' / args.problem.parent.name / f'seed_{args.seed}'
    output.mkdir(parents=True, exist_ok=True)
    plan_path = output / 'plan.txt'
    if plan_path.exists():
        plan_path.unlink()
    begin = time.monotonic()
    report = dict(backend='native C++ TP-MCTS C_MCTS', input_format='tp-mcts-extensions-2',
                  execution_semantics='upstream: goal may terminate with active actions; no final retiming',
                  objective='goal reachability within model deadline; no optimality claim', events=[], decisions=[])
    try:
        bundle = Bundle(args.domain, args.problem, args.config, args.max_groundings)
        experiment = bundle.config.get('experiment', {})
        if not isinstance(experiment, dict):
            raise InputError('Bundle experiment must be an object')
        args.deadline = args.deadline if args.deadline is not None else bundle.config['deadline']
        args.search_depth = args.search_depth if args.search_depth is not None else experiment.get('search_depth', 40)
        args.exploration_constant = (args.exploration_constant if args.exploration_constant is not None
                                     else experiment.get('exploration_constant', 10))
        if (type(args.search_depth) is not int or args.search_depth <= 0
                or type(args.exploration_constant) not in (int, float)
                or not math.isfinite(args.exploration_constant) or args.exploration_constant <= 0):
            raise InputError('Invalid bundle experiment search settings')
        report['settings'] = {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()}
        report['source_sha256'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in (args.domain, args.problem, args.config)}
        model = bundle.to_tp_mcts(args.deadline)
        _, convert = load_model_compiler()
        compiled = convert(model).converted_problem
        report.update(domain=bundle.domain, problem=bundle.name, ground_actions=len(model.actions),
                      ground_propositions=len(model.initial_values), compiled_actions=len(compiled.actions),
                      probability_groups=sum(len(a.probabilistic_effects) for a in compiled.actions),
                      instantaneous_actions=sum(type(a).__name__ == 'InstantaneousAction' for a in compiled.actions))
        from .cpp_backend import CppPlanner, binary_info
        _, report['native_build'] = binary_info()
        report['preparation_s'] = time.monotonic() - begin
        report['status'] = 'input_checked'
        if not args.check_input:
            with CppPlanner(compiled, seed=args.seed) as planner:
                solve_begin = time.monotonic()
                for step in range(args.max_steps + 1):
                    state = planner.snapshot()
                    report.update(final_state=state, makespan=state['end_time'])
                    if state['terminal']:
                        report['status'] = 'solved'
                        break
                    if state['end_time'] > compiled.deadline:
                        report['status'] = 'model_deadline'
                        break
                    if step == args.max_steps:
                        report['status'] = 'step_limit'
                        break
                    remaining = args.time_limit - (time.monotonic() - solve_begin)
                    if remaining <= 0:
                        report['status'] = 'time_limit'
                        break
                    decision = planner.decide(depth=args.search_depth, constant=args.exploration_constant,
                        selection=args.selection_type, iterations=args.search_iterations,
                        seconds=min(args.search_time, remaining), details=args.trace_search)
                    report['decisions'].append(decision)
                    if decision['action'] < 0:
                        report['status'] = 'search_failed'
                        break
                    action = planner.actions[decision['action']]
                    applied = planner.apply(decision['action'])
                    report['events'].append(dict(action=action.name, kind=type(action).__name__, **applied))
                report['solver_s'] = time.monotonic() - solve_begin
            report['total_iterations'] = sum(d['iterations'] for d in report['decisions'])
            # This is a native start/end event trace, including partial traces on failure.
            plan_path.write_text(''.join(f"{e['native_time']:.12g}: {e['action']}\n" for e in report['events']))
    except (InputError, ValueError, OSError) as error:
        report.update(status='input_error', reason=str(error))
    except Exception as error:
        import traceback
        report.update(status='backend_error', reason=f'{type(error).__name__}: {error}', traceback=traceback.format_exc())
    report['elapsed_wall_clock_s'] = time.monotonic() - begin
    (output / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    print(f"{report['status']}: {args.problem}")
    if 'reason' in report:
        print(report['reason'])
    print(f"Result: {output / 'result.json'}")
    if report['status'] == 'solved':
        print(f"Native makespan: {report['makespan']}; event trace: {plan_path}")
    return 0 if report['status'] in ('solved', 'input_checked') else (1 if report['status'] in ('input_error', 'backend_error') else 2)
