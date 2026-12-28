# TP-MCTS C++ 실행 확인 — 2026-11-11

현재 소스에서 Linux aarch64 정적 바이너리를 빌드하고 Docker에서 실행했다. 바이너리·빌드 도구 캐시가 처음에는 없었으며, 저장소에 명시된 build requirements를 설치한 뒤 빌드했다. 알고리즘 소스는 수정하지 않았다.

- 소스 커밋: `f3215dcf4e719ce274b4b53ac2e1d9760b524791`
- 바이너리: `code/01_TP_MCTS_CPP/build/portable/tp_mcts`
- SHA-256: `8bf3d1aa3f390940f4f457f74f2222c6e8a99802d8d9eaf007d0394091d7da56`
- 환경: `tp-mcts:local`, Python 3.10.22, NumPy 1.26.4, NetworkX 2.8.8.
- 실행 컨테이너 한도: CPU 2개 상당, 메모리 4GiB, 추가 swap 없음.
- C++ 서버 `TPMCTS_PROCESS1` 응답·종료 정상.

## 검사

| 검사 | 결과 |
|---|---|
| CTest STN 수치 검사 | 1개 통과 |
| 원본 소스·알고리즘 대조 검사 | 7개 통과 |
| Fraction·확률 전이 마이그레이션 검사 | 10개 통과 |

총 18개 검사 통과. 명령·종료 코드는 [tests.json](tests.json), 상세 내용은 [원본 대조 로그](upstream_alignment.log), [Fraction·확률 검사 로그](fraction_and_stochastic.log), [STN 로그](stn_numeric.log)에 저장했다. 원본 대조 검사에는 작은 PDDL을 main.py의 --online으로 실행하고 계획을 검증하는 검사도 포함된다.

## 원본 벤치마크 실행

결정당 검색 0.2초, 깊이 30, rootInterval, seed 0. 동일 시간 예산에서 실행했으며 고정 반복 수 차등 비교와는 별개다.

| 문제 | C++ 결과 | C++ 모델 makespan | Python 원본 결과 |
|---|---|---:|---|
| Hosting-1 | 목표 도달 | 10 | 목표 도달 / 10 |
| Prob Conc+7 | 목표 도달 | 15 | 목표 도달 / 14 |

[실행 요약](upstream/summary.json), [C++ Hosting](upstream/03_hosting_1_cpp_rootInterval.json), [C++ 확률 문제](upstream/16_prob_conc_7_cpp_rootInterval.json). 시간 예산 방식의 난수 소비·반복 수는 구현 속도에 따라 달라질 수 있으므로, 두 구현이 같은 계획을 생성했다는 뜻은 아니다.

## 실제 FO 입력 연결

결정당 검색 0.2초, 깊이 30, 전체 의사결정 제한 5초, 에피소드 검색·실행 벽시계 한도 20초, seed 0. 준비시간은 별도이므로 총 경과시간은 20초보다 길 수 있다. Native 주소 공간 상한은 실행기 기본 12GiB지만 실제 컨테이너 메모리는 4GiB로 제한했다.

| 입력 | 결과 | 기록된 결정 수 | 최대 결정시간 |
|---|---|---:|---:|
| Tomato FO p1 | 20초 에피소드 한도 도달, 목표 미완료 | 96 | 0.245초 |
| Butler FO p1 | 20초 에피소드 한도 도달, 목표 미완료 | 92 | 0.226초 |

[FO 실행 요약](fo/fo_online_5cdpuw_f/summary.json). 두 입력 모두 이 실행에서 C++ 예외나 결정당 5초 응답 초과는 기록되지 않았다. 이 짧은 실행은 FO p1의 완전한 해결을 확인한 결과는 아니다.

## macOS에서 실행

생성한 바이너리는 Linux용이므로 현재 Mac에서는 Docker 안에서 실행한다.

```bash
TEMPORAL_DOCKER_IMAGE=tp-mcts:local ./run_docker.sh \
  python3 -B code/01_TP_MCTS_CPP/main.py --help
```
