"""Online decisions using the upstream-compatible C++ TP-MCTS core.

The original clock assumption is explicit: planning time is measured and
bounded, but does not advance model time. Snap times are committed by STN;
no offline plan, task agenda, progress reward or final retiming is used.
"""
import hashlib
import json
import os
from contextlib import ExitStack
from pathlib import Path
import time

from .cpp_backend import PLANNER
from .finite_input import FiniteInput, fo_input_fingerprint
from .online_runner import NativeOnline, DecisionTimeout, EpisodeTimeout
from .online_validation import validate
from .pddl_replay import PddlReplay
from .leaf_evaluation import install as install_paper_leaf
from .pddl_adapter import InputError, UnsupportedModel


def run(args):
    problem=args.problem.resolve()
    nearby = problem.with_name('domain.pddl')
    domain=(args.domain or (nearby if nearby.exists() else problem.parent.parent/'domain.pddl')).resolve()
    heuristic = getattr(args, 'heuristic', None) or 'ptrpg'
    root=PLANNER.parents[1]
    output=args.output or root/'results/tp_mcts_fo'/problem.parent.parent.name/problem.stem
    output.mkdir(parents=True,exist_ok=True)
    plan=output/'plan.txt';plan.write_text('')
    trace=output/'decisions.jsonl';trace.write_text('')
    report=dict(backend='C++ reference TP-MCTS core with deterministic FO input adapter', online=True,
        algorithm='C_MCTS start/end + STN + '+('PTRPG' if heuristic == 'ptrpg' else heuristic)+' + '+args.selection_type,
        observability='full',durations='fixed seconds',unexpected_events=False,
        retiming=False,leaf_heuristic=heuristic,
        rollout_heuristic=heuristic+' leaf evaluation with deterministic PDDL input; no rollouts',
        upstream_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',
        input_adapter_sha256=fo_input_fingerprint(),
        clock_policy='Upstream assumption: model clock stops during search; measured whole-call decision limit still enforced.',
        numeric_adapter='exact finite one-hot quantities; existing PDDL capacities/targets unchanged',
        input_adapter_notes=['FO endpoint invariant guards instead of whole-interval effect mutex',
            '0.001 second endpoint separation for PDDL replay',
            'fixed-time dummy actions initialized at zero encode public TILs',
            'Boolean idle goals require all non-calendar actions to finish'],
        limitations=['This FO adapter supplies deterministic fixed-duration inputs; the native core also supports stochastic outcomes',
            'No observation model, belief update, or observation-history branching in this FO runner'],
        decision_limit_seconds=args.decision_limit,decisions=[],started_actions=[])
    begin=time.monotonic()
    native_trace = output/'native_trace.jsonl' if getattr(args,'native_trace',False) else None
    report['native_trace'] = str(native_trace) if native_trace else None
    try:
        finite=FiniteInput(domain,problem,args.max_groundings,reference_horizon=args.deadline)
        finite.compile();m=finite.physical
        payload=finite.serialize()
        report.update(domain=m.domain,problem=m.name,horizon=m.horizon,
            source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (domain,problem)},
            ground_actions=len(m.actions),finite_action_variants=len(finite.variants),
            snap_actions=len(finite.actions),bounded_fluents={' '.join(k):len(v) for k,v in finite.bounds.items()},
            projected_write_only_counters=[' '.join(k) for k in finite.bookkeeping],
            symbols=dict(native_facts=[str(f) for f in finite.fact_order],
                snap_actions=[a.name for a in finite.actions],
                physical_encoding={str(i):list(f) for i,f in finite.decode_ids.items()},
                ground_actions=[dict(action=a.schema,arguments=list(a.arguments)) for a in m.actions]),
            settings=dict(search_time_seconds=args.search_time,max_iterations_per_decision=args.search_iterations,
                search_depth=args.search_depth,selection=args.selection_type,episode_wall_limit_seconds=args.time_limit))
        if native_trace:
            report['symbols']['snap_meta'] = []
            by_name={a.name:i for i,a in enumerate(finite.actions)}
            for i,a in enumerate(finite.actions):
                stage,name=a.name.split('_',1);v=finite.by_name[name]
                physical=m.actions[v.original] if not v.calendar else None
                report['symbols']['snap_meta'].append(dict(id=i,name=a.name,stage=stage,
                    pair=by_name[('end_' if stage=='start' else 'start_')+name],
                    calendar=v.calendar,duration=v.duration/finite.scale,
                    action=physical.schema if physical else name,
                    arguments=list(physical.arguments) if physical else [],
                    positive=sorted(finite.fact_ids[f] for f in a.pos_preconditions),
                    negative=sorted(finite.fact_ids[f] for f in a.neg_preconditions),
                    add=sorted(finite.fact_ids[f] for f in a.add_effects),
                    delete=sorted(finite.fact_ids[f] for f in a.del_effects)))
            (output/'native_symbols.json').write_text(json.dumps(report['symbols'],ensure_ascii=False,indent=2)+'\n')
        report['preprocessing_seconds']=time.monotonic()-begin
        if args.check_input:
            report['status']='input_checked'
        else:
            with ExitStack() as resources:
                native = resources.enter_context(NativeOnline(finite,args.seed,args.memory_gb,args.cpu_cores,
                    server='--server',protocol='TPMCTS_PROCESS1',trace_path=native_trace))
                native.request(f'CONFIG {args.seed} 10\n',time.monotonic()+5)
                if heuristic in ('optic', 'til_relaxed'):
                    subplanner = None
                    if heuristic == 'optic':
                        binary = (args.optic_binary or os.environ.get('OPTIC_REPLAY_BINARY')
                                  or PLANNER/'build/optic-reference/optic-clp')
                    else:
                        binary = (args.trh_binary or os.environ.get('TIL_RELAXED_BINARY')
                                  or PLANNER/'build/til-reference/colin-trh')
                        subplanner = (args.colin_binary or os.environ.get('COLIN_SUBPLANNER_BINARY')
                                      or PLANNER/'build/til-reference/colin-clp')
                    native.pddl_replay = resources.enter_context(PddlReplay(binary, domain, problem, finite,
                                                                            subplanner=subplanner))
                    native.request(f'PDDL_REPLAY {heuristic}\n', time.monotonic()+5)
                    report['reference_binary'] = str(native.pddl_replay.binary)
                    if subplanner:
                        report['reference_subplanner'] = str(native.pddl_replay.subplanner)
                elif heuristic != 'ptrpg':
                    install_paper_leaf(native,heuristic,finite,(domain,problem),args)
                else:
                    native.request('HEURISTIC ptrpg\n',time.monotonic()+5)
                evaluate_initial = getattr(args, 'evaluate_initial', False)
                if args.trace_search or evaluate_initial:
                    report['initial_heuristic'] = native.request('EVALUATE\n', time.monotonic()+args.decision_limit)
                report['native_build']=dict(binary=str(native.binary),binary_sha256=hashlib.sha256(native.binary.read_bytes()).hexdigest(),protocol='TPMCTS_PROCESS1')
                report['limits']=dict(cpu_ids=native.cpu_ids,memory_gib=args.memory_gb)
                execution_begin=time.monotonic();opened={};now=0
                bookkeeping={k:m.initial_numbers[k] for k in finite.bookkeeping}
                report['status']='heuristic_evaluated' if evaluate_initial else 'step_limit'
                for step in range(0 if evaluate_initial else args.max_steps+1):
                    decision_begin=time.monotonic()
                    episode_deadline=execution_begin+args.time_limit if args.time_limit is not None else float('inf')
                    deadline=min(decision_begin+args.decision_limit,episode_deadline)
                    if deadline-time.monotonic()<.02: raise EpisodeTimeout('Episode wall-time budget exhausted')
                    before=native.request('SNAPSHOT 0\n',deadline)
                    if before['terminal'] and not opened:
                        report.update(status='solved',makespan=now,final_state=before)
                        report['validation']=validate(m,report['started_actions'])
                        if not report['validation']['valid']: report['status']='invalid_execution'
                        break
                    if step==args.max_steps: break
                    seconds=min(args.search_time,deadline-time.monotonic()-.02)
                    if seconds<=0: raise EpisodeTimeout('Episode wall-time budget exhausted')
                    iterations=-1 if args.search_iterations is None else args.search_iterations
                    mode=dict(avg=0,rootInterval=1,max=2)[args.selection_type]
                    choice=native.request(f'DECIDE {args.search_depth} {args.exploration_constant} {mode} {iterations} {seconds} 1\n',deadline)
                    if choice['action']<0:
                        report.update(status='search_failed',final_state=before,failed_decision=choice,
                            reason='No consistent visited root action selected by reference TP-MCTS')
                        break
                    aid=choice['action'];snap=finite.actions[aid];stage,name=snap.name.split('_',1);v=finite.by_name[name]
                    applied=native.request(f'APPLY {aid} 0 0\n',deadline)
                    now=applied['native_time'];started=[]
                    if not v.calendar:
                        a=m.actions[v.original]
                        _, old_numbers=finite.decode(before['state']);old_numbers.update(bookkeeping)
                        for effect in a.effects[stage]:
                            if effect[0] in ('increase','decrease') and tuple(effect[1]) in bookkeeping:
                                key=tuple(effect[1])
                                bookkeeping[key] += finite.value(effect[2],old_numbers)*(1 if effect[0]=='increase' else -1)
                        if stage=='start':
                            opened[name]=(now,len(report['started_actions']))
                            row=dict(id=v.original,start=now,end=now+v.duration/finite.scale,
                                action=a.schema,arguments=list(a.arguments),robot=a.robot)
                            report['started_actions'].append(row);started.append(row)
                            with plan.open('a') as f: f.write(f'{now:.6f}: ({a.schema} {" ".join(a.arguments)}) [{v.duration/finite.scale:.6f}]\n')
                        else:
                            start,_=opened.pop(name)
                            if abs(now-start-v.duration/finite.scale)>1e-6: raise RuntimeError('STN changed a committed fixed duration')
                    elapsed=time.monotonic()-decision_begin
                    if elapsed>args.decision_limit: raise DecisionTimeout('Full decision exceeded hard deadline')
                    facts,numbers=finite.decode(native.request('SNAPSHOT 0\n',deadline)['state'])
                    numbers.update(bookkeeping)
                    if time.monotonic()-decision_begin > args.decision_limit:
                        raise DecisionTimeout('Full decision including state transfer exceeded hard deadline')
                    row=dict(step=step,before=before,choice=choice,after=applied,
                        decision_wall_seconds=time.monotonic()-decision_begin,charged_compute_seconds=0,
                        started=started,selected_snap=snap.name,calendar=v.calendar,
                        physical=dict(time=now,facts=facts,numbers={' '.join(k):v for k,v in numbers.items()}))
                    if args.trace_search:
                        row['heuristic_after'] = native.request('EVALUATE\n', time.monotonic()+args.decision_limit)
                    report['decisions'].append(row)
                    with trace.open('a') as f: f.write(json.dumps(row)+'\n')
                    print(f'{step:03d} t={now:.3f} {snap.name} decision={row["decision_wall_seconds"]:.4f}s',flush=True)
    except EpisodeTimeout as error: report.update(status='episode_time_limit',reason=str(error))
    except DecisionTimeout as error:
        expired=('episode_deadline' in locals() and time.monotonic()>=episode_deadline
                 and time.monotonic()<decision_begin+args.decision_limit)
        report.update(status='episode_time_limit' if expired else 'decision_timeout',reason=str(error))
    except UnsupportedModel as error: report.update(status='unsupported_input',reason=str(error))
    except (InputError,OSError,ValueError) as error: report.update(status='input_error',reason=str(error))
    except Exception as error: report.update(status='execution_error',reason=f'{type(error).__name__}: {error}')
    report['elapsed_wall_clock_s']=time.monotonic()-begin
    report['max_decision_seconds']=max((d['decision_wall_seconds'] for d in report['decisions']),default=0)
    (output/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(f'{report["status"]}: {problem}\nResult: {output/"result.json"}',flush=True)
    if 'reason' in report: print(report['reason'],flush=True)
    return 0 if report['status'] in ('solved','input_checked','heuristic_evaluated') else 2
