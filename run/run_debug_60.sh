#!/usr/bin/env bash

# ===== 여기만 수정 =====
# 1 Tomato / 2 Butler / 3 Barman / 4 Cafe / 5 Machine Shop / 6 Prob Match Cellar
BENCHMARKS=("all")          # 예: (1 2)
CASES=()                    # ()는 각 도메인의 1~10 전체. 예: (1 9)
HEURISTIC=("all")           # 현행 13개. 예: ("ptrpg" "legacy:optic")
SEED=1
SEARCH_ITERATIONS=128       # Decision당 MCTS iterations
SEARCH_DEPTH=40
SELECTION="rootInterval"   # avg / rootInterval / rootIntervalConditional
EXPLORATION=10
DISCOUNT=0.95
RESPONSE_TIMEOUT=120        # 요청당 응답 제한(초)
RESULTS_DIR="results/tp_mcts_decision_debug"
# ======================

set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
export PYTHONHASHSEED=0
settings=(--benchmarks "${BENCHMARKS[@]}" --heuristics "${HEURISTIC[@]}" --seed "$SEED"
          --iterations "$SEARCH_ITERATIONS" --depth "$SEARCH_DEPTH" --selection "$SELECTION"
          --exploration "$EXPLORATION" --discount "$DISCOUNT" --timeout "$RESPONSE_TIMEOUT"
          --results-dir "$RESULTS_DIR")
if (( ${#CASES[@]} )); then
  settings+=(--cases "${CASES[@]}")
fi
exec "${PYTHON:-python3}" -B code/01_tp_mcts/tools/diagnostics/debug_decisions.py "${settings[@]}" "$@"
