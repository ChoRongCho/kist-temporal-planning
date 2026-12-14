"""PDDL entry point using only this C++ planner's local Python package."""
import sys

if "--fo" in sys.argv or "--yaml-fo" in sys.argv:
    sys.argv.remove("--fo" if "--fo" in sys.argv else "--yaml-fo")
    from python.execution.yaml_runner import main
else:
    from python.execution.pddl_runner import main


if __name__ == "__main__":
    raise SystemExit(main())
