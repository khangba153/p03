import time
import tracemalloc

from .astar import astar_mst, astar_mst_no_cache, astar_zero
from .bfs import bfs
from .dfs import dfs
from .engine import find_unreachable_targets, replay
from .ucs import ucs

ALGORITHMS = {
    "bfs": bfs,
    "dfs": dfs,
    "ucs": ucs,
    "astar-zero": astar_zero,
    "astar-mst": astar_mst,
    "astar-mst-no-cache": astar_mst_no_cache,
}
DEFAULT_TIMEOUT = 10.0
DEFAULT_MEMORY_MIB = 128.0


# Chạy và kiểm chứng lời giải theo cùng quy ước cho Terminal và GUI.
def run_search(warehouse, algorithm, timeout, memory_mib, trace=None, trace_metrics=None):
    solve = ALGORITHMS[algorithm]
    stats = {"expanded": 0, "generated": 0}
    status = None
    actions = None
    tracemalloc.start()
    start_time = time.perf_counter()
    deadline = start_time + timeout
    try:
        actions = solve(warehouse, stats, deadline, memory_mib, trace, trace_metrics)
    except TimeoutError:
        status = "TIMEOUT"
    except MemoryError:
        status = "OUT_OF_MEMORY"
    finally:
        end_time = time.perf_counter()
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    elapsed_ms = (end_time - start_time) * 1000
    peak_mib = peak_bytes / (1024 * 1024)
    # Vòng mở rộng cuối hoặc bước dựng đường cũng có thể vượt giới hạn.
    if status is None:
        if end_time >= deadline:
            status = "TIMEOUT"
        elif memory_mib is not None and peak_mib >= memory_mib:
            status = "OUT_OF_MEMORY"

    coordinates = []
    total_cost = None
    message = ""
    if status is not None:
        actions = None
    elif actions is None:
        status = "UNSOLVABLE"
        unreachable = find_unreachable_targets(warehouse)
        if unreachable:
            points = ", ".join(str(tuple(target)) for target in unreachable)
            message = f"Không thể đến điểm kiểm hàng {points} từ trạm gốc do tường cách ly."
        else:
            message = "Không có hành trình ghé đủ điểm kiểm hàng và quay về trạm."
    else:
        completed, total_cost, message = replay(warehouse, actions, coordinates)
        status = "SOLVED" if completed else "REPLAY_ERROR"

    return {
        "status": status,
        "algorithm": algorithm,
        "actions": actions,
        "coordinates": coordinates,
        "total_cost": total_cost,
        "message": message,
        "expanded": stats["expanded"],
        "generated": stats["generated"],
        "trace_costs": stats.get("trace_costs", []),
        "trace_heuristics": stats.get("trace_heuristics", []),
        "trace_metrics": stats.get("trace_metrics", []),
        "heuristic_ms": stats.get("heuristic_ms", 0.0),
        "mst_cache_hits": stats.get("mst_cache_hits", 0),
        "mst_cache_misses": stats.get("mst_cache_misses", 0),
        "mst_cache_enabled": algorithm == "astar-mst",
        "elapsed_ms": elapsed_ms,
        "peak_mib": peak_mib,
    }
