import json


DIRECTIONS = ("R", "D", "L", "U")


# Đọc và kiểm tra bản đồ JSON trước khi trả về dữ liệu.
def load_map(filename):
    with open(filename, encoding="utf-8") as file:
        warehouse = json.load(file)
    validate_map(warehouse)
    return warehouse


# Kiểm tra lưới, chi phí, trạm gốc và các điểm kiểm hàng.
def validate_map(warehouse):
    if not isinstance(warehouse, dict):
        raise ValueError("Bản đồ JSON phải là một đối tượng.")
    for field in ("grid", "terrain", "start", "depot", "targets"):
        if field not in warehouse:
            raise ValueError(f"Thiếu trường {field}.")

    grid = warehouse["grid"]
    if not isinstance(grid, list) or not grid or not isinstance(grid[0], str) or not grid[0]:
        raise ValueError("grid phải có ít nhất một hàng và một cột.")
    width = len(grid[0])
    for row in grid:
        if not isinstance(row, str) or len(row) != width:
            raise ValueError("Các hàng trong grid phải là chuỗi dài bằng nhau.")
        for cell in row:
            if cell not in ".#DP":
                raise ValueError("grid chỉ được chứa ., #, D hoặc P.")

    terrain = warehouse["terrain"]
    if not isinstance(terrain, list) or len(terrain) != len(grid):
        raise ValueError("terrain phải có cùng số hàng với grid.")
    for row in terrain:
        if not isinstance(row, str) or len(row) != width:
            raise ValueError("Mỗi hàng terrain phải có cùng số cột với grid.")
        for cost in row:
            if cost not in "123456789":
                raise ValueError("Chi phí mỗi ô phải nằm trong khoảng 1–9.")

    start = warehouse["start"]
    depot = warehouse["depot"]
    validate_position(grid, start, "start")
    validate_position(grid, depot, "depot")
    if start != depot:
        raise ValueError("Robot phải xuất phát tại trạm gốc.")

    targets = warehouse["targets"]
    if not isinstance(targets, list) or not 1 <= len(targets) <= 8:
        raise ValueError("Bản đồ phải có từ 1 đến 8 điểm kiểm hàng.")
    checked_targets = []
    for target in targets:
        validate_position(grid, target, "Điểm kiểm hàng")
        if target in checked_targets or target == depot:
            raise ValueError("Điểm kiểm hàng bị trùng hoặc nằm ở trạm gốc.")
        checked_targets.append(target)

    for row, cells in enumerate(grid):
        for col, cell in enumerate(cells):
            if cell == "D" and [row, col] != depot:
                raise ValueError("Ký hiệu D không khớp với depot.")
            if cell == "P" and [row, col] not in targets:
                raise ValueError("Ký hiệu P không khớp với targets.")


# Kiểm tra một tọa độ nằm trong bản đồ và không đè lên tường.
def validate_position(grid, position, name):
    if not isinstance(position, list) or len(position) != 2:
        raise ValueError(f"{name} phải có dạng [hàng, cột].")
    row, col = position
    if type(row) is not int or type(col) is not int:
        raise ValueError(f"{name} phải dùng hai số nguyên.")
    if not (0 <= row < len(grid) and 0 <= col < len(grid[0])):
        raise ValueError(f"{name} {position} nằm ngoài bản đồ.")
    if grid[row][col] == "#":
        raise ValueError(f"{name} {position} nằm trên ô tường.")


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
    for direction in DIRECTIONS:
        next_state, step_cost = move_robot(warehouse, state, direction)
        if step_cost > 0:
            moves.append((direction, next_state, step_cost))
    return moves


# Tìm những điểm kiểm hàng nằm ngoài vùng có thể đi tới từ trạm gốc.
def find_unreachable_targets(warehouse):
    start = tuple(warehouse["start"])
    reachable = {start}
    pending = [start]

    while pending:
        row, col = pending.pop()
        for direction in DIRECTIONS:
            new_row, new_col, cost = step(warehouse, row, col, direction)
            position = (new_row, new_col)
            if cost > 0 and position not in reachable:
                reachable.add(position)
                pending.append(position)

    return [target for target in warehouse["targets"] if tuple(target) not in reachable]


# Kiểm tra robot đã ghé đủ mục tiêu và quay về trạm gốc chưa.
def is_goal(warehouse, state):
    row, col, visited_mask = state
    all_visited = (1 << len(warehouse["targets"])) - 1
    return [row, col] == warehouse["depot"] and visited_mask == all_visited


# Chạy lại đường đi, ghi tọa độ nếu được yêu cầu và trả kết quả kiểm tra.
def replay(warehouse, actions, coordinates=None):
    if coordinates is not None:
        coordinates.clear()

    if actions is None:
        return False, 0, "Không có đường đi để kiểm tra."

    row, col = warehouse["start"]
    state = (row, col, 0)
    total_cost = 0
    if coordinates is not None:
        coordinates.append((row, col))

    for step_number, direction in enumerate(actions, start=1):
        state, step_cost = move_robot(warehouse, state, direction)
        if step_cost == 0:
            return False, total_cost, f"Bước {step_number} không hợp lệ."
        total_cost += step_cost
        if coordinates is not None:
            row, col, _ = state
            coordinates.append((row, col))

    if not is_goal(warehouse, state):
        return False, total_cost, "Robot chưa ghé đủ điểm hoặc chưa về trạm."

    return True, total_cost, "Đã ghé đủ điểm và về trạm."
