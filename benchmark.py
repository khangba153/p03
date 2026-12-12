import csv
import hashlib
import json
import platform
import re
import subprocess
from datetime import datetime
from pathlib import Path
from statistics import median

from Source.engine import load_map, replay
from Source.runner import ALGORITHMS, DEFAULT_MEMORY_MIB, DEFAULT_TIMEOUT, run_search


ROOT = Path(__file__).resolve().parent
REPEATS = 6
TIMINGS = ("runtime_ms", "peak_memory_mib", "heuristic_ms")
OPTIMAL = ("ucs", "astar-zero", "astar-mst", "astar-mst-no-cache")


# Ghi phiên bản Git nếu có, và mã kiểm tra của các tệp dùng để chạy.
def source_metadata(maps):
    commit = None
    if (ROOT / ".git").exists():
        try:
            commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        except (OSError, subprocess.CalledProcessError):
            pass

    digest = hashlib.sha256()
    files = [ROOT / "benchmark.py", *sorted((ROOT / "Source").glob("*.py")), *maps]
    for path in files:
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return {"source_commit": commit, "source_sha256": digest.hexdigest()}


# Lưu bảng CSV để mở bằng Excel hoặc xử lý lại.
def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


# Ghi mỗi cặp tọa độ [hàng, cột] trên một dòng.
def write_solutions(path, solutions):
    content = json.dumps(solutions, ensure_ascii=False, indent=2)
    coordinate_pattern = r"\[\n +(\d+),\n +(\d+)\n +\]"
    content = re.sub(coordinate_pattern, r"[\1, \2]", content)
    path.write_text(content + "\n", encoding="utf-8")


# Chạy tuần tự cùng giới hạn và đổi thứ tự thuật toán giữa các lượt.
def main():
    algorithms = list(ALGORITHMS)
    maps = sorted((ROOT / "tests" / "maps").glob("map*.json"))
    if len(maps) != 12:
        raise ValueError(f"Cần đúng 12 bản đồ thực nghiệm, hiện có {len(maps)}.")
    source = source_metadata(maps)

    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    rows = []
    summaries = []
    solutions = []
    manifest = []
    for path in maps:
        warehouse = load_map(path)
        map_id = path.stem.split("_", 1)[0]
        grid = warehouse["grid"]
        manifest.append({
            "map": map_id,
            "file": path.relative_to(ROOT).as_posix(),
            "rows": len(grid),
            "columns": len(grid[0]),
            "targets": len(warehouse["targets"]),
            "weighted": any(
                cell != "#" and warehouse["terrain"][r][c] != "1"
                for r, line in enumerate(grid) for c, cell in enumerate(line)
            ),
        })
        samples = {algorithm: [] for algorithm in algorithms}
        for repeat in range(REPEATS):
            offset = repeat % len(algorithms)
            for algorithm in algorithms[offset:] + algorithms[:offset]:
                result = run_search(warehouse, algorithm, DEFAULT_TIMEOUT, DEFAULT_MEMORY_MIB)
                actions = result["actions"]
                expected = "UNSOLVABLE" if map_id in ("map03", "map12") else "SOLVED"
                if result["status"] != expected:
                    raise RuntimeError(f"{map_id}/{algorithm}: {result['status']}, cần {expected}")
                if actions is not None and replay(warehouse, actions)[:2] != (True, result["total_cost"]):
                    raise RuntimeError(f"Replay thất bại: {map_id}/{algorithm}.")

                row = {
                    "map": map_id,
                    "algorithm": algorithm,
                    "repeat": repeat + 1,
                    "status": result["status"],
                    "steps": None if actions is None else len(actions),
                    "total_cost": result["total_cost"],
                    "expanded": result["expanded"],
                    "generated": result["generated"],
                    "mst_cache_hits": result["mst_cache_hits"],
                    "mst_cache_misses": result["mst_cache_misses"],
                    "runtime_ms": result["elapsed_ms"],
                    "peak_memory_mib": result["peak_mib"],
                    "heuristic_ms": result["heuristic_ms"] if algorithm.startswith("astar") else None,
                }
                rows.append(row)
                samples[algorithm].append(row)
                if repeat == 0:
                    solutions.append({**row, "actions": actions, "coordinates": result["coordinates"]})

        baseline = samples["astar-zero"][0]["expanded"]
        if len({samples[name][0]["total_cost"] for name in OPTIMAL}) != 1:
            raise RuntimeError(f"Chi phí UCS và A* không khớp trên {map_id}.")
        if samples["astar-mst"][0]["expanded"] != samples["astar-mst-no-cache"][0]["expanded"]:
            raise RuntimeError(f"Cache làm lệch số trạng thái mở rộng trên {map_id}.")
        for algorithm, measurements in samples.items():
            stable = {key: value for key, value in measurements[0].items()
                      if key not in TIMINGS and key != "repeat"}
            if any(any(row[key] != value for key, value in stable.items()) for row in measurements):
                raise RuntimeError(f"Kết quả giữa các lượt không ổn định: {map_id}/{algorithm}.")
            summary = dict(stable)
            for key in TIMINGS:
                values = [row[key] for row in measurements if row[key] is not None]
                summary[key] = round(median(values), 6) if values else None
            summary["expanded_reduction_pct_vs_astar_zero"] = (
                round(100 * (baseline - stable["expanded"]) / baseline, 4)
                if baseline and algorithm in ("astar-mst", "astar-mst-no-cache") else None
            )
            summaries.append(summary)

    write_csv(output / "benchmark_runs.csv", rows)
    write_csv(output / "benchmark.csv", summaries)
    write_solutions(output / "solutions.json", solutions)
    environment = {
        **source,
        "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "python": platform.python_version(),
        "repeats": REPEATS,
        "time_limit_s": DEFAULT_TIMEOUT,
        "memory_limit_mib": DEFAULT_MEMORY_MIB,
        "trace": False,
        "aggregation": "median per map and algorithm",
        "algorithms": algorithms,
        "maps": manifest,
    }
    (output / "environment.json").write_text(
        json.dumps(environment, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Đã lưu {len(rows)} lượt đo và {len(summaries)} dòng tổng hợp vào {output}.")


if __name__ == "__main__":
    main()
