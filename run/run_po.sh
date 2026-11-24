#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
BENCHMARKS=("03_pomdp/01_tomato" "03_pomdp/02_butler" "03_pomdp/03_barman" "03_pomdp/04_cafe" "03_pomdp/05_machine_shop" "03_pomdp/06_prob_match_cellar") # 하나만 선택 가능
INSTANCES=("p1") # ("p1" "p2") / ("all")
SIMULATIONS=512
MAX_DEPTH=40
MAX_STEPS=300
PARTICLES=1024
SEED=0 # 정수 / random
ROLLOUT="random" # 공통 기준선. tomato 정책은 tomato_po에서만 사용
BELIEF_UPDATE="tree" # 공통 기준선. reachable은 tomato_po 전용 확장
DISCOUNT=1
EXPLORATION=10
DECISION_LIMIT=5
EPISODE_LIMIT=300
CPU_COUNT=2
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
  --sims "$SIMULATIONS" --depth "$MAX_DEPTH" --steps "$MAX_STEPS" \
  --particles "$PARTICLES" --seed "$SEED" --rollout "$ROLLOUT" \
  --belief-update "$BELIEF_UPDATE" --discount "$DISCOUNT" --exploration "$EXPLORATION" \
  --decision-limit "$DECISION_LIMIT" --episode-limit "$EPISODE_LIMIT" \
  --cpus "$CPU_COUNT" --memory-gib "$MEMORY_GIB" "$@"
