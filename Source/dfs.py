from .bfs import build_path
from .engine import is_goal, neighbors


# Tìm một đường bằng DFS, trả về None nếu không tìm được đường.
def dfs(warehouse):
    row, col = warehouse["start"]
    start = (row, col, 0)
    stack = [start]
    parents = {start: None}

    while stack:
        state = stack.pop()
        if is_goal(warehouse, state):
            return build_path(parents, state)

        for direction, next_state, _ in neighbors(warehouse, state):
            if next_state not in parents:
                parents[next_state] = (state, direction)
                stack.append(next_state)

    return None
