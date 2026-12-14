# TP-MCTS 도구

| 폴더 | 역할 | 진입점 |
| --- | --- | --- |
| [`build/`](build/) | TP-MCTS와 논문 대조용 OPTIC·COLIN 빌드 | [TP-MCTS 빌드](build/build_tp_mcts_cpp.sh) |
| [`build/patches/`](build/patches/) | 원 저자 플래너의 prefix 재생을 위한 빌드 패치와 헤더 | [OPTIC 빌드](build/build_optic_reference.sh) · [TIL-Relaxed 빌드](build/build_til_reference.sh) |
| [`experiments/`](experiments/) | 휴리스틱 비교 실험 실행 | [run_mdp.sh](../../../run/run_mdp.sh) |
| [`diagnostics/`](diagnostics/) | 고정 decision 상황 재생과 후보 점수 비교 | [run_debug_60.sh](../../../run/run_debug_60.sh) · [상황 정의](diagnostics/decision_cases.json) |
| [`audits/`](audits/) | 저장된 실행 기록 검증, 원본 Python 대조, 과거 벤치마크 feasibility 재생 | [배치 검증](audits/audit_mdp_batch.py) · [장보기 deadline 대조](audits/audit_shopping_deadline.py) |

Feasibility 재생 스크립트는 만든 당시의 action 이름과 효과를 사용한다. 다른 버전의 벤치마크를 검증할 때는 당시 입력이 필요하다.
