#!/usr/bin/env bash
# ===== 여기만 수정 =====
BENCHMARKS=(all) # 1 Tomato / 2 Butler / 3 Barman / 4 Cafe / 5 Machine Shop / 6 Prob Match Cellar
INSTANCES=(p1)
SEEDS=({1..10})
HEURISTICS=(
  ptrpg temporal_landmark optic sapa_min_slack lpg_time_threats til_relaxed
  sapa_maxspan sapa_sumspan window_work duration_work work_slack work_threats work_til
)
MAX_STEPS=200
SEARCH_TIME=5       # Time limit per decision (s)
SEARCH_ITERATIONS=0 # 0: use the time limit. Positive: fixed path-sampling iterations per decision.
SEARCH_DEPTH=40
SELECTION=rootInterval
EXPLORATION=10
DISCOUNT=0.95
DECISION_LIMIT=10  # 탐색 결과 반환과 실행 처리를 포함한 응답 상한(초)
MEMORY_GIB=12
EVALUATION_HORIZON=3600
# ======================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
mkdir -p results/tp_mcts_mdp
exec "${PYTHON:-python3}" -B code/tools/run_mdp_batch.py \
  --output-prefix "results/tp_mcts_mdp/steps${MAX_STEPS}.search${SEARCH_TIME}s." \
  --seeds "${SEEDS[@]}" --heuristics "${HEURISTICS[@]}" \
  -- ./run/run_mdp.sh \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" --steps "$MAX_STEPS" \
  --planning-time "$SEARCH_TIME" --iterations "$SEARCH_ITERATIONS" --depth "$SEARCH_DEPTH" \
  --selection-type "$SELECTION" --exploration "$EXPLORATION" --discount "$DISCOUNT" \
  --decision-limit "$DECISION_LIMIT" --cpus 1 --memory-gib "$MEMORY_GIB" \
  --evaluation-horizon "$EVALUATION_HORIZON"
