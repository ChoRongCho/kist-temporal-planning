# -*- coding: utf-8 -*-
"""Build the offline conceptual lineage map. Run from any directory."""
from pathlib import Path
import json
from html import escape as esc

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'asset/review'
LIT = ROOT / 'asset/docs/02_literature'
sources = {p['id']: p for p in json.loads((LIT / '_metadata/sources.json').read_text())}
legacy = json.loads((OUT / 'data/operational_map_data.json').read_text())
history = json.loads((OUT / 'data/temporal_lineage_sources.json').read_text())['sources']

families = [
    dict(id='action', title='Action-based', color='#2756ad', question='무슨 행동을 언제 실행할까?',
         level='계획을 모델링하는 관점', why='순서만 정하면 가열 중 감시, 시간 창, 자원 점유, 행동의 중첩을 충분히 표현하기 어렵다.',
         problem='목표 상태를 이루기 위해 필요한 행동과 대안, 시작·종료 및 시간 관계를 생성한다.',
         idea='행동의 조건·효과와 duration을 표현하고, 행동 선택 탐색과 시간·수치 제약 추론을 결합한다.',
         effect='필요한 행동 구성을 찾으면서 동시성·시간 창·수치 자원과 계획 품질을 함께 고려할 수 있다.',
         limit='PDDL 같은 표현 언어와 특정 planner의 지원 범위를 구분한다. 결정적 계획의 존재가 불확실한 실행이나 새 요청에 대한 보장을 뜻하지는 않는다.',
         axes=['Facts·수치 변수·durative actions', '상태 공간, action graph, 부분 계획 등 여러 탐색 가지', '고정 duration부터 확률적 duration/effects까지 모델별 차이', '계획 생성부터 online 행동 선택까지 모델별 차이'],
         papers=['F02','P01','P06','P03','P02','P04','F04','Q11','U02','Q01'], refs=['H01','H02','H03','H04','H05','H11','H12']),
    dict(id='timeline', title='Timeline-based', color='#147969', question='시간에 따른 상태를 어떻게 구성할까?',
         level='계획을 모델링하는 관점', why='여러 로봇·설비·센서가 각각 어떤 상태로 시간을 보내고, 그 구간이 어떻게 맞물리는지 다룰 필요가 있다.',
         problem='상태 변수의 값이 유지되는 구간과 그 전이·동기화·자원 요구를 만족하는 시간적 구성을 찾는다.',
         idea='상태 값의 구간을 token으로 표현하고, 필요한 구간과 제약을 추가·선택하며 부분 계획을 정제한다.',
         effect='시스템 구성요소의 시간적 관계를 직접 드러내며 계획과 scheduling을 함께 구성한다. 필요한 활동의 생성도 포함할 수 있다.',
         limit='단일 planner가 아니라 여러 표현·framework의 계열이다. EUROPA, APSI, PLATINUm의 지원·보장이 모두 같지는 않으며, 고정된 작업의 시점 배정만으로 한정할 수도 없다.',
         axes=['State variables·tokens·동기화 제약', '구간·전이·제약의 추가, 부분 계획/계층의 정제', '결정적/불확실한 duration의 지원은 형식별 확인', 'Dispatch·monitor·repair/replan을 연결하는 framework'],
         papers=['T03','T06','P05'], refs=['H06','H07','H08','H09','H10']),
    dict(id='networks', title='Temporal networks', color='#9d6321', question='시간 제약을 지킬 수 있을까?',
         level='양쪽 표현에서 활용할 수 있는 공통 도구', why='종료시점을 직접 정할 수 없을 때, 단지 가능한 일정 하나를 찾는 것만으로 실행 가능성을 판단할 수 없다.',
         problem='시작·종료 사건 사이의 제약을 만족하는 일정이나, 관측에 반응하는 실행 전략의 존재를 판단한다.',
         idea='STN의 시간 차이 제약에 STNU의 contingent duration을 더하고, 조건·확률·관측 가정에 따라 다른 형식으로 확장한다.',
         effect='일관성, controllability, dispatchability, 확률적 실행 성공률처럼 서로 다른 질문을 정확히 구분해 분석한다.',
         limit='분석은 입력 network와 관측·duration 가정 안에서 유효하다. 새 symbolic 행동이나 동적 목표의 수용까지 자동으로 해결하지 않는다.',
         axes=['Timepoints·requirement/contingent constraints', '일정·실행 전략·필요한 제약/관측의 선택', '범위·조건·확률·부분 관측은 별개의 확장 방향', '종료 관측에 따른 실행시점 선택과 dispatch'],
         papers=['F01','U01','U03','U04','U05','Q09','Q10','B04'], refs=['H13']),
    dict(id='intersection', title='Uncertainty × Execution', color='#76509c', question='불확실한 실행 중 무엇을 바꿀까?',
         level='앞의 관점과 도구를 가로지르는 문제 조건', why='현장에서는 완료시간·결과가 예상과 다르고 새 요청도 들어오며, 계획을 계산하는 동안에도 시간이 흐른다.',
         problem='지금까지의 관측과 진행 중 행동을 반영해 후속 행동·일정·목표 대응을 갱신한다.',
         idea='관측에 따른 정책 선택, online 행동 탐색, 실행 이력을 보존하는 repair/replan, 동적 task 할당 등을 문제에 맞게 사용한다.',
         effect='사전에 한 번 정한 계획만 따르는 대신 남은 시간과 실제 실행 상황에 대응할 수 있다.',
         limit='Online은 새 목표 대응·계산 중 실행·stochastic duration을 모두 지원한다는 뜻이 아니다. 기대 성능, 개별 성공률, 근무 전체 신뢰성도 구분한다.',
         axes=['행동·token·network를 과제에 맞게 결합', '후속 행동, 시간 배분, task 할당, plan 전환', 'Duration·효과·요청·상태 관측을 구별', 'Dispatch·repair·replan 중 실제로 바꾸는 대상 확인'],
         papers=['U02','U07','B01','B05','Q01','Q04','Q02','Q03','M03','M05','B02','Q05','Q06','Q08','O01','O02'], refs=[])
]

# Four independent axes. These rows summarize representative models, not a feature checklist.
rows = [
('F02','action','PDDL2.1','행동·facts·수치','표현 언어','기본 durative action 모델','알고리즘이 아닌 언어'),
('P01','action','SAPA','시간·수치 행동','휴리스틱 행동 탐색','결정적 모델','계획 생성 중심'),
('P06','action','TFD','시간 정보를 갖는 상태','Temporal state-space','결정적 모델','계획 생성 중심'),
('P03','action','COLIN','행동·선형 수치 변화','행동과 시간·수치 제약','연속 변화 ≠ 확률성','계획 생성·제약 관리'),
('P02','action','POPF','행동·부분 순서','전방 탐색·제약 관리','결정적 모델','순서·시점 결정 지연'),
('P04','action','OPTIC','행동·선호·비용','계획·품질','결정적 모델','시간 의존 비용 고려'),
('Q11','action','Gerevini','행동·외부 시간 창','행동·시간 제약','예정된 외생 이벤트','알려진 일정 반영'),
('P05','timeline','FAPE','구간·chronicle·계층','부분 계획 정제','이 판본에서 보장 확인','계획 생성·계층 정제'),
('F01','networks','STN','사건·시간 차이 제약','일정의 일관성','Contingent link 없음','시점 배정·추론'),
('U01','networks','STNU/DC','사건·contingent 제약','실행 전략 존재','범위의 duration','관측에 따른 시점'),
('U03','networks','CSTNU','조건·시간 제약','조건부 실행 전략','조건·uncontrollable 시간','관측별 활성 제약'),
('U04','networks','Dispatchability','실행용 시간 network','실행 형식의 변환','STNU의 duration 범위','효율적인 dispatch'),
('Q09','networks','Lund','확률적 시간 network','시작시점·실행 전략','확률적 duration','관측 후 일정 조정'),
('Q10','networks','Robust PSTN','확률적 시간 network','범위·실행 전략','확률적 duration','유연한 dispatch'),
('B04','networks','PO temporal plans','부분 관측 시간 network','실행 전략 존재','관측 불가능한 사건','사용 가능한 관측 반영'),
('U02','intersection','Mausam–Weld','Concurrent actions','결과별 행동 정책','Duration·effects 확률성','후속 행동 선택'),
('U07','intersection','Mausam–Weld 2008','진행 중 행동·시간의 확장 상태','동시 행동·후속 정책','Duration·effects 확률성','확장 MDP / 일반 POMDP 아님'),
('B05','intersection','Khonji–Khalifa','History·belief·제약','관측별 정책 / partial ILP','부분 관측·durative 모델','정책 생성 / online 실행과 구분'),
('Q01','intersection','TP-MCTS','상태·start/end·제약','행동·시점','Effects 확률적 / duration 고정','Online 선택 / 탐색시간 무시'),
('Q04','intersection','Lacerda','확률·시간 임무','주·부가 목표 정책','실행시간·결과','남은 시간별 선택'),
('Q02','intersection','Staniaszek','위치·context·시간','방문·시간 배분','Context별 duration','현장 관측 반영'),
('Q03','intersection','Duckworth','시간 가변 환경','관측 반영 정책','환경·duration','예측 갱신·online 선택'),
('M03','intersection','SCoBA','Task·time window','할당·수행 정책','완료시간·성공','새 task 도착 시 갱신'),
('M05','intersection','Street','Announcement·위치','사전 배치·할당','요청 시각·위치·이동','알려진 task 발표 전 준비'),
('B02','intersection','TraCE','행동·불완전 지식','관측별 조건부 계획','숨겨진 facts / duration 알려짐','관측별 분기'),
('Q05','intersection','Situated replanning','행동·실행 상태','진행 중 행동·중단 경로','이 판본은 stochastic 보장 별도','실행과 일치하는 재계획'),
('Q06','intersection','Online replanning','실행 중 상태','전환할 초기 상태·계획','실제 계산시간','계산 중 실행 지속'),
('Q08','intersection','Lee','새 계획·실행 이력','계획 전환의 일관성','위험 검사 기여 별도 구분','실행 이력 보존'),
('O01','intersection','Lemai–Ingrand','계획·복구·실행 상태','계획과 실행의 교차','환경 변화','실행 구조와 계획 연결'),
('O02','intersection','BDI continual','목표·계획·실행 상태','지속적 계획','목표·환경 변화','새 목표 대응 구조'),
('Q12','intersection','Stochastic project scheduling','주어진 활동·자원','사전 대비·재조정','확률적 duration','활동의 일정 조정'),
('R01','intersection','Online cooking','조리 작업·팔·선후관계','하위 문제별 일정','주어진 처리시간','온라인 scheduling')
]
paper_data = dict(legacy['papers'])
paper_data.update({
 'U07':dict(id='U07',title=sources['U07']['title'],year=2008,authors=sources['U07']['authors'],venue=sources['U07']['venue'],
     role='동시 실행과 확률적 duration/effects를 확장 상태·행동 공간의 MDP로 정의하고, pruning·sampling·휴리스틱·근사로 탐색 부담을 줄인다.',
     limit='상태·행동 공간이 커지며 일반 hidden-state POMDP는 아니다. U02(2006)와 제목·판본을 구분한다.',source=sources['U07']['landing_url'],pdf='../../docs/02_literature/'+sources['U07']['path']),
 'B05':dict(id='B05',title=sources['B05']['title'],year=2023,authors=sources['B05']['authors'],venue=sources['B05']['venue'],
     role='부분 관측·duration·비용/위험 제약의 정책을 ILP로 표현하고, HILP가 history And-Or tree와 partial ILP로 필요한 탐색을 줄인다.',
     limit='고정 행동열 하나보다 조건부 정책으로 읽는다. History별 horizon 기준과 업무 deadline은 구분하며, 일반 concurrent PDDL planner나 online 실행기로 확대하지 않는다.',source=sources['B05']['landing_url'],pdf='../../docs/02_literature/'+sources['B05']['path'])
})
for ident, s in sources.items():
    if ident not in paper_data:
        paper_data[ident] = dict(id=ident,title=s['title'],year=s.get('year'),authors=s.get('authors',''),venue=s.get('venue',''),
             role=s.get('reading_note',''),limit='구체적인 지원 범위와 보장은 원문과 해당 판본을 확인한다.',
             source=s.get('landing_url',''),pdf='../../docs/02_literature/'+s['path'] if s.get('path') and (LIT/s['path']).exists() else None)
data = dict(families=families, rows=[dict(zip(['id','group','name','representation','search','uncertainty','execution'],r)) for r in rows], papers=paper_data, history=history)

# Standalone SVG also embedded in the HTML; explicit arrows survive AppKit rasterization.
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1500" viewBox="0 0 1440 1500" role="img" aria-labelledby="maptitle mapdesc">',
 '<title id="maptitle">Temporal Planning의 개념적 계보</title>',
 '<desc id="mapdesc">Action과 Timeline은 표현 관점, Temporal networks는 양쪽의 공통 추론 도구. 불확실성과 실행 조건은 이들을 가로지른다. 개념적 연결이며 직접 인용 관계를 뜻하지 않는다.</desc>',
 '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",sans-serif} .node{cursor:pointer}.node:hover rect{stroke-width:3}.node:focus rect{stroke:#111;stroke-width:3}</style>',
 '<rect width="1440" height="1500" fill="#f5f7fb"/>']
def text(x,y,value,size=22,fill='#26334b',weight=400):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}">{esc(value)}</text>')
def rect(x,y,w,h,fill='#fff',stroke='#dbe2ed',rx=15):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>')
def arrow(x,y,h,color='#a8b3c6'):
    parts.append(f'<path d="M{x} {y}V{y+h-9}" fill="none" stroke="{color}" stroke-width="2"/><path d="M{x-6} {y+h-9}L{x} {y+h}L{x+6} {y+h-9}Z" fill="{color}"/>')
def card(x,y,w,h,lines,color,group):
    parts.append(f'<g class="node" data-family="{group}" tabindex="0" role="button" aria-label="{esc(lines[0])}">')
    rect(x,y,w,h,'#fff',color)
    for i,line in enumerate(lines): text(x+22,y+34+i*32,line,22 if i==0 else 20,color if i==0 else '#33425b',650 if i==0 else 400)
    parts.append('</g>')
text(40,54,'Temporal Planning의 개념적 계보',34,weight=750)
text(40,90,'시간을 고려한 계획의 생성 · 검증 · 실행',22)
for x,label,sub in [(40,'Representation','무엇으로 표현하나?'),(390,'Search Space','무엇을 탐색하나?'),(740,'Uncertainty','무엇을 모르나?'),(1090,'Execution','실행 중 무엇을 결정하나?')]:
    rect(x,115,310,82,'#e9eef8','#e9eef8',10); text(x+17,147,label,22,'#24416c',650);text(x+17,176,sub,19)
text(40,232,'두 가지 표현 관점',22,'#344c6c',700)
text(1000,232,'공통 시간 추론 도구',22,'#7f531c',700)
xs=[40,510,980]; width=420
for i,f in enumerate(families[:3]):
    x=xs[i];c=f['color']
    rect(x,255,width,770,'#eef3fc' if i==0 else '#eaf5f1' if i==1 else '#fcf2e6',c)
    text(x+22,293,f['title'],27,c,750);text(x+22,326,f['question'],21,c)
card(57,351,386,162,['1980–1990s | 표현의 확장','STRIPS의 조건·효과를 출발점으로','DEVISER · SIPE · ZENO','시간 창 · 자원 · 중첩 · 연속 변화'],'#2756ad','action')
arrow(250,515,28)
card(57,545,386,162,['1999–2003 | 탐색 효율','TGP · TP4 · SAPA','Graph · mutex · heuristic search','시간 제약 아래 빠른 계획 탐색'],'#2756ad','action')
arrow(250,709,28)
card(57,739,386,197,['PDDL2.1과 여러 탐색 가지','LPG · CRIKEY3 · TFD','COLIN (JAIR 2012) · POPF · OPTIC','행동 선택 + 시간·수치 추론','다음 이름이 앞을 대체하지 않음'],'#2756ad','action')
text(63,977,'F02 · P01–P06 · F04 · Q11',20,'#2756ad',650)
card(527,351,386,162,['선행 맥락과 1990s','NONLIN / O-PLAN → 제약 통합','HSTS → 계획·스케줄링 통합','O-PLAN ≠ 현대 timeline 형식'],'#147969','timeline')
arrow(720,515,28)
card(527,545,386,162,['우주선의 자율 계획·실행','Remote Agent → EUROPA 계열','1998년 전후 시스템 문헌','1999년 5월 우주 실험'],'#147969','timeline')
arrow(720,709,28)
card(527,739,386,197,['Framework와 상태 구간 정제','EUROPA / EUROPA2','APSI · PLATINUm','State variables · tokens · 동기화','FAPE → 구간·계층 정제의 연결'],'#147969','timeline')
text(533,977,'T03 → T06 → P05',20,'#147969',650)
card(997,351,386,130,['STP / STN','사건 시점 사이의 시간 차이 제약','일정의 존재 · 생성 중에도 사용'],'#9d6321','networks')
arrow(1190,483,28)
card(997,513,386,162,['STNU / Controllability','환경이 결정하는 종료시점','Strong · weak · dynamic','관측에 반응하는 전략의 존재'],'#9d6321','networks')
arrow(1190,677,28)
card(997,707,386,229,['여러 방향의 확장과 실행','CSTN / CSTNU → 조건','PSTN → 확률적 duration','POSTNU → 일부 사건의 비관측','STNUST → sensing timepoints','Dispatchability → 실행할 형태'],'#9d6321','networks')
text(1003,977,'F01 · U01/U03/U04 · Q09/Q10',19,'#9d6321',650)
text(40,1063,'STN/STNU는 두 표현 관점의 내부에서도 사용 가능 · 세 열은 상호 배타적 분류가 아님',22,'#475c78',600)
for x in [250,720,1190]: arrow(x,1080,34,'#76509c')
card(40,1122,1360,130,['교차하는 문제 조건 | Uncertainty × Execution','Mausam–Weld (2006/2008) · Khonji–Khalifa (2023) · TP-MCTS (2025)','확장 상태 · belief와 관측별 정책 · online 탐색은 별도로 구분해 연결'],'#76509c','intersection')
arrow(720,1254,30,'#76509c')
rect(40,1292,1360,122,'#e7edf9','#2756ad')
text(64,1329,'사용자 문제 | 정해진 근무시간 동안 필수 업무와 안전 조건을 지키는 로봇',25,'#24416c',750)
text(64,1365,'행동 선택 + 시간적 실행 가능성 + stochastic duration·관측 + 외생 이벤트·동적 목표',23,'#24416c')
text(64,1395,'기대 reward · 작업별 성공확률 · 근무 전체의 신뢰성을 구분해 문제를 정의한다.',20,'#344c6c')
text(40,1450,'화살표: 개념·연구 질문의 확장. 직접 인용·구현 상속·연구의 대체 순서가 아니다.',20,'#53647e')
text(40,1480,'출처·판본·개별 한계는 「시간 계획의 계보와 연구 지도」와 클릭형 지도의 상세 설명 참조.',18,'#53647e')
parts.append('</svg>')
svg='\n'.join(parts)
(OUT/'images/temporal_research_map.svg').write_text(svg)

# Information and online decisions form a second map, rather than another lineage branch.
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1040" viewBox="0 0 1440 1040" role="img" aria-labelledby="beliefTitle beliefDesc">',
 '<title id="beliefTitle">부분 관측과 stochastic duration의 연결</title>',
 '<desc id="beliefDesc">시간 표현과 정보의 불확실성을 구별하고 관측, 정보 갱신, 후속 정책 탐색, 실행을 반복한다. 세 논문은 서로 다른 부분을 해결한다.</desc>',
 '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}</style>',
 '<rect width="1440" height="1040" fill="#f5f7fb"/>']
def bcard(x,y,w,h,lines,color):
    rect(x,y,w,h,'#fff',color)
    for i,line in enumerate(lines):text(x+20,y+35+i*34,line,22 if i==0 else 20,color if i==0 else '#33425b',650 if i==0 else 400)
def right_arrow(x,y,length):
    parts.append(f'<path d="M{x} {y}h{length-9}" stroke="#9aaec9" stroke-width="2" fill="none"/><path d="M{x+length-9} {y-6}L{x+length} {y}L{x+length-9} {y+6}Z" fill="#9aaec9"/>')
text(40,55,'부분 관측 × 확률적 시간 × 온라인 결정',34,weight=750)
text(40,94,'전체 계보의 ‘불확실성 × 실행’을 확대하기 · 세 연구가 동일한 문제를 푸는 것은 아니다',22)
bcard(40,125,420,130,['표현의 관점','Action / Timeline','필요한 행동·구간·시간 관계'],'#2756ad')
bcard(510,125,420,130,['정보와 불확실성','현재 상태를 모름 ≠ 미래 시간 변동','Belief · duration · 관측 모델'],'#76509c')
bcard(980,125,420,130,['시간 추론 도구','STN / STNU / probabilistic constraints','일관성 · controllability · 성공률'],'#9d6321')
text(40,300,'실행하며 얻는 정보에 따라 후속 결정을 바꾸는 루프',24,'#24416c',650)
for x,lines,c in [(40,['관측 + 시간 경과','완료·미완료·센서·요청','관측 지연도 모델링'],'#147969'),(390,['정보·의무 갱신','Belief + running actions','목표·deadline·잔여 시간'],'#76509c'),(740,['후속 결정 탐색','관측별 대안·시간 제약','단일 행동열과 정책 구분'],'#2756ad'),(1090,['실행할 결정 선택','Start / wait / sense 등','계산 중에도 시간 경과'],'#147969')]:
 bcard(x,330,310,150,lines,c)
for x in [350,700,1050]:right_arrow(x,405,30)
parts.append('<path d="M1245 480V535H195V490" stroke="#9aaec9" stroke-width="2" fill="none"/><path d="M189 490L195 480L201 490Z" fill="#9aaec9"/>')
text(440,523,'현재 관측에 맞춰 반복 · 실행 이력과 위험 조건을 이어 간다',20,'#53647e')
bcard(40,585,420,220,['U07 | Mausam–Weld (2008)','중첩·확률적 duration/effects','확장 MDP 상태·행동 공간','Pruning · sampling · 휴리스틱','일반 hidden-state POMDP 아님'],'#2756ad')
bcard(510,585,420,220,['B05 | Khonji–Khalifa (2023)','부분 관측·duration·위험/비용','History별 조건부 정책','HILP · And-Or tree · partial ILP','일반 concurrent 실행기는 아님'],'#76509c')
bcard(980,585,420,220,['Q01 | TP-MCTS (2025)','동시 행동·시점의 online 선택','Start/end + temporal reasoning','MCTS와 시간 제약 관리','구현 duration 고정 / effects 확률적'],'#9d6321')
rect(40,850,1360,120,'#e7edf9','#2756ad')
text(62,887,'사용자 문제에 더할 조건 | 무엇을 모르고, 무엇을 관측하며, 무엇을 바꾸는가?',26,'#24416c',700)
text(62,923,'근무 종료·필수 업무·안전 조건을 유지하면서, 부분 관측을 필요한 환경 조건으로 명시한다.',22,'#24416c')
text(40,1010,'전체 정책을 미리 구할 필요는 없다. 온라인 재계획만으로 관측별 정책 탐색과 같아지지도 않는다.',20,'#53647e')
parts.append('</svg>');belief_svg='\n'.join(parts)
(OUT/'images/temporal_belief_connections.svg').write_text(belief_svg)

PAGE = r'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Temporal Planning의 계보와 네 축</title><style>
:root{--font:18px;--ink:#202f47;--sub:#53647d;--line:#d9e1ed;--blue:#2756ad}*{box-sizing:border-box}body{margin:0;background:#f4f6fa;color:var(--ink);font:var(--font)/1.7 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}a{color:var(--blue)}button,input,select{font:inherit}button{cursor:pointer}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #e2a223;outline-offset:3px}header{background:#fff;border-bottom:1px solid var(--line);padding:27px max(24px,calc((100vw - 1440px)/2))}h1{font-size:1.85rem;line-height:1.35;margin:0 0 12px}h2{font-size:1.35rem;margin:0 0 12px}h3{font-size:1.1rem;margin:0 0 8px}p{margin:8px 0 15px}small,.muted{color:var(--sub)}main{max-width:1488px;padding:24px;margin:auto}.tools{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.tools button,.filters select,.filters input{border:1px solid var(--line);border-radius:8px;background:#fff;padding:8px 13px}.tools a{margin-right:12px}nav{position:sticky;top:0;z-index:10;background:#f4f6faf5;display:flex;gap:8px;padding:14px 0;flex-wrap:wrap}nav button{border:1px solid var(--line);background:white;border-radius:9px;padding:10px 20px;color:var(--ink)}nav button[aria-selected=true]{background:var(--blue);color:white;border-color:var(--blue)}[hidden]{display:none!important}.panel,.card{background:#fff;border:1px solid var(--line);border-radius:15px;padding:25px;margin:16px 0}.intro{max-width:1000px}.axisgrid,.coffeegrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.coffeegrid{grid-template-columns:repeat(3,1fr)}.axisgrid .card,.coffeegrid .card{margin:0;padding:20px}.axisgrid strong{display:block;color:#2756ad}.hint{background:#eaf0fc;border-left:4px solid #2756ad;padding:14px 18px;margin:15px 0}.graph{overflow:auto;border:1px solid var(--line);border-radius:16px;background:#f5f7fb}.graph svg{display:block;width:100%;min-width:950px;height:auto}.familybuttons{display:flex;gap:9px;flex-wrap:wrap;margin:20px 0}.familybuttons button{border:1px solid var(--line);border-radius:25px;padding:8px 17px;background:white}.familybuttons button[aria-pressed=true]{background:#263955;color:white}.detail{border-top:5px solid var(--accent,#2756ad)}.detail dl{display:grid;grid-template-columns:110px 1fr;gap:10px 18px}.detail dt{font-weight:700}.detail dd{margin:0}.axislist{padding:16px 20px;background:#f4f6fa;border-radius:10px}.chips{display:flex;gap:8px;flex-wrap:wrap}.chip{background:#edf2fc;border:1px solid #d4def1;color:#244679;padding:5px 11px;border-radius:7px;text-align:left}.filters{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}.filters input{min-width:250px;flex:1}.tablewrap{overflow:auto;border:1px solid var(--line);border-radius:10px}table{border-collapse:collapse;width:100%;min-width:1100px;font-size:.91rem}th,td{padding:14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{background:#edf2fa}td:first-child{min-width:175px}td button{color:var(--blue);border:0;background:none;padding:0;text-align:left;text-decoration:underline}td small{display:block}tr:last-child td{border-bottom:0}.formula{border:1px solid #c7d7f0;border-radius:12px;padding:23px;background:#eff4fc;font-size:1.14rem;color:#244679}.readpath li{margin:12px 0}.tag{font-size:.85rem;color:#66748a}.exampleline{border-left:3px solid #b3c5df;padding-left:14px;margin-top:18px}dialog{max-width:850px;width:calc(100% - 32px);max-height:85vh;border:1px solid var(--line);border-radius:16px;padding:28px;color:var(--ink);font:inherit;overflow:auto}dialog::backdrop{background:#15294480}.close{float:right;border:1px solid var(--line);border-radius:8px;background:white;padding:4px 12px}.sourceitem{border-bottom:1px solid var(--line);padding:16px 0}.sourceitem:last-child{border:0}footer{padding:28px 0;color:var(--sub);font-size:.88rem}@media(max-width:850px){.axisgrid,.coffeegrid{grid-template-columns:1fr}.detail dl{grid-template-columns:1fr;gap:4px}.detail dd{margin-bottom:12px}main{padding:15px}.panel{padding:18px}h1{font-size:1.6rem}}
</style></head><body>
<header><span class="tag">개념적 계보 · 기존 자료집과 연결 · 2026-10-20</span><h1>Temporal Planning은 어떤 질문에서 갈라지고 연결될까?</h1>
<p class="intro">연도별 planner 목록보다 먼저, <strong>표현 · 탐색 공간 · 불확실성 · 실행</strong>의 네 축을 구별합니다. Action-based와 Timeline-based는 표현 관점이고, Temporal networks는 양쪽에서 쓸 수 있는 시간 추론 도구입니다.</p>
<div class="tools"><button id="smaller" aria-label="글자 크기 줄이기">A−</button><output id="fontSize" aria-live="polite">18px</output><button id="larger" aria-label="글자 크기 키우기">A+</button><span class="muted">그림은 브라우저 확대도 가능</span><a href="../../docs/03_review/03_시간_계획의_계보와_연구_지도.md">전체 설명</a><a href="../../docs/03_review/06_관련_연구_한글_정리.md">한글 Related Work</a><a href="../../docs/03_review/05_부분_관측과_확률적_실행시간.md">부분 관측과 시간</a><a href="temporal_operational_questions.html">업무 장면의 여섯 질문</a></div></header>
<main><nav role="tablist" aria-label="연구 지도 보기"><button role="tab" id="tab-lineage" data-tab="lineage" aria-controls="lineage" aria-selected="true">① 큰 계보</button><button role="tab" id="tab-axes" data-tab="axes" aria-controls="axes" aria-selected="false">② 네 축으로 논문 비교</button><button role="tab" id="tab-coffee" data-tab="coffee" aria-controls="coffee" aria-selected="false">③ 같은 커피, 세 관점</button><button role="tab" id="tab-position" data-tab="position" aria-controls="position" aria-selected="false">④ 내 문제와 읽기 순서</button><button role="tab" id="tab-belief" data-tab="belief" aria-controls="belief" aria-selected="false">⑤ Belief와 시간 연결</button></nav>
<section id="lineage" role="tabpanel" aria-labelledby="tab-lineage"><div class="hint">그림의 상자를 누르면 아래에 해당 계열의 <strong>동기 → 문제 → 아이디어·효과 → 한계</strong>가 나옵니다. 화살표는 개념적 연결이며 모든 논문의 직접 인용·상속 관계는 아닙니다.</div>
<div class="graph">__SVG__</div><div class="familybuttons" id="familyButtons"></div><article class="panel detail" id="familyDetail" aria-live="polite"></article>
<details class="panel"><summary>추가 확인한 계보·framework 출처</summary><p>기존 자료집 PDF와 구별한 웹 출처입니다. 개별 원문·초록·공식 framework 설명의 확인 범위는 각 항목에 적었습니다.</p><div id="history"></div></details></section>
<section id="axes" role="tabpanel" aria-labelledby="tab-axes" hidden><div class="axisgrid"><div class="card"><strong>Representation</strong>세계와 계획을 무엇으로 나타내나?</div><div class="card"><strong>Search Space</strong>행동·구간·제약·정책 중 무엇을 바꾸나?</div><div class="card"><strong>Uncertainty</strong>Duration·효과·요청·현재 상태 중 무엇을 모르나?</div><div class="card"><strong>Execution</strong>실행 중 무엇을 새로 결정하나?</div></div>
<p class="hint">아래 그룹은 읽기 위한 묶음입니다. ‘교차·응용’은 별도의 상호 배타적 표현 방식이 아닙니다. 논문 이름을 누르면 기여·경계와 원문 링크가 나옵니다.</p>
<div class="filters"><input id="search" type="search" aria-label="논문 검색" placeholder="논문·ID·불확실성·실행 조건 검색"><select id="group" aria-label="읽기 그룹"><option value="all">모든 읽기 그룹</option><option value="action">Action-based</option><option value="timeline">Timeline·계층 정제</option><option value="networks">시간 network</option><option value="intersection">교차·응용 문제</option></select><output id="count" aria-live="polite"></output></div>
<div class="tablewrap"><table><thead><tr><th>연구 / 판본</th><th>표현</th><th>탐색·정제 대상</th><th>주요 불확실성</th><th>실행 중 결정</th></tr></thead><tbody id="paperRows"></tbody></table></div>
<p class="muted">대표 연구의 비교이며 모든 지원 기능을 판정한 표는 아닙니다. 세부 동기·효과·한계는 Related Work와 원문에서 이어 읽습니다.</p></section>
<section id="coffee" role="tabpanel" aria-labelledby="tab-coffee" hidden><div class="panel"><h2>주문 후 60초 안에 커피를 전달한다</h2><p>추출은 환경에 따라 25–45초 걸립니다. 세 표현은 같은 업무의 다른 측면을 드러냅니다.</p><div class="coffeegrid"><div class="card"><h3>Action-based</h3><p>준비 → 추출 → 전달</p><p>행동의 시작·종료 조건과 효과, 수행 중 조건을 둡니다. 어떤 행동과 대안을 선택할지 찾습니다.</p><div class="exampleline">추출을 시작하려면 컵이 놓여 있어야 한다. 전달을 마치면 주문이 완료된다.</div></div><div class="card"><h3>Timeline-based</h3><p>Machine: Idle / Brewing / Ready<br>Robot: Prepare / Carry / Serve<br>Cup: Empty / Filled / Delivered</p><p>상태가 유지되는 구간을 구성하고 서로 동기화합니다.</p><div class="exampleline">Brewing이 끝난 뒤 Filled가 시작되고, Serve 구간과 필요한 상태가 맞물린다.</div></div><div class="card"><h3>Temporal network</h3><p>시작·종료 시점과 그 사이의 제약</p><p>추출 시간은 [25,45]초, 전달 완료는 주문 후 60초 이내라는 제약을 표현합니다.</p><div class="exampleline">종료시점을 직접 정할 수 없다면, 종료 관측 뒤 어떻게 반응할지 검토한다.</div></div></div>
<p class="muted">개념 예시입니다. 구체적인 행동·token·network 형식의 전체 의미론을 정의한 것은 아닙니다.</p></div>
<div class="panel"><h2>같은 25–45초도 누가 정하느냐에 따라 다르다</h2><p><strong>로봇이 선택하는 duration</strong>은 허용 구간 내 값을 제어할 수 있습니다. <strong>환경이 결정하는 duration</strong>은 시작 후 종료를 기다려야 합니다. STNU의 contingent link는 후자를 나타냅니다. 확률분포는 기본 STNU에 자동으로 포함되지 않습니다.</p>
<dl><dt><strong>Strong controllability</strong></dt><dd>제어 가능한 시점들을 미리 정해 모든 허용 duration에 대응할 수 있는가?</dd><dt><strong>Weak controllability</strong></dt><dd>각 duration의 실현값을 미리 안다면 그 경우에 맞는 일정이 있는가?</dd><dt><strong>Dynamic controllability</strong></dt><dd>미래를 모르고 지금까지의 관측에만 반응하는 전략으로 모든 허용 duration에 대응할 수 있는가?</dd></dl></div>
<div class="panel"><h2>새 조건을 붙이면 어떤 질문이 추가될까?</h2><p><strong>종료 신호가 지연된다</strong> → 관측 가정이 바뀝니다. <strong>확인 행동을 선택한다</strong> → sensing의 시간·비용과 정보 가치를 묻습니다. <strong>새 주문이 온다</strong> → 목표와 필요한 행동·구간·제약이 바뀔 수 있습니다.</p><p>이들은 하나의 선형 발전 단계가 아닙니다. 조건 분기, 확률, 관측, 제어 가능한 선택을 구분해서 붙여 읽습니다.</p></div></section>
<section id="position" role="tabpanel" aria-labelledby="tab-position" hidden><div class="panel"><h2>사용자 문제의 위치</h2><p>요양원·급식소에서 정해진 근무시간 동안 정기 업무, 예정된 외부 일정, 갑작스러운 요청을 처리합니다. 행동의 소요시간은 확률적일 수 있고, 관측이 후속 결정을 바꿉니다.</p><div class="formula">행동 선택 + 시간적 실행 가능성 + stochastic duration·관측<br>+ 외생 이벤트·동적 목표 + 근무 전체의 성공 조건</div>
<ol><li><strong>표현:</strong> Facts·목표·durative action을 중심으로 생각하되, timeline을 같은 환경의 비교 관점으로 봅니다.</li><li><strong>탐색:</strong> 시점만 조정할지, 행동 구성과 대안까지 바꿀지 정합니다.</li><li><strong>불확실성:</strong> 미래 duration, 잔여 시간, 숨겨진 상태, 요청 도착을 구분합니다.</li><li><strong>실행:</strong> 진행 중 행동과 이력을 보존하며 dispatch·repair·replan 중 무엇을 결정할지 정합니다.</li></ol>
<p class="hint">‘실패 없이’의 대상은 필수 업무·안전 조건·근무 종료 조건으로 구체화합니다. 기대 reward, 개별 성공확률, 근무 전체의 신뢰성은 다릅니다. 모든 계열 전체를 동시에 새로 해결해야 한다는 뜻은 아닙니다.</p><p><a href="../../docs/03_review/02_연구_문제와_환경_정의.md">문제 정의 초안</a> · <a href="temporal_operational_questions.html">실제 근무 장면으로 연결</a> · <a href="../images/temporal_paper_connections.svg">논문 사이의 구체적 비교 관계</a></p></div>
<div class="panel"><h2>개념을 연결하는 읽기 순서</h2><ol class="readpath"><li><strong>T03 / F02 + 커피 사례:</strong> 행동·상태·구간·시작/종료 조건을 구분합니다.</li><li><strong>DEVISER → ZENO → TGP/SAPA → PDDL2.1 → TFD/POPF:</strong> 표현에서 탐색 효율로 질문이 확장되는 맥락입니다.</li><li><strong>T03 timeline 절 → HSTS/EUROPA → IJCAI tutorial → FAPE:</strong> 같은 업무를 상태 구간으로 다시 봅니다.</li><li><strong>F01 → U01 → U03 또는 Q09/Q10:</strong> 일관성·controllability·조건·확률을 구분합니다.</li><li><strong>U02 → U07 ↔ Q01 → Q05/Q06/Q08:</strong> 불확실한 행동 선택과 실제 실행을 연결합니다.</li><li><strong>B01 → B05 + B02/B04:</strong> Belief·관측별 정책·시간 사건의 비관측을 구분합니다.</li><li><strong>Q04/Q02/Q03 + M03/M05:</strong> 근무시간·관측·동적 요청의 문제 설정을 비교합니다.</li></ol><p class="muted">학습을 위한 순서입니다. 이론의 최초 등장 시각이나 직접 상속 관계를 뜻하지 않습니다.</p></div>
<div class="panel"><h2>첨부 글에서 보완한 구분</h2><p>COLIN은 현재 자료집의 JAIR 2012 판본으로 표시했습니다. Remote Agent의 1998년 전후 문헌과 1999년 실험을 구분했습니다. 불확실한 duration과 행동 선택의 결합은 Mausam–Weld(2006)도 포함합니다. TP-MCTS 구현은 duration이 고정이고 effects가 확률적입니다.</p><p>Cheng 등(2026)의 sensing 연구는 주어진 network와 미리 정한 sensing 후보에 대한 결과입니다. 임의의 symbolic action 생성이나 모든 network의 실행 가능성으로 확대하지 않습니다.</p></div></section>
<section id="belief" role="tabpanel" aria-labelledby="tab-belief" hidden><div class="panel"><h2>부분 관측은 기존 계보의 어디에 붙을까?</h2><p>Stochastic duration은 미래 시간의 변동이고 hidden state는 현재 상태를 모르는 문제입니다. Belief는 모르는 상태를 관측으로 추론하는 표현입니다. 진행 중 행동·경과 시간·현재 의무와 함께 다루되, 실제 잔여 시간을 아는 값처럼 넣지 않습니다.</p><p class="hint">전체 정책을 미리 계산할 필요는 없습니다. 다만 <strong>관측별 후속 결정을 탐색하는 정책</strong>과 <strong>행동열 하나를 정한 뒤 다시 계획하는 방식</strong>은 구분합니다.</p></div><div class="graph">__BELIEF_SVG__</div><div class="panel"><h2>세 논문의 동기와 범위를 비교하며 읽기</h2><div class="chips"><button class="chip" data-paper="U07">U07 · Mausam–Weld 2008</button><button class="chip" data-paper="B05">B05 · Khonji–Khalifa 2023</button><button class="chip" data-paper="Q01">Q01 · TP-MCTS 2025</button></div><p>U07은 중첩·확률적 시간의 행동 선택, B05는 부분 관측·duration·비용/위험 제약의 정책, Q01은 시간 관계를 고려한 online 행동·시점 선택이 중심입니다. 세 접근이 서로의 기능을 모두 포함하지는 않습니다.</p><p>B05의 history별 horizon 정의를 각 업무의 deadline 보장으로 바꾸어 읽지 않습니다. Q01 구현은 duration이 고정이고 effects가 확률적입니다. Online 탐색을 지원한다는 것과 계산 중 실행·새 목표·hidden state를 모두 처리한다는 것도 다릅니다.</p><p><a href="../../docs/03_review/05_부분_관측과_확률적_실행시간.md">동기·정식화·효과·한계 전체 설명</a> · <a href="../images/temporal_belief_connections.svg">연결 그림 크게 열기</a></p></div><div class="panel"><h2>네 환경에 적용할 질문</h2><ol><li>완료 여부를 즉시 아는가? 종료 신호가 늦거나 빠질 수 있는가?</li><li>어떤 hidden facts·context가 다음 행동과 시간 예측을 바꾸는가?</li><li>관측 결과에 따라 어떤 후속 행동을 다르게 선택하는가?</li><li>새 요청이 belief와 별도로 의무·deadline을 어떻게 바꾸는가?</li><li>재계획 뒤에도 실행 이력·누적 제약·근무 전체 위험을 어떻게 이어 가는가?</li></ol><p>상세 방법을 읽을 때는 state representation, successor generation, search tree, temporal constraints, heuristic, computational cost를 확인합니다. 문제 정의와 성공 기준을 먼저 파악한 뒤 쓰는 두 번째 읽기 틀입니다.</p></div></section>
<footer>서지와 확인 범위: <a href="../data/temporal_lineage_sources.json">추가 출처</a> · <a href="../../docs/02_literature/SOURCES.md">기존 자료집</a>. 현재 __CATALOG_COUNT__개 항목·PDF __PDF_COUNT__개이며 계보용 웹 출처는 별도로 구분했습니다. 네트워크 없이 열람 가능하고 외부 링크만 인터넷을 사용합니다.</footer></main>
<dialog id="paperDialog" aria-labelledby="paperTitle"><button class="close" id="closeDialog" aria-label="논문 상세 닫기">닫기</button><div id="paperDetail"></div></dialog>
<script id="mapData" type="application/json">__DATA__</script><script>
'use strict';
const D=JSON.parse(document.getElementById('mapData').textContent);
const $=id=>document.getElementById(id);
const safe=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let selected='action',font=18;
function setTab(name){document.querySelectorAll('[data-tab]').forEach(b=>{const active=b.dataset.tab===name;b.setAttribute('aria-selected',String(active));b.tabIndex=active?0:-1;});document.querySelectorAll('[role="tabpanel"]').forEach(s=>s.hidden=s.id!==name);}
document.querySelectorAll('[data-tab]').forEach(b=>{b.addEventListener('click',()=>setTab(b.dataset.tab));b.addEventListener('keydown',e=>{const tabs=[...document.querySelectorAll('[data-tab]')];let i=tabs.indexOf(b);if(e.key==='ArrowRight')i=(i+1)%tabs.length;else if(e.key==='ArrowLeft')i=(i-1+tabs.length)%tabs.length;else if(e.key==='Home')i=0;else if(e.key==='End')i=tabs.length-1;else return;e.preventDefault();setTab(tabs[i].dataset.tab);tabs[i].focus();});});
function changeFont(delta){font=Math.min(26,Math.max(15,font+delta));document.documentElement.style.setProperty('--font',font+'px');document.documentElement.style.fontSize=font+'px';$('fontSize').textContent=font+'px';}
$('larger').addEventListener('click',()=>changeFont(1));$('smaller').addEventListener('click',()=>changeFont(-1));changeFont(0);
const chip=id=>{const p=D.papers[id];return p?`<button class="chip" data-paper="${safe(id)}">${safe(id)} · ${safe(p.title.split(':')[0])}</button>`:'';};
function showFamily(id){selected=id;const f=D.families.find(x=>x.id===id);if(!f)return;$('familyDetail').style.setProperty('--accent',f.color);$('familyDetail').innerHTML=`<span class="tag">${safe(f.level)}</span><h2>${safe(f.title)} — ${safe(f.question)}</h2><dl><dt>동기</dt><dd>${safe(f.why)}</dd><dt>문제 정의</dt><dd>${safe(f.problem)}</dd><dt>해결 아이디어</dt><dd>${safe(f.idea)}</dd><dt>달성한 효과</dt><dd>${safe(f.effect)}</dd><dt>남은 범위</dt><dd>${safe(f.limit)}</dd></dl><div class="axislist">${f.axes.map((v,i)=>`<p><strong>${['표현','탐색','불확실성','실행'][i]}</strong> · ${safe(v)}</p>`).join('')}</div><h3>자료집에서 이어 읽기</h3><div class="chips">${f.papers.map(chip).join('')}</div>${f.refs.length?'<p>추가 출처: '+f.refs.map(id=>{const s=D.history.find(x=>x.id===id);return `<a href="${safe(s.url)}" target="_blank" rel="noopener">${safe(id)} · ${safe(s.title.split(':')[0])}</a>`;}).join(' / ')+'</p>':''}`;document.querySelectorAll('[data-select-family]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.selectFamily===id)));}
$('familyButtons').innerHTML=D.families.map(f=>`<button data-select-family="${f.id}" aria-pressed="false">${safe(f.title)}</button>`).join('');
document.querySelectorAll('[data-family]').forEach(n=>{const choose=()=>{showFamily(n.dataset.family);$('familyDetail').scrollIntoView({behavior:'smooth',block:'start'});};n.addEventListener('click',choose);n.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose();}});});
document.querySelectorAll('[data-select-family]').forEach(b=>b.addEventListener('click',()=>showFamily(b.dataset.selectFamily)));
function renderRows(){const term=$('search').value.trim().toLocaleLowerCase(),group=$('group').value;const rows=D.rows.filter(r=>(group==='all'||r.group===group)&&[...Object.values(r),D.papers[r.id]?.title].join(' ').toLocaleLowerCase().includes(term));$('count').textContent=rows.length+' / '+D.rows.length+'편';$('paperRows').innerHTML=rows.map(r=>`<tr><td><button data-paper="${r.id}">${safe(r.name)}</button><small>${safe(r.id)} · ${safe(D.papers[r.id]?.year)}</small></td><td>${safe(r.representation)}</td><td>${safe(r.search)}</td><td>${safe(r.uncertainty)}</td><td>${safe(r.execution)}</td></tr>`).join('')||( '<tr><td colspan="5">검색 조건에 맞는 연구가 없습니다.</td></tr>');}
$('search').addEventListener('input',renderRows);$('group').addEventListener('change',renderRows);
function openPaper(id){const p=D.papers[id];if(!p)return;$('paperDetail').innerHTML=`<span class="tag">${safe(id)} · ${safe(p.year)} · ${safe(p.venue)}</span><h2 id="paperTitle">${safe(p.title)}</h2><p>${safe(p.authors)}</p><h3>연결되는 문제와 기여</h3><p>${safe(p.role)}</p><h3>읽을 때 남겨둘 경계</h3><p>${safe(p.limit)}</p><p><a href="${safe(p.source)}" target="_blank" rel="noopener">공식 출처·서지</a>${p.pdf?` · <a href="${safe(p.pdf)}" target="_blank" rel="noopener">자료집 PDF</a>`:''}</p>`;$('paperDialog').showModal();}
document.addEventListener('click',e=>{const n=e.target.closest('[data-paper]');if(n)openPaper(n.dataset.paper);});$('closeDialog').addEventListener('click',()=>$('paperDialog').close());
$('history').innerHTML=D.history.map(s=>`<div class="sourceitem"><strong>${safe(s.id)} · ${safe(s.title)}</strong><p>${safe(s.authors)}${s.year?' · '+safe(s.year):''}</p><p>${safe(s.note)}</p><small>${safe(s.verified)}</small><p><a href="${safe(s.url)}" target="_blank" rel="noopener">출처 열기</a></p></div>`).join('');
showFamily('action');renderRows();
const requestedPaper=new URLSearchParams(location.search).get('paper');
if(requestedPaper&&D.papers[requestedPaper]){setTab('axes');openPaper(requestedPaper);}
</script></body></html>'''
(OUT/'html/temporal_research_map.html').write_text(PAGE.replace('__SVG__',svg).replace('__BELIEF_SVG__',belief_svg).replace('__CATALOG_COUNT__',str(len(sources))).replace('__PDF_COUNT__',str(sum((LIT / x['path']).exists() for x in sources.values()))).replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')))
print(f'Built lineage SVG/HTML: {len(rows)} comparison rows, {len(history)} supplementary sources.')
