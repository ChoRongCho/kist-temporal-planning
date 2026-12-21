# TP-MCTS 휴리스틱 비교 실험

전체 계획 실험과 고정 상태에서 다음 action 하나를 선택한 실험을 한 보고서에 모았다. 결과표는 각 배치에서 사용한 평가기와 벤치마크를 기준으로 작성했다. 공통 휴리스틱 이름은 하나로 정하고, 배치별 구현 차이는 부록에 적었다.

## PDF 빌드

VS Code에서 `main.tex`를 열고 LaTeX Workshop의 **Build LaTeX project**를 실행한다. `main.tex`의 빌드 지시가 이 폴더의 `build.sh`를 선택한다. 터미널에서는 이 폴더에서 아래 명령을 실행하면 된다.

```bash
./build.sh
```

`xelatex`이 설치돼 있으면 스크립트가 바로 사용한다. `xetex`만 설치된 경우에는 `xelatex.ini`로 임시 포맷을 만들어 빌드한다. 본문에 나눔명조, 고정폭 글꼴에 Noto Sans Mono CJK KR을 사용한다.

## 실험 기록

- [12월 전체 계획 분석](../../results/tp_mcts_mdp/steps300.search5s.upal3zt1/analysis.md)과 [탐색량](../../results/tp_mcts_mdp/steps300.search5s.upal3zt1/search_volume.md). 결과표는 인스턴스별 기록 780개를 집계했다.
- [11월 전체 계획 배치](../../results/tp_mcts_mdp/steps200.search5s.6jixui9z)와 [11월 보고서 원본](../tp-mcts-results/main.tex). 성공 건수는 별도의 인스턴스별 기록 780개를 집계했다.
- [12월 고정 상태 비교](../../results/decision_dq72x337/comparison.md), [채점 기준](../../results/decision_dq72x337/action_quality.md), [decision별 채점 CSV](../../results/decision_dq72x337/action_quality.csv), [상황 목록](../../results/decision_dq72x337/report.md). 기존 14개 설정의 채점은 CSV 840행을 사용했고, 상황별 시각과 후보 수는 각 도메인의 `cases.json`에 기록돼 있다.
- [12월 10일 고정 상태 분석](../../asset/docs/04_연구노트/20261210_TP-MCTS_decision_분석보고서.md)은 서버 배치 `decision_9y9x_ppc`의 분석이다. [Tomato 점수와 rootInterval 계산](../../asset/docs/04_연구노트/20261210.md)과 [초기 상태 PTRPG 기록](../../results/tp_mcts_decision_debug/server_decision_39gbnxbv/01_tomato/case01/ptrpg/decision.json)에서 두 사례의 근거를 확인할 수 있다.
- [Cafe Sapa Sum-Duration 실행 기록](../../results/tp_mcts_mdp/steps300.search5s.upal3zt1/seed1/sapa_sumduration/cafe_fo/p1/trace.jsonl)에서 컵 지지와 빠르게 젓기의 동시 실행을 확인할 수 있다.
- [12월 15일 Temporal Merge-and-Shrink 실행](../../results/tp_mcts_decision_debug/decision_ga5wv6ze/report.md)은 Tomato와 Butler의 6번 상황을 대상으로 했다. [Tomato 후보별 점수](../../results/tp_mcts_decision_debug/decision_ga5wv6ze/01_tomato/case06/report.md)와 [Butler 후보별 점수](../../results/tp_mcts_decision_debug/decision_ga5wv6ze/02_butler/case06/report.md)에 decision JSON과 trace 링크가 있다.
- [12월 16일 Temporal Merge-and-Shrink 순차 재실행 결과](../../results/tp_mcts_decision_debug/decision_9x6rv90q/comparison_summary.md)와 [채점 CSV](../../results/tp_mcts_decision_debug/decision_9x6rv90q/action_quality.csv). 본문 비교표와 두 6번 상황의 상세 결과는 이 배치를 사용한다.
- [12월 16일 앞선 병렬 실행](../../results/tp_mcts_decision_debug/temporal_merge_and_shrink_all.KDEizsG2/report.md)에서도 같은 60개 상황을 평가했다.
- [현재 구현 설명](../../code/01_tp_mcts/src/heuristic/README.md)에는 실행 ID와 12월 당시 OPTIC 및 COLIN-TRH 호출 경로의 차이가 정리돼 있다.

저장소 루트에서 다음 명령으로 Temporal Merge-and-Shrink를 6개 도메인의 1–10번 상황에 적용한다.

```bash
./run/run_debug_60.sh --benchmarks all --heuristics temporal_merge_and_shrink
```
