"""Read OPTIC's own heuristic value for a deterministic PDDL replay state.

OPTIC must be built without NDEBUG so -r runs its diagnostic evaluation.
The event index counts OPTIC's replayed starts, ends and timed literals.
"""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess

_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_NUMBER = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_INITIAL = re.compile(r"^Heuristic value of initial state:\s*(?:" + _NUMBER + r"|dead end)")
_EVENT = re.compile(r"^(?:\*\*\* )?After step (.+?), (heuristic value is |a dead end has been reached)")


def replay_scores(stdout: str) -> list[tuple[str, float | None]]:
    """Return original values in replay order. None is OPTIC's dead end."""
    values = []
    for line in _ANSI.sub("", stdout).splitlines():
        if _INITIAL.match(line):
            # OPTIC can evaluate the initial state twice with some flag combinations.
            if values:
                raise ValueError("OPTIC reported two replay evaluations")
            match = re.match(_NUMBER, line.split(":", 1)[1].strip())
            values.append(("initial state", float(match[0]) if match else None))
        else:
            match = _EVENT.match(line)
            if match:
                if not values:
                    raise ValueError("OPTIC reported an event without an initial heuristic")
                value = re.match(_NUMBER, line[match.end():])
                values.append((match[1], float(value[0]) if value else None))
    return values


def evaluate(
    optic: Path, domain: Path, problem: Path, plan: Path, after_event: int, timeout: float
) -> dict:
    if after_event < 0 or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Event index must be nonnegative and timeout must be positive")
    result = subprocess.run(
        [str(optic.resolve()), "-N", "-r", str(domain), str(problem), str(plan)],
        capture_output=True, text=True, timeout=timeout, check=False,
    )
    values = replay_scores(result.stdout)
    if len(values) <= after_event:
        diagnostic = _ANSI.sub("", result.stderr or result.stdout).splitlines()
        last_lines = "\n".join(diagnostic[-8:])
        raise ValueError(
            f"OPTIC did not evaluate requested event {after_event} "
            f"(exit {result.returncode}). Use an OPTIC Debug build and a valid replay prefix.\n"
            f"{last_lines}"
        )
    event, h = values[after_event]
    if h is not None and (not math.isfinite(h) or h < 0):
        raise ValueError(f"Unexpected OPTIC heuristic {h!r}")
    return {"event_index": after_event, "event": event, "h": h,
            "dead_end": h is None, "score": 0.0 if h is None else 1.0 / (1.0 + h)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--optic", type=Path, required=True, help="Path to the OPTIC Debug executable")
    parser.add_argument("domain", type=Path)
    parser.add_argument("problem", type=Path)
    parser.add_argument("plan", type=Path, help="PDDL plan containing the state to evaluate")
    parser.add_argument("--after-event", type=int, default=0, help="0 for initial state")
    parser.add_argument("--timeout", type=float, default=15)
    args = parser.parse_args()
    try:
        result = evaluate(args.optic, args.domain, args.problem, args.plan, args.after_event, args.timeout)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
