import heapq
from itertools import count

from .bfs import build_path
from .engine import is_goal, neighbors
from .limits import check_memory_limit, check_timeout


# Tìm hành trình có tổng terrain cost nhỏ nhất bằng Uniform Cost Search.
def ucs(warehouse, stats=None, deadline=None, memory_limit_mib=None, trace=None, trace_metrics=None):
    if stats is None:
        stats = {}
    stats["expanded"] = 0
    stats["generated"] = 0
    if trace is not None:
        stats["trace_costs"] = []
    metrics = trace_metrics
    if trace is not None or trace_metrics is not None:
        if metrics is None:
            metrics = []
        stats["trace_metrics"] = metrics

    row, col = warehouse["start"]
    start = (row, col, 0)

    # Mỗi entry gồm (tổng chi phí, thứ tự thêm vào, state).
    # Thứ tự phụ tránh việc heap phải so sánh các state khi chi phí bằng nhau.
    sequence = count()
    frontier = [(0, next(sequence), start)]

    # best_g lưu chi phí tốt nhất đã biết cho từng state đầy đủ.
    best_g = {start: 0}
    parents = {start: None}

    while frontier:
        check_timeout(deadline)
        check_memory_limit(memory_limit_mib)

        current_cost, _, state = heapq.heappop(frontier)

        # Bỏ qua entry cũ nếu đã tìm được đường rẻ hơn đến cùng state.
        if current_cost != best_g.get(state):
            continue

        # Chỉ kiểm tra goal khi state được lấy ra khỏi priority queue.
        if is_goal(warehouse, state):
            return build_path(parents, state)

        if trace is not None:
            trace.append(state)
            stats["trace_costs"].append(current_cost)
        if metrics is not None:
            metrics.append({"g": current_cost})

        moves = neighbors(warehouse, state)
        stats["expanded"] += 1
        stats["generated"] += len(moves)

        for direction, next_state, step_cost in moves:
            new_cost = current_cost + step_cost
            old_cost = best_g.get(next_state)

            # Chỉ cập nhật state khi tìm được đường đi có tổng chi phí thấp hơn.
            if old_cost is None or new_cost < old_cost:
                best_g[next_state] = new_cost
                parents[next_state] = (state, direction)
                heapq.heappush(
                    frontier,
                    (new_cost, next(sequence), next_state)
                )

    return None
