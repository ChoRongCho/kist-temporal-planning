#!/usr/bin/env python3
"""Regenerate local reading inventory, provenance and BibLaTeX/CSV exports."""
import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
items=json.loads((ROOT/'_metadata/sources.json').read_text())
records={x['id']:x for x in json.loads((ROOT/'_metadata/downloads.json').read_text())}
labels={'00_Textbooks_and_Tutorials':'교재·강의·학위논문','01_Foundations_and_Formalisms':'기초와 형식화','02_Temporal_Planners':'대표 temporal planner','03_Online_Planning_and_Execution':'온라인 계획과 실행','04_Temporal_Uncertainty':'시간 불확실성과 실행 가능성','05_Partial_Observability':'부분 관측과 belief','06_Multi_Robot_Allocation_and_Scheduling':'멀티로봇 할당·스케줄링·능력','07_Household_and_Robot_Applications':'가사·로봇 적용 사례','08_Recent_Temporal_Numeric_Work':'최근 temporal-numeric 연구'}
lines=['# 자료 목록과 출처','', '초기 수집: 2026-10-12. 로컬 파일 확인: 2026-10-14. **45개 항목 중 44개 PDF 확보, 1개 링크만 보관.** DOI/출판 정보가 없는 필드는 추정해서 채우지 않았다. 출판사 최종본, 저자 원고, preprint, 강의자료가 섞여 있으므로 인용 시 각 항목의 판본을 확인한다.','', 'PDF 제목·저자와 파일 형식을 확인했다. 모든 논문을 정독하거나 실험을 재현한 문헌 리뷰는 아니다. 아래 메모는 초록·도입부와 일부 관련 절을 바탕으로 한 읽기 안내다.','', '[읽는 순서](READING_GUIDE.md) · [BibLaTeX](references.bib) · [CSV](catalog.csv) · [다운로드·해시 기록](_metadata/downloads.json)','']
for group,label in labels.items():
 lines+=['## '+label,'']
 group_lines=['# '+label,'','[전체 안내](../README.md) · [출처와 판본](../SOURCES.md)','','| ID | 연도 | 자료 | 읽을 이유 |','|---|---|---|---|']
 for x in [x for x in items if x['group']==group]:
  r=records[x['id']];ok=r['status']=='downloaded'
  link=f"[{x['title']}]({Path(x['path']).name})" if ok else f"[{x['title']}]({x['landing_url']}) — PDF 미확보"
  group_lines.append(f"| {x['id']} | {x['year']} | {link} | {x['reading_note']} |")
  lines += [f"### {x['id']} · {x['title']}",'',f"- 저자: {x['authors']}",f"- 연도·출처: {x['year']} · {x['venue']}",f"- 자료 유형: {x['kind']}",f"- 읽기 메모: {x['reading_note']}",f"- 출처 페이지: [공식/저자/학술 저장소]({x['landing_url']})"]
  if ok:
   frag='#page=76' if x['id']=='U01' else ''
   lines += [f"- 로컬 원문: [{Path(x['path']).name}]({x['path']}{frag}) · {r['pages']} PDF쪽 · {r['bytes']:,} bytes",f"- 실제 다운로드: [원문 URL]({r['download_url']})"]
  else:
   lines += ['- **PDF 미확보**: 원 서버의 HTTP 530/접속 실패. 출처에서 서지와 원문 존재를 확인했으나 파일은 저장하지 못했다. 같은 제목의 2007년 논문 F04는 확보했다.']
  if x.get('version_note'): lines += ['- 판본 주의: '+x['version_note']]
  lines+=['']
 (ROOT/group/'README.md').write_text('\n'.join(line.rstrip() for line in group_lines).rstrip()+'\n')
(ROOT/'SOURCES.md').write_text('\n'.join(line.rstrip() for line in lines).rstrip()+'\n')
fields=['id','year','title','authors','venue','kind','group','path','status','pages','landing_url','download_url','sha256','reading_note','version_note']
with (ROOT/'catalog.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
 for x in items:
  merged={**x,**records[x['id']]}; w.writerow({k:merged.get(k,'') for k in fields})
def esc(s):return str(s).replace('&',r'\&').replace('%',r'\%').replace('_',r'\_')
bib=['% UTF-8 BibLaTeX-compatible reading collection; source versions are retained.','% Minimal entries: no unverified issue, page, DOI, or venue fields are invented.','']
for x in items:
 kind={'book':'book','thesis':'phdthesis'}.get(x['kind'],'misc')
 fields={'title':'{'+esc(x['title'])+'}','author':esc(x['authors'].replace('; ',' and ')),'year':str(x['year']),'url':x['landing_url'],'urldate':'2026-10-12'}
 fields[{'book':'publisher','phdthesis':'school'}.get(kind,'howpublished')]=esc(x['venue'])
 if records[x['id']]['status']=='downloaded':fields['file']=x['path']
 if x.get('version_note'):fields['note']=esc(x['version_note'])
 bib += [f"@{kind}{{TP_{x['id']},"]+[f'  {k} = {{{v}}},' for k,v in fields.items()]+['}','']
(ROOT/'references.bib').write_text('\n'.join(bib))
print(f'Catalog generated: {len(items)} records')
