"""Shared defaults for the command line, GUI and benchmark."""

DEFAULT_ALGORITHM = "astar-mst"
DEFAULT_TIMEOUT_SECONDS = 10.0
DEFAULT_MEMORY_MIB = 128.0
BENCHMARK_RUNS = 3

ALGORITHMS = ("bfs", "dfs", "ucs", "astar-zero", "astar-mst", "astar-mst-uncached")
DIRECTIONS = {"R": (0, 1), "D": (1, 0), "L": (0, -1), "U": (-1, 0)}
