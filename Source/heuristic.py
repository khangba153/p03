"""Manhattan, Prim and the per-run MST cache."""
from time import perf_counter


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def mst_weight(points):
    """Dense Prim on the complete Manhattan graph."""
    if len(points) <= 1:
        return 0
    distances = {point: manhattan(point, points[0]) for point in points[1:]}
    weight = 0
    while distances:
        nearest = min(distances, key=distances.get)
        weight += distances.pop(nearest)
        for point in distances:
            distances[point] = min(distances[point], manhattan(nearest, point))
    return weight


class Heuristic:
    def __init__(self, problem, enabled, cached):
        self.problem = problem
        self.enabled = enabled
        self.cached = cached
        self.cache = {}
        self.hits = self.misses = 0
        self.elapsed = 0.0

    def __call__(self, state):
        if not self.enabled:
            return 0
        start = perf_counter()
        try:
            mask = state[2]
            remaining = tuple(p for p in self.problem.targets if not mask & self.problem.bits[p])
            if not remaining:
                return manhattan(state, self.problem.depot)
            if self.cached and mask in self.cache:
                self.hits += 1
                tree = self.cache[mask]
            else:
                self.misses += 1
                tree = mst_weight((*remaining, self.problem.depot))
                if self.cached:
                    self.cache[mask] = tree
            return min(manhattan(state, p) for p in remaining) + tree
        finally:
            self.elapsed += perf_counter() - start
