"""Execute the C++ port on all original models; replay in original MDP/STN.

This is independent semantic validation, not a Python fallback search. Choices,
chance sampling, PTRPG and MCTS stay native. Algorithm equality is tested by
compare_tp_mcts_upstream.py separately.
"""
import argparse
import itertools
import json
from pathlib import Path
import resource
import tempfile
import time
from collections import Counter

import compare_tp_mcts_upstream as original


def write_report(out,summary,rows):
    source=json.loads((original.CPP/'upstream_source.json').read_text())
    runs=summary['runs'];counts=Counter(r['status'] for r in runs)
    summary.update(upstream_commit=source['commit'],counts=dict(counts),
        original_replay_valid_count=sum(r['original_replay_valid'] for r in runs))
    lookup={(r['instance'],r['selection']):r for r in runs}
    lines=['# 원본 TP-MCTS 벤치마크의 C++ 실행과 원본 환경 재생','',
        f'원본 커밋 `{source["commit"]}`. 확률 효과를 보존한 원본 생성기·grounder·Convert_problem을 사용했다.', '',
        '검색·확률 샘플링·PTRPG·선택은 C++에서 실행한다. Python은 각 선택이 원본 MDP에서 합법인지, 다음 상태가 원본 확률 함수의 비영 joint support에 있는지, 원본 STN이 확정 시각을 수용하는지 검사한다.', '',
        f'전체 {len(runs)}개 실행: 목표 도달 {counts["solved"]}개, 탐색 실패 {counts["search_failed"]}개, 검증 오류 {counts["validation_error"]}개. 재생 검증 통과 {summary["original_replay_valid_count"]}개.', '',
        f'고정 {summary["settings"]["iterations"]}회/결정·깊이 {summary["settings"]["depth"]}·seed {summary["settings"]["seed"]}. 원본처럼 목표가 참이면 진행 중 행동이 있어도 성공이며 탐색 중 모델 시간은 정지한다. 표의 시간은 모델 makespan이다. 계산시간에는 Python 재생 검사도 포함되므로 벽시계 성능 실험으로 사용하지 않는다.', '',
        '이 재생 검사는 모델 의미론 검증이다. MCTS의 선택/가치 동등성, 샘플러 분포, 논문의 100회 성공률 실험과 구분한다. 실패나 step limit은 목표 달성으로 세지 않는다.', '',
        '| 원본 문제 | root-interval | earliest | max |','|---|---|---|---|']
    for row in rows:
        cells=[row['label']]
        for mode in ('rootInterval','avg','max'):
            r=lookup.get((row['id'],mode))
            if not r:cells.append('—');continue
            label=f'성공 · {r["makespan"]:g}초' if r['status']=='solved' else r['status']
            cells.append(f'[{label} ({r["decisions"]}결정)]({row["id"]}_{mode}.json)')
        lines.append('| '+' | '.join(cells)+' |')
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n')
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')


def supported_successors(state,action):
    """Exact joint support, preserving MDP's pre-state and delete precedence."""
    base=(set(state.predicates)|action.add_effects)-action.del_effects
    groups=[]
    for effect in action.probabilistic_effects:
        distribution=effect.probability_function(state,None)
        if distribution:groups.append([values for p,values in distribution.items() if p>0])
    support=[]
    for joint in itertools.product(*groups):
        add=set();delete=set()
        for values in joint:
            add.update(f for f,v in values.items() if v)
            delete.update(f for f,v in values.items() if not v)
        support.append((base|add)-delete)
    return support


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--iterations',type=int,default=16)
    parser.add_argument('--depth',type=int,default=30)
    parser.add_argument('--seed',type=int,default=0)
    parser.add_argument('--max-steps',type=int,default=1000)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if min(args.iterations,args.depth,args.max_steps)<=0 or args.seed<0:parser.error('Positive limits and nonnegative seed required')
    resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3))
    reference=original.load_upstream()
    from python.execution.native_session import CppPlanner
    from python.model_input.model_compiler import fact_index
    rows=json.loads(original.MANIFEST.read_text())['instances']
    directory=original.ROOT/'results/tp_mcts_upstream';directory.mkdir(parents=True,exist_ok=True)
    out=args.output or Path(tempfile.mkdtemp(prefix='native_replay_',dir=directory));out.mkdir(parents=True,exist_ok=True)
    summary=dict(settings={k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},runs=[])
    print('Results:',out,flush=True)
    for row in rows:
        problem,descriptor=original.generate(row,reference)
        facts,index=fact_index(problem)
        mdp=reference[2](problem,.95)
        for mode in ('rootInterval','avg','max'):
            report=dict(instance=row['id'],label=row['label'],selection=mode,input=descriptor,
                seed=args.seed,iterations=args.iterations,depth=args.depth,trace=[],status='step_limit',
                upstream_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',generator_parameters=row)
            start=time.monotonic();stn=reference[4](mdp);previous=None
            try:
                with CppPlanner(problem,seed=args.seed) as cpp:
                    report['native_build']=cpp.build_info
                    for step in range(args.max_steps):
                        before=cpp.snapshot()
                        state=reference[0].engines.State({facts[i] for i in before['state']})
                        if before['terminal']:
                            assert mdp.is_terminal(state)
                            report.update(status='solved',makespan=before['end_time']);break
                        decision=cpp.decide(iterations=args.iterations,depth=args.depth,
                            constant=30 if row['domain']=='machine_shop' else 10,selection=mode)
                        if decision['action']<0:
                            report['status']='search_failed';break
                        action=problem.actions[decision['action']]
                        assert action in mdp.legal_actions(state),'Native choice is illegal in original MDP'
                        support=supported_successors(state,action)
                        applied=cpp.apply(decision['action']);after=cpp.snapshot()
                        predicates={facts[i] for i in after['state']}
                        assert predicates in support,'Observed native successor is outside original joint outcome support'
                        previous=reference[5](stn,action,previous)
                        stn.fix_action_time(previous,applied['native_time'])
                        assert stn.is_consistent(),'Original STN rejects native dispatch time'
                        assert abs(stn.get_current_end_time()-after['end_time'])<1e-9,'STN makespan differs'
                        assert len(stn._potential_end_actions)==after['active'],'Pending action count differs'
                        assert bool(mdp.is_terminal(reference[0].engines.State(predicates)))==after['terminal'],'Goal status differs'
                        report['trace'].append(dict(action=action.name,time=applied['native_time'],
                            state=after['state'],iterations=decision['iterations']))
                    else:
                        if cpp.snapshot()['terminal']:report.update(status='solved',makespan=cpp.snapshot()['end_time'])
                report['original_replay_valid']=True
            except Exception as error:
                import traceback
                traceback.print_exc()
                report.update(status='validation_error',reason=str(error),original_replay_valid=False)
            report.update(decisions=len(report['trace']),elapsed_seconds=time.monotonic()-start)
            target=out/f'{row["id"]}_{mode}.json';target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
            summary['runs'].append({k:report.get(k) for k in ('instance','label','selection','status','makespan','decisions','elapsed_seconds','original_replay_valid','reason')})
            (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
            print(row['id'],mode,report['status'],report['decisions'],round(report['elapsed_seconds'],2),flush=True)
    write_report(out,summary,rows)
    return int(any(not r['original_replay_valid'] for r in summary['runs']))


if __name__=='__main__':raise SystemExit(main())
