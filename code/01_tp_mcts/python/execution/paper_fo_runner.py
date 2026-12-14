"""논문 벤치마크의 사전 컴파일 입력을 C++ TP-MCTS로 실행한다."""
import hashlib
import json
import time
from types import SimpleNamespace

from .native_session import SELECTION_MODES
from .native_process import NativeOnline, DecisionTimeout
from ..leaf_evaluation.evaluator import install as install_paper_leaf
from ..model_input.pddl_adapter import UnsupportedModel
from ..model_input.paper_fo_input import read_native_model, source_paths


def run_one(args, name, instance, folder, output):
    output.mkdir(parents=True)
    paths = source_paths(folder, instance)
    begin = time.monotonic()
    heuristic = getattr(args, 'heuristic', 'ptrpg')
    report = dict(benchmark=name, instance=instance, observability='full',
        backend='reference C_MCTS in tp_mcts', input_format='tp-mcts-extensions-2',
        transition='unchanged original paper bundle', selection=args.selection_type, heuristic=heuristic,
        discount=args.discount, seed=args.seed, decisions=0, events=0, search_simulations=0,
        execution_semantics='original: goal may terminate with active actions; no final retiming')
    try:
        input_data, payload, source_hashes = read_native_model(paths, args.discount)
        report['source_sha256'] = source_hashes
        (output/'input.native').write_text(payload)
        actions = input_data['actions']
        (output/'symbols.json').write_text(json.dumps(dict(
            actions=actions, original_experiment=input_data['original_experiment']), indent=2)+'\n')
        report.update(input_sha256=hashlib.sha256(payload.encode()).hexdigest(),
            ground_actions=input_data['ground_actions'], snap_actions=len(actions),
            task_deadline=input_data['task_deadline'],
            preprocessing_seconds=time.monotonic()-begin)
        model = SimpleNamespace(serialize=lambda: payload)
        with NativeOnline(model, args.seed, args.memory_gib, args.cpus,
                          server='--server', protocol='TPMCTS_PROCESS1',
                          trace_path=output/'native_trace.jsonl' if args.native_trace else None) as native:
            if heuristic != 'ptrpg' and not heuristic.startswith('legacy:'):
                from ..model_input.bundle_adapter import Bundle
                bundle=Bundle(*paths)
                bundle.snap_labels=actions
                install_paper_leaf(native,heuristic,bundle)
            elif heuristic != 'ptrpg':
                native.request(f'HEURISTIC {heuristic}\n', time.monotonic()+5)
            native.request(f'CONFIG {args.seed} 10\n',time.monotonic()+5)
            snapshot = native.request('SNAPSHOT 0\n',time.monotonic()+5)
            report['status'] = 'input_checked'
            if getattr(args,'evaluate_initial',False):
                report['initial_heuristic']=native.request('EVALUATE\n',time.monotonic()+args.decision_limit)
                report['status']='heuristic_evaluated'
            elif not args.check_input:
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
                        mode = SELECTION_MODES[args.selection_type]
                        count = args.iterations if args.iterations > 0 else -1
                        choice = native.request(
                            f'DECIDE {args.depth} {args.exploration} {mode} {count} {min(args.planning_time,remaining)} 1\n',deadline)
                        report['decisions'] += 1
                        report['search_simulations'] += choice['iterations']
                        action = choice['action']
                        if action < 0:
                            report.update(status='search_failed',reason='No consistent visited root action selected by reference C_MCTS',failed_decision=choice)
                            break
                        # 실행 시각은 C++ STN이 결정한 값을 사용한다.
                        applied = native.request(f'APPLY {action} 0 0\n',deadline)
                        snapshot = native.request('SNAPSHOT 0\n',deadline)
                        row = dict(event=step+1,action=actions[action],choice=choice,
                                   applied=applied,state=snapshot['state'],terminal=snapshot['terminal'])
                        trace.write(json.dumps(row)+'\n')
                        trace.flush()
                        report['events'] += 1
                        report['model_time'] = applied['native_time']
                        print(f'[{name}/{instance}] t={applied["native_time"]:.3f} {actions[action]}',flush=True)
                    report['final_state'] = snapshot
                    if snapshot['terminal']:
                        report['status']='solved'
    except UnsupportedModel as error:
        report.update(status='unsupported_input',reason=str(error))
    except DecisionTimeout as error:
        report.update(status='decision_time_limit',reason=str(error))
    except KeyboardInterrupt:
        report.update(status='interrupted',reason='Interrupted by user')
    except Exception as error:
        report.update(status='input_error' if 'input_data' not in locals() else 'execution_error',
                      reason=f'{type(error).__name__}: {error}')
    report['wall_seconds']=time.monotonic()-begin
    (output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'[{name}/{instance}] {report["status"]} ({report["wall_seconds"]:.2f}s)',flush=True)
    if report.get('reason'):
        print('  '+report['reason'],flush=True)
    return report
