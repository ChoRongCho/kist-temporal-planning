#!/usr/bin/env bash

# ===== 여기만 수정 =====
BENCHMARK="05_barman_fo"              # 01_tomato_fo / 02_butler_fo / 05_barman_fo / 06_cafe_fo
# INSTANCES=("p1" "p2" "p3" "p4" "p5") # ("p1" "p2") / ("all")
INSTANCES=("p3") # ("p1" "p2") / ("all")
PLANNER="planners/optic-cplex"      # 프로젝트 기준 경로 또는 절대 경로
PLANNER_OPTIONS=(-N)               # Bash 배열. 예: (-N -h)
CPU_CORES=2                        # 현재 허용된 CPU 중 최대 이 개수에 affinity 설정
MEMORY_GB=12                       # planner 프로세스의 가상 주소 공간 상한, GiB
TIME_LIMIT_SECONDS=300             # 인스턴스당 실제 경과시간 및 CPU 시간 상한, 초
RESULTS_DIR="code/results/optic_fo" # 로그·계획·실행 정보 저장 위치
# =================================

set -euo pipefail
# Optional: ./run/run_optic_fo.sh 06_cafe_fo all (no arguments keeps the settings above).
if (( $# > 0 )); then
  BENCHMARK="$1"
  shift
fi
if (( $# > 0 )); then
  INSTANCES=("$@")
fi
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if ! command -v python3 >/dev/null 2>&1; then
  echo '실행하려면 Python 3가 필요합니다. 프로젝트 Docker 환경에서도 실행할 수 있습니다.' >&2
  exit 1
fi

# Python 표준 라이브러리로 자원을 제한하므로 taskset 등 추가 패키지가 필요 없습니다.
exec python3 "$project_root/code/tools/run_optic_fo.py" "$project_root" "$BENCHMARK" "$PLANNER" "$CPU_CORES" \
  "$MEMORY_GB" "$TIME_LIMIT_SECONDS" "$RESULTS_DIR" "${#INSTANCES[@]}" \
  "${INSTANCES[@]}" "${PLANNER_OPTIONS[@]}"
