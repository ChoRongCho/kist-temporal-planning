#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
BENCHMARKS=("02_mdp/01_tomato" "02_mdp/02_butler" "02_mdp/03_barman" "02_mdp/04_cafe" "02_mdp/05_machine_shop" "02_mdp/06_prob_match_cellar")
INSTANCES=("p1") # ("all")
SEARCH_TIME=1
SEARCH_ITERATIONS=0 # 0: 시간 기반, 양수: 고정 탐색 횟수
SEARCH_DEPTH=40
SELECTION="rootInterval" # avg / rootInterval / max
EXPLORATION=10
DISCOUNT=0.95
DECISION_LIMIT=5
EPISODE_LIMIT=300
MAX_STEPS=1000
CPU_CORES=2
MEMORY_GIB=12
SEED=0
EVALUATION_HORIZON=3600 # 작업 마감이 없는 Barman/Cafe의 PTRPG 평가용; 작업 제약을 추가하지 않음
NATIVE_TRACE=0
# ======================
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
trace_args=()
if (( NATIVE_TRACE )); then trace_args=(--native-trace); fi
exec "$PYTHON" -B code/01_TP_MCTS_CPP/main.py --fo \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" \
  --planning-time "$SEARCH_TIME" --iterations "$SEARCH_ITERATIONS" \
  --depth "$SEARCH_DEPTH" --selection-type "$SELECTION" --exploration "$EXPLORATION" --discount "$DISCOUNT" \
  --decision-limit "$DECISION_LIMIT" --episode-limit "$EPISODE_LIMIT" \
  --steps "$MAX_STEPS" --cpus "$CPU_CORES" --memory-gib "$MEMORY_GIB" \
  --seed "$SEED" --evaluation-horizon "$EVALUATION_HORIZON" "${trace_args[@]}" "$@"
