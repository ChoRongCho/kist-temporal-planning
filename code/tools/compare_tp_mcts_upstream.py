"""Run original GitHub benchmark generators, without a PDDL projection.

Worker subprocesses isolate UP global state and cap resources. Python uses the
unmodified upstream plan() for wall-budget runs. Stochastic callbacks are
compiled into guarded outcome tables. This is an execution audit,
not the paper's 100-trial success-rate experiment.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import resource
import signal
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]
UPSTREAM=ROOT/'code/reference/01_TP_MCTS_UPSTREAM'
CPP=ROOT/'code/01_tp_mcts'
MANIFEST=ROOT/'code/data/paper/manifest.json'


def load_upstream():
    sys.path.insert(0,str(UPSTREAM));sys.path.insert(0,str(CPP))
    previous=sys.argv
    try:
        sys.argv=[previous[0]]
        import unified_planning as up
        import unified_planning.shortcuts
        import unified_planning.domains
        from unified_planning.engines.convert_problem import Convert_problem
        from unified_planning.engines.mdp import MDP
        from unified_planning.engines.solvers.mcts import C_MCTS
        from unified_planning.engines.utils import create_init_stn,update_stn
    finally:sys.argv=previous
    assert UPSTREAM in Path(up.__file__).resolve().parents
    return up,Convert_problem,MDP,C_MCTS,create_init_stn,update_stn


def generate(row,reference):
    up=reference[0]
    classes=dict(stuck_car_1o=up.domains.Stuck_Car_1o,stuck_car=up.domains.Stuck_Car,
        hosting=up.domains.Hosting,nasa_rover=up.domains.Nasa_Rover,
        machine_shop=up.domains.Machine_Shop,simple=up.domains.Simple,
        conc=up.domains.Conc,prob_conc=up.domains.Prob_Conc,
        prob_match_cellar=up.domains.Prob_MatchCellar)
    model=classes[row['domain']](kind='regular',deadline=row['deadline'],
        object_amount=row['object_amount'],garbage_amount=row['garbage_amount'])
    grounder=up.engines.compilers.Grounder(model.grounding_map()) if row['domain']=='nasa_rover' else up.engines.compilers.Grounder()
    ground=grounder._compile(model.problem).problem
    compiled=reference[1](ground).converted_problem
    actions=[]
    for a in compiled.actions:
        kind=type(a).__name__
        start=a if kind=='InstantaneousStartAction' else a.start_action if kind=='InstantaneousEndAction' else None
        actions.append(dict(name=a.name,kind=kind,duration=start.duration.lower.int_constant_value() if start else 0,
            positive=sorted(map(str,a.pos_preconditions)),negative=sorted(map(str,a.neg_preconditions)),
            add=sorted(map(str,a.add_effects)),delete=sorted(map(str,a.del_effects)),
            probability_groups=[sorted(map(str,pe.fluents)) for pe in a.probabilistic_effects]))
    signature=dict(deadline=compiled.deadline,initial=sorted((str(k),str(v)) for k,v in compiled.initial_values.items()),
                   goals=sorted(map(str,compiled.goals)),actions=actions)
    descriptor=dict(ground_actions=len(ground.actions),ground_propositions=len(ground.initial_values),
        snap_actions=len(compiled.actions),probability_groups=sum(len(a.probabilistic_effects) for a in compiled.actions),
        instantaneous_actions=sum(type(a).__name__ not in ('InstantaneousStartAction','InstantaneousEndAction') for a in compiled.actions),
        structural_sha256=hashlib.sha256(json.dumps(signature,sort_keys=True).encode()).hexdigest(),
        generator_sha256=hashlib.sha256((UPSTREAM/'unified_planning/domains'/({'prob_conc':'probabilistic_conc'}.get(row['domain'],row['domain'])+'.py')).read_bytes()).hexdigest(),
        callbacks_preserved=True)
    assert descriptor['ground_actions']==row['source_actions'],descriptor
    assert descriptor['ground_propositions']==row['source_propositions'],descriptor
    assert descriptor['probability_groups']==row['probability_groups'],descriptor
    assert descriptor['instantaneous_actions']==row['instantaneous_actions'],descriptor
    return compiled,descriptor


def equivalent(a,b):
    if isinstance(a,dict):return set(a)==set(b) and all(equivalent(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(equivalent(x,y) for x,y in zip(a,b))
    if isinstance(a,(int,float)) and not isinstance(a,bool):return math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b


def write_report(out,summary):
    manifest=json.loads(MANIFEST.read_text())
    run_mode=summary['settings']['selection']
    mode_label=dict(rootInterval='root-interval',avg='earliest',max='max')[run_mode]
    seconds=summary['settings']['search_time']
    source=json.loads((CPP/'upstream_source.json').read_text())
    for entry in source['files']:
        payload=(UPSTREAM/entry['path']).read_bytes()
        actual=hashlib.sha1(b'blob '+str(len(payload)).encode()+b'\0'+payload).hexdigest()
        assert actual==entry['sha'],entry['path']
    for path,expected in manifest['source_sha256'].items():
        assert hashlib.sha256((UPSTREAM/path).read_bytes()).hexdigest()==expected,path
    runs={}
    for path in out.glob('*.json'):
        if path.name=='summary.json':continue
        try:r=json.loads(path.read_text())
        except ValueError:continue
        if all(k in r for k in ('instance','backend','selection')):
            runs[r['instance'],r['backend'],r['selection']]=r
    labels=dict(solved='성공',search_failed='탐색 실패',model_deadline='모델 마감',
        unsupported_stochastic_effects='입력 미지원',wall_time_limit='외부 벽시계 한도',
        execution_error='실행 오류',process_failed='프로세스 실패',matched='일치',matched_prefix='접두부 일치')
    def cell(instance,backend,mode=None):
        mode=mode or run_mode
        r=runs.get((instance,backend,mode))
        if not r:return '—'
        text=labels.get(r['status'],r['status'])
        if r.get('makespan') is not None:text+=f' / 모델 {r["makespan"]:g}초'
        if backend!='parity' and r['status']!='unsupported_stochastic_effects':
            text+=f' / 계산 {r["elapsed_seconds"]:.2f}초'
        if backend=='parity':
            if r.get('terminal')=='same_search_failure':text+=' · 양쪽 탐색 실패'
            count=r.get('matched_decisions',r.get('verified_prefix_decisions',0))
            text+=f' ({count}결정'+('까지 일치)' if r['status']=='wall_time_limit' else ')')
        return f'[{text}]({instance}_{backend}_{mode}.json)'
    matched=[r for r in runs.values() if r['backend']=='parity' and r['status']=='matched']
    cpp=[r for r in runs.values() if r['backend']=='cpp']
    py=[r for r in runs.values() if r['backend']=='python']
    unsupported=[r for r in cpp if r['status']=='unsupported_stochastic_effects']
    parity=[r for r in runs.values() if r['backend']=='parity']
    has_execution=bool(py or cpp)
    equal_inputs=[]
    for row in manifest['instances']:
        a=runs.get((row['id'],'python',run_mode),{})
        b=runs.get((row['id'],'cpp',run_mode),{})
        if a.get('input') and b.get('input'):
            assert a['input']['structural_sha256']==b['input']['structural_sha256'],row['id']
            equal_inputs.append(row['id'])
    counts=dict(python_runs=len(py),cpp_attempts=len(cpp),
        python_solved=sum(r['status']=='solved' for r in py),cpp_solved=sum(r['status']=='solved' for r in cpp),
        python_search_failed=sum(r['status']=='search_failed' for r in py),
        python_wall_time_limit=sum(r['status']=='wall_time_limit' for r in py),
        cpp_unsupported=len(unsupported),fixed_work_matched=len(matched),
        matched_goal_runs=sum(r.get('terminal')=='goal' for r in matched),
        matched_same_failure_runs=sum(r.get('terminal')=='same_search_failure' for r in matched),
        matched_snap_transitions=sum(r.get('matched_decisions',0) for r in matched),
        fixed_work_attempts=sum(r['backend']=='parity' for r in runs.values()),
        max_observed_outcome_branches=max((r.get('max_outcome_branches',0) for r in matched),default=0),
        shared_compiled_parity_inputs=len({r['instance'] for r in parity if r.get('input')}),
        verified_prefix_transitions=sum(r.get('verified_prefix_decisions',0) for r in parity if r['status']=='wall_time_limit'),
        compiled_input_hash_pairs_equal=len(equal_inputs))
    (out/'audit_counts.json').write_text(json.dumps(counts,indent=2)+'\n')
    provenance=dict(upstream_commit=source['commit'],git_blob_files_verified=len(source['files']),
        paper_generator_source_hashes_verified=len(manifest['source_sha256']),
        native_binary_sha256=sorted({r['native_build']['binary_sha256'] for r in runs.values() if r.get('native_build')}))
    (out/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    lines=['# 원본 TP-MCTS 벤치마크 직접 비교', '',
      '원본 GitHub 커밋 `b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239`의 생성기·grounder·Convert_problem을 사용했다. 토마토/집사, PDDL 변환본, 확률을 지운 결정적 투영본을 사용하지 않았다.', '',
      '고정 반복 비교는 원본 C_MCTS를 직접 호출했다. 벽시계 비교의 Python은 수정하지 않은 `mcts.plan()`을 직접 호출했다. C++에도 같은 컴파일 모델과 seed를 전달했다. 확률 함수는 조건별 결과 분포로 컴파일하고 C++에서 샘플링한다.', '',
      f'고정 반복 일치 {len(matched)}/{counts["fixed_work_attempts"]}, 일치한 snap 전이 {counts["matched_snap_transitions"]}개. 목표 도달 일치 {counts["matched_goal_runs"]}개, 같은 탐색 실패 일치 {counts["matched_same_failure_runs"]}개.', '',
      (f'별도 벽시계 실행: Python {counts["python_solved"]}/{len(py)} 성공·{counts["python_search_failed"]}개 탐색 실패·{counts["python_wall_time_limit"]}개 외부 시간 한도, C++ {counts["cpp_solved"]}/{len(cpp)} 성공·{len(unsupported)}개 입력 미지원.' if has_execution else '이 폴더는 Python/C++를 고정 반복 수로 실제 실행한 차등 검사다. 별도의 1초 벽시계 예산 성능 실험은 이 폴더에서 실행하지 않았다.'), '',
      '## 설정과 검증 범위', '',
      f'- 깊이 {summary["settings"]["depth"]}, seed {summary["settings"]["seed"]}, 각 입력/선택 방식 1회. '+(f'벽시계 실행 비교: {mode_label}, 검색 {seconds}초/결정.' if has_execution else '고정 반복 검사에서는 벽시계 예산으로 반복을 중단하지 않는다.'),
      '- 탐색 상수: Machine Shop 30, 나머지 10. Discount 0.95. CPU affinity 2개·주소 공간 12GiB. 원본 가정대로 탐색 중 모델 시간 정지.',
      f'- 개별 worker 벽시계 안전 한도 {summary["settings"]["wall_limit"]}초. 원본과 같이 목표가 참이면 진행 중 행동이 있어도 성공으로 센다. 별도 PDDL retiming/VAL 검증은 하지 않았다.',
      f'- 고정 반복 비교: 원본 입력 × 지정 선택 방식, 결정당 {summary["settings"]["iterations"]}회. 같은 작업량과 난수열에서 상태·합법 행동·후보 방문/가치/시간 구간·확률 결과별 하위 상태·실행 전이를 대조했다.',
      f'- 추가 후보 PTRPG 진단 probe 주기: {summary["settings"].get("probe_every",1)} (0은 추가 probe 없음). 확률 PTRPG를 검색 외에서 호출하면 원본 난수열도 소비한다.',
      '- 논문의 100회 반복 및 10초 예산 실험은 수행하지 않았다. 단일 seed 결과를 성공률 재현으로 해석하지 않는다.',
      '- C_MCTS의 root-interval·earliest·max가 비교 대상이다. 다른 baseline인 combination/RTDP, PO belief 검색, 토마토·집사 전체 성공 및 결정 응답 5초 보장은 이 실험의 검증 대상이 아니다.',
      '- Conc deadline은 공개 runexpMain의 15초다(논문 서술의 9초와 차이). Machine Shop(3)은 논문 표의 크기이며 공개 스크립트의 해당 loop는 주석 상태다.',
      (f'- 별도 worker의 컴파일 입력 구조 해시가 일치한 Python/C++ 쌍: {len(equal_inputs)}개.' if has_execution else f'- 차등 검사에서 같은 컴파일 모델을 Python/C++에 공유한 원본 입력: {counts["shared_compiled_parity_inputs"]}개. 각 입력의 구조 해시를 JSON에 저장했다.'), '',
      f'- 원본 {len(source["files"])}개 파일 Git blob SHA-1 및 생성기/실행 설정 {len(manifest["source_sha256"])}개 SHA-256을 재검사했다. C++ 바이너리 해시는 provenance.json에 고정했다.', '',
      '## 실제 결과', '']
    headers=['원본 문제','확률 효과 그룹']
    if has_execution:headers.extend([f'Python 원본, {seconds:g}초',f'C++, {seconds:g}초'])
    headers.extend(['고정 반복 root-interval','고정 반복 earliest','고정 반복 max'])
    lines.extend(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|'])
    for row in manifest['instances']:
        if not any(k[0]==row['id'] for k in runs):continue
        values=[row['label'],str(row['probability_groups'])]
        if has_execution:values.extend([cell(row['id'],'python'),cell(row['id'],'cpp')])
        values.extend(cell(row['id'],'parity',mode) for mode in ('rootInterval','avg','max'))
        lines.append('| '+' | '.join(values)+' |')
    absent_hashes=[r['label'] for r in py if not r.get('input')]
    if absent_hashes:
        lines.extend(['','컴파일 입력 해시가 저장되지 않아 쌍별 해시 대조에서 제외한 원본 Python 실행: '+', '.join(absent_hashes)+'. 해당 결과의 중단 상태와 로그를 참고한다. 해시 불일치로 판정한 것은 아니다.'])
    lines.extend(['','모델 시간은 계획의 makespan이다. 실제 계산 경과시간과 로그, C++의 검색 반복 수는 각 JSON과 summary.json에 별도 저장했다. 같은 1초라도 C++와 Python의 탐색 반복 수가 달라 결과가 달라질 수 있다.', '',
      'NASA Rover에는 원본의 순간 행동도 4/8/12개 포함된다. 해당 행동을 duration 0의 독립 순간 행동으로 전달해 검증했다.', '',
      '고정 반복의 일치는 같은 실패가 일치한 경우도 포함한다. 유한한 실행 비교는 전체 상태 공간에 대한 동등성 증명이나 논문 성공률 재현은 아니다.'])
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n')
    return counts


def worker(args):
    row=next(x for x in json.loads(MANIFEST.read_text())['instances'] if x['id']==args.instance)
    report=dict(instance=row['id'],label=row['label'],backend=args.backend,seed=args.seed,
        selection=args.selection,depth=args.depth,seconds_per_search=args.search_time,
        probe_every=args.probe_every,
        upstream_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',generator_parameters=row)
    begin=time.monotonic();output=Path(args.output);output.parent.mkdir(parents=True,exist_ok=True)
    try:
        reference=load_upstream()
        import numpy as np
        from python.execution.native_session import CppPlanner
        from python.model_input.native_format import export_model
        from tests.support.reference_support import PythonPlanner
        compiled,report['input']=generate(row,reference)
        report['compilation_seconds']=time.monotonic()-begin
        report['status']='prepared'
        output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        random.seed(args.seed);np.random.seed(args.seed)
        if args.backend!='python':
            try:export_model(compiled)
            except ValueError as error:
                missing=[]
                if report['input']['probability_groups']:missing.append('stochastic callbacks')
                if report['input']['instantaneous_actions']:missing.append('unsplit instantaneous actions')
                report.update(status='unsupported_stochastic_effects',reason=str(error),unsupported_features=missing)
                return report
        exploration=30 if row['domain']=='machine_shop' else 10
        search_begin=time.monotonic()
        if args.backend=='python':
            # Direct call to the actual downloaded upstream plan, with its
            # original terminal semantics (goal during execution is allowed).
            success,makespan=reference[0].engines.solvers.mcts.plan(
                reference[2](compiled,.95),90,args.search_time,args.depth,exploration,args.selection,10)
            report.update(status='solved' if success else 'search_failed',
                          makespan=float(makespan) if math.isfinite(makespan) else None)
        elif args.backend=='cpp':
            decisions=[]
            with CppPlanner(compiled,seed=args.seed) as planner:
                report['native_build']=planner.build_info
                while planner.snapshot()['end_time']<=compiled.deadline:
                    choice=planner.decide(depth=args.depth,constant=exploration,selection=args.selection,
                                          seconds=args.search_time,details=True)
                    decisions.append(choice)
                    if choice['action']<0:
                        report.update(status='search_failed');break
                    applied=planner.apply(choice['action'])
                    print('snap',len(decisions),planner.actions[choice['action']].name,applied,flush=True)
                    if applied['terminal']:
                        report.update(status='solved',makespan=planner.snapshot()['end_time']);break
                else:report['status']='model_deadline'
            report['decisions']=decisions
        else:
            matched=0
            with PythonPlanner(compiled,reference) as py,CppPlanner(compiled,seed=args.seed) as cpp:
                report['native_build']=cpp.build_info
                report['max_outcome_branches']=0
                for step in range(args.parity_steps):
                    probe=args.probe_every>0 and step%args.probe_every==0
                    a,b=py.snapshot(probe=probe),cpp.snapshot(probe=probe)
                    if not equivalent(a,b):
                        report.update(status='mismatch',stage='state/legality/STN/PTRPG',step=step,python=a,cpp=b);break
                    if a['terminal']:
                        report.update(status='matched',terminal='goal',makespan=a['end_time']);break
                    a=py.decide(depth=args.depth,constant=exploration,selection=args.selection,iterations=args.iterations,details=True)
                    b=cpp.decide(depth=args.depth,constant=exploration,selection=args.selection,iterations=args.iterations,details=True)
                    fields=('action','iterations','root_visits','actions')
                    if not all(equivalent(a[k],b[k]) for k in fields):
                        report.update(status='mismatch',stage='search',step=step,python=a,cpp=b);break
                    report['max_outcome_branches']=max(report['max_outcome_branches'],
                        max((len(x['outcome_states']) for x in b['actions']),default=0))
                    if a['action']<0:
                        report.update(status='matched',terminal='same_search_failure');break
                    a,b=py.apply(a['action']),cpp.apply(b['action'])
                    if not equivalent(a,b):
                        report.update(status='mismatch',stage='apply',step=step,python=a,cpp=b);break
                    matched+=1
                    if matched%10==0:
                        report.update(status='checking',matched_decisions=matched)
                        checkpoint=output.with_suffix('.json.tmp')
                        checkpoint.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
                        checkpoint.replace(output)
                    print('matched',matched,'state/action/value/STN/transition',flush=True)
                else:report.update(status='matched_prefix',terminal=f'{args.parity_steps}-step comparison cap')
            report.update(matched_decisions=matched,iterations_per_decision=args.iterations)
        report['search_wall_seconds']=time.monotonic()-search_begin
    except Exception as error:
        import traceback
        traceback.print_exc()
        report.update(status='execution_error',reason=f'{type(error).__name__}: {error}')
    finally:
        report['elapsed_seconds']=time.monotonic()-begin
        output.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--worker',action='store_true')
    p.add_argument('--instance')
    p.add_argument('--backend',choices=['python','cpp','parity'])
    p.add_argument('--selection',choices=['rootInterval','avg','max'],default='rootInterval')
    p.add_argument('--search-time',type=float,default=1)
    p.add_argument('--depth',type=int,default=30)
    p.add_argument('--seed',type=int,default=0)
    p.add_argument('--iterations',type=int,default=16)
    p.add_argument('--parity-steps',type=int,default=500)
    p.add_argument('--probe-every',type=int,default=0,help='Optional extra candidate PTRPG probes; 0 compares native search/transition without inserting extra diagnostic draws')
    p.add_argument('--parity-only',action='store_true')
    p.add_argument('--execution-only',action='store_true')
    p.add_argument('--modes',nargs='+',choices=['rootInterval','avg','max'],default=['rootInterval','avg','max'])
    p.add_argument('--wall-limit',type=float,default=180)
    p.add_argument('--instances',nargs='+',default=['all'])
    p.add_argument('--output')
    p.add_argument('--resume',action='store_true',help='Keep completed jobs and retry error/interrupted jobs in --output')
    args=p.parse_args()
    if min(args.search_time,args.depth,args.iterations,args.wall_limit)<=0 or args.seed<0:
        p.error('Search/resource limits must be positive and seed nonnegative')
    if args.worker:
        r=worker(args);print(json.dumps({k:r.get(k) for k in ('instance','backend','status','makespan','elapsed_seconds')}),flush=True)
        return 0
    rows=json.loads(MANIFEST.read_text())['instances']
    if args.instances!=['all']:
        unknown=set(args.instances)-{r['id'] for r in rows}
        if unknown:p.error(f'Unknown instances: {sorted(unknown)}')
        rows=[r for r in rows if r['id'] in args.instances]
    results=ROOT/'results/tp_mcts_upstream';results.mkdir(parents=True,exist_ok=True)
    out=Path(args.output).resolve() if args.output else Path(tempfile.mkdtemp(prefix='audit_',dir=results))
    out.mkdir(parents=True,exist_ok=True)
    summary=dict(settings=vars(args),scope='Single-seed execution audit, not a 100-trial paper replication',
        upstream_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',runs=[])
    if args.resume and (out/'summary.json').exists():
        summary=json.loads((out/'summary.json').read_text())
        for setting in ('search_time','depth','seed','iterations','wall_limit','selection'):
            if summary['settings'][setting]!=getattr(args,setting):
                p.error(f'--resume cannot mix different {setting} settings in one report')
        summary.setdefault('resume_history',[]).append(vars(args))
    print('Results:',out,flush=True)
    jobs=[]
    for row in rows:
        if not args.execution_only:jobs.extend((row,'parity',mode) for mode in args.modes)
    if not args.parity_only:
        for row in rows:jobs.extend((row,b,args.selection) for b in ('cpp','python'))
    affinity=sorted(os.sched_getaffinity(0))[:2]
    def limits():
        os.sched_setaffinity(0,affinity)
        resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3))
        resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    for row,backend,mode in jobs:
        name=f'{row["id"]}_{backend}_{mode}'
        destination=out/(name+'.json');log=out/(name+'.log')
        if args.resume and destination.exists():
            prior=json.loads(destination.read_text())
            if prior.get('status') not in ('execution_error','process_failed','interrupted'):
                print('KEEP',name,prior.get('status'),flush=True)
                continue
            archive=out/'harness_attempts';archive.mkdir(exist_ok=True)
            import shutil
            shutil.copy2(destination,archive/destination.name)
            if log.exists():shutil.copy2(log,archive/log.name)
        command=[sys.executable,'-B',str(Path(__file__).resolve()),'--worker','--instance',row['id'],
            '--backend',backend,'--selection',mode,'--search-time',str(args.search_time),'--depth',str(args.depth),
            '--seed',str(args.seed),'--iterations',str(args.iterations),'--output',str(destination)]
        command.extend(['--parity-steps',str(args.parity_steps)])
        command.extend(['--probe-every',str(args.probe_every)])
        print('START',name,flush=True);start=time.monotonic()
        env={**os.environ,'PYTHONHASHSEED':'0','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}
        with log.open('w') as f:
            process=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,
                preexec_fn=limits,start_new_session=True,env=env)
            try:process.wait(timeout=args.wall_limit)
            except (subprocess.TimeoutExpired,KeyboardInterrupt) as error:
                os.killpg(process.pid,signal.SIGTERM)
                try:process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid,signal.SIGKILL);process.wait()
                status='wall_time_limit' if isinstance(error,subprocess.TimeoutExpired) else 'interrupted'
                partial=json.loads(destination.read_text()) if destination.exists() else {}
                partial.update(instance=row['id'],label=row['label'],backend=backend,
                    selection=mode,status=status,elapsed_seconds=time.monotonic()-start)
                destination.write_text(json.dumps(partial,ensure_ascii=False,indent=2)+'\n')
                if status=='interrupted':return 130
        r=json.loads(destination.read_text()) if destination.exists() else dict(instance=row['id'],backend=backend,status='process_failed',returncode=process.returncode)
        record={k:r.get(k) for k in ('instance','label','backend','selection','status','makespan','elapsed_seconds','matched_decisions','reason')}
        record.update(result=str(destination.relative_to(ROOT)),log=str(log.relative_to(ROOT)))
        summary['runs']=[r for r in summary['runs'] if (r['instance'],r['backend'],r['selection'])!=(row['id'],backend,mode)]
        summary['runs'].append(record)
        (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
        print('END',name,r['status'],round(time.monotonic()-start,2),flush=True)
    print('COUNTS',write_report(out,summary),flush=True)
    return 0


if __name__=='__main__':sys.exit(main())
