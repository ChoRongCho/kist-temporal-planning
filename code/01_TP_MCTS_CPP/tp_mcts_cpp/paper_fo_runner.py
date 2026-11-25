"""Bounded original FO bundle execution through the unchanged reference compiler."""
import hashlib
import json
import time
from types import SimpleNamespace

from .bundle_adapter import Bundle
from .cpp_backend import export_model
from .model_compiler import load_model_compiler
from .online_runner import NativeOnline, DecisionTimeout


def run_one(args, name, instance, folder, output):
    output.mkdir(parents=True)
    paths = (folder/'domain.pddl', folder/'instance'/f'{instance}.pddl',
             folder/'instance'/f'{instance}.config.json')
    begin = time.monotonic()
    heuristic = getattr(args, 'heuristic', 'ptrpg')
    report = dict(benchmark=name, instance=instance, observability='full',
        backend='reference C_MCTS in 01_TP_MCTS_CPP', input_format='tp-mcts-extensions-2',
        transition='unchanged original paper bundle', selection=args.selection_type, heuristic=heuristic,
        discount=args.discount, seed=args.seed, decisions=0, events=0,
        execution_semantics='original: goal may terminate with active actions; no final retiming')
    try:
        report['source_sha256'] = {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        bundle = Bundle(*paths)
        _, convert = load_model_compiler()
        compiled = convert(bundle.to_tp_mcts()).converted_problem
        payload = export_model(compiled, discount=args.discount)
        (output/'input.native').write_text(payload)
        actions = list(compiled.actions)
        (output/'symbols.json').write_text(json.dumps(dict(
            actions=[a.name for a in actions], original_experiment=bundle.config.get('experiment', {})), indent=2)+'\n')
        report.update(input_sha256=hashlib.sha256(payload.encode()).hexdigest(),
            ground_actions=len(bundle.actions), snap_actions=len(actions),
            task_deadline=bundle.config['deadline'],
            preprocessing_seconds=time.monotonic()-begin)
        model = SimpleNamespace(serialize=lambda: payload)
        with NativeOnline(model, args.seed, args.memory_gib, args.cpus,
                          server='--server', protocol='TPMCTS_PROCESS1',
                          trace_path=output/'native_trace.jsonl' if args.native_trace else None) as native:
            if heuristic != 'ptrpg':
                native.request(f'HEURISTIC {heuristic}\n', time.monotonic()+5)
            native.request(f'CONFIG {args.seed} 10\n',time.monotonic()+5)
            snapshot = native.request('SNAPSHOT 0\n',time.monotonic()+5)
            report['status'] = 'input_checked'
            if not args.check_input:
                episode_deadline = time.monotonic() + args.episode_limit if args.episode_limit is not None else float('inf')
                report['status'] = 'step_limit'
                with (output/'trace.jsonl').open('w') as trace:
                    for step in range(args.steps):
                        if snapshot['terminal']:
                            report['status'] = 'solved'
                            break
                        remaining = episode_deadline-time.monotonic()
                        if remaining <= 0:
                            report.update(status='episode_time_limit',reason='Episode wall-time budget exhausted')
                            break
                        deadline = time.monotonic()+min(args.decision_limit,remaining)
                        mode = dict(avg=0,rootInterval=1,max=2)[args.selection_type]
                        count = args.iterations if args.iterations > 0 else -1
                        choice = native.request(
                            f'DECIDE {args.depth} {args.exploration} {mode} {count} {min(args.planning_time,remaining)} 1\n',deadline)
                        report['decisions'] += 1
                        action = choice['action']
                        if action < 0:
                            report.update(status='search_failed',reason='No consistent visited root action selected by reference C_MCTS',failed_decision=choice)
                            break
                        # Preserve the original STN-selected time, without overriding it with an event clock.
                        applied = native.request(f'APPLY {action} 0 0\n',deadline)
                        snapshot = native.request('SNAPSHOT 0\n',deadline)
                        row = dict(event=step+1,action=actions[action].name,choice=choice,
                                   applied=applied,state=snapshot['state'],terminal=snapshot['terminal'])
                        trace.write(json.dumps(row)+'\n');trace.flush()
                        report['events'] += 1
                        report['model_time'] = applied['native_time']
                        print(f'[{name}/{instance}] t={applied["native_time"]:.3f} {actions[action].name}',flush=True)
                    report['final_state'] = snapshot
                    if snapshot['terminal']: report['status']='solved'
    except DecisionTimeout as error:
        report.update(status='decision_time_limit',reason=str(error))
    except KeyboardInterrupt:
        report.update(status='interrupted',reason='Interrupted by user')
    except Exception as error:
        report.update(status='input_error' if 'compiled' not in locals() else 'execution_error',
                      reason=f'{type(error).__name__}: {error}')
    report['wall_seconds']=time.monotonic()-begin
    (output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'[{name}/{instance}] {report["status"]} ({report["wall_seconds"]:.2f}s)',flush=True)
    if report.get('reason'): print('  '+report['reason'],flush=True)
    return report
