"""Evaluate a committed deterministic PDDL prefix with an original planner.

OPTIC and COLIN-TRH read durative plan rows. A row describes both endpoints.
Match replayed events so a pending end or a TIL cannot replace the requested state.
"""
from fractions import Fraction
from functools import lru_cache
from collections import defaultdict, deque
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from .pddl_adapter import InputError, UnsupportedModel

_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_ABOUT = re.compile(r"^About to apply (.+), originally at ([\d.]+)$")
_AFTER = re.compile(r"^(?:\*\*\* )?After step (.+?), (.+)$")
_SCHEDULE = re.compile(r"^Minimum timestamp of (new step|reused end|its corresponding end): ([\d.]+)$")


def _raw_value(message):
    if message.startswith(("dead end", "a dead end has been reached")):
        return None
    value = float(message.removeprefix("heuristic value is ").split(",", 1)[0])
    if not math.isfinite(value) or value < 0:
        raise InputError(f"Invalid OPTIC relaxed plan length: {message}")
    return value


def prefix_value(stdout, expected):
    """Read only the original heuristic at the identified replay state."""
    initialized = False
    index = 0
    active = None
    scheduled = None
    paired_ends = defaultdict(deque)
    for line in _ANSI.sub("", stdout).splitlines():
        line = line.strip().removeprefix('(G)')
        if line.startswith("Heuristic value of initial state:"):
            value = _raw_value(line.partition(":")[2].strip())
            initialized = True
            if not expected:
                return value
            continue
        about = _ABOUT.fullmatch(line)
        if about:
            if not initialized or active is not None:
                raise InputError("Incomplete OPTIC endpoint evaluation before the next replay event")
            active, timestamp = about[1], Fraction(about[2])
            scheduled = None
            if (active, timestamp) != expected[index]:
                raise InputError(f"OPTIC replay event {index+1}: expected {expected[index]}, "
                                 f"received {(active, timestamp)}")
            continue
        schedule = _SCHEDULE.fullmatch(line)
        if schedule and active is not None:
            event_time = Fraction(schedule[2])
            if schedule[1] == "its corresponding end":
                if active.endswith(" start"):
                    paired_ends[active.removesuffix(" start")].append(event_time)
            else:
                scheduled = event_time
            continue
        after = _AFTER.fullmatch(line)
        if after:
            if active != after[1]:
                raise InputError(f"OPTIC evaluated an unexpected endpoint: {after[1]}")
            value = _raw_value(after[2])
            if value is None and "LP deemed action choice invalid" in after[2]:
                # This committed prefix is LP-inconsistent. Appending endpoints
                # cannot make its fixed timestamps consistent. The reference
                # does not compute a meaningful schedule for a skipped end here.
                return None
        elif line == "Is the end of a skippable action":
            # In OPTIC's doBenchmark this branch executes 'continue' without
            # changing currSQI. Its value is the last value actually computed.
            if active is None or not active.endswith(" end"):
                raise InputError("Unexpected compression-safe endpoint in OPTIC replay")
            pending = paired_ends[active.removesuffix(" end")]
            scheduled = pending[0] if pending else None
        else:
            continue
        if active.endswith(" end"):
            pending = paired_ends[active.removesuffix(" end")]
            if pending:
                pending.popleft()
        if scheduled != expected[index][1]:
            raise InputError(f"OPTIC scheduled {active} at {scheduled}, "
                             f"but the TP-MCTS prefix requires {expected[index][1]} seconds")
        index += 1
        if index == len(expected):
            return value
        active = None
    tail = "\n".join(_ANSI.sub("", stdout).splitlines()[-4:])
    raise InputError(f"OPTIC did not evaluate the requested prefix ({index}/{len(expected)}). "
                     f"Use a Debug build with -r replay support.\n{tail}")


def trh_prefix_value(stdout, expected, *, leaf_only=False):
    index = 0
    active = None
    for line in _ANSI.sub("", stdout).splitlines():
        line = line.strip()
        about = _ABOUT.fullmatch(line)
        if about:
            active = (about[1], Fraction(about[2]))
            if index < 1 or index > len(expected) or active != expected[index - 1]:
                raise InputError(f"COLIN-TRH replay event {index} differs from the requested prefix: {active}")
        after = _AFTER.fullmatch(line)
        if (after and active and after[1] == active[0] and
                after[2] == "a dead end has been reached: LP deemed action choice invalid"):
            if leaf_only:
                raise UnsupportedModel(f"COLIN-TRH could not replay {active[0]} at {active[1]} seconds")
            # COLIN skips TRH on an LP-inconsistent, fixed prefix. Its raw
            # output buffer is untouched in that branch.
            return None
        if not line.startswith("TP_MCTS_TRH_RESULT "):
            continue
        _, step, scheduled, raw = line.split()
        if int(step) != index or (index > 0 and active is None):
            raise InputError("COLIN-TRH returned an incomplete or out-of-order prefix")
        if scheduled == "skipped":
            if active is None or not active[0].endswith(" end"):
                raise InputError("Unexpected compression-safe endpoint in COLIN-TRH replay")
        elif index and not math.isclose(float(scheduled), float(active[1]), rel_tol=0, abs_tol=1e-9):
            raise InputError(f"COLIN-TRH scheduled {active[0]} at {scheduled}, expected {active[1]}")
        value = float(raw)
        skipped_evaluation = leaf_only and index < len(expected) and math.isnan(value)
        if not skipped_evaluation and (not math.isfinite(value) or (value < 0 and value != -1)):
            raise InputError(f"COLIN-TRH did not compute a raw TIL-Relaxed value at event {index}")
        if index == len(expected):
            return None if value == -1 else value
        active = None
        index += 1
    tail = "\n".join(_ANSI.sub("", stdout).splitlines()[-5:])
    raise InputError(f"COLIN-TRH did not return a value for the requested prefix.\n{tail}")


def executable(path):
    resolved = Path(path).expanduser().resolve()
    if not resolved.is_file() or not os.access(resolved, os.X_OK):
        raise InputError(f"Cannot execute reference planner: {resolved}")
    return resolved


def reference_replay(name, spec, options, domain, problem, model):
    """Use the backend selected by the C++ evaluator, with CLI and environment overrides."""
    leaf_only = name == 'til_relaxed_mod'
    if spec is None:  # Pre-component-protocol binaries do not describe their backend.
        spec = ({'binary': 'optic-reference/optic-clp'} if name == 'optic' else
                {'binary': 'til-reference/colin-trh-mod' if leaf_only else 'til-reference/colin-trh',
                 'subplanner': 'til-reference/colin-clp'})
    build = Path(__file__).resolve().parents[1] / 'build'
    if name == 'optic':
        flag, env = 'optic_binary', 'OPTIC_REPLAY_BINARY'
    else:
        flag = 'trh_binary'
        env = 'TIL_RELAXED_MOD_BINARY' if leaf_only else 'TIL_RELAXED_BINARY'
    binary = getattr(options, flag, None) or os.environ.get(env) or build / spec['binary']
    subplanner = None
    if 'subplanner' in spec:
        subplanner = (getattr(options, 'colin_binary', None) or os.environ.get('COLIN_SUBPLANNER_BINARY')
                      or build / spec['subplanner'])
    return PddlReplay(binary, domain, problem, model, subplanner=subplanner, leaf_only=leaf_only)


class PddlReplay:
    def __init__(self, binary, domain, problem, finite, *, subplanner=None, leaf_only=False):
        self.binary = executable(binary)
        self.subplanner = executable(subplanner) if subplanner else None
        self.leaf_only = leaf_only
        self.domain = Path(domain).resolve()
        self.problem = Path(problem).resolve()
        self.events = []
        for snap in (finite.actions if finite is not None else []):
            if snap.name == "no-op":
                self.events.append(None)
                continue
            stage, name = snap.name.split("_", 1)
            variant = finite.by_name[name]
            duration = Fraction(variant.duration, finite.scale)
            if variant.calendar:
                label = f"TIL {int(name.removeprefix('calendar'))}"
            else:
                action = finite.physical.actions[variant.original]
                label = "(" + " ".join((action.schema, *action.arguments)) + ")"
            self.events.append((label, stage, duration, variant.calendar))
        self._scratch = TemporaryDirectory(prefix="tp-mcts-pddl-")
        self._plan = Path(self._scratch.name) / "prefix.plan"
        if self.subplanner:
            # COLIN-TRH calls this fixed relative path for its relaxed subproblem.
            wrapper = self._plan.parent / "lib/colin-clp"
            wrapper.parent.mkdir()
            args = [sys.executable, str(Path(__file__).with_name("colin_subplanner.py")), str(self.subplanner)]
            wrapper.write_text("#!/usr/bin/env python3\nimport os, sys\n"
                               f"os.execv({sys.executable!r}, {args!r} + sys.argv[1:])\n", encoding="utf-8")
            wrapper.chmod(0o700)
        self._cached = lru_cache(maxsize=1024)(self._run)
        self._cached_projection = lru_cache(maxsize=128)(self._run_projection) if leaf_only else None

    def __enter__(self):
        return self

    def __exit__(self, *unused):
        self._cached.cache_clear()
        if self._cached_projection is not None:
            self._cached_projection.cache_clear()
        self._scratch.cleanup()

    def evaluate(self, prefix, deadline, limits):
        self.deadline = deadline
        self.limits = limits
        return self._cached(tuple((action, Fraction(start)) for action, start in prefix))

    def _run(self, prefix):
        expected = []
        rows = []
        for action, at in prefix:
            if not 0 <= action < len(self.events) or self.events[action] is None:
                raise InputError(f"Cannot replay native action {action} as a PDDL endpoint")
            label, stage, duration, calendar = self.events[action]
            if calendar:
                if stage != "end" or at != duration:
                    raise InputError("Calendar entry does not match its original PDDL TIL time")
                expected.append((label, at))
            else:
                expected.append((f"{label} {stage}", at))
                if stage == "start":
                    rows.append(f"{float(at):.15f}: {label} [{float(duration):.15f}]\n")
        self._plan.write_text("".join(rows), encoding="utf-8")
        return self.invoke(expected, self.deadline, self.limits)

    def evaluate_projection(self, projection, deadline, limits):
        self.deadline = deadline
        self.limits = limits
        domain, problem, rows, expected = projection
        evaluate = self._cached_projection or self._run_projection
        return evaluate(domain, problem, rows, tuple(expected))

    def _run_projection(self, domain, problem, rows, expected):
        directory = self._plan.parent
        domain_path, problem_path = directory / 'domain.pddl', directory / 'problem.pddl'
        domain_path.write_text(domain)
        problem_path.write_text(problem)
        self._plan.write_text(rows)
        return self.invoke(expected, self.deadline, self.limits, (domain_path, problem_path))

    def invoke(self, expected, deadline, limits, paths=None):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Decision time limit reached during reference leaf evaluation")
        if self.subplanner:
            # Keep explicit starts and ends when replaying native endpoints.
            options = ["-4", "-I", "-k", "-r"] if self.leaf_only else ["-4", "-I", "-r"]
            length_variable, parse = "TP_MCTS_TRH_PREFIX_LENGTH", trh_prefix_value
        else:
            options, length_variable, parse = ["-N", "-r"], "TP_MCTS_OPTIC_PREFIX_LENGTH", prefix_value
        domain, problem = paths or (self.domain, self.problem)
        command = [str(self.binary), *options, str(domain), str(problem), str(self._plan)]
        error_log = self._plan.parent / "subplanner-error"
        error_log.unlink(missing_ok=True)
        order = self._plan.parent / "prefix-order"
        order.write_text(''.join(label + '\n' for label, _ in expected), encoding='utf-8')
        env = {**os.environ, length_variable: str(len(expected)), 'TP_MCTS_REPLAY_ORDER': str(order)}
        env.pop('TP_MCTS_TRH_LEAF_ONLY', None)
        if self.leaf_only:
            env['TP_MCTS_TRH_LEAF_ONLY'] = '1'
        with subprocess.Popen(command, cwd=self._scratch.name, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, start_new_session=True, preexec_fn=limits,
                              env=env) as process:
            try:
                stdout, _ = process.communicate(timeout=remaining)
            except BaseException as exc:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.communicate()
                if isinstance(exc, subprocess.TimeoutExpired):
                    raise TimeoutError("Decision time limit reached during reference leaf evaluation") from exc
                raise
        if error_log.exists():
            raise InputError(error_log.read_text())
        # Both author frontends can prove unreachability before entering their
        # replay loop (e.g. a single sampled action has no goal add effect).
        clean = _ANSI.sub("", stdout)
        if "the problem has been deemed" in clean and "unsolvable." in clean:
            return None
        if process.returncode != 0:
            diagnostic = "\n".join(_ANSI.sub("", stdout).splitlines()[-5:])
            if process.returncode == 2 and 'preprocessing removed' in diagnostic:
                raise UnsupportedModel(next(line for line in diagnostic.splitlines() if 'preprocessing removed' in line))
            raise InputError(f"Reference replay exited with status {process.returncode}.\n{diagnostic}")
        if self.leaf_only:
            return trh_prefix_value(stdout, expected, leaf_only=True)
        return parse(stdout, expected)
