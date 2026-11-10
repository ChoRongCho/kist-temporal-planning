"""Call the separately built C++ executable; runtime never invokes a compiler."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

PLANNER = Path(__file__).resolve().parents[1]
ROOT = PLANNER.parents[1]
from .model_compiler import fact_index

PROTOCOL = "TPMCTS_PROCESS1"


def export_model(problem, discount=.95):
    """Export the *same* reference-compiled actions, including its mutex guards."""
    from tp_mcts_cpp.vendor_model.engines.action import InstantaneousStartAction, InstantaneousEndAction
    facts, index = fact_index(problem)
    actions = list(problem.actions)
    ids = {a.name: i for i, a in enumerate(actions)}
    lines = [f"TPMCTS1 {len(facts)} {len(actions)} {problem.deadline} {discount}"]

    def emit(values):
        numbers = sorted(index[fact] for fact in values)
        lines.append(" ".join(map(str, [len(numbers), *numbers])))

    initial = problem.initial_values
    emit(initial)
    emit(fact for fact, value in initial.items() if value.bool_constant_value())
    emit(problem.goals)
    for action in actions:
        if action.probabilistic_effects:
            raise ValueError("The C++ PDDL backend supports the same deterministic subset as pddl_adapter, not stochastic callbacks")
        if isinstance(action, InstantaneousStartAction):
            kind, pair, start = 1, ids[action.end_action.name], action
        elif isinstance(action, InstantaneousEndAction):
            kind, pair, start = 2, ids[action.start_action.name], action.start_action
        else:
            raise ValueError(f"Unsupported native action type: {type(action).__name__}")
        execution = next(f for f in start.add_effects if f.fluent().name == "inExecution")
        duration = start.duration.lower.int_constant_value()
        lines.append(f"{kind} {pair} {duration} {index[execution]}")
        for terms in (action.pos_preconditions, action.neg_preconditions, action.add_effects, action.del_effects):
            emit(terms)
        emit(f for f in action.add_effects if f.fluent().name != "inExecution")
    return "\n".join(lines) + "\n"



def binary_info():
    path = Path(os.environ.get("TP_MCTS_CPP_BINARY", PLANNER / "build/tp_mcts")).expanduser().resolve()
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


class CppPlanner:
    def __init__(self, problem, reference=None):
        self.process = None
        self._stderr = None
        self.actions = list(problem.actions)
        self.facts, self.fact_ids = fact_index(problem)
        path, self.build_info = binary_info()
        model = export_model(problem)
        try:
            self._stderr = tempfile.TemporaryFile(mode="w+b")
            self.process = subprocess.Popen([str(path), "--server"], stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=self._stderr, text=True, encoding="utf-8", bufsize=1)
            hello = self._read_response()
            if hello != {"protocol": PROTOCOL, "abi": 1}:
                raise RuntimeError(f"Native planner protocol mismatch: {hello}")
            ready = self._request(f"MODEL {len(model.encode('utf-8'))}\n" + model)
            if ready != {"ready": True}:
                raise RuntimeError(f"Native planner did not accept the model: {ready}")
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
        return self._request(
            f"DECIDE {int(depth)} {float(constant)} {int(selection == 'rootInterval')} "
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
