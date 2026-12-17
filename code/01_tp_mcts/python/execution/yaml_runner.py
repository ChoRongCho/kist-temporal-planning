"""temporal YAML 벤치마크를 C++ TP-MCTS로 실행하고 결과를 저장한다."""
import argparse
from copy import copy
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import signal
import sys
import tempfile
import time
from .native_session import SELECTION_MODES
from .experiment_selection import (
    LEGACY_HEURISTICS as LEGACY_HEURISTICS, MDP_HEURISTICS as HEURISTICS,
    add_selection_arguments, selected_heuristics, selected_seeds,
)
from ..model_input.yaml_compiler import YamlInput
from ..validation.yaml_validation import Replay
from .native_process import NativeOnline, DecisionTimeout
from ..leaf_evaluation.evaluator import install as install_paper_leaf
from .native_binary import probe_online_binary
from ..model_input.pddl_adapter import InputError, UnsupportedModel

from ..paths import ROOT
BENCHMARKS = ('tomato_fo', 'butler_fo', 'barman_fo', 'cafe_fo', 'machine_shop_fo', 'prob_match_cellar_fo')
PAPER_BENCHMARKS = BENCHMARKS[4:]
BENCHMARK_FOLDERS = dict(zip(BENCHMARKS,
    ('02_mdp/01_tomato', '02_mdp/02_butler', '02_mdp/03_barman', '02_mdp/04_cafe', '02_mdp/05_machine_shop', '02_mdp/06_prob_match_cellar')))


def benchmark_name(value):
    aliases = {folder: name for name, folder in BENCHMARK_FOLDERS.items()}
    aliases.update({str(i): name for i, name in enumerate(BENCHMARKS, 1)})
    aliases.update({f'{i:02d}_{name}': name for i,name in enumerate(BENCHMARKS,1)})
    aliases.update({folder.replace('02_mdp/','mdp/'):name for name,folder in BENCHMARK_FOLDERS.items()})
    return aliases.get(value, value)


def run_one(args, name, instance, output):
    folder = ROOT/'benchmark'/BENCHMARK_FOLDERS[name]
    if name in PAPER_BENCHMARKS:
        from .paper_fo_runner import run_one as run_paper
        return run_paper(args, name, instance, folder, output)
    domain, problem = folder/'domain.yaml', folder/'instance'/f'{instance}.yaml'
    output.mkdir(parents=True)
    begin = time.monotonic()
    heuristic = getattr(args, 'heuristic', 'ptrpg')
    report = dict(benchmark=name, instance=instance, observability='full',
                  transition='categorical distributions declared in the MDP domain YAML',
                  backend='reference C_MCTS in tp_mcts', selection=args.selection_type, heuristic=heuristic,
                  code_sharing_between_planners=False, seed=args.seed, decisions=0, events=0,
                  cpu_ids=sorted(os.sched_getaffinity(0))[:args.cpus],
                  search_simulations=0,
                  source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (domain, problem)})
    phase = 'initialization'
    try:
        model = YamlInput(domain, problem, discount=args.discount)
        (output/'symbols.json').write_text(json.dumps(model.symbols(), indent=2)+'\n')
        payload = model.serialize()
        (output/'input.native').write_text(payload)
        report.update(input_sha256=hashlib.sha256(payload.encode()).hexdigest(),
                      ground_actions=len(model.data['grounded']), snap_actions=len(model.actions),
                      bounded_task_horizon=model.bounded,
                      ptrpg_evaluation_horizon=float(model.horizon) if model.bounded else None,
                      discount=args.discount,
                      timing='STN start/end with zero added event separation',
                      preprocessing_seconds=time.monotonic()-begin)
        # 이 경로는 reference C_MCTS 프로토콜로 모델을 보내고 decision마다 같은 프로세스를 재사용한다.
        with NativeOnline(model, args.seed, args.memory_gib, args.cpus,
                          server='--server', protocol='TPMCTS_PROCESS1',
                          trace_path=output/'native_trace.jsonl' if args.native_trace else None) as native:
            if heuristic != 'ptrpg' and not heuristic.startswith('legacy:'):
                install_paper_leaf(native,heuristic,model)
            elif heuristic != 'ptrpg' or not args.check_input:
                native.request(f'HEURISTIC {heuristic}\n', time.monotonic()+5)
            native.request(f'CONFIG {args.seed} 10\n', time.monotonic()+5)
            snapshot=native.request('SNAPSHOT 0\n',time.monotonic()+5)
            (output/'initial_state.json').write_text(json.dumps(snapshot)+'\n')
            if getattr(args,'evaluate_initial',False):
                report['initial_heuristic']=native.request('EVALUATE\n',time.monotonic()+args.decision_limit)
                report['status']='heuristic_evaluated'
            elif args.check_input:
                report.update(status='input_checked',root_candidates=len(snapshot['mdp_legal']))
            else:
                episode_deadline = time.monotonic() + args.episode_limit if args.episode_limit is not None else float('inf')
                now=0.
                report['status']='step_limit'
                validator=Replay(model)
                with (output/'trace.jsonl').open('w') as trace:
                    for step in range(args.steps):
                        if snapshot['terminal']:
                            report.update(status='solved',makespan=now)
                            break
                        left=episode_deadline-time.monotonic()
                        if left<=0:
                            report.update(status='episode_time_limit',reason='Episode wall-time budget exhausted')
                            break
                        deadline = time.monotonic() + min(args.decision_limit, left)
                        automatic = [i for i in snapshot['mdp_legal'] if model.actions[i]['automatic']]
                        automatic_event = bool(automatic)
                        choice = None
                        if automatic:
                            action = automatic[0]
                        else:
                            phase = 'decide'
                            mode = SELECTION_MODES[args.selection_type]
                            count = args.iterations if args.iterations > 0 else -1
                            choice = native.request(
                                f'DECIDE {args.depth} {args.exploration} {mode} {count} '
                                f'{min(args.planning_time, left)} 1\n',
                                deadline,
                            )
                            report['decisions'] += 1
                            report['search_simulations'] += choice['iterations']
                            action = choice['action']
                            if action < 0:
                                report.update(
                                    status='search_failed',
                                    reason='No consistent visited root action selected by reference C_MCTS',
                                    failed_decision=choice,
                                )
                                break
                        # 선택 결과를 실제 상태에 반영한 뒤 다음 decision의 시작 상태를 조회한다.
                        phase = 'apply'
                        applied = native.request(
                            f'APPLY {action} {int(automatic_event)} {now}\n', deadline
                        )
                        now = applied['native_time']
                        phase = 'snapshot'
                        snapshot = native.request('SNAPSHOT 0\n', deadline)
                        row = dict(
                            event=step + 1,
                            action_id=action,
                            action=model.metadata[action],
                            time=now,
                            automatic=automatic_event,
                            choice=choice,
                            state=snapshot['state'],
                            terminal=snapshot['terminal'],
                        )
                        validator.step(row)
                        # 실행 후 상태와 일치하는 YAML outcome만 기록한다. 추가 샘플링은 하지 않는다.
                        row['matching_outcomes'] = [
                            dict(name=o['name'], probability=float(o['probability']))
                            for o in validator.matching_outcomes
                        ]
                        trace.write(json.dumps(row)+'\n')
                        trace.flush()
                        report['events']+=1
                        report['model_time']=now
                        report['validation']=validator.report()
                        label=model.metadata[action]
                        info = 'automatic' if automatic_event else (
                            f'decision={report["decisions"]} search={choice["decision_s"]:.3f}s '
                            f'iterations={choice["iterations"]} candidates={len(choice["actions"])}')
                        outcomes = '|'.join(o['name'] for o in row['matching_outcomes'])
                        if outcomes:
                            info += f' outcome={outcomes}'
                        print(f'[{name}/{instance}] t={now:.3f} {label.get("stage")}:{label.get("action",label.get("kind"))} '
                              f'[event={step+1} {info}]',flush=True)
                    if snapshot['terminal']:
                        report.update(status='solved',makespan=now)
                    report['model_time']=now
                    report['validation']=validator.report()
    except UnsupportedModel as error:
        report.update(status='unsupported_input',reason=str(error))
    except DecisionTimeout as error:
        report.update(status='decision_time_limit',reason=str(error),
                      timeout_phase=phase, timeout_event=report['events']+1)
    except KeyboardInterrupt:
        report.update(status='interrupted',reason='Interrupted by user')
    except Exception as error:
        report.update(status='input_error' if 'model' not in locals() else 'execution_error',reason=f'{type(error).__name__}: {error}')
    report['wall_seconds']=time.monotonic()-begin
    (output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'[{name}/{instance}] {report["status"]} ({report["wall_seconds"]:.2f}s)',flush=True)
    if report.get('reason'):
        print('  '+report['reason'],flush=True)
    return report


def parse_arguments(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--benchmarks',nargs='+',type=benchmark_name,choices=(*BENCHMARKS,'all'),default=['tomato_fo','butler_fo'])
    p.add_argument('--instances',nargs='+',default=['p1'])
    p.add_argument('--check-input',action='store_true')
    p.add_argument('--iterations',type=int,default=0)
    p.add_argument('--planning-time',type=float,default=1)
    p.add_argument('--depth',type=int,default=40)
    p.add_argument('--steps',type=int,default=1000)
    p.add_argument('--selection-type',choices=SELECTION_MODES,default='rootInterval')
    p.add_argument('--evaluate-initial',action='store_true',help='Report raw h and score before acting')
    add_selection_arguments(p, heuristic='ptrpg', seed=0)
    p.add_argument('--exploration',type=float,default=10)
    p.add_argument('--discount',type=float,default=.95)
    p.add_argument('--decision-limit',type=float,default=5)
    p.add_argument('--episode-limit',type=float,help='Optional wall-time limit per instance in seconds (default: unlimited)')
    p.add_argument('--cpus','--cores-per-run',type=int,default=2,help='실험 1건에 배정할 CPU 수')
    p.add_argument('--memory-gib',type=int,default=12)
    p.add_argument('--dry-run',action='store_true', help='선택한 조합을 출력하고 종료합니다.')
    p.add_argument('--native-trace',action='store_true')
    p.add_argument('--output',type=Path)
    p.add_argument('--batch-mode',choices=('manifest','worker'),help=argparse.SUPPRESS)
    args=p.parse_args(argv)
    args.heuristics = selected_heuristics(p, 'mdp', args.heuristics)
    args.seeds = selected_seeds(p, args.seeds)
    # 개별 실행 API와 기존 요약 파일에는 하나의 휴리스틱과 seed를 전달한다.
    if len(args.heuristics) == 1:
        args.heuristic = args.heuristics[0]
    if len(args.seeds) == 1:
        args.seed = args.seeds[0]
    if not 0<=args.discount<=1:
        p.error('Discount must be in [0,1]')
    if args.episode_limit is not None and not args.episode_limit > 0:
        p.error('--episode-limit must be positive')
    if min(args.planning_time,args.depth,args.steps,args.decision_limit,args.cpus,args.memory_gib)<=0 or args.iterations<0:
        p.error('Search/resource limits must be positive')
    return args


def main(arguments=None):
    args=parse_arguments(arguments)
    batch_mode=vars(args).pop('batch_mode')
    if 'all' in args.benchmarks and args.benchmarks != ['all']:
        print('Use benchmark all on its own.', file=sys.stderr)
        return 2
    benchmarks=BENCHMARKS if args.benchmarks==['all'] else args.benchmarks
    inputs=[]
    for name in benchmarks:
        folder=ROOT/'benchmark'/BENCHMARK_FOLDERS[name]/'instance'
        extension='pddl' if name in PAPER_BENCHMARKS else 'yaml'
        names=[f.stem for f in sorted(folder.glob('p*.'+extension))] if args.instances==['all'] else args.instances
        for instance in names:
            if Path(instance).name != instance or not (folder/f'{instance}.{extension}').is_file():
                print(f'Unknown input: {name}/{instance}', file=sys.stderr)
                return 2
            inputs.append((name,instance))
    if not inputs or len(set(inputs)) != len(inputs):
        print('Choose at least one unique benchmark instance.', file=sys.stderr)
        return 2
    combinations = len(args.heuristics) * len(args.seeds)
    settings = {k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()}
    if batch_mode == 'manifest':
        if not args.dry_run:
            try:
                probe_online_binary()
            except InputError as error:
                print(error, file=sys.stderr)
                return 1
        print(json.dumps({'settings':settings, 'inputs':inputs}))
        return 0
    if batch_mode == 'worker':
        if combinations * len(inputs) != 1 or args.output is None:
            raise ValueError('A batch worker requires one run and an output directory.')
        # 종료 처리에서 C++ 프로세스와 연결된 외부 평가기를 정리한다.
        signal.signal(signal.SIGTERM, signal.default_int_handler)
    print(f'휴리스틱 {len(args.heuristics)}종 × 문제 {len(inputs)}개 × seed {len(args.seeds)}개 = {combinations * len(inputs)}건')
    print('휴리스틱:', ', '.join(args.heuristics))
    print('문제:', ', '.join(f'{name}/{instance}' for name, instance in inputs))
    print('seed:', ', '.join(map(str, args.seeds)), flush=True)
    if args.dry_run:
        return 0
    root=args.output
    if root is None:
        destination=ROOT/'results/tp_mcts_mdp'
        destination.mkdir(parents=True,exist_ok=True)
        root=Path(tempfile.mkdtemp(prefix='fo_',dir=destination))
    root.mkdir(parents=True,exist_ok=True)
    print('결과: '+str(root),flush=True)
    reports=[]
    for heuristic, seed, (name, instance) in product(args.heuristics, args.seeds, inputs):
        case = copy(args)
        case.heuristic, case.seed = heuristic, seed
        folder = root
        if combinations > 1:
            folder = root / f'seed{seed}' / heuristic
            print(f'[{heuristic} · seed {seed}] {name}/{instance}', flush=True)
        reports.append(run_one(case, name, instance, folder/name/instance))
        if reports[-1]['status']=='interrupted':
            break
    if batch_mode != 'worker':
        (root/'summary.json').write_text(json.dumps({'settings':settings,'runs':reports},indent=2)+'\n')
    return 0 if all(r['status'] in ('solved','input_checked','heuristic_evaluated') for r in reports) else 2
