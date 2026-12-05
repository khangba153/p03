import json


# Đọc bản đồ JSON thành một từ điển Python.
def load_map(filename):
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


# Trả về (hàng, cột, phí của bước); nếu bị chặn thì giữ nguyên vị trí và phí 0.
def step(warehouse, row, col, direction):
    new_row = row
    new_col = col

    if direction == "R":
        new_col += 1
    elif direction == "L":
        new_col -= 1
    elif direction == "D":
        new_row += 1
    elif direction == "U":
        new_row -= 1
    else:
        return row, col, 0

    grid = warehouse["grid"]
    if not (0 <= new_row < len(grid) and 0 <= new_col < len(grid[0])):
        return row, col, 0

    if grid[new_row][new_col] == "#":
        return row, col, 0

    step_cost = int(warehouse["terrain"][new_row][new_col])
    return new_row, new_col, step_cost


# Di chuyển robot, cập nhật mask và trả về trạng thái mới cùng phí của bước.
def move_robot(warehouse, state, direction):
    row, col, visited_mask = state
    new_row, new_col, step_cost = step(warehouse, row, col, direction)

    if step_cost == 0:
        return state, 0

    for index, target in enumerate(warehouse["targets"]):
        if [new_row, new_col] == target:
            visited_mask = visited_mask | (1 << index)
            break

    return (new_row, new_col, visited_mask), step_cost


# Liệt kê các bước hợp lệ dưới dạng (hướng, trạng thái mới, chi phí).
def neighbors(warehouse, state):
    moves = []
    for direction in ("R", "D", "L", "U"):
        next_state, step_cost = move_robot(warehouse, state, direction)
        if step_cost > 0:
            moves.append((direction, next_state, step_cost))
    return moves


# Kiểm tra robot đã ghé đủ mục tiêu và quay về trạm gốc chưa.
def is_goal(warehouse, state):
    row, col, visited_mask = state
    all_visited = (1 << len(warehouse["targets"])) - 1
    return [row, col] == warehouse["depot"] and visited_mask == all_visited


# Chạy lại đường đi và trả về (đã hoàn thành, chi phí đã đi, thông báo).
def replay(warehouse, actions):
    if actions is None:
        return False, 0, "Không có đường đi để kiểm tra."

    row, col = warehouse["start"]
    state = (row, col, 0)
    total_cost = 0

    for step_number, direction in enumerate(actions, start=1):
        state, step_cost = move_robot(warehouse, state, direction)
        if step_cost == 0:
            return False, total_cost, f"Bước {step_number} không hợp lệ."
        total_cost += step_cost

    if not is_goal(warehouse, state):
        return False, total_cost, "Robot chưa ghé đủ điểm hoặc chưa về trạm."

    return True, total_cost, "Đã ghé đủ điểm và về trạm."
