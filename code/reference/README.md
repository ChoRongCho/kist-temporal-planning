# 이전 비교 구현과 원본

현재 PO 실험의 입력은 [루트 benchmark](../../benchmark/README.md)에 있고, 실행기는 [C++ POMCP](../02_pomcp/README.md)에 있다. 이 폴더에는 원본 대조와 이전 비교에 쓰인 구현을 보관한다.

| 폴더 | 내용 |
|---|---|
| [00_changmin](00_changmin/README.md) | 기존 모듈 구현·공통 baseline_runtime |
| [01_TP_MCTS](01_TP_MCTS/README.md) | 기존 TP-MCTS Python 입력 연결 및 Unified Planning |
| [01_TP_MCTS_UPSTREAM](01_TP_MCTS_UPSTREAM/README.md) | 원본 대조용 TP-MCTS 스냅샷 |
| [02_HOPS](02_HOPS/README.md) | HOPS에서 착안한 연구용 temporal 변형 |
| [03_OnPlan](03_OnPlan/README.md) | OnPlan에서 착안한 primitive UCT 변형 |
| [04_RAE_UPOM](04_RAE_UPOM/README.md) | Operational method·UPOM 변형 |
| [05_MRTA](05_MRTA/README.md) | MATLAB 원본과 Python 이식·기존 공통 입력 연결 |
| [06_PDTS_IPDTS](06_PDTS_IPDTS/README.md) | 기존 Python PDTS·상태 그래프 입력 변환 |
| [07_Modular_Printers](07_Modular_Printers/README.md) | 입력 계약·구현 보류 기록 |
| [08_TraCE](08_TraCE/) | 기존 TraCE 실험 |
| [09_POMCP](09_POMCP/README.md) | h2r/pomdp-py 원본 스냅샷 |
| [review](review/README.md) | 이전 TP-MCTS 코드 리뷰·진단 도구 |
| reports | 이전 지원 범위·검사 결과·소스 상태 JSON |
| notes | 이전 메모 |

각 방법의 `unsupported`·`unimplemented` 범위를 그대로 둔다. 폴더를 옮겼다는 이유로 논문 원본 재현이나 PO 지원이 추가된 것은 아니다. 공통 baseline 실행기는 `code/tools/compare_baselines.py`로 모았다.

```bash
python3 code/tools/compare_baselines.py --instance paper/03_hosting_1 --check-input
python3 code/reference/01_TP_MCTS/main.py --instance paper/03_hosting_1 --solve
python3 -m unittest discover -s code/reference/05_MRTA/tests -v
python3 -m unittest discover -s code/reference/06_PDTS_IPDTS/tests -v
```

TP-MCTS/POMCP의 vendored 알고리즘 원본은 경로 이동 전과 바이트 동일함을 확인한다. 공통 데이터는 계속 `code/data`에 두고, 관측 fixture만 `benchmark/fixtures`로 옮겼다. 과거 결과 JSON 안의 옛 경로·해시는 역사적 실행 기록이므로 고치지 않는다.
