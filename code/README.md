# 코드 안내

현재 PO 실험의 시작점은 루트의 [run/run_pomdp.sh](../run/run_pomdp.sh)다. 모델 파일은 [benchmark/](../benchmark/README.md)에 있고, 이 폴더에는 구현·실행 도구·검사를 둔다. 실행 결과는 프로젝트 루트의 `results/`에 저장한다.

| 위치 | 역할 |
|---|---|
| [09_POMCP_cpp](09_POMCP_cpp/README.md) | C++ POMCP 및 네 PO 도메인이 공유하는 시간 전이·관측·환경 실행 |
| [01_TP_MCTS_CPP](01_TP_MCTS_CPP/README.md) | 원본 TP-MCTS의 C++ 이식 및 기존 FO 비교 |
| [tools](tools/) | 배치 실행, 입력·계획 검증, 로그 분석 Python |
| [tests](tests/) | 공통 입력·기존 baseline·FO·관측 모델 회귀 검사 |
| [benchmark_catalog.py](benchmark_catalog.py) | 루트 benchmark 경로·문제 선택·이전 번호 별칭 |
| [baseline_common](baseline_common/) | 이전 비교 구현이 공유하는 입력·측정·실행 계약 |
| [reference](reference/README.md) | 이전 Python 구현, 논문 원본, 리뷰, 검증 이력 |
| [data](data/README.md) | 논문 원본 데이터·기존 공통 입력; 현재 PO 벤치마크는 여기 두지 않음 |

## 자주 수정할 파일

- 도메인·전이·관측: `benchmark/<이름>/domain.yaml`.
- 실제 초기 상태·초기 belief·달력·목표: `benchmark/<이름>/instance/pN.yaml`.
- 공통 실험 모수: `run/run_pomdp.sh` 상단.
- YAML 준비: `09_POMCP_cpp/pomcp_cpp/temporal_input.py`.
- 실제 환경과 시뮬레이션의 공통 전이: `09_POMCP_cpp/src/temporal.cc`.
- 원본 POMCP 선택·확장·backup: `09_POMCP_cpp/src/search.cc`.
- 여러 문제의 실행·결과 요약: `tools/run_po.py`.

`run/`에는 shell script만 둔다. 환경을 준비하는 Python과 planner의 검색 코드는 구분한다. `run_pomdp.sh`는 네 도메인에 다른 정책을 몰래 적용하지 않는다. 기본값은 모두 random/tree이며 Tomato 확장은 명시적으로 선택한다.

## 검사

```bash
./run/run_pomdp.sh --check-input --instances all
python3 -m unittest discover -s code/09_POMCP_cpp/tests -v
python3 -m unittest discover -s code/tests -v
python3 code/tools/check_po_drafts.py
```

마지막 명령은 Tomato·Butler의 원래 FO와 PO 모델 정의를 비교한다. 환경 재생·검색 성공률 검사는 아니다. 기존 FO 실행기와 원본 비교 스크립트도 새 benchmark/reference 경로를 사용한다.

2026-11-20 정리에서 이전 비교 구현은 `reference/`로 이동했다. 데이터·알고리즘 원본과 과거 JSON 실행 결과는 보존했다. 이동으로 달라지는 Python 경로·실행 진입점은 갱신했다. 두 C++ 구현의 위치는 유지했다.
