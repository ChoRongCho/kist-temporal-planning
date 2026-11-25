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
# ======================
set -euo pipefail
if (( $# > 0 )) && [[ "$1" != --* ]]; then
  BENCHMARKS=("$1")
  shift
fi
if (( $# > 0 )) && [[ "$1" != --* ]]; then
  INSTANCES=("$1")
  shift
fi
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
exec "$PYTHON" -B code/tools/run_po.py \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" \
  --sims "$SIMULATIONS" --depth "$SEARCH_DEPTH" --steps "$MAX_STEPS" \
  --particles "$PARTICLES" --seed "$SEED" --rollout "$ROLLOUT" \
  --belief-update "$BELIEF_UPDATE" --discount "$DISCOUNT" --exploration "$EXPLORATION" \
  --decision-limit "$DECISION_LIMIT" --episode-limit "$EPISODE_LIMIT" \
  --cpus "$CPU_CORES" --memory-gib "$MEMORY_GIB" "$@"
