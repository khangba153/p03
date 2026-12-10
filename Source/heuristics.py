# Các heuristic lower-bound cho bài toán robot kho.
import math


def manhattan(first, second):
    """Trả về khoảng cách Manhattan giữa hai tọa độ."""
    return abs(first[0] - second[0]) + abs(first[1] - second[1])


def minimum_spanning_tree(points):
    """Tính trọng số MST của các điểm bằng Prim và khoảng cách Manhattan."""
    if len(points) <= 1:
        return 0

    connected = [False] * len(points)
    best_edges = [math.inf] * len(points)
    best_edges[0] = 0
    total_cost = 0

    for _ in points:
        next_index = -1
        next_cost = math.inf

        for index, edge_cost in enumerate(best_edges):
            if not connected[index] and edge_cost < next_cost:
                next_index = index
                next_cost = edge_cost

        if next_index == -1:
            raise ValueError("Không thể kết nối các điểm để tính MST.")

        connected[next_index] = True
        total_cost += next_cost

        for index, point in enumerate(points):
            if connected[index]:
                continue
            distance = manhattan(points[next_index], point)
            if distance < best_edges[index]:
                best_edges[index] = distance

    return total_cost


class MSTCache:
    """Cache chi phí MST theo visited_mask trong một lượt tìm kiếm."""

    def __init__(self):
        self._costs = {}
        self.hits = 0
        self.misses = 0

    def get_cost(self, visited_mask, remaining_targets, depot):
        """Trả MST đã cache hoặc tính và lưu MST cho visited_mask."""
        if visited_mask in self._costs:
            self.hits += 1
            return self._costs[visited_mask]

        self.misses += 1
        points = [tuple(target) for target in remaining_targets]
        points.append(tuple(depot))
        cost = minimum_spanning_tree(points)
        self._costs[visited_mask] = cost
        return cost


def zero_heuristic(warehouse, state, cache=None):
    """Heuristic h=0, tương đương UCS về thứ tự ưu tiên."""
    return 0


def manhattan_mst_heuristic(warehouse, state, cache=None):
    """Lower bound: nối vị trí hiện tại tới target gần nhất rồi nối MST."""
    row, col, visited_mask = state
    position = (row, col)
    depot = tuple(warehouse["depot"])
    targets = warehouse["targets"]

    remaining_targets = [
        tuple(target)
        for index, target in enumerate(targets)
        if not visited_mask & (1 << index)
    ]

    if not remaining_targets:
        return manhattan(position, depot)

    nearest_target_cost = min(
        manhattan(position, target) for target in remaining_targets
    )

    if cache is None:
        points = remaining_targets + [depot]
        mst_cost = minimum_spanning_tree(points)
    else:
        mst_cost = cache.get_cost(
            visited_mask, remaining_targets, depot
        )

    return nearest_target_cost + mst_cost
