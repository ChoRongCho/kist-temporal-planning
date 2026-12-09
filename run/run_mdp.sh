#!/usr/bin/env bash
# ===== 여기만 수정 =====
# 1 Tomato / 2 Butler / 3 Barman / 4 Cafe / 5 Machine Shop / 6 Prob Match Cellar
BENCHMARKS=(3) # 인수 없이 실행할 도메인
INSTANCES=("p1") # ("all")
HEURISTIC=("ptrpg") # ("all") / ("ptrpg" "optic"). 목록은 ./run/run_mdp.sh --list
SEED=("0") # ("random") / ("1-10") / ("2-10") / ("1" "2" "3")
SEARCH_TIME=1  # 한 번의 행동 선택에 사용하는 탐색 시간(초)
SEARCH_ITERATIONS=0 # 0: 시간 기반, 양수: 고정 탐색 횟수
SEARCH_DEPTH=40
SELECTION="rootInterval" # avg / rootInterval / rootIntervalConditional / max
EXPLORATION=10
DISCOUNT=0.95 # 확률적 MDP에 적용
DECISION_LIMIT=5  # 결정 1회의 응답 제한(초)
MAX_STEPS=200     # 인스턴스당 최대 실행 스텝. 행동 시작·종료와 자동 이벤트를 각각 1회로 계산
CPU_CORES=2       # 단일 실행용. 비교·병렬 실험은 아래 COMPARE_CPU_CORES 사용
MEMORY_GIB=12
NATIVE_TRACE=0
# 휴리스틱 비교 기본값 (mdp / pddl / batch)
COMPARE_BENCHMARKS=(all)
COMPARE_SEARCH_TIME=5
COMPARE_DECISION_LIMIT=10
COMPARE_CPU_CORES=1 # 실험 1건에 배정할 코어 수. batch에서 2로 두면 20코어로 최대 10건 실행
BATCH_MAX_CORES=20  # batch 전체가 사용할 물리 코어 수의 상한
# ======================
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
planner=code/01_tp_mcts
python="${PYTHON:-python3}"
case ${1:-} in
  -h|--help)
    cat <<'HELP'
./run/run_mdp.sh [--benchmarks 3 --instances p1 --heuristics all --seeds 1-10] [--dry-run]
./run/run_mdp.sh --list
./run/run_mdp.sh [mdp|pddl] [all|paper|variants|legacy|휴리스틱 ...] [--seeds random] [--dry-run]
./run/run_mdp.sh batch all --seeds 1-10 [--max-cores 20] [--cores-per-run 1] [--dry-run]
./run/run_mdp.sh batch ptrpg --seeds 2-10 --selections avg rootIntervalConditional

모든 모드가 상단 HEURISTIC과 SEED 배열을 읽습니다. 명령행에서 지정한 값이 우선합니다.
mdp와 pddl은 선택한 휴리스틱을 여섯 도메인의 p1에 순서대로 적용합니다.
batch는 같은 휴리스틱에서 도메인·instance·seed 조합을 병렬 실행합니다. --selections로 선택 방식도 비교합니다.
각 모드의 옵션은 모드 이름 뒤에 --help를 붙여 확인하세요.
아래는 기본 MDP 실행 옵션입니다.
HELP
    exec "$python" -B "$planner/main.py" --fo --help ;;
  --list) exec "$python" -B "$planner/tools/run_heuristics.py" mdp "$@" ;;
  mdp|pddl|batch) mode=$1; shift ;;
  ''|-*) mode=single ;;
  *) mode=mdp ;;
esac
if [[ $mode != single ]]; then
  BENCHMARKS=("${COMPARE_BENCHMARKS[@]}")
  SEARCH_TIME=$COMPARE_SEARCH_TIME
  DECISION_LIMIT=$COMPARE_DECISION_LIMIT
  CPU_CORES=$COMPARE_CPU_CORES
  if (( $# )) && [[ $1 != -* ]]; then
    HEURISTIC=()
    while (( $# )) && [[ $1 != -* ]]; do HEURISTIC+=("$1"); shift; done
  fi
fi
selection_args=(--heuristics "${HEURISTIC[@]}" --seeds "${SEED[@]}")
common=(--benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}"
        --planning-time "$SEARCH_TIME" --decision-limit "$DECISION_LIMIT"
        --steps "$MAX_STEPS" --iterations "$SEARCH_ITERATIONS"
        --cpus "$CPU_CORES" --memory-gib "$MEMORY_GIB"
        --depth "$SEARCH_DEPTH" --selection-type "$SELECTION" --exploration "$EXPLORATION")
if (( NATIVE_TRACE )); then common+=(--native-trace); fi
if [[ $mode != pddl ]]; then common+=(--discount "$DISCOUNT"); fi

if [[ $mode == mdp || $mode == pddl ]]; then
  if [[ $mode == pddl && -z ${PYTHON:-} && -x "$planner/build/pddl-python/bin/python" ]] &&
     "$planner/build/pddl-python/bin/python" -c 'import networkx, numpy' 2>/dev/null; then
    python="$planner/build/pddl-python/bin/python"
  fi
  exec "$python" -B "$planner/tools/run_heuristics.py" "$mode" "${selection_args[@]}" "${common[@]}" "$@"
fi

worker=("$python" -B "$planner/main.py" --fo "${common[@]}")
if [[ $mode == batch ]]; then
  exec "$python" -B code/tools/run_mdp_batch.py \
    --output-prefix "results/tp_mcts_mdp/steps${MAX_STEPS}.search${SEARCH_TIME}s." \
    --max-cores "$BATCH_MAX_CORES" "$@" -- "${worker[@]}" "${selection_args[@]}"
fi
exec "${worker[@]}" "${selection_args[@]}" "$@"
