#!/usr/bin/env python3
"""Stream a native C++ JSONL trace; do not rerun search or infer unvisited branches."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


def analyze(folder):
    folder=Path(folder).resolve()
    symbols=json.loads((folder/'native_symbols.json').read_text())
    meta={r['id']:r for r in symbols['snap_meta']}
    trace=folder/'native_trace.jsonl'
    output=folder/'trace_analysis';output.mkdir(exist_ok=True)
    decisions={};counts=Counter();pending_deadlines={};parents={};nodes={}
    root_pending={};current=None;request=None;expected_sequence=0
    overruns=0;positive_overruns=0;positive_deadends=0;examples=[];deadend_examples=[]
    actual=[]
    def label(a):
        if a is None or a<0:return 'no action'
        row=meta[a]
        return f"{row['stage']} {row['action']} {' '.join(row['arguments'])}".strip()
    def root_action(node):
        seen=set()
        while node in parents and node not in seen:
            seen.add(node);parent,action=parents[node]
            if parent==1:return action
            node=parent
        return None
    with trace.open() as source,(output/'temporal_overruns.jsonl').open('w') as violations:
        for line_number,line in enumerate(source,1):
            r=json.loads(line)
            if r['seq']!=expected_sequence:raise ValueError(f'Trace sequence gap at line {line_number}')
            expected_sequence+=1;event=r['event'];counts[event]+=1;decision=r['decision']
            if event=='session_ready':
                pending_deadlines={p['action']:meta[p['action']]['duration'] for p in r['stn']['pending']}
            elif event=='decision_begin':
                parents={};nodes={};request=None;current=None
                root_pending={p['action']:(p['start_event'],p['end_event']) for p in r['stn']['pending']}
                decisions[decision]=dict(decision=decision,chosen=None,action=None,time=None,
                    iterations=None,root_candidates=0,root_stn_rejections=[],
                    ptrpg_evaluations=0,positive_ptrpg=0,positive_overruns=0,
                    positive_dead_end_evaluations=0,root_values=[])
            elif event=='node_begin':nodes[r['node']]=0
            elif event=='candidate_accepted':
                nodes[r['node']]+=1
                if r['node']==1:decisions[decision]['root_candidates']+=1
            elif event=='candidate_stn_rejected' and r['node']==1:
                decisions[decision]['root_stn_rejections'].append(dict(action=r['action'],name=label(r['action'])))
            elif event=='outcome_branch':parents[r['child']]=(r['node'],r['action'])
            elif event=='heuristic_request':request=r
            elif event=='ptrpg_begin':
                fixed={}
                for p in r['pending_stn']['pending']:
                    action=p['action']
                    if (root_pending.get(action)==(p['start_event'],p['end_event'])
                            and action in pending_deadlines):fixed[action]=pending_deadlines[action]
                current=dict(evaluation=r['evaluation'],request=request,fixed=fixed,violations=[])
            elif event=='ptrpg_apply' and current and r['phase']=='first':
                action=r['action'];bound=current['fixed'].get(action)
                if bound is not None and r['time'] is not None and r['time']>bound+1e-8:
                    current['violations'].append(dict(action=action,name=label(action),
                        fixed_end=bound,relaxed_end=r['time'],excess_seconds=r['time']-bound,
                        trace_seq=r['seq']))
            elif event=='ptrpg_end':
                row=decisions[decision];row['ptrpg_evaluations']+=1
                positive=r['value'] is not None and r['value']>0
                row['positive_ptrpg']+=int(positive)
                req=current['request'];action=root_action(req['node']) if req else None
                if req and req['node']==1:action=req.get('action')
                for violation in current['violations']:
                    record=dict(decision=decision,iteration=r['iteration'],evaluation=r['evaluation'],
                        node=req['node'] if req else None,root_action=action,
                        root_action_name=label(action),value=r['value'],**violation)
                    violations.write(json.dumps(record,ensure_ascii=False)+'\n');overruns+=1
                    if positive:
                        positive_overruns+=1;row['positive_overruns']+=1
                        if len(examples)<20:examples.append(record)
                if positive and req and req.get('context')=='leaf' and nodes.get(req['node'])==0:
                    row['positive_dead_end_evaluations']+=1;positive_deadends+=1
                    if len(deadend_examples)<20:deadend_examples.append(dict(decision=decision,
                        iteration=r['iteration'],node=req['node'],value=r['value'],
                        root_action=action,root_action_name=label(action)))
                current=None
            elif event=='decision_end':
                row=decisions[decision];row.update(chosen=r['chosen'],action=label(r['chosen']),iterations=r['iterations'],
                    root_values=[dict(action=a['action'],name=label(a['action']),**a['stats']) for a in r['candidates']])
            elif event=='execute_end':
                a=meta[r['action']];time=r['time']['value']
                decisions[decision]['time']=time
                actual.append(dict(step=r['step'],decision=decision,action=label(r['action']),time=time))
                if a['stage']=='start':pending_deadlines[a['pair']]=time+a['duration']
                else:pending_deadlines.pop(a['id'],None)
    result_file=folder/'result.json'
    runtime=json.loads(result_file.read_text()) if result_file.exists() else {}
    summary=dict(events=dict(counts),trace_rows=expected_sequence,trace_bytes=trace.stat().st_size,
        scope='Every recorded explored branch; unvisited theoretical branches are not enumerated. No event sampling.',
        runtime_status=runtime.get('status'),settings=runtime.get('settings'),
        diagnostic_timing='File I/O counts against time limits; fixed iterations are needed for tracing parity.',
        decisions=list(decisions.values()),executions=actual,
        ptrpg_fixed_end_overruns=overruns,positive_fixed_end_overruns=positive_overruns,
        positive_dead_end_evaluations=positive_deadends,
        overrun_examples=examples,dead_end_examples=deadend_examples)
    (output/'analysis.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    lines=['# C++ TP-MCTS 분기 로그 분석','',
        f"실행 상태: `{runtime.get('status')}`. 결정 {len(decisions)}개, 실제 snap 실행 {len(actual)}개, 로그 {expected_sequence:,}행.",'',
        '기록된 모든 탐색 분기를 읽었으며 이벤트를 샘플링하지 않았다. 고정 반복 계측 실행은 시간 예산 성능 실험과 구분한다.','',
        '| 검사 | 건수 |','|---|---:|',
        f'| PTRPG가 이미 고정된 종료 시각을 넘겨 적용한 end | {overruns} |',
        f'| 위 종료 시각 위반을 포함하면서 양의 평가를 반환 | {positive_overruns} |',
        f'| 실제 다음 후보가 0개인 새 leaf에 양의 평가를 반환 | {positive_deadends} |','',
        '종료 시각 위반은 결정 시작 때 이미 실행 중이었고, 동일한 STN 이벤트가 해당 평가에도 남아 있는 행동만 집계한다. '
        '미확정된 가상 행동의 lower bound를 마감으로 간주하지 않는다. 상세 사례 전체는 `temporal_overruns.jsonl`에 기록한다.','',
        '| 결정 | 실제 선택 | 시각(초) | 반복 | root 후보 | root STN 탈락 | 양의 PTRPG | 양의 종료 시각 위반 |','|---:|---|---:|---:|---:|---:|---:|---:|']
    for d in decisions.values():
        at='—' if d['time'] is None else f"{d['time']:.6f}"
        lines.append(f"| {d['decision']} | {d['action']} | {at} | {d['iterations']} | {d['root_candidates']} | {len(d['root_stn_rejections'])} | {d['positive_ptrpg']} | {d['positive_overruns']} |")
    (output/'analysis.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({k:summary[k] for k in ('runtime_status','trace_rows','trace_bytes',
        'ptrpg_fixed_end_overruns','positive_fixed_end_overruns','positive_dead_end_evaluations')},ensure_ascii=False))
    print(output/'analysis.md')
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,help='FO instance result directory containing native_trace.jsonl and native_symbols.json')
    analyze(parser.parse_args().folder)
