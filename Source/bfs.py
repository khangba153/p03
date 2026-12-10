from collections import deque

from .engine import is_goal, neighbors
from .limits import check_memory_limit, check_timeout


# Tìm chuỗi hướng đi ít bước nhất, trả về None nếu không có đường.
def bfs(warehouse, stats=None, deadline=None, memory_limit_mib=None, trace=None, trace_metrics=None):
    if stats is None:
        stats = {}
    stats["expanded"] = 0
    stats["generated"] = 0
    metrics = trace_metrics
    if trace is not None or trace_metrics is not None:
        if metrics is None:
            metrics = []
        stats["trace_metrics"] = metrics

    row, col = warehouse["start"]
    start = (row, col, 0)
    queue = deque([start])
    parents = {start: None}
    depths = {start: 0} if trace is not None or metrics is not None else None

    while queue:
        check_timeout(deadline)
        check_memory_limit(memory_limit_mib)
        state = queue.popleft()
        if is_goal(warehouse, state):
            return build_path(parents, state)

        moves = neighbors(warehouse, state)
        if trace is not None:
            trace.append(state)
        if metrics is not None:
            metrics.append({"depth": depths[state]})
        stats["expanded"] += 1
        stats["generated"] += len(moves)

        for direction, next_state, _ in moves:
            if next_state not in parents:
                parents[next_state] = (state, direction)
                if metrics is not None:
                    depths[next_state] = depths[state] + 1
                queue.append(next_state)

    return None


# Lần ngược qua các trạng thái cha để dựng lại chuỗi hướng đi.
def build_path(parents, state):
    actions = []
    while parents[state] is not None:
        previous_state, direction = parents[state]
        actions.append(direction)
        state = previous_state

    actions.reverse()
    return actions
