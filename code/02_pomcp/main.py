#!/usr/bin/env python3
"""Native POMCP CLI forwarding. No Python planning implementation."""
import sys
from pomcp_cpp.cpp_backend import run

if __name__ == "__main__":
    try:
        if '--domain' in sys.argv or '--problem' in sys.argv:
            from pomcp_cpp.temporal_runner import run as temporal_run
            sys.exit(temporal_run(sys.argv[1:]))
        sys.exit(run(sys.argv[1:]))
    except (FileNotFoundError, ValueError, KeyError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
