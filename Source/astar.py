import heapq
import time
from itertools import count

from .bfs import build_path
from .engine import is_goal, neighbors
from .heuristics import (
    MSTCache,
    manhattan_mst_heuristic,
    zero_heuristic,
)
from .limits import check_memory_limit, check_timeout


def astar_search(
    warehouse,
    heuristic,
    stats=None,
    deadline=None,
    memory_limit_mib=None,
    trace=None,
    cache=None,
    trace_metrics=None,
):
    """Chạy A* với heuristic được truyền vào và best_g theo full state."""
    if stats is None:
        stats = {}

    stats["expanded"] = 0
    stats["generated"] = 0
    stats["heuristic_ms"] = 0.0
    stats["mst_cache_hits"] = 0
    stats["mst_cache_misses"] = 0

    if trace is not None:
        stats["trace_costs"] = []
        stats["trace_heuristics"] = []
    metrics = trace_metrics
    if trace is not None or trace_metrics is not None:
        if metrics is None:
            metrics = []
        stats["trace_metrics"] = metrics

    def estimate(state):
        started = time.perf_counter()
        value = heuristic(warehouse, state, cache)
        stats["heuristic_ms"] += (
            time.perf_counter() - started
        ) * 1000
        return value

    row, col = warehouse["start"]
    start = (row, col, 0)
    start_g = 0
    start_h = estimate(start)

    sequence = count()
    frontier = [(start_g + start_h, next(sequence), start_g, start_h, start)]
    best_g = {start: start_g}
    parents = {start: None}

    while frontier:
        check_timeout(deadline)
        check_memory_limit(memory_limit_mib)

        _, _, current_g, current_h, state = heapq.heappop(frontier)

        # Bỏ qua entry cũ khi đã có đường rẻ hơn đến cùng state.
        if current_g != best_g.get(state):
            continue

        # Goal chỉ được chấp nhận khi lấy khỏi priority queue.
        if is_goal(warehouse, state):
            return build_path(parents, state)

        if trace is not None:
            trace.append(state)
            stats["trace_costs"].append(current_g)
            stats["trace_heuristics"].append(current_h)
        if metrics is not None:
            metrics.append({
                "g": current_g,
                "h": current_h,
                "f": current_g + current_h,
            })

        moves = neighbors(warehouse, state)
        stats["expanded"] += 1
        stats["generated"] += len(moves)

        for direction, next_state, step_cost in moves:
            new_g = current_g + step_cost
            old_g = best_g.get(next_state)

            if old_g is not None and new_g >= old_g:
                continue

            new_h = estimate(next_state)
            best_g[next_state] = new_g
            parents[next_state] = (state, direction)
            heapq.heappush(
                frontier,
                (
                    new_g + new_h,
                    next(sequence),
                    new_g,
                    new_h,
                    next_state,
                ),
            )

    return None


def astar_zero(
    warehouse, stats=None, deadline=None, memory_limit_mib=None, trace=None, trace_metrics=None
):
    """A* với h=0, baseline phải cho optimal cost như UCS."""
    return astar_search(
        warehouse,
        zero_heuristic,
        stats,
        deadline,
        memory_limit_mib,
        trace,
        trace_metrics=trace_metrics,
    )


def astar_mst(
    warehouse, stats=None, deadline=None, memory_limit_mib=None, trace=None, trace_metrics=None
):
    """A* với heuristic Manhattan + MST và cache riêng mỗi lượt."""
    if stats is None:
        stats = {}

    cache = MSTCache()
    try:
        return astar_search(
            warehouse,
            manhattan_mst_heuristic,
            stats,
            deadline,
            memory_limit_mib,
            trace,
            cache,
            trace_metrics,
        )
    finally:
        stats["mst_cache_hits"] = cache.hits
        stats["mst_cache_misses"] = cache.misses


def astar_mst_no_cache(
    warehouse, stats=None, deadline=None, memory_limit_mib=None, trace=None, trace_metrics=None
):
    """A* Manhattan + MST không cache, dùng làm baseline benchmark."""
    return astar_search(
        warehouse,
        manhattan_mst_heuristic,
        stats,
        deadline,
        memory_limit_mib,
        trace,
        None,
        trace_metrics,
    )
