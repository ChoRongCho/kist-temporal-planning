#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
# 1 Tomato / 2 Butler / 3 Barman / 4 Cafe / 5 Machine Shop / 6 Prob Match Cellar
BENCHMARKS=(all) # 하나만 (1), 여러 개 (1 3), 전체 (all)
INSTANCES=("p1") # ("all")
SEARCH_TIME=1  # 한 번의 행동 선택에 사용하는 탐색 시간(초)
SEARCH_ITERATIONS=0 # 0: 시간 기반, 양수: 고정 탐색 횟수
SEARCH_DEPTH=40
SELECTION="rootInterval" # avg / rootInterval / max
EXPLORATION=10
HEURISTIC="til" # ptrpg / tl (temporal_landmark) / optic / sapa (sapa_min_slack) / lpg (lpg_time_threats) / til (til_relaxed)
DISCOUNT=0.95
DECISION_LIMIT=5  # 결정 1회의 응답 제한(초)
MAX_STEPS=100     # 인스턴스당 최대 실행 스텝. 행동 시작·종료와 자동 이벤트를 각각 1회로 계산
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
  --heuristic "$HEURISTIC" --decision-limit "$DECISION_LIMIT" \
  --steps "$MAX_STEPS" --cpus "$CPU_CORES" --memory-gib "$MEMORY_GIB" \
  --seed "$SEED" --evaluation-horizon "$EVALUATION_HORIZON" "${trace_args[@]}" "$@"
