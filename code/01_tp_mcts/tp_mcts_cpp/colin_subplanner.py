"""Pass standard COLIN's plan to the relaxed-subproblem reader in COLIN-TRH."""
from pathlib import Path
import re
import subprocess
import sys


def main():
    completed = subprocess.run(sys.argv[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    output = completed.stdout
    print(output, end="")
    if completed.returncode == 0 and ";;;; Solution Found" in output:
        print("=====Plan Start=====")
        for line in output.splitlines():
            if re.fullmatch(r"\s*\d+(?:\.\d+)?:\s*\([^()]+\)\s*\[\d+(?:\.\d+)?\]\s*", line):
                print(line.strip())
        print("=====Plan Stop=====")
    elif not (completed.returncode >= 0 and
              any(text in output.lower() for text in ("unsolvable", "cannot be solved", "problem has no solution"))):
        diagnostic = "\n".join(output.splitlines()[-5:])
        Path("subplanner-error").write_text(f"COLIN subproblem solver exited with code {completed.returncode}.\n{diagnostic}")
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
