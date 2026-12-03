"""Save reproducible benchmark rows and solution JSON."""
import argparse
import csv
import json
import platform
from pathlib import Path
from statistics import median

from Source.config import ALGORITHMS, BENCHMARK_RUNS, DEFAULT_MEMORY_MIB, DEFAULT_TIMEOUT_SECONDS
from Source.engine import Problem
from Source.search import solve

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=BENCHMARK_RUNS)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")
    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    rows, cases = [], {}
    for path in sorted((ROOT / "tests/maps").glob("*.json")):
        problem = Problem.load(path)
        results = {}
        for algorithm in ALGORITHMS:
            repeats = [solve(problem, algorithm) for _ in range(args.runs)]
            if len({item["status"] for item in repeats}) != 1:
                raise RuntimeError(f"Inconsistent result status: {path.stem}/{algorithm}")
            result = repeats[0].copy()
            for field in ("runtime_ms", "peak_memory_mb", "heuristic_time_ms"):
                result[field] = round(median(r[field] for r in repeats), 6)
            results[algorithm] = result
            rows.append({"map": path.stem, **{k: v for k, v in result.items()
                        if k not in {"actions", "coordinates", "message"}}})
        cases[path.stem] = results
        print(path.stem, results["ucs"]["status"], results["ucs"]["total_cost"])
    with (output / "benchmark.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (output / "solutions.json").write_text(json.dumps(cases, indent=2), encoding="utf-8")
    (output / "environment.json").write_text(json.dumps(
        dict(platform=platform.platform(), processor=platform.processor(), python=platform.python_version(),
             repetitions=args.runs, timeout_s=DEFAULT_TIMEOUT_SECONDS, memory_limit_mib=DEFAULT_MEMORY_MIB,
             timing="Median with tracemalloc enabled; excludes JSON I/O and replay."), indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
