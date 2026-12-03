"""Graph search on (row, col, visited mask)."""
import tracemalloc
from time import perf_counter

from .config import ALGORITHMS, DEFAULT_MEMORY_MIB, DEFAULT_TIMEOUT_SECONDS
from .engine import replay
from .heuristic import Heuristic
from .uninformed import run_uninformed
from .weighted import run_weighted

def solve(problem, algorithm, timeout=DEFAULT_TIMEOUT_SECONDS, memory_mb=DEFAULT_MEMORY_MIB,
          record_trace=False, measure_memory=True):
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    metrics = {"expanded": 0, "generated": 0}
    heuristic = Heuristic(problem, algorithm.startswith("astar-mst"), algorithm == "astar-mst")
    trace = [] if record_trace else None
    if measure_memory or memory_mb is not None:
        tracemalloc.start()
        tracing = True
    else:
        tracing = False
    started = perf_counter()

    def resources():
        if perf_counter() - started >= timeout:
            return "TIMEOUT"
        if memory_mb is not None and tracemalloc.get_traced_memory()[1] >= memory_mb * 1024**2:
            return "OUT_OF_MEMORY"
        return None

    try:
        try:
            if algorithm in ("bfs", "dfs"):
                status, cost, actions = run_uninformed(problem, algorithm, resources, metrics, trace)
            else:
                status, cost, actions = run_weighted(problem, heuristic, resources, metrics, trace)
        except MemoryError:
            status, cost, actions = "OUT_OF_MEMORY", None, []
        elapsed = (perf_counter() - started) * 1000
        peak = tracemalloc.get_traced_memory()[1] / 1024**2 if tracing else None
    finally:
        if tracing:
            tracemalloc.stop()

    states = []
    if status == "SOLVED":
        states, replay_cost = replay(problem, actions)
        if cost != replay_cost:
            raise RuntimeError(f"Search cost {cost} disagrees with replay {replay_cost}.")
    output = dict(status=status, algorithm=algorithm, actions=actions,
                  coordinates=[s[:2] for s in states], total_cost=cost,
                  path_length=len(actions) if status == "SOLVED" else None,
                  runtime_ms=elapsed, peak_memory_mb=peak, cache_hits=heuristic.hits,
                  cache_misses=heuristic.misses, heuristic_time_ms=heuristic.elapsed * 1000,
                  replay_verified=status == "SOLVED", **metrics)
    if trace is not None:
        output.update(trace=trace, route_states=states)
    if status == "UNSOLVABLE":
        output["message"] = "Search exhausted all reachable states; at least one target is unreachable."
    return output
