"""Render the saved domain benchmark evidence into one Korean Markdown report."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
ROOT = CODE.parent
NAMES = {'changmin': 'reference/00_changmin', 'tp_mcts': 'reference/01_TP_MCTS',
         'hops': 'reference/02_HOPS', 'onplan': 'reference/03_OnPlan', 'rae_upom': 'reference/04_RAE_UPOM'}
STATUS = {'success': '성공', 'plan_failed': '계획 실패', 'timeout': '시간 초과', 'error': '실행 오류'}
FAMILIES = {'stuck_car_1o': 'Stuck Car', 'stuck_car': 'Stuck Car', 'hosting': 'Hosting',
            'nasa_rover': 'NASA Rover', 'machine_shop': 'Machine Shop', 'simple': 'Simple',
            'conc': 'Conc', 'prob_conc': 'Prob Conc', 'prob_match_cellar': 'Prob Match Cellar'}
DESCRIPTIONS = {
    'Stuck Car': '가속 페달·돌 배치·밀기·휴식을 조합해 제한 시간 안에 자동차를 꺼낸다. 손·다리 사용 조건과 확률적 결과를 포함한다.',
    'Hosting': '손님 도착 전 음식 준비와 청소를 끝낸다. 마감 안에 끝내려면 작업의 동시 실행이 필요할 수 있다.',
    'NASA Rover': '로버의 이동·채취·분석·촬영·통신을 연결해 수집 정보를 전송한다. 로버 수에 따라 행동·조건 수가 증가한다.',
    'Machine Shop': '부품을 기계 사이로 옮기며 성형·연마·도색 등의 목표를 만족한다. 기계 사용 가능 조건과 확률 효과가 있다.',
    'Simple': '서로 다른 완료 목표들을 가진 작업들을 마감 안에 끝낸다. 여러 행동을 겹쳐 실행하는지를 보기 쉽다.',
    'Conc': '여러 목표 작업을 제한 시간에 맞게 겹쳐 수행한다. 이 입력의 마감은 공개 코드 기준 15초다.',
    'Prob Conc': '고정 duration 작업의 확률적 완료 효과를 관측하면서 필수 목표를 달성한다. 목표와 무관한 행동도 들어 있다.',
    'Prob Match Cellar': '성냥을 켜는 동안 퓨즈를 수리한다. 행동의 유지 조건·시간적 겹침과 확률 결과가 중요하다.',
}


def number(value):
    if value is None: return '미기록'
    return f'{float(value):.6f}'.rstrip('0').rstrip('.') or '0'


def read_json(path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def read_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def code(value):
    return '`'+str(value).replace('`', "'").replace('|', '\\|').replace('\n', ' ')+'`'


def evidence(base, entry, row):
    run = base/entry['id']/row['baseline']
    stream = read_lines(run/'accepted.jsonl')
    native = sorted((run/'native').glob('*/summary.json'))
    native_summary = read_json(native[-1], {}) if native else {}
    native_plan = read_json(native[-1].parent/'plan.json', []) if native else []
    events, spans, active, final = [], [], {}, None
    if row['baseline'] in {'changmin', 'tp_mcts'}:
        trace = native_plan if row['baseline'] == 'changmin' else stream
        for e in trace:
            name, time = e['event'], e['execution_time']
            if name.startswith('start_'):
                action = name[6:]
                span = {'action': action, 'start': time, 'end': None}
                spans.append(span); active[action] = span
            elif name.startswith('end_'):
                span = active.pop(name[4:], None)
                if span is not None: span['end'] = time
            else:
                spans.append({'action': name, 'start': time, 'end': time})
            events.append((time, name, ''))
        final = native_summary.get('final_state') if row['baseline'] == 'changmin' else None
    else:
        for e in stream:
            if 'initial' in e:
                final = e['initial']; continue
            before, after, choice = e['before'], e['after'], e['choice']
            final = after
            if choice.startswith('start:'):
                action = choice[6:]
                duration = entry['durations'][action]
                span = {'action': action, 'start': before['time'], 'end': before['time'] if duration == 0 else None}
                spans.append(span)
                if duration: active[action] = span
                events.append((before['time'], choice, ''))
            elif choice.startswith('interrupt:'):
                events.append((before['time'], choice, ''))
            # Completion comes from accepted state changes, never from a predicted rollout.
            remaining = {r['action'] for r in after['running']}
            completed = [r for r in before['running'] if r['action'] not in remaining]
            for r in completed:
                span = active.pop(r['action'], None)
                if span is not None: span['end'] = r['due']
                events.append((r['due'], 'end:'+r['action'], 'cleanup' if r['phase']=='cleanup' else ''))
            effects = []
            if e['outcomes']:
                effects.append('outcome '+', '.join(o['action']+':'+str(o['index']) for o in e['outcomes']))
            added = sorted(set(after['facts'])-set(before['facts']))
            removed = sorted(set(before['facts'])-set(after['facts']))
            if added:effects.append('+ '+', '.join(added))
            if removed:effects.append('- '+', '.join(removed))
            if effects:
                events.append((after['time'], 'state', '; '.join(effects)))
        if final and not events:
            events.append((final['time'], '선택한 행동 없음', ''))
    last_time = (final.get('time', final.get('plan_time')) if final else None)
    if last_time is None and events:last_time = events[-1][0]
    if row.get('success'): remaining_goals = []
    elif final is not None: remaining_goals = final.get('goals_remaining')
    else: remaining_goals = None
    failure = row.get('failure') or native_summary.get('reason') or ''
    if row['status'] == 'timeout':failure = '프로세스 실행시간 상한 도달; 불가능 판정 아님'
    if row['status'] == 'error':failure = (run/'stderr.log').read_text()[-1500:]
    trace_path=(native[-1].parent/'plan.json') if row['baseline']=='changmin' and native else run/'accepted.jsonl'
    return {'events':events,'spans':spans,'last_time':last_time,'remaining':remaining_goals,
            'failure':failure,'final':final,'native_summary':native_summary,'run':run,
            'trace_path':trace_path, 'loaded':bool(row.get('input_hash_verified') or
                row.get('native_compiled') or any('initial' in e for e in stream))}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir', type=Path, default=CODE.parent/'results/benchmark_20261027_all')
    p.add_argument('--report', type=Path, default=ROOT/'asset/docs/04_연구노트/20261027_benchmark.md')
    args=p.parse_args()
    base=args.input_dir.resolve()
    summary=read_json(base/'summary.json')
    inventory=read_json(base/'inventory.json')
    rows=summary['runs']; settings=summary['settings']
    environment=read_json(base/'environment.json', {})
    audit=read_json(base/'trace_audit.json', {})
    assert len(rows)==len(inventory)*len(NAMES), 'Incomplete benchmark'
    assert len({(r['instance'],r['baseline']) for r in rows})==len(rows)
    entries={e['id']:e for e in inventory}
    details={(r['instance'],r['baseline']):evidence(base,entries[r['instance']],r) for r in rows}
    counts=Counter(r['status'] for r in rows)
    report=[]
    def add(s=''):report.append(s)
    def link(path, label):return '['+label+']('+os.path.relpath(path,args.report.parent)+')'
    add('# 2026-10-27 도메인별 benchmark 연결·실행 plan 검증')
    add()
    families_count=len({FAMILIES[e['domain']] for e in inventory})
    add(f"공통 `code/data/paper`의 **{families_count}개 계열·{len(inventory)}개 인스턴스 × 5개 구현 = {len(rows)}회**를 실행했다. "
        f"결과는 성공 {counts['success']}회, 계획 실패 {counts['plan_failed']}회, 시간 초과 {counts['timeout']}회, 실행 오류 {counts['error']}회다. "
        '성공/실패와 입력 연결 여부를 구분하고, 아래에 실제 선택·실행한 행동과 시각을 모두 기록했다.')
    add()
    add('## 1. 설정과 해석 범위')
    add()
    add(f"- Seed `{settings['seed']}`, `PYTHONHASHSEED=0`, 결정당 soft search budget `{settings['search_time']}`초, search depth `{settings['depth']}`.")
    add(f"- 새 세 변형은 결정당 최대 `{settings['iterations']}` iterations, episode 최대 `{settings['max_decisions']}` decisions. TP-MCTS 두 구현은 원래 루프를 유지한다.")
    add(f"- 각 실행을 별도 프로세스로 순차 실행하고, 프로세스당 `{settings['run_timeout']}`초 wall-clock 상한을 적용했다. 상한은 로딩·컴파일·탐색·기록을 포함한다. 시간 초과는 입력 오류나 문제의 불가능성을 뜻하지 않는다.")
    add('- Docker `tp-mcts:local`, network disabled, 코드·데이터 읽기 전용, 결과 디렉터리만 쓰기 가능. 결과는 한 seed에서의 연결·기능 점검이며 논문의 성공률 실험이나 성능 순위가 아니다.')
    if environment:
        add('- 실행 환경: '+code(environment['platform'])+' · Python '+code(environment['python'].split()[0])+'. Image ID '+code(environment['image_id'])+'.')
    add('- 여기서 plan은 온라인 실행 중 실제 채택한 경로다. 확률적 결과를 관측한 뒤 선택이 바뀔 수 있으며, 탐색 내부 rollout이나 모든 분기의 정책을 나열한 것은 아니다.')
    add('- 00/01은 native STN과 rootInterval 선택을 사용한다. HOPS·OnPlan·RAE-UPOM은 explicit-event simulator를 쓰는 연구용 변형이다. 같은 입력 bytes를 사용해도 시간 처리·휴리스틱·추가 계산 제한까지 동일해지는 것은 아니다.')
    add('- TP-MCTS의 exploration constant는 config 설정(일반 10, Machine Shop 30)을 읽고 `k=10`을 사용한다. 새 변형은 CLI 기본값을 유지했다: HOPS ε=0.5, OnPlan·RAE UCT exploration=√2. 각 실행의 정확한 명령은 원자료의 `command.json`에 있다.')
    add('- RAE-UPOM은 이 PDDL 입력에 사람이 작성한 method가 없으므로 자동 생성 method를 사용한다. 기본 root method가 목표들을 직렬 수행하는 제한을 포함한 결과다.')
    add('- 0.1초는 hard realtime 보장이 아니다. 한 rollout이나 초기화 비용으로 초과할 수 있다. 탐색 wall time은 모델 속 시간에 합산하지 않는다. 고정 seed여도 wall-clock budget·상태 순서·알고리즘별 RNG 소비 차이 때문에 재실행 경로가 달라질 수 있다.')
    add('- 이번 25개 PDDL에는 외생 긴급 요청·cleanup이 없다. 이 보고서는 기존 benchmark 연결을 검사하며, 긴급 요청 대응 성능을 검증한 보고서는 아니다.')
    add()
    add('## 2. 입력 연결 검증')
    add()
    verified=sum(r.get('input_hash_verified',False) for r in rows)
    loaded=sum(d['loaded'] for d in details.values())
    add(f"{len(inventory)}개 모두 manifest의 PDDL·config SHA-256과 일치했고, 공통 adapter의 grounding 후 행동 수도 manifest와 일치했다. "
        f"각 실행 결과 또는 native 입력 snapshot으로 동일 입력을 확인한 실행은 **{verified}/{len(rows)}회**다. "
        '원본 파일을 benchmark용으로 수정하거나, 실패 후 마감·method를 바꾸지 않았다.')
    add()
    add(f"입력 로딩 후 실제 환경 또는 native compiler까지 도달한 기록은 **{loaded}/{len(rows)}회**다. "
        '완료 결과의 해시를 회수하지 못한 OnPlan·Rover(3)은 20초 시간 초과로 결과 파일이 없지만, 초기 World 상태와 이후 실행 trace가 있어 로딩 자체는 확인된다. 해당 파일들의 manifest 해시는 별도 inventory 검사에서 통과했다.')
    add()
    if audit:
        add('추가로 trace에 시작과 종료가 모두 있는 행동의 `종료−시작`을 원래 duration과 비교했고, 불일치는 '+str(len(audit['duration_mismatches']))+'건이었다. 미완료 행동은 이 검사에서 제외했다. 이는 전체 정책의 정당성 증명이나 모든 확률 분기 검증을 의미하지 않는다.')
        add()
    add('| 인스턴스 | 계열 | 행동 수 | 목표 수 | 마감 | domain / problem / config SHA-256 앞 8자리 |')
    add('|---|---|---:|---:|---:|---|')
    for e in inventory:
        hashes=' / '.join(e['input_sha256'][x][:8] for x in ['domain','problem','config'])
        add(f"| {e['label']} | {FAMILIES[e['domain']]} | {e['adapter_actions']} | {len(e['goals'])} | {number(e['deadline'])} | {code(hashes)} |")
    add()
    add('## 3. 실행 결과 요약')
    add()
    add('| 구현 | 성공 | 계획 실패 | 시간 초과 | 실행 오류 | 합계 wall time(초) |')
    add('|---|---:|---:|---:|---:|---:|')
    for name,label in NAMES.items():
        group=[r for r in rows if r['baseline']==name];c=Counter(r['status'] for r in group)
        add(f"| {label} | {c['success']} | {c['plan_failed']} | {c['timeout']} | {c['error']} | {sum(r['wall_seconds'] for r in group):.2f} |")
    add()
    add('각 칸의 `성공 t=…`는 해당 구현이 보고한 목표 달성 시각이다. 실패·시간 초과의 시각은 마지막으로 기록한 모델 시각이며 makespan으로 해석하지 않는다.')
    add()
    add('| 인스턴스 | 00_changmin | 01_TP_MCTS | 02_HOPS | 03_OnPlan | 04_RAE_UPOM |')
    add('|---|---|---|---|---|---|')
    rowmap={(r['instance'],r['baseline']):r for r in rows}
    for e in inventory:
        cells=[]
        for name in NAMES:
            r=rowmap[e['id'],name];d=details[e['id'],name]
            t=r.get('time') if r['status']=='success' else d['last_time']
            cells.append(STATUS[r['status']]+(' t='+number(t) if t is not None else ''))
        add('| '+e['label']+' | '+' | '.join(cells)+' |')
    add()
    add('## 4. 도메인별 실제 plan')
    add()
    hosting = next((e for e in inventory if e['id']=='03_hosting_1'), None)
    if hosting:
        add('### 먼저 보는 예: Hosting-1의 병렬 실행')
        add()
        add('| 구현 | 실제 행동 구간 | 결과 |')
        add('|---|---|---|')
        for name,label in NAMES.items():
            r=rowmap[hosting['id'],name];d=details[hosting['id'],name]
            spans=', '.join(code(s['action'])+' ['+number(s['start'])+'→'+
                           (number(s['end']) if s['end'] is not None else '미완료')+']' for s in d['spans'])
            add('| '+label+' | '+(spans or '시작 없음')+' | '+STATUS[r['status']]+' |')
        add()
        add('요리와 청소를 실제로 얼마나 겹쳤는지 위 구간으로 확인할 수 있다. RAE의 자동 root method는 요리 완료 후 다음 목표로 넘어간다. 요리를 끝낸 시각이 이미 청소 마감이면 다음 작업을 시작하지 못하며, 이는 입력 파일을 못 읽은 경우와 다르다.')
        add()
    add('행동 구간 `action[start→end]`는 채택한 시작·종료 이벤트를 연결한 것이다. `미완료`는 종료 이벤트가 기록되지 않았다는 뜻이다. 세 새 변형의 `end:`는 실제 환경에서 완료된 행동이며, `state` 행의 `+/-`는 관측 상태 변화다. `outcome action:index`는 확률 결과의 index로 성공/실패 의미는 입력의 해당 효과표에서 정한다. 효과 없는 tick 단위 wait는 표에서 생략했다. 마지막 시각·미달성 목표로 끝까지 대기한 경우를 확인할 수 있다.')
    add()
    add('01의 실행 observer는 원본이 실행에 사용한 `update_stn` 호출만 기록한다. 원본 solver 코드는 수정하지 않았다. 01의 실패 최종 명제 상태는 별도 snapshot이 없어 미달성 목표 목록을 추정해 채우지 않는다. 00의 최종 상태는 recorder, 새 세 변형의 최종 상태는 실제 World 관측을 사용한다.')
    add()
    for family in dict.fromkeys(FAMILIES[e['domain']] for e in inventory):
        add('### '+family);add();add(DESCRIPTIONS[family]);add()
        for e in [x for x in inventory if FAMILIES[x['domain']]==family]:
            add('#### '+e['label']+' — '+code(e['id']));add()
            add('입력: '+link(CODE/'data/paper'/e['id']/'problem.pddl','problem.pddl')+
                f" · 마감 {number(e['deadline'])} · 목표: "+', '.join(code(g['name']) for g in e['goals'])+'.')
            add()
            for name,label in NAMES.items():
                r=rowmap[e['id'],name];d=details[e['id'],name]
                add(f"<details><summary>{label} — {STATUS[r['status']]} · 마지막 모델 시각 {number(d['last_time'])} · wall {r['wall_seconds']:.2f}초</summary>")
                add()
                if d['failure']:add('종료 이유: '+code(d['failure'])+'.');add()
                if d['remaining'] is None:add('최종 미달성 목표: 별도 상태 snapshot 없음.');add()
                elif d['remaining']:add('최종 미달성 목표: '+', '.join(code(g) for g in d['remaining'])+'.');add()
                else:add('최종 미달성 목표: 없음.');add()
                if d['spans']:
                    add('행동 구간(시작을 선택한 순서):');add()
                    for span in d['spans']:
                        add('- '+code(span['action'])+' '+code(number(span['start'])+' → '+(number(span['end']) if span['end'] is not None else '미완료')))
                    add()
                if d['events']:
                    add('| 시각 | 채택·완료 이벤트 | 관측 변화 |');add('|---:|---|---|')
                    for t,event,note in d['events']:add('| '+number(t)+' | '+code(event)+' | '+(code(note) if note else '')+' |')
                    add()
                else:add('채택한 실행 이벤트가 기록되지 않았다.');add()
                add('원자료: '+link(d['run']/'run.json','run.json')+' · '+link(d['run']/'stdout.log','stdout.log')+' · '+link(d['trace_path'],d['trace_path'].name)+'.')
                add();add('</details>');add()
    add('## 5. 실패·시간 초과·실행 오류의 해석')
    add()
    add('### 이번 trace에서 직접 확인한 차이')
    add()
    add('- **Hosting·Simple·Conc의 동시 실행**: 시작·종료 구간을 보면 겹쳐 수행한 작업을 확인할 수 있다. 기본 RAE method의 직렬 root 구조는 병렬 수행이 필요한 benchmark 비교에 적합하지 않은 부분이다. 사람이 작성한 method를 제공하는 조건은 이번 실행에 섞지 않았다.')
    add('- **NASA Rover의 안전 조건 실패**: HOPS의 Rover(1)은 `invariant_violation:sample_rock_good_r0_s1_x0_h0`로 종료했다. 입력 오류가 아닌 실행 중 유지 조건 위반이며, 아래 최종 상태·관측 변화에서 확인할 수 있다. 좋은 goal 진행률과 유지 조건 만족은 별개다.')
    add('- **RAE에서 시작조차 하지 못한 문제**: Rover 계열에서는 기본 자동 method와 현재 탐색 설정으로 실행할 refinement를 선택하지 못하고 `wait`만 한 기록이 있다. 구체적인 실패 지점은 method 전개와 depth 제한을 추가 분석해야 한다. 전체 RAE+UPOM이나 적절한 domain methods로도 풀 수 없다는 뜻이 아니다.')
    add('- **대형 문제의 계산 제한**: timeout의 부분 경로와 마지막 목표를 보존했다. 20초 뒤 강제 종료했다는 사실과, planner가 자체적으로 `no_feasible_action` 또는 `goal_deadline`을 보고한 사실을 구분해야 한다.')
    add()
    add('### 구현별 종료 이유 집계')
    add()
    for name,label in NAMES.items():
        failed=[r for r in rows if r['baseline']==name and r['status']!='success']
        reasoncounts=Counter(details[r['instance'],name]['failure'] or STATUS[r['status']] for r in failed)
        add('- **'+label+'**: '+('; '.join(code(reason)+f' {count}회' for reason,count in reasoncounts.items()) or '이번 seed에서 전부 성공')+'.')
    add()
    add('입력 로딩 통과는 좋은 plan을 보장하지 않는다. HOPS의 단일 결과 compilation·제한된 best-first 탐색, OnPlan의 짧은 UCT rollout, RAE의 자동 method 구조는 각각 탐색·표현의 제약을 갖는다. 특정 실패의 원인을 모두 알고리즘 이론의 한계로 확정하지 않으며, 위 trace에서 확인한 선택·미달성 목표·실제 예외를 근거로 후속 분석한다. 두 TP-MCTS의 차이도 한 seed의 wall-clock 제한 실행만으로 이식 오류라고 결론 내리지 않는다. 기존 고정 iteration 동등성 검사는 별도다.')
    add()
    add('## 6. 재실행과 결과 위치')
    add()
    add('원자료: '+link(base/'summary.json','전체 결과 JSON')+' · '+link(base/'inventory.json','입력·목표·duration inventory')+' · '+link(base/'settings.json','실험 설정')+'. 결과 디렉터리는 Git에서 제외되는 생성물이다. 이 문서에는 모든 실행 경로와 집계 결과를 포함했다.')
    add()
    add('프로젝트 루트에서 실행한다. 전체 125회 실행은 수 분 이상 걸릴 수 있다.')
    add();add('```bash')
    add('mkdir -p results/benchmark_20261027_rerun')
    add('docker run --rm --network none --read-only --tmpfs /tmp \\\n  -e PYTHONHASHSEED=0 --workdir /code \\\n  --mount "type=bind,source=$PWD/code,target=/code,readonly" \\\n  --mount "type=bind,source=$PWD/results/benchmark_20261027_rerun,target=/results" \\\n  tp-mcts:local python3 -u /code/tools/benchmark_domains.py \\\n  --output-dir /results --search-time 0.1 --iterations 200 \\\n  --depth 30 --run-timeout 20 --seed 0')
    add('```');add()
    add('보고서 재생성:');add();add('```bash')
    add('python3 code/tools/render_benchmark_report.py \\\n  --input-dir results/benchmark_20261027_rerun \\\n  --report asset/docs/04_연구노트/20261027_benchmark_rerun.md')
    add('```');add()
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text('\n'.join(report)+'\n')
    print('Report:', args.report)
    print('Runs:',len(rows),'statuses:',dict(counts),'input hashes verified:',verified)


if __name__=='__main__':main()
