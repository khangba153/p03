from collections import deque

from .engine import is_goal, neighbors


# Tìm chuỗi hướng đi ít bước nhất, trả về None nếu không có đường.
def bfs(warehouse):
    row, col = warehouse["start"]
    start = (row, col, 0)
    queue = deque([start])
    parents = {start: None}

    while queue:
        state = queue.popleft()
        if is_goal(warehouse, state):
            return build_path(parents, state)

        for direction, next_state, _ in neighbors(warehouse, state):
            if next_state not in parents:
                parents[next_state] = (state, direction)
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
