#!/usr/bin/env python3
"""Regenerate local reading inventory, provenance and BibLaTeX/CSV exports."""
import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
items=json.loads((ROOT/'_metadata/sources.json').read_text())
records={x['id']:x for x in json.loads((ROOT/'_metadata/downloads.json').read_text())}
labels={'00_Textbooks_and_Tutorials':'교재·강의·학위논문','01_Foundations_and_Formalisms':'기초와 형식화','02_Temporal_Planners':'대표 temporal planner','03_Online_Planning_and_Execution':'온라인 계획과 실행','04_Temporal_Uncertainty':'시간 불확실성과 실행 가능성','05_Partial_Observability':'부분 관측과 belief','06_Multi_Robot_Allocation_and_Scheduling':'멀티로봇 할당·스케줄링·능력','07_Household_and_Robot_Applications':'가사·로봇 적용 사례','08_Recent_Temporal_Numeric_Work':'최근 temporal-numeric 연구','09_Bounded_Continual_Robot_Planning':'운영시간·동적 업무·확률적 실행의 로봇 계획','11_Online_Stochastic_Exogenous_Planning':'확률적 행동 결과·온라인 탐색·외생 이벤트'}
available=sum(records.get(x['id'],{}).get('status')=='downloaded' for x in items)
checked=max((x.get('verified_on',x.get('checked_at',''))[:10] for x in records.values()),default='미확인')
lines=['# 자료 목록과 출처','', f'초기 수집: 2026-10-12. 최근 로컬 확인: {checked}. **{len(items)}개 항목 중 {available}개 PDF 확보, {len(items)-available}개 링크만 보관.** DOI/출판 정보가 없는 필드는 추정해서 채우지 않았다. 출판사 최종본, 저자 원고, preprint, 강의자료가 섞여 있으므로 인용 시 각 항목의 판본을 확인한다.','', '모든 논문을 정독하거나 실험을 재현한 문헌 리뷰는 아니다. 아래 메모는 초록·도입부와 일부 관련 절을 바탕으로 한 읽기 안내다. Q 계열의 검토 범위와 비교 근거는 [집중 문헌 리뷰](09_Bounded_Continual_Robot_Planning/REVIEW.md), 기존 파일의 중복·누락은 [자료집 점검](../03_review/07_문헌_자료집_점검_기록.md)에 기록했다.','', '[읽는 순서](READING_GUIDE.md) · [BibLaTeX](references.bib) · [CSV](catalog.csv) · [다운로드·해시 기록](_metadata/downloads.json)','']
for group,label in labels.items():
 lines+=['## '+label,'']
 group_lines=['# '+label,'','[전체 안내](../README.md) · [출처와 판본](../SOURCES.md)','']
 if group in {'04_Temporal_Uncertainty','05_Partial_Observability'}:
  group_lines+=['[확률적 시간 계획과 부분 관측 논문 6편 리뷰](../10_Temporal_and_Belief_Planning/REVIEW.md) · [요청 논문 원문 묶음](../10_Temporal_and_Belief_Planning/README.md)','']
 if group=='09_Bounded_Continual_Robot_Planning':
  selected=[x for x in items if x['group']==group]
  count=sum(records[x['id']]['status']=='downloaded' for x in selected)
  group_lines+=['[논문별 비교·검증 범위·읽기 순서](REVIEW.md) · [연구 문제 정의](../../03_review/02_연구_문제와_환경_정의.md)','',f'{len(selected)}개 집중 항목 중 PDF {count}개 확보. 검토 범위와 미확보 항목은 리뷰와 아래 목록을 확인한다.','']
 if group=='11_Online_Stochastic_Exogenous_Planning':
  group_lines+=['[13편 통합 리뷰·비교표·읽는 순서](review.md) · [TP-MCTS와 비교](review.md#tp-mcts-comparison) · [RAE+UPOM 2021 리뷰](review.md#paper-o04)','']
  selected=[x for x in items if x['group']==group]
  count=sum(records[x['id']]['status']=='downloaded' for x in selected)
  group_lines+=['[문제·입력·출력·방법과 원문 근거](../../04_연구노트/20261026.md#9-확률적-행동-결과온라인-탐색외생-이벤트-논문-모음) · [최근 2022–2026 연구 보완](../../04_연구노트/20261026.md#10-최근-연구-보완-20222026)','', f'{len(selected)}개 항목 중 PDF {count}편을 확보했고 기존 [RAE+UPOM 2021, O04](O04_2021_Patra_RAE_UPOM.pdf)를 연결했다. O04는 기존 파일의 상대 심볼릭 링크이며 중복 집계하지 않는다. 최근 연구 중 세 조건의 직접 비교·관련 후속·실행 전제 검토 대상을 연구노트 §10에서 구분한다. RAE 계열 2019·2020·2021·2025는 같은 연구 계열이다. Martínez와 ROSPlan은 PROST를 사용하므로 논문 수를 독립 알고리즘 수로 해석하지 않는다.','', '사용자가 제공한 제조 시스템·FLAP 출판사 PDF를 E11·E12로 등록했다. [RAE 제공 파일](E09_2025_Lima_RAE_Mobile_Robot_arXiv_v1.pdf)은 E09와 해시가 같고, [ExoPredicator 학회판](E10_2026_Liang_ExoPredicator_ICLR.pdf)은 E10 arXiv 판과 별도 판본으로 보관한다. 같은 논문의 사본·판본은 확보 편수에 중복 집계하지 않는다.','', '[초기 수집·검증 기록](../_metadata/stochastic_exogenous_review_2026-10-26.json) · [최근 연구 수집·검증 기록](../_metadata/recent_stochastic_exogenous_review_2026-10-26.json)','']
 group_lines+=['| ID | 연도 | 자료 | 읽을 이유 |','|---|---|---|---|']
 for x in [x for x in items if x['group']==group]:
  r=records[x['id']];ok=r['status']=='downloaded'
  link=f"[{x['title']}]({Path(x['path']).name})" if ok else f"[{x['title']}]({x['landing_url']}) — PDF 미확보"
  has_review=group=='11_Online_Stochastic_Exogenous_Planning' and (ROOT/group/'review.md').exists()
  review_link=f" [논문 리뷰](review.md#paper-{x['id'].lower()})" if has_review else ''
  group_lines.append(f"| {x['id']} | {x['year']} | {link} | {x['reading_note']}{review_link} |")
  lines += [f"### {x['id']} · {x['title']}",'',f"- 저자: {x['authors']}",f"- 연도·출처: {x['year']} · {x['venue']}",f"- 자료 유형: {x['kind']}",f"- 읽기 메모: {x['reading_note']}",f"- 출처 페이지: [공식/저자/학술 저장소]({x['landing_url']})"]
  if ok:
   frag='#page=76' if x['id']=='U01' else ''
   url=r.get('download_url',x['pdf_urls'][0])
   origin='공식 원문(기존 로컬 파일 등록)' if r.get('acquisition_method')=='existing_local_copy' else '실제 다운로드'
   lines += [f"- 로컬 원문: [{Path(x['path']).name}]({x['path']}{frag}) · {r['pages']} PDF쪽 · {r['bytes']:,} bytes"]
   if r.get('acquisition_method')=='user_provided_local_copy':
    lines += ['- 입수 경로: 사용자 제공 로컬 PDF.']
   else:
    lines += [f"- {origin}: [원문 URL]({url})"]
   for copy in r.get('local_copies',[]):
    note='동일 해시 사본' if copy['identical_to_canonical'] else '별도 판본'
    lines += [f"- 사용자 제공 {note}: [{Path(copy['path']).name}]({copy['path']}) · {copy['pages']} PDF쪽"]
  else:
   errors='; '.join(dict.fromkeys(a.get('error','') for a in r.get('attempts',[]) if a.get('error')))
   lines += ['- **PDF 미확보**: '+(errors or '공개 원문 접속/다운로드 실패. 출처 링크를 보관한다.')]
   if x['id']=='T07': lines += ['- 같은 제목의 2007년 논문 F04는 확보했다.']
  if x.get('version_note'): lines += ['- 판본 주의: '+x['version_note']]
  lines+=['']
 (ROOT/group/'README.md').write_text('\n'.join(line.rstrip() for line in group_lines).rstrip()+'\n')
(ROOT/'SOURCES.md').write_text('\n'.join(line.rstrip() for line in lines).rstrip()+'\n')
fields=['id','year','title','authors','venue','kind','group','path','status','pages','landing_url','doi','download_url','sha256','reading_note','version_note']
with (ROOT/'catalog.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
 for x in items:
  merged={**x,**records[x['id']]}; w.writerow({k:merged.get(k,'') for k in fields})
def esc(s):return str(s).replace('&',r'\&').replace('%',r'\%').replace('_',r'\_')
bib=['% UTF-8 BibLaTeX-compatible reading collection; source versions are retained.','% Minimal entries: no unverified issue, page, DOI, or venue fields are invented.','']
for x in items:
 kind={'book':'book','thesis':'phdthesis','mastersthesis':'mastersthesis'}.get(x['kind'],'misc')
 fields={'title':'{'+esc(x['title'])+'}','author':esc(x['authors'].replace('; ',' and ')),'year':str(x['year']),'url':x['landing_url'],'urldate':x.get('accessed_on','2026-10-12')}
 fields[{'book':'publisher','phdthesis':'school','mastersthesis':'school'}.get(kind,'howpublished')]=esc(x['venue'])
 if x.get('doi'):fields['doi']=x['doi']
 if records[x['id']]['status']=='downloaded':fields['file']=x['path']
 if x.get('version_note'):fields['note']=esc(x['version_note'])
 bib += [f"@{kind}{{TP_{x['id']},"]+[f'  {k} = {{{v}}},' for k,v in fields.items()]+['}','']
# 초기 자료집의 sources.json에 없는 서지는 주제별 BibTeX를 원본으로 유지한다.
potential = ROOT / '16_Potential_Heuristics'
bib.extend([
 '% 16_Potential_Heuristics | 2026-12-21',
 (potential / 'references.bib').read_text(encoding='utf-8').rstrip(),
 '',
 '% Additional workshop papers and one bibliographic record',
 (potential / 'supplement.bib').read_text(encoding='utf-8').rstrip(),
 '',
])
(ROOT/'references.bib').write_text('\n'.join(bib), encoding='utf-8')
print(f'Catalog generated: {len(items)} records')
