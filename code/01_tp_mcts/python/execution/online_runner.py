"""별도 수치 온라인 모드에서 환경 시계에 맞춰 action을 실행한다."""
import hashlib
import json
import time

from ..model_input.online_model import OnlineModel
from ..model_input.pddl_adapter import InputError
from ..paths import ROOT
from .native_process import DecisionTimeout, EpisodeTimeout, NativeOnline


def run(args):
    root = ROOT
    problem = args.problem.resolve()
    nearby = problem.with_name('domain.pddl')
    domain = (args.domain or (nearby if nearby.exists() else problem.parent.parent / 'domain.pddl')).resolve()
    output = args.output or root / 'results/tp_mcts_cpp_online' / problem.parent.parent.name / problem.stem / f'seed_{args.seed}'
    output.mkdir(parents=True, exist_ok=True)
    plan_path, trace_path = output / 'plan.txt', output / 'decisions.jsonl'
    plan_path.write_text('')
    trace_path.write_text('')
    report = {'backend': 'C++ event-driven MCTS online extension', 'online': True,
        'observability': 'full', 'unexpected_events': False, 'durations': 'fixed seconds',
        'retiming': False, 'selection': 'UCT with discounted progress rewards',
        'algorithm_note': 'Separate temporal/numeric online extension; not a claim of unchanged reference TP-MCTS algorithm or performance.',
        'clock_policy': 'Event simulation; measured decision latency advances the physical execution clock. Starts and ends are irrevocably committed.',
        'decision_limit_seconds': args.decision_limit, 'decisions': [], 'started_actions': []}
    begin = time.monotonic()
    try:
        model = OnlineModel(domain, problem, args.max_groundings)
        payload = model.serialize()
        report.update(domain=model.domain, problem=model.name, horizon=model.horizon,
            source_sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (domain, problem)},
            ground_actions=len(model.actions), grounding_candidates=model.grounding_candidates,
            symbols={'facts': model.facts, 'numbers': model.numbers})
        report['rollout_heuristic'] = ('public tomato task-stage cost with deterministic rollout'
            if any('\n'+tag+' ' in payload for tag in ('TOMATO1', 'TOMATO2')) else
            'public butler milestone agenda with relaxed-distance deterministic rollout'
            if '\nBUTLER1 ' in payload else 'relaxed Boolean-distance deterministic rollout')
        report['settings'] = {'search_time_seconds': args.search_time,
            'max_iterations_per_decision': args.search_iterations, 'search_depth': args.search_depth,
            'episode_wall_limit_seconds': args.time_limit, 'seed': args.seed}
        if args.check_input:
            report['status'] = 'input_checked'
        else:
            with NativeOnline(model, args.seed, args.memory_gb, args.cpu_cores) as native:
                report['native_build'] = {'binary': str(native.binary),
                    'binary_sha256': hashlib.sha256(native.binary.read_bytes()).hexdigest(), 'protocol': 'TPMCTS_ONLINE1'}
                report['limits'] = {'cpu_ids': native.cpu_ids, 'memory_gib': args.memory_gb}
                report['preprocessing_seconds'] = time.monotonic() - begin
                execution_begin = time.monotonic()
                report['status'] = 'step_limit'
                for step in range(args.max_steps + 1):
                    decision_begin = time.monotonic()
                    deadline = min(decision_begin + args.decision_limit, execution_begin + args.time_limit)
                    before = native.request('SNAPSHOT\n', deadline)
                    if before['terminal']:
                        report.update(status='solved', final_state=before, makespan=before['time'])
                        break
                    if step == args.max_steps:
                        break
                    remaining = deadline - time.monotonic() - .02
                    if remaining <= 0:
                        if deadline == execution_begin + args.time_limit:
                            raise EpisodeTimeout('Episode wall-time budget exhausted')
                        raise DecisionTimeout('No decision budget remains')
                    seconds = min(args.search_time, remaining)
                    choice = native.request(f'DECIDE {args.search_depth} {args.search_iterations or -1} {seconds} {args.exploration_constant}\n', deadline)
                    if choice['action'] == -2:
                        report.update(status='search_failed', final_state=before)
                        break
                    # 상태 조회, 프로세스 통신, 탐색, Python 처리에 걸린 시간을 모두 포함한다.
                    elapsed = time.monotonic() - decision_begin
                    charged_ticks = round(elapsed * 1_000_000)
                    result = native.request(f'APPLY {choice["action"]} {charged_ticks} {choice["wait_until_ticks"]}\n', deadline)
                    full_seconds = time.monotonic() - decision_begin
                    if full_seconds > args.decision_limit:
                        raise DecisionTimeout('Full online decision call exceeded its deadline')
                    started = []
                    with plan_path.open('a') as plan:
                        for item in result['started']:
                            a = model.actions[item['id']]
                            item = dict(item, action=a.schema, arguments=list(a.arguments), robot=a.robot)
                            started.append(item)
                            plan.write(f'{item["start"]:.6f}: ({a.schema} {" ".join(a.arguments)}) [{item["end"]-item["start"]:.6f}]\n')
                    decision = {'step': step, 'before': before, 'choice': choice,
                        'decision_wall_seconds': full_seconds, 'charged_compute_seconds': charged_ticks/1_000_000,
                        'post_dispatch_response_seconds': max(0, full_seconds-charged_ticks/1_000_000),
                        'after': result['state'], 'started': started}
                    report['decisions'].append(decision)
                    report['started_actions'].extend(started)
                    with trace_path.open('a') as trace:
                        trace.write(json.dumps(decision) + '\n')
                    action = 'wait' if choice['action'] < 0 else model.actions[choice['action']].schema
                    print(f'{step:03d} t={before["time"]:.3f} -> {result["state"]["time"]:.3f} {action} decision={full_seconds:.4f}s', flush=True)
                if report['status'] == 'solved':
                    from ..validation.online_validation import validate
                    report['validation'] = validate(model, report['started_actions'])
                    if not report['validation']['valid']:
                        report['status'] = 'invalid_execution'
    except EpisodeTimeout as error:
        report.update(status='episode_time_limit', reason=str(error))
    except DecisionTimeout as error:
        episode_expired = ('execution_begin' in locals()
            and time.monotonic() >= execution_begin + args.time_limit
            and time.monotonic() < decision_begin + args.decision_limit)
        report.update(status='episode_time_limit' if episode_expired else 'decision_timeout', reason=str(error))
    except (InputError, OSError, ValueError) as error:
        report.update(status='input_error', reason=str(error))
    except Exception as error:
        report.update(status='execution_error', reason=f'{type(error).__name__}: {error}')
    report['elapsed_wall_clock_s'] = time.monotonic() - begin
    report['max_decision_seconds'] = max((d['decision_wall_seconds'] for d in report['decisions']), default=0)
    (output / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    print(f'{report["status"]}: {problem}\nResult: {output / "result.json"}', flush=True)
    if 'reason' in report:
        print(report['reason'], flush=True)
    return 0 if report['status'] in ('solved', 'input_checked') else 2
