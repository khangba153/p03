import time
import tracemalloc

from .astar import astar_mst, astar_mst_no_cache, astar_zero
from .bfs import bfs
from .dfs import dfs
from .engine import replay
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
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    coordinates = []
    total_cost = None
    message = ""
    if status is None:
        if actions is None:
            status = "UNSOLVABLE"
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
        "peak_mib": peak_bytes / (1024 * 1024),
    }
