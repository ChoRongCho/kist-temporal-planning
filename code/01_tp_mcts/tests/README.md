# TP-MCTS 테스트

| 폴더 | 검증 범위 |
| --- | --- |
| [`cpp/`](cpp/) | STN, rootInterval 집계와 legacy 휴리스틱의 C++ 단위 테스트 |
| [`model_input/`](model_input/) | PDDL·YAML 변환, 논문 벤치마크 입력 생성 |
| [`execution/`](execution/) | C++ 프로세스 통신, CLI 옵션, 실행 로그, 독립 실행 |
| [`heuristics/`](heuristics/) | leaf 입력과 계산값, 외부 대조 플래너와의 비교 |
| [`reference_parity/`](reference_parity/) | 원본 TP-MCTS와 상태 전이, 탐색 결과 및 시간 계산 비교 |
| [`support/`](support/) | 테스트에서 사용하는 벤치마크 경로, 원본 플래너 어댑터, 실행 재생 함수 |

프로젝트 루트에서 실행한다.

```bash
./code/01_tp_mcts/tools/build/build_tp_mcts_cpp.sh
python3 -B -m unittest discover -s code/01_tp_mcts/tests -v
python3 -B -m unittest discover -s code/01_tp_mcts/tests -p 'test_native_trace.py' -v
```

빌드 스크립트는 C++ 테스트 실행 파일도 만든다. 빌드 디렉터리를 `ctest --test-dir`에 지정해 실행한다.
