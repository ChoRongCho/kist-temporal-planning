#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
# 1 Tomato / 2 Butler / 3 Barman / 4 Cafe / 5 Machine Shop / 6 Prob Match Cellar
BENCHMARKS=(all) # 하나만 (1), 여러 개 (1 3), 전체 (all)
INSTANCES=("p1") # ("p1" "p2") / ("all")
SIMULATIONS=512
SEARCH_DEPTH=40
MAX_STEPS=300
PARTICLES=1024
SEED=0 # 정수 / random
ROLLOUT="random" # 공통 기준선. tomato 정책은 tomato_po에서만 사용
BELIEF_UPDATE="tree" # 공통 기준선. reachable은 tomato_po 전용 확장
DISCOUNT=1
EXPLORATION=10
DECISION_LIMIT=5
EPISODE_LIMIT=300
CPU_CORES=2
MEMORY_GIB=12
# Tomato의 순차 PTRPG/STN 실험
PTRPG_SEARCH_TIME=1
# seed 병렬 실험
BATCH_DOMAINS=(1 3 4 5 6)
BATCH_INSTANCE=p1
BATCH_SEEDS=({1..10})
BATCH_HEURISTICS=(ptrpg)
BATCH_SEARCH_TIME=5
BATCH_MAX_DECISIONS=200
# ======================
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
mode_args=()
case ${1:-} in
  batch)
    shift
    planner="$project_root/code/02_pomcp"
    export PYTHONPATH="$planner${PYTHONPATH:+:$PYTHONPATH}"
    exec "$PYTHON" -B -m pomcp_cpp.temporal_batch \
      --domains "${BATCH_DOMAINS[@]}" --instance "$BATCH_INSTANCE" --seeds "${BATCH_SEEDS[@]}" \
      --heuristics "${BATCH_HEURISTICS[@]}" --search-time "$BATCH_SEARCH_TIME" \
      --max-decisions "$BATCH_MAX_DECISIONS" "$@" ;;
  ptrpg-stn)
    shift
    BENCHMARKS=(1)
    SIMULATIONS=0
    ROLLOUT=random
    BELIEF_UPDATE=reachable
    mode_args=(--ptrpg-stn --planning-time "$PTRPG_SEARCH_TIME") ;;
  -h|--help)
    echo '단계 실행: ./run/run_pomdp.sh [도메인 문제] [옵션]'
    echo 'Tomato PTRPG/STN: ./run/run_pomdp.sh ptrpg-stn [옵션]'
    echo '병렬 실험: ./run/run_pomdp.sh batch [--help]'
    exec "$PYTHON" -B code/tools/run_po.py --help ;;
esac
if (( $# > 0 )) && [[ "$1" != -* ]]; then
  BENCHMARKS=("$1")
  shift
fi
if (( $# > 0 )) && [[ "$1" != -* ]]; then
  INSTANCES=("$1")
  shift
fi
exec "$PYTHON" -B code/tools/run_po.py \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" \
  --sims "$SIMULATIONS" --depth "$SEARCH_DEPTH" --steps "$MAX_STEPS" \
  --particles "$PARTICLES" --seed "$SEED" --rollout "$ROLLOUT" \
  --belief-update "$BELIEF_UPDATE" --discount "$DISCOUNT" --exploration "$EXPLORATION" \
  --decision-limit "$DECISION_LIMIT" --episode-limit "$EPISODE_LIMIT" \
  --cpus "$CPU_CORES" --memory-gib "$MEMORY_GIB" "${mode_args[@]}" "$@"
