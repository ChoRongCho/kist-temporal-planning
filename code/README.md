# 코드 안내

두 C++ 플래너는 각각의 소스, 의존성, 빌드와 테스트를 갖는다. 벤치마크 입력은 프로젝트 루트의 [benchmark](../benchmark/README.md), 실행 결과는 `results/`에 둔다.

| 위치 | 역할 | 실행 |
| --- | --- | --- |
| [01_tp_mcts](01_tp_mcts/README.md) | 완전관측 확률적 시간 계획 | [run_mdp.sh](../run/run_mdp.sh) |
| [02_pomcp](02_pomcp/README.md) | 부분관측 시간 계획 및 환경 재생 | [run_pomdp.sh](../run/run_pomdp.sh) |
| [heuristic_example](heuristic_example/README.md) | Python으로 potential과 남은 서빙 기회 계산 연습 | `python3 code/heuristic_example/01_potential.py` |
| [tools](tools/) | 벤치마크 경로, 배치 실행, 계획 검증, 결과 분석 | |
| [tests](tests/) | 프로젝트 실행기와 입력의 통합 테스트 | |
| [reference](reference/README.md) | 논문 원본 구현과 이전 비교 실행 | |
| [data](data/README.md) | 논문 원본 입력과 기존 비교 자료 | |

`baseline_common/`은 `reference/`의 이전 비교 구현에서 사용한다. 각 플래너의 파일 위치와 단일 실행 명령은 해당 README에 정리했다. [이전 경로와 현재 경로](../asset/docs/01_guideline/PROJECT_LAYOUT.md#2026-12-03-c-플래너-폴더)
