"""Command-line entry point."""
import argparse
import json
import math

from Source.config import ALGORITHMS, DEFAULT_ALGORITHM, DEFAULT_MEMORY_MIB, DEFAULT_TIMEOUT_SECONDS
from Source.engine import Problem
from Source.search import solve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", nargs="?")
    parser.add_argument("--algorithm", choices=ALGORITHMS, default=DEFAULT_ALGORITHM)
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SECONDS)
    parser.add_argument("--memory-mb", type=float, default=DEFAULT_MEMORY_MIB)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--gui", action="store_true")
    args = parser.parse_args()
    if args.gui:
        from Source.gui import launch
        launch(args.map)
        return 0
    if not args.map:
        parser.error("map is required without --gui")
    if (not math.isfinite(args.timeout) or args.timeout <= 0 or
            not math.isfinite(args.memory_mb) or args.memory_mb <= 0):
        parser.error("resource limits must be finite positive numbers")
    try:
        problem = Problem.load(args.map)
    except (ValueError, OSError) as exc:
        print(json.dumps({"status": "INVALID", "message": str(exc)}, ensure_ascii=True, indent=2))
        return 2
    output = solve(problem, args.algorithm, args.timeout, args.memory_mb, args.trace)
    print(json.dumps(output, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
