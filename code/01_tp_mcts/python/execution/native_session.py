"""빌드된 C++ 실행기에 모델을 보내고 decision과 실행 상태를 받는다."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from ..paths import PLANNER
from ..model_input.model_compiler import fact_index
from ..model_input.native_format import export_model

PROTOCOL = "TPMCTS_PROCESS1"
SELECTION_MODES = dict(avg=0, rootInterval=1, max=2, rootIntervalConditional=3)


def binary_info():
    from .native_binary import online_binary
    try:
        path = online_binary()
    except ValueError as error:
        raise RuntimeError(f'C++ executable missing or not executable. Build it first: ./code/01_tp_mcts/tools/build/build_tp_mcts_cpp.sh\n{error}') from error
    if not path.is_file() or not os.access(path, os.X_OK):
        build = PLANNER / ("build/docker" if path == PLANNER / "build/docker/tp_mcts" else "build")
        raise RuntimeError(
            f"C++ executable missing or not executable: {path}\n"
            "Build it first (Python does not compile):\n"
            f"cmake -S {PLANNER} -B {build} -G Ninja -DCMAKE_BUILD_TYPE=Release\n"
            f"cmake --build {build} --parallel\n"
            "Or set TP_MCTS_CPP_BINARY to an existing executable."
        )
    return path, {"binary": str(path), "binary_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                  "protocol": PROTOCOL, "execution": "persistent subprocess"}


# 모델 하나를 올린 프로세스를 관리한다. 같은 세션에서 여러 번 decision과 APPLY를 요청한다.
class CppPlanner:
    def __init__(self, problem, reference=None, seed=0, k=10, trace_path=None):
        self.process = None
        self._stderr = None
        self.actions = list(problem.actions)
        self.facts, self.fact_ids = fact_index(problem)
        path, self.build_info = binary_info()
        model = export_model(problem)
        environment = None if trace_path is None else dict(os.environ, TP_MCTS_NATIVE_TRACE=str(Path(trace_path).resolve()))
        try:
            self._stderr = tempfile.TemporaryFile(mode="w+b")
            self.process = subprocess.Popen([str(path), "--server"], stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=self._stderr, text=True, encoding="utf-8", bufsize=1, env=environment)
            hello = self._read_response()
            if hello != {"protocol": PROTOCOL, "abi": 1}:
                raise RuntimeError(f"Native planner protocol mismatch: {hello}")
            ready = self._request(f"MODEL {len(model.encode('utf-8'))}\n" + model)
            if ready != {"ready": True}:
                raise RuntimeError(f"Native planner did not accept the model: {ready}")
            self._request(f'CONFIG {int(seed)} {int(k)}\n')
        except BaseException:
            self.close()
            raise

    def _read_response(self):
        line = self.process.stdout.readline()
        if not line:
            self._stderr.seek(0)
            diagnostic = self._stderr.read()[-8000:].decode("utf-8", errors="replace")
            raise RuntimeError(f"Native planner exited without a response. {diagnostic}")
        try:
            result = json.loads(line)
        except ValueError as error:
            raise RuntimeError(f"Invalid native planner response: {line[:500]}") from error
        if "error" in result:
            raise RuntimeError(result["error"])
        return result

    def _request(self, command):
        if self.process is None:
            raise RuntimeError("Native planner is closed")
        try:
            self.process.stdin.write(command)
            self.process.stdin.flush()
        except (BrokenPipeError, OSError) as error:
            raise RuntimeError("Native planner process is unavailable") from error
        return self._read_response()

    def snapshot(self, probe=False):
        return self._request(f"SNAPSHOT {int(probe)}\n")

    def decide(self, depth=40, constant=10, selection="rootInterval", iterations=None, seconds=.1, details=False):
        if selection not in SELECTION_MODES:
            raise ValueError(f'Unknown selection mode: {selection}')
        return self._request(
            f"DECIDE {int(depth)} {float(constant)} {SELECTION_MODES[selection]} "
            f"{-1 if iterations is None else int(iterations)} {float(seconds)} {int(details)}\n")

    def apply(self, action, native_time=None):
        return self._request(f"APPLY {int(action)} {int(native_time is not None)} {float(native_time or 0)}\n")

    def close(self):
        process, self.process = getattr(self, "process", None), None
        if process is not None:
            try:
                process.stdin.close()
            except OSError:
                pass
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            process.stdout.close()
        if getattr(self, "_stderr", None) is not None:
            self._stderr.close()
            self._stderr = None

    def __enter__(self):
        return self

    def __exit__(self, *unused):
        self.close()

    def __del__(self):
        self.close()
