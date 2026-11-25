# 공통 입력 연결과 논문 대조 — 2026-10-28

**후속 변경:** 05 MRTA는 MATLAB 소스를 해석한 Python backend로 전환했다. MATLAB·Octave 없이 공통 독립 작업을 3초에 완료한다. [포팅 범위와 검증](../05_MRTA/PYTHON_PORT.md) · [새 비교 원자료](../../../results/mrta_python_20261028/comparison/summary.json). 아래 표와 실행 로그는 Python 포팅 이전 입력 통합 시점의 기록이며, 그때의 `runtime_unavailable`을 현재 상태로 해석하지 않는다.

01–07은 같은 `code/data` 입력을 읽어 지원 여부를 보고한다. 실행 가능한 범위에서는 각 방법의 탐색기를 호출한다. **모든 baseline이 연구 문제 전체를 구현한 상태라는 뜻은 아니다.** `00_changmin`은 파일 164개의 SHA-256을 변경 전후 대조해 변경이 없음을 확인했다.

## 변경 내용

- 공통 선택자: `--instance`, 또는 `--domain`·`--problem`·`--config`, 또는 `--scenario`.
- 공통 진단: `--check-input`. 지원 불가·미구현은 이유와 `success: null`을 반환한다.
- [compare_baselines.py](../../tools/compare_baselines.py): 01–07 선택·독립 프로세스 실행·입력 SHA-256 검사·실패 유형 분리. 기본 비교에서 00은 제외한다.
- 05·06의 종전 전용 JSON 실행기는 `--native`로 보존했다.
- `data/readme.md` → [data/README.md](../../data/README.md), `data/paper/readme.md` → [data/paper/README.md](../../data/paper/README.md). 00 밖의 문서 참조도 수정했다.

## 미연결 구현의 원문 확인과 조치

| 방법 | 확인한 원문 | 이번 조치와 범위 |
|---|---|---|
| MRTA | [PDF 5–6쪽](../05_MRTA/MRTA.pdf#page=5): task deadline·capability·coalition·battery·작업 분할/인계. Task precedence는 포함하지 않는다고 명시 | 정적인 조건·양의 end 효과를 갖는 **독립 필수 작업**만 원본 할당기로 변환. 확률 효과·선후관계·선택적 행동·외생 이벤트·중단·release는 거절. 실제 원본 MATLAB/Octave 실행은 미검증 |
| PDTS/IPDTS | [PDF 7–9쪽, Def. 3·Alg. 1–3](../06_PDTS_IPDTS/PDTS_IPDTS.pdf#page=7): NBA 상태·ATS task·배정·예상 위치/시각·최대 완료 시각 비용. [11–12쪽](../06_PDTS_IPDTS/PDTS_IPDTS.pdf#page=11): local NFA를 사용하는 IPDTS | 기존 Python PDTS는 유지. 공통 결정론적 temporal 상태 그래프를 NBA로 컴파일하고 PDTS에 연결. 이 경로는 IPDTS가 아니며 확률 효과를 거절 |
| Modular Printers | [PDF 18–25쪽](../07_Modular_Printers/Modular_Printers.pdf#page=18): regression·시간 네트워크·자원 순서·planning graph heuristic. [37–40쪽](../07_Modular_Printers/Modular_Printers.pdf#page=37): 미래 상태 예측·Chained Best-First Search. [50쪽](../07_Modular_Printers/Modular_Printers.pdf#page=50): temporal STRIPS/PDDL 사이의 자체 표현 | 같은 입력의 검증 진입점만 추가. 이전 “GitHub 구현이 없으면 보류” 요청을 유지해 **planner는 미구현**. 다른 탐색기를 논문 구현으로 표기하지 않음 |

저장소 확인 이력은 [upstream_source_status.json](upstream_source_status.json)에 있다. 07의 공개 코드가 존재하지 않는다고 증명한 것은 아니다.

### PDTS 변환의 의미

노드는 현재 사실·절대 시각·진행 중 행동과 종료 시각·관측한 목표를 포함한다. 공통 temporal model에서 합법적인 start/interrupt/wait 전이를 생성하고, 목표 달성 상태에 종료용 수용 self-loop를 추가한다. 시각별 가상 clock robot의 이동 완료 시각으로 원 전이의 절대 시각을 표현해, native PDTS의 `max(ready)` 비용과 원 경과시간을 맞춘다. 실제 로봇 배정 정보를 추정해서 추가한 것은 아니다.

선택된 경로는 원 model에서 다시 실행해 성공과 makespan을 검사한다. 외생 이벤트의 미래 목록은 전달하지 않으며, 관측 결과가 예상과 다르면 현재 상태에서 재컴파일한다. 이 변환은 원문의 compact ATS 대신 **시간 상태를 명시적으로 열거**하므로 지수적인 전처리 비용이 발생할 수 있다. 변환 비용도 탐색 시간에 포함한다. 상태/깊이/시간 상한에 걸리면 `compilation_complete: false`를 남기며, 제한된 그래프의 탐색 실패를 원 문제의 불가능성으로 해석하지 않는다.

## 기존 25개 입력의 지원 범위

| 방법 | 변환·입력 지원 | 미지원 | 미구현 |
|---|---:|---:|---:|
| 01 TP-MCTS | 25 | 0 | 0 |
| 02 HOPS 변형 | 25 | 0 | 0 |
| 03 OnPlan 변형 | 25 | 0 | 0 |
| 04 RAE-UPOM 변형 | 25 | 0 | 0 |
| 05 MRTA 독립 작업 변환 | 5 | 20 | 0 |
| 06 PDTS 상태 그래프 변형 | 7 | 18 | 0 |
| 07 Modular Printers | 0 | 0 | 25 |

이는 **입력 적합성 검사**다. 지원 입력을 전부 해결했거나 원 논문의 전체 모델을 구현했다는 의미가 아니다. MRTA에서 적합 판정을 받은 5개는 모두 전용 JSON validator까지 통과했다. 세부 이유·파일 hash는 [support_audit.json](../../../results/common_input_20261028/support_audit.json)에 있다.

## 실제 실행 확인

아래는 seed 0의 연결 확인이다. 누적 탐색 시간은 각 결정 호출의 wall time 합계이며 초 단위다. 지원 불가·미구현·환경 부재를 계획 실패로 세지 않았다.

### Hosting-1 — 같은 Docker 이미지에서 01–07

조건: 결정당 0.1초 soft budget, iterations 1000, depth 30.

| 방법 | 상태 | 경과시간 | 누적 탐색 시간 |
|---|---|---:|---:|
| tp_mcts | success | 10 | 0.400118 |
| hops | success | 10.0 | 0.006172 |
| onplan | success | 10.0 | 0.831894 |
| rae_upom | plan_failed | 10.0 | 0.000071 |
| mrta | unsupported | — | — |
| pdts_ipdts | success | 10.0 | 0.005847 |
| modular_printers | unimplemented | — | — |

[원자료·설정·입력 hash](../../../results/common_input_20261028/hosting_docker/summary.json).

HOPS와 PDTS 변형은 `cook 0–10`, `clean 5–10`으로 종료를 맞췄다. RAE 변형은 자동 생성 method의 순차 수행 때문에 청소 마감을 놓쳤다. 명시적인 병렬 method가 없는 **현재 adapter의 제한**이며, RAE 원 논문 전체에 대한 실패 판정이 아니다.

### 독립 작업 2개 — host Python

조건: 결정당 0.1초 soft budget, iterations 1000, depth 60.

| 방법 | 상태 | 경과시간 | 누적 탐색 시간 |
|---|---|---:|---:|
| tp_mcts | runtime_unavailable | — | — |
| hops | success | 3.0 | 0.000315 |
| onplan | success | 6.0 | 0.626212 |
| rae_upom | success | 5.0 | 0.000076 |
| mrta | runtime_unavailable | — | — |
| pdts_ipdts | success | 3.0 | 0.011649 |
| modular_printers | unimplemented | — | — |

[원자료·설정·입력 hash](../../../results/common_input_20261028/independent/summary.json).

이 입력의 최단 makespan은 3초다. 별도 Docker 실행에서 원 TP-MCTS도 같은 파일을 읽고 3초 계획으로 성공했다. [TP-MCTS 원자료](../../../results/common_input_20261028/independent_docker/summary.json). MRTA는 변환까지 가능하지만 host에 MATLAB/Octave가 없어 실행하지 않았다. 이번 작업에서 MRTA Docker 실행을 우회하거나 다시 시도하지 않았다.

### 긴급 요청·cleanup·전체 재시작 — host Python

조건: 결정당 0.2초 soft budget, iterations 3000, depth 60.

| 방법 | 상태 | 경과시간 | 누적 탐색 시간 |
|---|---|---:|---:|
| tp_mcts | unsupported | — | — |
| hops | success | 14.0 | 0.003358 |
| onplan | success | 14.0 | 3.668013 |
| rae_upom | success | 14.0 | 0.200272 |
| mrta | unsupported | — | — |
| pdts_ipdts | success | 14.0 | 0.076854 |
| modular_printers | unimplemented | — | — |

[원자료·설정·입력 hash](../../../results/common_input_20261028/interrupt_restart/summary.json).

PDTS 변형은 `cook@0 → 요청 관측@2 → place_knife@2 → interrupt@2 → cleanup 완료@3 → serve 3–5 → cook 재시작 5–13`을 실행했다. 전체 근무 종료까지 관측하는 설정이므로 결과 `time`은 14초다. 나머지 세 변형도 기존 목표와 새 요청을 모두 완료했다. [PDTS 실행 trace](../../../results/common_input_20261028/interrupt_restart/pdts_ipdts_0.json).

### 확률 효과·재시도 — host Python

조건: 결정당 0.1초 soft budget, iterations 1000, depth 30.

| 방법 | 상태 | 경과시간 | 누적 탐색 시간 |
|---|---|---:|---:|
| tp_mcts | unsupported | — | — |
| hops | success | 4.0 | 0.000348 |
| onplan | success | 4.0 | 0.336825 |
| rae_upom | success | 5.0 | 0.000132 |
| mrta | unsupported | — | — |
| pdts_ipdts | unsupported | — | — |
| modular_printers | unimplemented | — | — |

[원자료·설정·입력 hash](../../../results/common_input_20261028/stochastic_retry/summary.json).

## 검증과 해석의 한계

| 검사 | 결과 |
|---|---|
| 공통 환경·기존 3개 변형·새 입력 계약·MRTA 변환·PDTS 시간 변환 | 31개 테스트 통과 |
| MRTA 원본 무결성·bridge·schedule 검사 | 14개 테스트 통과. 실제 원본 계산 검증과 구분 |
| 기존 native PDTS/IPDTS | 28개 테스트 통과 |
| 전체 | **73개 테스트 통과** |
| `00_changmin` 보존 | 164개 파일의 SHA-256 동일 |
| 실제 01 TP-MCTS | 기존 Docker 이미지에서 Hosting-1·새 독립 작업 입력 모두 성공 |

[기계 판독 검증 기록](../../../results/common_input_20261028/verification.json). 실행 명령과 옵션은 [README.md](../../README.md)에 있다.

이번 결과는 동일 입력 연결과 기능 점검이다. 반복 seed·문제 크기별 통계·방법별 domain knowledge와 변환 비용을 통제한 우월성 실험은 아니다. 특히 02–04는 기존 연구용 변형이고, 06의 temporal 연결도 논문에 없는 상태 그래프 컴파일이다. 이 결과로 원 논문의 성능·표현력·신규성을 판단하지 않는다.

현재 공통 환경은 **완전관측·고정 duration**이다. 연구 문제의 부분관측 belief와 확률적 행동 종료시간은 구현하지 않았다. 탐색 시간도 근무 경과시간에 합산하지 않으므로, 실제 운영 중 계산 지연까지 고려한 deadline 보장은 아직 측정한 것이 아니다.
