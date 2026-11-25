#!/usr/bin/env bash

# ===== 여기만 수정 =====
PYTHON="python3"
BUILD_DIR="code/01_TP_MCTS_CPP/build/portable"
BUILD_JOBS=2
# ======================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
local_tools="$project_root/asset/cache/tp_mcts_cpp/build-tools"
if [[ -d "$local_tools" ]]; then
  export PYTHONPATH="$local_tools${PYTHONPATH:+:$PYTHONPATH}"
fi
if ! "$PYTHON" -c 'import cmake, ninja, ziglang' 2>/dev/null; then
  echo 'C++ 빌드 도구가 필요합니다. 한 번 설치한 후 다시 실행하세요:' >&2
  echo "$PYTHON -m pip install --target asset/cache/tp_mcts_cpp/build-tools -r code/01_TP_MCTS_CPP/requirements-build.txt" >&2
  exit 1
fi
cmake_binary="$("$PYTHON" -c 'import cmake; print(cmake.CMAKE_BIN_DIR + "/cmake")')"
ninja_binary="$("$PYTHON" -c 'import pathlib,ninja; candidates=[pathlib.Path(ninja.__file__).parent.parent/"bin/ninja"]; candidates += [pathlib.Path(ninja.BIN_DIR)/"ninja"] if ninja.BIN_DIR else []; print(next(p for p in candidates if p.is_file()))')"
# Zig's standard-library probe can write a file named "-" in the current directory.
mkdir -p "$BUILD_DIR"
build_path="$(cd -- "$BUILD_DIR" && pwd)"
"$cmake_binary" -E chdir "$build_path" "$cmake_binary" --fresh -S "$project_root/code/01_TP_MCTS_CPP" -B "$build_path" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE="$project_root/code/01_TP_MCTS_CPP/cmake/zig-toolchain.cmake" \
  -DPython3_EXECUTABLE="$(command -v "$PYTHON")" \
  -DCMAKE_MAKE_PROGRAM="$ninja_binary" -DTP_MCTS_PORTABLE=ON
"$cmake_binary" --build "$BUILD_DIR" --parallel "$BUILD_JOBS"
printf 'CLOSE\n' | "$BUILD_DIR/tp_mcts" --server
echo "완료: $BUILD_DIR/tp_mcts (호스트·Docker 공통 정적 바이너리)"
