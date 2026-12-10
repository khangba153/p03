from .bfs import build_path
from .engine import is_goal, neighbors
from .limits import check_memory_limit, check_timeout


# Tìm một đường bằng DFS, trả về None nếu không tìm được đường.
def dfs(warehouse, stats=None, deadline=None, memory_limit_mib=None, trace=None):
    if stats is None:
        stats = {}
    stats["expanded"] = 0
    stats["generated"] = 0
    if trace is not None:
        stats["trace_metrics"] = []

    row, col = warehouse["start"]
    start = (row, col, 0)
    stack = [start]
    parents = {start: None}
    depths = {start: 0} if trace is not None else None

    while stack:
        check_timeout(deadline)
        check_memory_limit(memory_limit_mib)
        state = stack.pop()
        if is_goal(warehouse, state):
            return build_path(parents, state)

        moves = neighbors(warehouse, state)
        if trace is not None:
            trace.append(state)
            stats["trace_metrics"].append({"depth": depths[state]})
        stats["expanded"] += 1
        stats["generated"] += len(moves)

        for direction, next_state, _ in moves:
            if next_state not in parents:
                parents[next_state] = (state, direction)
                if trace is not None:
                    depths[next_state] = depths[state] + 1
                stack.append(next_state)

    return None
