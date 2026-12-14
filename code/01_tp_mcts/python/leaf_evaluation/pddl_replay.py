"""확정된 결정론적 PDDL 실행 prefix를 원 저자의 플래너에 전달해 비용을 읽는다.

OPTIC과 COLIN-TRH는 한 계획 행에 시작과 종료를 함께 받는다.
재생된 endpoint와 요청한 endpoint를 대조해 예약된 종료나 TIL이 처리되기 전후의 평가를 구분한다.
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

from ..paths import PLANNER
from ..model_input.pddl_adapter import InputError, UnsupportedModel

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
    """지정된 prefix까지 재생했을 때 원 저자 플래너가 계산한 휴리스틱 비용을 읽는다."""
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
                # 확정된 prefix의 시각이 LP 제약을 위반하면 endpoint를 뒤에 추가해도 모순이 풀리지 않는다.
                # 이 경우 원본 플래너는 건너뛴 종료 endpoint의 평가값을 계산하지 않는다.
                return None
        elif line == "Is the end of a skippable action":
            # OPTIC의 doBenchmark는 이 분기에서 currSQI를 갱신하기 전에 넘어간다.
            # 기존 값은 가장 최근 평가가 완료된 상태의 값이다.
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
            # COLIN은 시각이 확정된 prefix의 LP가 불일치하면 TRH 계산을 건너뛴다.
            # 해당 분기에서는 raw cost 출력이 갱신되지 않는다.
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
    """실행 옵션과 환경 변수를 확인해 C++ 평가기가 요청한 원본 백엔드를 연다."""
    leaf_only = name == 'til_relaxed_mod'
    if spec is None:  # 구형 프로토콜에서는 백엔드 정보가 생략된다.
        spec = ({'binary': 'optic-reference/optic-clp'} if name == 'optic' else
                {'binary': 'til-reference/colin-trh-mod' if leaf_only else 'til-reference/colin-trh',
                 'subplanner': 'til-reference/colin-clp'})
    build = PLANNER / 'build'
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
            # COLIN-TRH는 완화 문제를 풀 때 이 상대 경로의 실행기를 부른다.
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
            # C++ 기록을 재생할 때 시작·종료 endpoint 각각을 입력에 남긴다.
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
        # 두 원 저자 플래너는 재생을 시작하기 전에 도달 불가를 판정할 수 있다.
        # 예를 들어 샘플링한 미래에 목표를 추가하는 효과가 하나도 없는 경우다.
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
