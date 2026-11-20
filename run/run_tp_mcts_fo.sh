#!/usr/bin/env bash

# ===== 여기만 수정 =====
PYTHON="python3"
BENCHMARKS=("01_tomato_fo" "02_butler_fo")
# INSTANCES=("p1" "p2" "p3" "p4" "p5")
INSTANCES=("p1")
SEARCH_TIME=1               # 원본과 같은 시간 예산 기반 탐색, 초
SEARCH_ITERATIONS=0         # 0: 시간 기반. 양수: 원본/C++ 고정 반복 비교용
SEARCH_DEPTH=40
NATIVE_TRACE=0              # 1: 모든 탐색 분기·PTRPG 층을 JSONL로 기록. 분석에는 고정 반복 권장
DECISION_LIMIT=5            # 상태 전달·탐색·dispatch 전체 응답 제한, 초
CPU_CORES=2
MEMORY_GB=12                # native planner RLIMIT_AS, GiB
TIME_LIMIT=300              # 인스턴스별 벽시계 상한, 초
MAX_STEPS=1000              # start/end snap action 수 기준
SEED=0
RESULTS_DIR="code/results/tp_mcts_fo"
# ======================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
trace_args=()
if (( NATIVE_TRACE )); then
  trace_args=(--native-trace)
fi
exec "$PYTHON" -B "$project_root/code/tools/run_tp_mcts_fo.py" \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" \
  --search-time "$SEARCH_TIME" --search-iterations "$SEARCH_ITERATIONS" \
  --search-depth "$SEARCH_DEPTH" --decision-limit "$DECISION_LIMIT" \
  --cpu-cores "$CPU_CORES" --memory-gb "$MEMORY_GB" \
  --time-limit "$TIME_LIMIT" --max-steps "$MAX_STEPS" \
  --seed "$SEED" --results-dir "$RESULTS_DIR" "${trace_args[@]}" "$@"
