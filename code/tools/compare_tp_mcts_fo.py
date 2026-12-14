"""Compare native and unchanged GitHub C_MCTS on the same adapted FO input."""
import argparse
import hashlib
import json
import copy
import multiprocessing
import os
from pathlib import Path
import random
import resource
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace

import compare_tp_mcts_upstream as upstream
from fo_python_adapter import python_session

ROOT=Path(__file__).resolve().parents[2]


def native_fingerprint():
    sys.path.insert(0,str(upstream.CPP))
    from python.execution.native_binary import online_binary
    path=online_binary()
    return dict(binary=str(path),binary_sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def input_fingerprint():
    sys.path.insert(0,str(upstream.CPP))
    from python.model_input.finite_input import fo_input_fingerprint
    return fo_input_fingerprint()


def reusable_result(result,args,binary_sha256):
    if result.get('status') not in ('solved','search_failed','decision_timeout','episode_time_limit','step_limit','invalid_execution'):
        return False
    if result.get('input_adapter_sha256') != input_fingerprint():
        return False
    sources=result.get('source_sha256',{})
    if not sources or not all((ROOT/key).exists() and hashlib.sha256((ROOT/key).read_bytes()).hexdigest()==value for key,value in sources.items()):
        return False
    keys=('search_time','depth','selection','decision_limit','episode_limit','max_steps','seed')
    if not all(result.get('settings',{}).get(key)==getattr(args,key) for key in keys):
        return False
    # A rebuilt planner must not inherit completed results from the old binary.
    # Missing fingerprints in earlier CPP results are conservatively rerun.
    if result.get('backend')=='cpp':
        return result.get('native_build',{}).get('binary_sha256')==binary_sha256
    return result.get('backend')=='python'


def indexed_converter(base):
    """Original mutex rules, with indexed names and cached immutable effects."""
    class IndexedConverter(base):
        def _mutex_actions(self):
            problem=self._converted_problem
            by_name={action.name:action for action in problem.actions}
            objects={obj.name:obj for obj in problem.all_objects}
            assert len(by_name)==len(problem.actions)
            # Only replace symbol lookup while the original pass runs. Keep
            # action order, conditions/effects and every mutex rule unchanged.
            problem.action_by_name=by_name.__getitem__
            problem.object_by_name=objects.get
            getters=('all_effects','_negative_start_assignment','_positive_start_assignment',
                     '_negative_end_assignment','_positive_end_assignment')
            # The original durative definitions are immutable during this
            # pass: only converted snap preconditions are extended. Reusing
            # their read-only effect lists/sets changes no mutex test.
            for name in getters:
                original=getattr(self,name)
                cache={}
                def cached(action,original=original,cache=cache):
                    key=id(action)
                    if key not in cache:cache[key]=original(action)
                    return cache[key]
                setattr(self,name,cached)
            try:super()._mutex_actions()
            finally:
                del problem.action_by_name
                del problem.object_by_name
                for name in getters:delattr(self,name)
    return IndexedConverter


def prepared(domain,instance,progress=None):
    reference=upstream.load_upstream()
    from python.model_input.finite_input import FiniteInput
    folder=ROOT/'benchmark/01_offline'/{'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler','05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[domain]
    finite=FiniteInput(folder/'domain.pddl',folder/'instance'/f'{instance}.pddl')
    if progress is not None:progress(dict(stage='upstream_compile',ground_actions=len(finite.physical.actions),action_variants=len(finite.variants)))
    finite.compile(package=(reference[0],indexed_converter(reference[1])))
    payload=finite.serialize()
    return finite,reference,payload


class NativeSession:
    def __init__(self,payload,seed):
        from python.execution.native_process import NativeOnline
        self.native=NativeOnline(SimpleNamespace(serialize=lambda:payload),seed,12,2,server='--server',protocol='TPMCTS_PROCESS1')
        self.native.request(f'CONFIG {seed} 10\n',time.monotonic()+5)
        self.deadline=time.monotonic()+600
    def snapshot(self,probe=False):return self.native.request(f'SNAPSHOT {int(probe)}\n',self.deadline)
    def decide(self,depth=40,constant=10,selection='rootInterval',iterations=None,seconds=1,details=True):
        return self.native.request(f'DECIDE {depth} {constant} {dict(avg=0,rootInterval=1,max=2)[selection]} {-1 if iterations is None else iterations} {seconds} {int(details)}\n',self.deadline)
    def apply(self,action):return self.native.request(f'APPLY {action} 0 0\n',self.deadline)
    def close(self):self.native.close()


def worker(args,model=None,preparation_seconds=None):
    output=Path(args.output);output.mkdir(parents=True,exist_ok=True)
    report=dict(domain=args.domain,instance=args.instance,backend=args.backend,
        settings=vars(args),observability='full',durations='fixed seconds',unexpected_events=False,
        input_adapter_sha256=input_fingerprint(),
        upstream_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',decisions=[])
    begin=time.monotonic();planner=None
    def save():
        report['elapsed_seconds']=time.monotonic()-begin
        temp=output/'result.tmp';temp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');temp.replace(output/'result.json')
    try:
        finite,reference,payload=model if model is not None else prepared(args.domain,args.instance)
        if args.backend in ('cpp','parity'):report['native_build']=native_fingerprint()
        import numpy as np
        np.random.seed(args.seed);random.seed(args.seed)
        report.update(preprocessing_seconds=time.monotonic()-begin if preparation_seconds is None else preparation_seconds,
            common_input_sha256=hashlib.sha256(payload.encode()).hexdigest(),
            source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'benchmark/01_offline'/{'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler','05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[args.domain]/'domain.pddl',ROOT/'benchmark/01_offline'/{'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler','05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[args.domain]/'instance'/f'{args.instance}.pddl')},
            ground_actions=len(finite.physical.actions),action_variants=len(finite.variants),snap_actions=len(finite.actions),facts=len(finite.fact_order),
            adapter='shared finite Boolean quantities, public calendar initialization, seconds-valued PTRPG, 1ms dispatch separation, idle goals')
        report['status']='input_prepared';(output/'plan.txt').write_text('');save()
        if args.backend=='parity':
            cpp=NativeSession(payload,args.seed);planner=cpp
            py=python_session(finite,reference)
            for step in range(args.parity_steps):
                a,b=py.snapshot(),cpp.snapshot()
                assert upstream.equivalent(a,b),('snapshot',step,a,b)
                if a['terminal']:break
                a=py.decide(depth=args.depth,iterations=args.iterations,selection=args.selection,details=True)
                b=cpp.decide(depth=args.depth,iterations=args.iterations,selection=args.selection,details=True)
                for key in ('action','iterations','root_visits','actions'):
                    assert upstream.equivalent(a[key],b[key]),('decision',step,key,a[key],b[key])
                if a['action']<0:break
                a,b=py.apply(a['action']),cpp.apply(b['action'])
                assert upstream.equivalent(a,b),('apply',step,a,b)
                report['decisions'].append(dict(step=step,matched=True))
                save()
            report['status']='matched_prefix';save();return
        initialization_begin=time.monotonic()
        planner=NativeSession(payload,args.seed) if args.backend=='cpp' else python_session(finite,reference)
        report['backend_initialization_seconds']=time.monotonic()-initialization_begin
        start=time.monotonic();opened={};started=[]
        report['status']='running'
        def timeout(_signal,_frame):raise TimeoutError('whole decision wall deadline')
        signal.signal(signal.SIGALRM,timeout)
        for step in range(args.max_steps):
            epoch=time.monotonic();deadline=min(epoch+args.decision_limit,start+args.episode_limit)
            if deadline<=epoch:report['status']='episode_time_limit';break
            if args.backend=='cpp':planner.deadline=deadline
            signal.setitimer(signal.ITIMER_REAL,max(.001,deadline-time.monotonic()))
            try:
                before=planner.snapshot()
                if before['terminal'] and not opened:
                    report.update(status='solved',makespan=before['end_time']);break
                choice=planner.decide(depth=args.depth,selection=args.selection,
                    seconds=min(args.search_time,max(.001,deadline-time.monotonic()-.01)),details=True)
                if choice['action']<0:
                    report.update(status='search_failed',reason='No executable action selected by the current TP-MCTS tree',final_state=before,final_choice=choice);break
                applied=planner.apply(choice['action'])
                snap=finite.actions[choice['action']];stage,name=snap.name.split('_',1);v=finite.by_name[name]
                if not v.calendar:
                    if stage=='start':
                        action=finite.physical.actions[v.original]
                        opened[name]=applied['native_time']
                        row=dict(start=applied['native_time'],end=applied['native_time']+v.duration/finite.scale,
                            action=action.schema,arguments=list(action.arguments),robot=action.robot,id=v.original)
                        started.append(row)
                        with (output/'plan.txt').open('a') as f:f.write(f'{row["start"]:.6f}: ({action.schema} {" ".join(action.arguments)}) [{v.duration/finite.scale:.6f}]\n')
                    else:
                        actual_start=opened.pop(name)
                        assert abs(applied['native_time']-actual_start-v.duration/finite.scale)<1e-6
                elapsed=time.monotonic()-epoch
                report['decisions'].append(dict(step=step,action=snap.name,model_time=applied['native_time'],wall_seconds=elapsed,iterations=choice['iterations']))
            except TimeoutError:
                report.update(status='episode_time_limit' if deadline==start+args.episode_limit else 'decision_timeout',
                    timeout_wall_seconds=time.monotonic()-epoch,timeout_step=step,
                    reason='Episode computation budget exhausted' if deadline==start+args.episode_limit else 'Whole decision exceeded 5-second response limit');break
            finally:signal.setitimer(signal.ITIMER_REAL,0)
            save()
        else:report['status']='step_limit'
        report.update(search_wall_seconds=time.monotonic()-start,started_actions=started,
            max_decision_seconds=max([r['wall_seconds'] for r in report['decisions']]+[report.get('timeout_wall_seconds',0)]))
        report.setdefault('final_state',before)
        if report['status']=='solved':
            from python.validation.online_validation import validate
            from validate_fo_plan import replay
            report['validation']=validate(finite.physical,started)
            report['independent_replay']=replay(ROOT/'benchmark/01_offline'/{'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler','05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[args.domain]/'domain.pddl',ROOT/'benchmark/01_offline'/{'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler','05_barman_fo':'03_barman','06_cafe_fo':'04_cafe'}[args.domain]/'instance'/f'{args.instance}.pddl',output/'plan.txt')
            if not report['validation']['valid']:report['status']='invalid_execution'
    except Exception as error:
        import traceback
        traceback.print_exc();report.update(status='execution_error',reason=f'{type(error).__name__}: {error}')
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        if planner is not None:planner.close()
        save()


def pair_worker(args):
    """Prepare once; fork isolated backends without pickling UP's cyclic model."""
    output=Path(args.output);output.mkdir(parents=True,exist_ok=True)
    (output/'preparation.json').write_text(json.dumps(dict(status='preparing'))+'\n')
    def alarm(_signal,_frame):raise TimeoutError('Common FO preparation budget exhausted')
    signal.signal(signal.SIGALRM,alarm)
    begin=time.monotonic()
    try:
        signal.setitimer(signal.ITIMER_REAL,args.preparation_limit)
        def progress(details):
            (output/'preparation_stage.json').write_text(json.dumps(dict(details,elapsed_seconds=time.monotonic()-begin),indent=2)+'\n')
        model=prepared(args.domain,args.instance,progress)
    except Exception as error:
        signal.setitimer(signal.ITIMER_REAL,0)
        import traceback
        traceback.print_exc()
        status='preprocessing_timeout' if isinstance(error,TimeoutError) else 'preprocessing_error'
        detail=dict(status=status,reason=f'{type(error).__name__}: {error}',preprocessing_seconds=time.monotonic()-begin)
        stage=output/'preparation_stage.json'
        if stage.exists():detail.update(json.loads(stage.read_text()))
        (output/'preparation.json').write_text(json.dumps(detail,indent=2)+'\n')
        for backend in args.pending_backends:
            folder=output/backend;folder.mkdir(exist_ok=True)
            (folder/'result.json').write_text(json.dumps(dict(detail,domain=args.domain,instance=args.instance,backend=backend,decisions=[]),indent=2)+'\n')
        return
    finally:signal.setitimer(signal.ITIMER_REAL,0)
    prep_seconds=time.monotonic()-begin
    (output/'preparation.json').write_text(json.dumps(dict(status='prepared',preprocessing_seconds=prep_seconds,
        common_input_sha256=hashlib.sha256(model[2].encode()).hexdigest(),action_variants=len(model[0].variants),snap_actions=len(model[0].actions)),indent=2)+'\n')
    print('PREPARED',args.domain,args.instance,round(prep_seconds,2),flush=True)
    context=multiprocessing.get_context('fork')
    for backend in args.pending_backends:
        child_args=copy.copy(args);child_args.backend=backend;child_args.output=str(output/backend)
        folder=Path(child_args.output);folder.mkdir(exist_ok=True)
        def execute():
            with (folder/'stdout.log').open('w') as log:
                os.dup2(log.fileno(),1);os.dup2(log.fileno(),2)
                worker(child_args,model,prep_seconds)
        child=context.Process(target=execute)
        print('START',args.domain,args.instance,backend,flush=True)
        worker_started=time.monotonic()
        child.start()
        try:
            child.join(args.episode_limit+45)
            if child.is_alive():
                child.terminate();child.join(2)
                if child.is_alive():child.kill();child.join()
                path=folder/'result.json';detail=json.loads(path.read_text()) if path.exists() else {}
                detail.update(status='worker_time_limit',reason='Backend exceeded episode and initialization budget',
                    last_checkpoint_elapsed_seconds=detail.get('elapsed_seconds'),elapsed_seconds=time.monotonic()-worker_started)
                path.write_text(json.dumps(detail,indent=2)+'\n')
        except KeyboardInterrupt:
            child.terminate();child.join(2)
            if child.is_alive():child.kill();child.join()
            raise
        path=folder/'result.json';detail=json.loads(path.read_text()) if path.exists() else dict(status='process_failed',exit_code=child.exitcode)
        if not path.exists():path.write_text(json.dumps(detail,indent=2)+'\n')
        print('END',args.domain,args.instance,backend,detail['status'],len(detail.get('decisions',[])),flush=True)


def write_report(output,summary):
    runs=summary['runs'];lookup={(r['domain'],r['instance'],r['backend']):r for r in runs}
    if summary['settings']['parity_only']:
        lines=['# FO 공통 어댑터의 초기 결정 대조','','같은 Boolean 모델·초 단위 PTRPG·달력 초기화·1ms 실행 간격을 양쪽에 적용했다. 상태·후보 방문/가치/시간 구간·확률 결과별 하위 상태·전이를 대조한다. 이 기록은 초기 접두부 대조이며 전체 목표 달성 실험이 아니다.','','| 도메인 | 입력 | 결과 | 일치한 결정 |','|---|---|---|---|']
        for r in runs:lines.append(f'| {r["domain"]} | {r["instance"]} | {r["status"]} | {r["decision_count"]} |')
        (output/'REPORT.md').write_text('\n'.join(lines)+'\n');return
    lines=['# Tomato / Butler FO: C++와 원본 Python 비교','','PO는 drafts의 명세/관측 계약 초안이며 실행 가능한 PO planner는 아직 없다. 이 실험은 두 FO 도메인의 현재 PDDL을 사용한다. 원본 C_MCTS·MDP·PTRPG 파일은 수정하지 않고, 양쪽에 공통 수량/달력/시간 표현 어댑터를 적용했다.','','고정 목표·고정 duration·돌발 이벤트 없음·rootInterval·깊이 '+str(summary['settings']['depth'])+'·결정당 검색 '+str(summary['settings']['search_time'])+'초·응답 한도 '+str(summary['settings']['decision_limit'])+'초·에피소드 '+str(summary['settings']['episode_limit'])+'초·seed '+str(summary['settings']['seed'])+'. CPU 2개·메모리/주소 공간 12GiB. 공통 입력 준비는 별도 '+str(summary['settings'].get('preparation_limit',300))+'초 한도다. 단일 실행이며 성공률 통계가 아니다. 검색 중 모델 시간은 원본처럼 정지한다.','','| 도메인 | 입력 | C++ | 원본 Python | 공통 준비 | 동일 입력 해시 |','|---|---|---|---|---|---|']
    for domain in summary['settings']['domains']:
        for instance in summary['settings']['instances']:
            pair=[lookup.get((domain,instance,b)) for b in ('cpp','python')]
            cells=[]
            for r,b in zip(pair,('cpp','python')):
                if r is None:cells.append('대기');continue
                text=f'{r["status"]} · {r.get("decision_count",0)}결정'
                if r.get('search_wall_seconds') is not None:text+=f' · 탐색/실행 {r["search_wall_seconds"]:.2f}초'
                cells.append(f'[{text}]({domain}/{instance}/{b}/result.json)')
            equal='확인' if all(pair) and pair[0].get('common_input_sha256')==pair[1].get('common_input_sha256') and pair[0].get('common_input_sha256') else '미확인'
            values=[r['preprocessing_seconds'] for r in pair if r and r.get('preprocessing_seconds') is not None]
            preparation=f'{max(values):.2f}초' if values else '대기'
            lines.append('| '+' | '.join([domain,instance,*cells,preparation,equal])+' |')
    lines.extend(['','`search_failed`: 이번 실행 상태에서 TP-MCTS가 실행할 행동을 선택하지 못함. `episode_time_limit`: 300초 에피소드 계산 예산 소진. `decision_timeout`: 단일 결정 5초 응답 한도. `preprocessing_timeout`: 공통 모델 준비 한도 초과로 양쪽 탐색 미실행. 시간/탐색 실패는 해가 없다는 증명이 아니다.','','`solved`는 원본 PDDL 자체 검사와 독립 재생을 통과해야 한다. 원본은 수량·TIL·소수 duration PDDL을 직접 읽는 실행 경로가 없어 공통 표현 어댑터를 사용했다. Python의 내부 STN은 정수 밀리초, MCTS/PTRPG에 보이는 시각과 duration은 C++와 동일한 초다. 휴리스틱 공식·UCT·보상·backup은 변경하지 않았다.','','공통 입력 SHA-256은 같은 Boolean 수량 변환·TIL·종료 idle 조건의 일치를 확인한다. 원본 PDDL 대비 확장된 입력이므로 OPTIC의 탐색시간과 직접 비교하지 않는다. 동일 wall-time은 동일 반복 수를 뜻하지 않으며, 실행 속도 차이로 난수 소비와 선택 경로가 달라질 수 있다. 같은 고정 반복 수의 차등 검사와 구분한다.','','토마토 p1·p2는 각 backend가 독립 준비한 최초 완료 결과를 보존했다. 이후 입력은 공통 모델을 한 번 준비하고 fork로 분리하여 실행한다. UP 모델의 순환 참조 때문에 pickle 캐시는 사용하지 않는다. 표의 공통 준비는 한 입력의 두 준비 기록 중 큰 값이고 탐색/실행 시간에서 제외했다. 원본 snapshot 커밋: `b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239`.'])
    lines.extend(['','입력 준비 비용을 줄이기 위해 원본 mutex pass의 행동/객체 이름을 인덱싱하고, 변하지 않는 원본 효과 목록을 캐시했다. 원본 mutex 판정 규칙은 그대로 호출한다. 준비 구현을 단계적으로 최적화했으므로 행 사이의 준비 시간은 통제된 속도 비교가 아니다. 자세한 소스·검사 근거는 [audit.json](audit.json)에 기록했다.','','실패한 실행의 `plan.txt`는 부분 실행 기록이며 완성된 유효 계획이 아니다. [현재 PDDL에 대한 기존 OPTIC p1 계획 재생](existing_optic_p1_replay.json)은 두 도메인 모두 통과했다. 이는 TP-MCTS 성공 기록에 포함하지 않는다. [PO 초안 검사](po_draft_contracts.json)는 관측 계약만 검사하며 PO 플래너 실행 결과가 아니다.'])
    if (output/'stn_numeric_diagnosis.json').exists():
        lines[2:2]=['**이 폴더에는 수정 전 C++ STN 수치 오류 재현 자료도 보관되어 있다.** 당시 집사 p1은 같은 고정 8회 검색으로 6결정까지 일치한 뒤, C++의 다음 검색이 worker 345초 한도까지 돌아오지 않았다. 원본 Python의 해당 검색은 약 1.45초에 끝났다. 아래 표의 각 실행 버전은 개별 result.json의 native_build와 해당 실험의 audit.json을 따른다. 과거 재현 자료만으로 현재 바이너리의 오류 여부를 판정하지 않는다.','']
        lines.extend(['','추가 고정 반복 대조: [두 p1의 초기 16결정 검사](../compare__e9cb1oe/REPORT.md). 토마토는 16결정 일치, 집사는 6결정 일치 후 C++ 응답 정지로 외부 worker 한도에 걸렸다.','',
            '[디버거 스택](stall_stack.log)에서 `STN::upper`의 큐 갱신 반복을 확인했다. [정지한 22노드·100간선 그래프](stalled_stn_graph.json)를 저장했고, [정확 유리수 및 정수 밀리초 대조](stn_numeric_diagnosis.json)에서 원인을 확인했다. 의도한 `180.003 - 120.003 - 60 = 0` 순환이 이진 부동소수점 간선으로는 `-1/70368744177664`가 된다. 같은 간선을 정수 밀리초로 표현하면 음수 순환이 없고 2회 완화 순회 후 종료한다. 이 문제는 휴리스틱 추가가 아니라 C++ 시간 표현의 수치 오류다. 모든 시간 초과 사례가 같은 원인이라고 확정한 것은 아니다.','',
            '재현 입력: [원본 Python의 7개 고정 반복 결정](butler_p1_8iter_python.json), [동일 C++ 프로토콜 입력](butler_p1_8iter_repro.in), [GDB 그래프 추출 스크립트](inspect_stall.gdb). 오류 재현 당시 C++ 코어는 미수정 상태였다. 이 자료와 수정 후의 실행 결과는 구분한다.'])
        audit_path=output/'audit.json'
        if audit_path.exists():
            followup=json.loads(audit_path.read_text()).get('followup_fix_report')
            if followup:lines.extend(['',f'후속 수정과 검증: [STN 수치 오류 수정]({followup}).'])
    lines.extend(['','| 입력 | 원래 ground 행동 | 유한 수량 변환 후 행동 | start/end 행동 | 상태 명제 |','|---|---|---|---|---|'])
    for domain in summary['settings']['domains']:
        for instance in summary['settings']['instances']:
            path=output/domain/instance/'cpp/result.json'
            if path.exists():
                data=json.loads(path.read_text())
                lines.append('| '+' | '.join([domain+'/'+instance,*[str(data.get(k,'—')) for k in ('ground_actions','action_variants','snap_actions','facts')]])+' |')
    (output/'REPORT.md').write_text('\n'.join(lines)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--worker',action='store_true');p.add_argument('--domain');p.add_argument('--instance')
    p.add_argument('--pair-worker',action='store_true');p.add_argument('--resume',action='store_true')
    p.add_argument('--pending-backends',nargs='+',default=['cpp','python'])
    p.add_argument('--preparation-limit',type=float,default=300)
    p.add_argument('--backend',choices=['cpp','python','parity'])
    p.add_argument('--domains',nargs='+',default=['01_tomato_fo','02_butler_fo'])
    p.add_argument('--instances',nargs='+',default=['p1','p2','p3','p4','p5'])
    p.add_argument('--search-time',type=float,default=1);p.add_argument('--depth',type=int,default=40)
    p.add_argument('--selection',choices=['avg','rootInterval','max'],default='rootInterval')
    p.add_argument('--decision-limit',type=float,default=5);p.add_argument('--episode-limit',type=float,default=300)
    p.add_argument('--max-steps',type=int,default=1000);p.add_argument('--seed',type=int,default=0)
    p.add_argument('--iterations',type=int,default=8);p.add_argument('--parity-steps',type=int,default=4)
    p.add_argument('--parity-only',action='store_true');p.add_argument('--output')
    args=p.parse_args()
    if args.worker:worker(args);return
    if args.pair_worker:pair_worker(args);return
    base=ROOT/'results/tp_mcts_fo_comparison';base.mkdir(parents=True,exist_ok=True)
    output=Path(args.output) if args.output else Path(tempfile.mkdtemp(prefix='compare_',dir=base));output.mkdir(parents=True,exist_ok=True)
    summary=dict(settings=vars(args),runs=[])
    print('Results:',output,flush=True)
    affinity=sorted(os.sched_getaffinity(0))[:2]
    def limits():
        os.sched_setaffinity(0,affinity);resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3))
    if not args.parity_only:
        binary_sha256=native_fingerprint()['binary_sha256']
        for domain in args.domains:
            for instance in args.instances:
                pair=output/domain/instance;pair.mkdir(parents=True,exist_ok=True)
                pending=[]
                for backend in ('cpp','python'):
                    path=pair/backend/'result.json'
                    valid=False
                    if args.resume and path.exists():
                        result=json.loads(path.read_text())
                        valid=reusable_result(result,args,binary_sha256)
                    if not valid:pending.append(backend)
                if pending:
                    command=[sys.executable,'-B',__file__,'--pair-worker','--domain',domain,'--instance',instance,'--output',str(pair),'--pending-backends',*pending]
                    for key in ('search_time','depth','selection','decision_limit','episode_limit','max_steps','seed','preparation_limit'):
                        command.extend(['--'+key.replace('_','-'),str(getattr(args,key))])
                    print('PREPARE',domain,instance,flush=True)
                    with (pair/'pair.log').open('w') as log:
                        process=subprocess.Popen(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,preexec_fn=limits,start_new_session=True,
                            env={**os.environ,'PYTHONHASHSEED':'0','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
                        try:process.wait(timeout=args.preparation_limit+len(pending)*(args.episode_limit+50)+30)
                        except (subprocess.TimeoutExpired,KeyboardInterrupt):
                            os.killpg(process.pid,signal.SIGTERM)
                            try:process.wait(timeout=2)
                            except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
                            raise
                for backend in ('cpp','python'):
                    path=pair/backend/'result.json';r=json.loads(path.read_text()) if path.exists() else dict(status='process_failed')
                    if r.get('status') in ('running','input_prepared'):r.update(status='process_failed',reason='Worker exited without a completed result')
                    record={k:r.get(k) for k in ('status','reason','elapsed_seconds','search_wall_seconds','makespan','max_decision_seconds','common_input_sha256','preprocessing_seconds','action_variants','snap_actions','facts')}
                    record.update(domain=domain,instance=instance,backend=backend,decision_count=len(r.get('decisions',[])))
                    summary['runs'].append(record)
                    print('RESULT',domain,instance,backend,record['status'],record['decision_count'],flush=True)
                (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');write_report(output,summary)
        return
    for domain in args.domains:
        for instance in args.instances:
            for backend in (['parity'] if args.parity_only else ['cpp','python']):
                destination=output/domain/instance/backend;destination.mkdir(parents=True,exist_ok=True)
                command=[sys.executable,'-B',__file__,'--worker','--domain',domain,'--instance',instance,'--backend',backend,'--output',str(destination)]
                for key in ('search_time','depth','selection','decision_limit','episode_limit','max_steps','seed','iterations','parity_steps'):
                    command.extend(['--'+key.replace('_','-'),str(getattr(args,key))])
                print('START',domain,instance,backend,flush=True)
                with (destination/'stdout.log').open('w') as log:
                    worker_started=time.monotonic()
                    process=subprocess.Popen(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,preexec_fn=limits,start_new_session=True,
                        env={**os.environ,'PYTHONHASHSEED':'0','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
                    try:process.wait(timeout=max(120,args.episode_limit+45))
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid,signal.SIGTERM)
                        try:process.wait(timeout=2)
                        except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
                        path=destination/'result.json';r=json.loads(path.read_text()) if path.exists() else {}
                        r.update(status='worker_time_limit',reason='Supervisor wall-time limit exceeded',
                            last_checkpoint_elapsed_seconds=r.get('elapsed_seconds'),elapsed_seconds=time.monotonic()-worker_started)
                        path.write_text(json.dumps(r)+'\n')
                path=destination/'result.json';r=json.loads(path.read_text()) if path.exists() else dict(status='process_failed')
                record={k:r.get(k) for k in ('status','reason','elapsed_seconds','makespan','max_decision_seconds','common_input_sha256','preprocessing_seconds','action_variants','snap_actions','facts')}
                record.update(domain=domain,instance=instance,backend=backend,decision_count=len(r.get('decisions',[])))
                summary['runs'].append(record);(output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
                write_report(output,summary)
                print('END',domain,instance,backend,record['status'],record['decision_count'],flush=True)


if __name__=='__main__':main()
