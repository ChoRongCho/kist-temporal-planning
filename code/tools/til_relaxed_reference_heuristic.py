"""Read the authors' TIL-Relaxed heuristic at a deterministic PDDL replay state."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile

_PLAN_STEP = re.compile(r"\d+\.\d+:\s*\([^()]+\)\s*\[\d+(?:\.\d+)?\]")
_RAW = re.compile(r"^KIST_TRH_RAW (\d+) (\S+)$", re.MULTILINE)


def subplanner(colin: Path, args: list[str]) -> int:
    result = subprocess.run([str(colin), *args], stdout=subprocess.PIPE, text=True)
    print(result.stdout, end="")
    if result.returncode == 0 and ";;;; Solution Found" in result.stdout:
        plan = [line.strip() for line in result.stdout.splitlines()
                if _PLAN_STEP.fullmatch(line.strip())]
        print("=====Plan Start=====")
        for step in plan:
            print(step)
        print("=====Plan Stop=====")
    return result.returncode


def evaluate(
    trh: Path, colin: Path, domain: Path, problem: Path, plan: Path | None,
    after_event: int, timeout: float,
) -> dict:
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Timeout must be positive")
    if after_event < 0 or (after_event > 0 and plan is None):
        raise ValueError("Use a nonnegative event index and supply --plan to replay events")
    for binary in (trh, colin):
        if not binary.is_file() or not os.access(binary, os.X_OK):
            raise ValueError(f"Executable required: {binary}")
    with tempfile.TemporaryDirectory(prefix="til-relaxed-reference-") as scratch:
        wrapper = Path(scratch, "lib", "colin-clp")
        wrapper.parent.mkdir()
        command = [sys.executable, str(Path(__file__).resolve()), "--subplanner", str(colin.resolve())]
        literal_command = ", ".join(repr(arg) for arg in command)
        wrapper.write_text(
            "#!/usr/bin/env python3\n"
            "import os\nimport sys\n"
            f"os.execv({sys.executable!r}, [{literal_command}, *sys.argv[1:]])\n",
            encoding="utf-8",
        )
        wrapper.chmod(0o700)
        trh_command = [str(trh.resolve()), "-4"]
        if plan is not None:
            trh_command.extend(["-r", "-s"])
        trh_command.extend([str(domain.resolve()), str(problem.resolve())])
        if plan is not None:
            trh_command.append(str(plan.resolve()))
        with subprocess.Popen(
            trh_command, cwd=scratch,
            env={**os.environ, "KIST_TRH_PROBE_EVENT": str(after_event),
                 "KIST_TRH_PROBE_CURRENT_EVENT": "0"},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
        ) as process:
            try:
                stdout, stderr = process.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.communicate()
                raise
    values = _RAW.findall(stderr)
    if process.returncode != 0 or len(values) != 1 or int(values[0][0]) != after_event:
        diagnostic = "\n".join((stderr or stdout).splitlines()[-8:])
        raise ValueError(
            f"COLIN-TRH did not report a raw heuristic for event {after_event} "
            f"(exit {process.returncode}). "
            f"Check its probe patch and the COLIN relaxed subproblem solver.\n{diagnostic}"
        )
    h = float(values[0][1])
    if not math.isfinite(h) or h < 0:
        raise ValueError(f"Unexpected raw COLIN-TRH heuristic: {h!r}")
    return {"event_index": after_event, "h": h, "score": 1 / (1 + h)}


def main() -> None:
    if len(sys.argv) > 2 and sys.argv[1] == "--subplanner":
        raise SystemExit(subplanner(Path(sys.argv[2]), sys.argv[3:]))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trh", type=Path, required=True, help="Patched COLIN-TRH executable")
    parser.add_argument("--colin", type=Path, required=True, help="Standard COLIN executable")
    parser.add_argument("domain", type=Path)
    parser.add_argument("problem", type=Path)
    parser.add_argument("--plan", type=Path, help="PDDL plan containing the state to evaluate")
    parser.add_argument("--after-event", type=int, default=0, help="0 for initial state")
    parser.add_argument("--timeout", type=float, default=15)
    args = parser.parse_args()
    try:
        result = evaluate(
            args.trh, args.colin, args.domain, args.problem, args.plan,
            args.after_event, args.timeout,
        )
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
