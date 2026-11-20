"""Locate and launch the native executable; never download or compile implicitly."""
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parents[1]


def binary_path():
    override = os.environ.get("POMCP_CPP_BINARY")
    candidates = [Path(override)] if override else [BASE / "build/portable/pomcp", BASE / "build/pomcp"]
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate.resolve()
    raise FileNotFoundError(
        "C++ 실행기가 없습니다. POMCP_CPP_BINARY로 지정하거나 "
        "code/09_POMCP_cpp/README.md의 CMake 빌드 안내를 확인하세요."
    )


def run(arguments):
    return subprocess.run([str(binary_path()), *arguments], check=False).returncode
