#!/usr/bin/env bash
# ===== 여기만 수정 =====
BENCHMARKS=(1 2 3 4 5 6)              # Tomato / Butler / Barman / Cafe / Machine Shop / Prob Match Cellar
INSTANCES=(p1)
SEEDS=({1..10})                        # 두 선택 방식에 공통으로 적용
HEURISTICS=(
  ptrpg temporal_landmark optic sapa_min_slack lpg_time_threats til_relaxed
  sapa_maxspan sapa_sumspan window_work duration_work work_slack work_threats work_til
)
SELECTIONS=(avg rootIntervalConditional) # Earliest / Root-interval (conditional mean)
MAX_STEPS=200
SEARCH_TIME=5                         # Decision time limit (s)
SEARCH_ITERATIONS=0                    # 0: 시간 제한, 양수: decision당 고정 iteration 수
SEARCH_DEPTH=40
EXPLORATION=10
DISCOUNT=0.95
DECISION_LIMIT=10
MEMORY_GIB=12
EVALUATION_HORIZON=3600
# ======================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
mkdir -p results/tp_mcts_mdp
exec "${PYTHON:-python3}" -B code/tools/run_mdp_batch.py \
  --output-prefix results/tp_mcts_mdp/selection. \
  --seeds "${SEEDS[@]}" --heuristics "${HEURISTICS[@]}" --selections "${SELECTIONS[@]}" \
  -- ./run/run_mdp.sh \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" --steps "$MAX_STEPS" \
  --planning-time "$SEARCH_TIME" --iterations "$SEARCH_ITERATIONS" --depth "$SEARCH_DEPTH" \
  --exploration "$EXPLORATION" --discount "$DISCOUNT" --decision-limit "$DECISION_LIMIT" \
  --cpus 1 --memory-gib "$MEMORY_GIB" --evaluation-horizon "$EVALUATION_HORIZON"
