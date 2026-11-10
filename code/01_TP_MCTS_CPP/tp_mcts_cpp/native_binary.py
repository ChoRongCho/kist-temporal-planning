"""Select and probe the online executable before starting an experiment."""
import json
import os
from pathlib import Path
import subprocess

from .pddl_adapter import InputError

PLANNER = Path(__file__).resolve().parents[1]


def online_binary():
    explicit = os.environ.get('TP_MCTS_CPP_BINARY')
    candidates = [Path(explicit).expanduser()] if explicit else [
        PLANNER/'build/portable/tp_mcts', PLANNER/'build/online/tp_mcts', PLANNER/'build/tp_mcts']
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return path.resolve()
    raise InputError('실행 가능한 C++ 바이너리가 없습니다. ./run/build_tp_mcts_cpp.sh로 먼저 빌드하세요. '
                     '또는 TP_MCTS_CPP_BINARY에 실행 파일을 지정하세요.')


def probe_online_binary():
    path = online_binary()
    try:
        result = subprocess.run([str(path), '--online-server'], input='CLOSE\n',
                                text=True, capture_output=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise InputError(f'C++ 실행기 사전 검사 실패: {path}\n{error}') from error
    try:
        messages = [json.loads(line) for line in result.stdout.splitlines()]
        valid = result.returncode == 0 and messages == [
            {'protocol': 'TPMCTS_ONLINE1', 'abi': 1}, {'closed': True}]
    except ValueError:
        valid = False
    if not valid:
        diagnostic = result.stderr[-2000:] or result.stdout[-2000:]
        raise InputError(f'C++ 실행기 사전 검사 실패: {path}\n{diagnostic}\n'
                         '호스트·Docker 공통 빌드: ./run/build_tp_mcts_cpp.sh\n'
                         'TP_MCTS_CPP_BINARY를 지정했다면 해당 바이너리도 확인하세요.')
    return path
