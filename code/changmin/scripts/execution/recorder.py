"""Durable per-run metadata, search summaries, execution trace, and console log."""

import contextlib
from datetime import datetime
import hashlib
import importlib.metadata
import json
import math
from numbers import Integral, Real
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time
import traceback
import uuid
from zoneinfo import ZoneInfo

from scripts._bootstrap import PROJECT_ROOT

ZONE = ZoneInfo("Asia/Seoul")
SUM_FIELDS = ("iterations", "simulated_transitions", "heuristic_evaluations", "heuristic_seconds",
              "heuristic_values_recorded", "heuristic_value_sum", "state_nodes_created",
              "action_nodes_created", "stn_checks", "temporal_prunes", "search_seconds")


def timestamp():
    return datetime.now(ZONE).isoformat(timespec="microseconds")


def clean(value):
    """Use strict JSON. Nonfinite scores and unbounded/undefined times become null."""
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, Real):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(key): clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(item) for item in value]
    raise TypeError(f"Unsupported log value: {type(value).__name__}")


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(clean(value), ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


class Tee:
    def __init__(self, terminal, file):
        self.terminal, self.file = terminal, file

    def write(self, text):
        self.terminal.write(text)
        self.file.write(text)
        self.file.flush()
        return len(text)

    def flush(self):
        self.terminal.flush()
        self.file.flush()

    def isatty(self):
        return self.terminal.isatty()


def runtime_metadata():
    versions = {}
    for name in ["numpy", "networkx", "dill"]:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    files = [PROJECT_ROOT / "main.py", PROJECT_ROOT / "requirements.txt",
             PROJECT_ROOT / "vendor/source_sha256.json", *sorted((PROJECT_ROOT / "scripts").rglob("*.py"))]
    hashes = {str(path.relative_to(PROJECT_ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in files if path.is_file()}
    revision, dirty = None, None
    try:
        result = subprocess.run(["git", "-C", str(PROJECT_ROOT), "rev-parse", "HEAD"],
                                capture_output=True, text=True)
        revision = result.stdout.strip() if result.returncode == 0 else None
        result = subprocess.run(["git", "-C", str(PROJECT_ROOT), "status", "--porcelain", "--", "."],
                                capture_output=True, text=True)
        dirty = bool(result.stdout.strip()) if result.returncode == 0 else None
    except OSError:
        pass
    return {"python": sys.version, "python_executable": sys.executable,
            "platform": platform.platform(), "machine": platform.machine(),
            "cpu_count": os.cpu_count(), "dependencies": versions,
            "python_hash_seed": os.environ.get("PYTHONHASHSEED"),
            "code": {"git_revision": revision, "git_dirty": dirty, "sha256": hashes}}


class RunRecorder:
    def __init__(self, log_root, label, metadata=None):
        safe_label = re.sub(r"[^A-Za-z0-9_.-]+", "_", label)[:80] or "run"
        self.run_id = f"{datetime.now(ZONE):%Y%m%d_%H%M%S}_{safe_label}_{uuid.uuid4().hex[:8]}"
        self.run_dir = Path(log_root).expanduser().resolve() / self.run_id
        self.metadata = {"schema_version": 1, "run_id": self.run_id, "timezone": str(ZONE),
                         "started_at": timestamp(), **(metadata or {})}
        self.summary = {"schema_version": 1, "run_id": self.run_id, "started_at": self.metadata["started_at"],
                        "status": "running",
                        "success": None, "makespan": None, "search_decisions": 0,
                        "executed_events": 0, "search_totals": {name: 0 for name in SUM_FIELDS},
                        "max_search_depth": 0}
        self.plan = []
        self.input_paths = {}
        self.started = time.perf_counter()

    def __enter__(self):
        self.run_dir.mkdir(parents=True, exist_ok=False)
        self.console = (self.run_dir / "console.log").open("x", encoding="utf-8")
        self.search_file = (self.run_dir / "search.jsonl").open("x", encoding="utf-8")
        self.execution_file = (self.run_dir / "execution.jsonl").open("x", encoding="utf-8")
        self.redirects = contextlib.ExitStack()
        self.redirects.enter_context(contextlib.redirect_stdout(Tee(sys.stdout, self.console)))
        self.redirects.enter_context(contextlib.redirect_stderr(Tee(sys.stderr, self.console)))
        try:
            self.metadata["runtime"] = runtime_metadata()
            atomic_json(self.run_dir / "metadata.json", self.metadata)
            atomic_json(self.run_dir / "plan.json", self.plan)
            self._summary()
        except BaseException:
            self.redirects.close()
            for stream in [self.console, self.search_file, self.execution_file]:
                stream.close()
            raise
        return self

    def capture_inputs(self, paths):
        destination = self.run_dir / "inputs"
        destination.mkdir()
        self.metadata["inputs"] = {}
        for role, path in paths.items():
            path = Path(path).expanduser().resolve()
            data = path.read_bytes()
            name = {"domain": "domain.pddl", "problem": "problem.pddl", "config": "config.json"}[role]
            snapshot = destination / name
            snapshot.write_bytes(data)
            self.input_paths[role] = snapshot
            self.metadata["inputs"][role] = {"source": str(path), "snapshot": f"inputs/{name}",
                                             "sha256": hashlib.sha256(data).hexdigest()}
        self.update_metadata()

    def update_metadata(self, **values):
        self.metadata.update(values)
        atomic_json(self.run_dir / "metadata.json", self.metadata)

    def initial_state(self, value):
        atomic_json(self.run_dir / "initial_state.json", value)
        self.summary["final_state"] = value
        self._summary()

    def _line(self, stream, step, value):
        row = {"schema_version": 1, "step": step, "recorded_at": timestamp(), **value}
        stream.write(json.dumps(clean(row), ensure_ascii=False, allow_nan=False) + "\n")
        stream.flush()

    def record_search(self, step, value):
        self._line(self.search_file, step, value)
        self.summary["search_decisions"] += 1
        for name in SUM_FIELDS:
            self.summary["search_totals"][name] += value["statistics"][name]
        self.summary["max_search_depth"] = max(self.summary["max_search_depth"], value["statistics"]["max_depth"])
        self._summary()

    def record_execution(self, step, value):
        self._line(self.execution_file, step, value)
        self.summary["executed_events"] += 1
        self.summary["final_state"] = value["after"]
        self.plan.append({"step": step, **value["choice"], "execution_time": value["execution_time"],
                          "plan_time": value["after"]["plan_time"], "reward": value["reward"],
                          "terminal": value["terminal"]})
        atomic_json(self.run_dir / "plan.json", self.plan)
        self._summary()

    def finish(self, status, *, success=None, makespan=None, reason=None, final_state=None):
        self.summary.update(status=status, success=success, makespan=makespan, reason=reason)
        if final_state is not None:
            self.summary["final_state"] = final_state
        self.summary["finished_at"] = timestamp()
        self._summary()

    def _summary(self):
        self.summary["wall_seconds"] = time.perf_counter() - self.started
        totals = self.summary["search_totals"]
        totals["heuristic_value_mean"] = (totals["heuristic_value_sum"] / totals["heuristic_values_recorded"]
                                          if totals["heuristic_values_recorded"] else None)
        atomic_json(self.run_dir / "summary.json", self.summary)

    def __exit__(self, error_type, error, tb):
        try:
            if error_type is not None:
                details = {"type": error_type.__name__, "message": str(error),
                           "traceback": "".join(traceback.format_exception(error_type, error, tb))}
                atomic_json(self.run_dir / "error.json", details)
                self.console.write(details["traceback"])
                self.console.flush()
                self.finish("interrupted" if issubclass(error_type, KeyboardInterrupt) else "error",
                            reason=(self.summary.get("reason") if issubclass(error_type, SystemExit)
                                    and self.summary["status"] == "error" else details["type"]))
            elif self.summary["status"] == "running":
                self.finish("completed")
            else:
                self.summary["finished_at"] = timestamp()
                self._summary()
        finally:
            self.redirects.close()
            for stream in [self.search_file, self.execution_file, self.console]:
                stream.close()
        return False
