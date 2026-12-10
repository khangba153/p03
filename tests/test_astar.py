import heapq
import unittest
from collections import deque
from itertools import count
from pathlib import Path
from unittest.mock import patch

from Source.astar import astar_search, astar_mst, astar_mst_no_cache, astar_zero
from Source.engine import is_goal, load_map, neighbors, replay
from Source.heuristics import (
    MSTCache,
    manhattan,
    manhattan_mst_heuristic,
    minimum_spanning_tree,
)
from Source.runner import ALGORITHMS, run_search
from Source.ucs import ucs


TESTS_DIR = Path(__file__).resolve().parent


def zero_test_heuristic(warehouse, state, cache):
    return 0


def shortest_cost_to_goal(warehouse, start_state):
    """Tính exact remaining cost bằng Dijkstra để kiểm tra heuristic."""
    sequence = count()
    frontier = [(0, next(sequence), start_state)]
    best_cost = {start_state: 0}

    while frontier:
        current_cost, _, state = heapq.heappop(frontier)
        if current_cost != best_cost.get(state):
            continue
        if is_goal(warehouse, state):
            return current_cost

        for _, next_state, step_cost in neighbors(warehouse, state):
            new_cost = current_cost + step_cost
            if new_cost < best_cost.get(next_state, float("inf")):
                best_cost[next_state] = new_cost
                heapq.heappush(
                    frontier, (new_cost, next(sequence), next_state)
                )

    return None


def reachable_states(warehouse):
    """Liệt kê các state có thể tới được từ trạng thái bắt đầu."""
    row, col = warehouse["start"]
    start = (row, col, 0)
    queue = deque([start])
    visited = {start}

    while queue:
        state = queue.popleft()
        for _, next_state, _ in neighbors(warehouse, state):
            if next_state not in visited:
                visited.add(next_state)
                queue.append(next_state)

    return visited


class AStarTests(unittest.TestCase):
    def test_manhattan_and_mst_values(self):
        self.assertEqual(manhattan((1, 2), (4, 6)), 7)
        self.assertEqual(
            minimum_spanning_tree([(0, 0), (0, 2), (2, 2)]),
            4,
        )
        self.assertEqual(minimum_spanning_tree([(3, 4)]), 0)
        self.assertEqual(minimum_spanning_tree([]), 0)

    def test_mst_cache_hits_for_same_mask_and_separates_masks(self):
        cache = MSTCache()
        targets = [[0, 2], [2, 2]]
        depot = [0, 0]

        first = cache.get_cost(0, targets, depot)
        repeated = cache.get_cost(0, targets, depot)
        different_mask = cache.get_cost(1, [[2, 2]], depot)

        self.assertEqual(first, 4)
        self.assertEqual(repeated, first)
        self.assertEqual(different_mask, 4)
        self.assertEqual(cache.hits, 1)
        self.assertEqual(cache.misses, 2)

    def test_mst_heuristic_handles_remaining_target_counts(self):
        warehouse = load_map(TESTS_DIR / "sample.json")
        depot = tuple(warehouse["depot"])
        all_mask = (1 << len(warehouse["targets"])) - 1

        start = (depot[0], depot[1], 0)
        after_first_target = (0, 2, 1)
        all_targets_visited = (2, 2, all_mask)
        goal = (depot[0], depot[1], all_mask)

        self.assertEqual(manhattan_mst_heuristic(warehouse, start), 6)
        self.assertEqual(
            manhattan_mst_heuristic(warehouse, after_first_target),
            6,
        )
        self.assertEqual(
            manhattan_mst_heuristic(warehouse, all_targets_visited),
            manhattan((2, 2), depot),
        )
        self.assertEqual(manhattan_mst_heuristic(warehouse, goal), 0)

    def test_mst_heuristic_is_admissible_for_every_sample_state(self):
        warehouse = load_map(TESTS_DIR / "sample.json")

        for state in reachable_states(warehouse):
            with self.subTest(state=state):
                estimate = manhattan_mst_heuristic(warehouse, state)
                exact_cost = shortest_cost_to_goal(warehouse, state)

                self.assertIsNotNone(exact_cost)
                self.assertLessEqual(estimate, exact_cost)

    def test_astar_zero_matches_ucs_on_weighted_and_uniform_maps(self):
        filenames = [
            "sample.json",
            "maps/map01_trong_so.json",
            "maps/map02_duong_vong.json",
            "maps/map04_ba_muc_tieu.json",
            "maps/map05_phi_ve_tram.json",
            "maps/map07_ucs_detour.json",
            "maps/map08_ucs_four_targets.json",
            "maps/map09_ucs_five_targets.json",
        ]

        for filename in filenames:
            with self.subTest(map=filename):
                warehouse = load_map(TESTS_DIR / filename)
                astar_actions = astar_zero(warehouse)
                ucs_actions = ucs(warehouse)

                astar_valid, astar_cost, astar_message = replay(
                    warehouse, astar_actions
                )
                ucs_valid, ucs_cost, ucs_message = replay(
                    warehouse, ucs_actions
                )

                self.assertTrue(astar_valid, astar_message)
                self.assertTrue(ucs_valid, ucs_message)
                self.assertEqual(astar_cost, ucs_cost)

    def test_astar_mst_matches_ucs_and_collects_cache_metrics(self):
        filenames = [
            "maps/map01_trong_so.json",
            "maps/map07_ucs_detour.json",
            "maps/map09_ucs_five_targets.json",
        ]

        for filename in filenames:
            with self.subTest(map=filename):
                warehouse = load_map(TESTS_DIR / filename)
                stats = {}
                trace = []

                astar_actions = astar_mst(
                    warehouse, stats=stats, trace=trace
                )
                ucs_actions = ucs(warehouse)

                astar_valid, astar_cost, astar_message = replay(
                    warehouse, astar_actions
                )
                ucs_valid, ucs_cost, ucs_message = replay(
                    warehouse, ucs_actions
                )

                self.assertTrue(astar_valid, astar_message)
                self.assertTrue(ucs_valid, ucs_message)
                self.assertEqual(astar_cost, ucs_cost)
                self.assertGreater(stats["mst_cache_misses"], 0)
                self.assertGreater(stats["mst_cache_hits"], 0)
                self.assertGreaterEqual(stats["heuristic_ms"], 0.0)
                self.assertEqual(len(trace), len(stats["trace_costs"]))
                self.assertEqual(len(trace), len(stats["trace_heuristics"]))

    def test_cached_and_uncached_astar_have_same_optimal_cost(self):
        warehouse = load_map(TESTS_DIR / "maps" / "map09_ucs_five_targets.json")

        cached_stats = {}
        uncached_stats = {}
        cached_actions = astar_mst(warehouse, stats=cached_stats)
        uncached_actions = astar_mst_no_cache(
            warehouse, stats=uncached_stats
        )

        cached_valid, cached_cost, cached_message = replay(
            warehouse, cached_actions
        )
        uncached_valid, uncached_cost, uncached_message = replay(
            warehouse, uncached_actions
        )

        self.assertTrue(cached_valid, cached_message)
        self.assertTrue(uncached_valid, uncached_message)
        self.assertEqual(cached_cost, uncached_cost)
        self.assertGreater(cached_stats["mst_cache_hits"], 0)
        self.assertEqual(uncached_stats["mst_cache_hits"], 0)
        self.assertEqual(uncached_stats["mst_cache_misses"], 0)

    def test_astar_returns_none_for_unreachable_target(self):
        warehouse = load_map(TESTS_DIR / "maps" / "map03_vo_nghiem.json")

        self.assertIsNone(astar_zero(warehouse))
        self.assertIsNone(astar_mst(warehouse))

    def test_astar_ignores_stale_priority_queue_entries(self):
        start = (0, 0, 0)
        state_a = (0, 1, 0)
        state_b = (1, 0, 0)
        state_c = (1, 1, 0)
        goal = (1, 2, 0)

        graph = {
            start: [("A-expensive", state_a, 5), ("B", state_b, 1)],
            state_b: [("A-cheaper", state_a, 1)],
            state_a: [("C", state_c, 10)],
            state_c: [("Goal", goal, 1)],
            goal: [],
        }

        def fake_neighbors(warehouse, state):
            return graph.get(state, [])

        def fake_is_goal(warehouse, state):
            return state == goal

        trace = []
        stats = {}
        with patch("Source.astar.neighbors", side_effect=fake_neighbors), patch(
            "Source.astar.is_goal", side_effect=fake_is_goal
        ):
            actions = astar_search(
                {"start": [0, 0]},
                zero_test_heuristic,
                stats=stats,
                trace=trace,
            )

        self.assertEqual(
            actions, ["B", "A-cheaper", "C", "Goal"]
        )
        self.assertEqual(trace.count(state_a), 1)
        self.assertEqual(stats["expanded"], 4)
        self.assertEqual(stats["trace_costs"], [0, 1, 2, 12])
        self.assertEqual(stats["trace_heuristics"], [0, 0, 0, 0])

    def test_runner_registers_astar_variants_and_replays_results(self):
        warehouse = load_map(TESTS_DIR / "maps" / "map01_trong_so.json")

        for algorithm_name, algorithm in (
            ("astar-zero", astar_zero),
            ("astar-mst", astar_mst),
            ("astar-mst-no-cache", astar_mst_no_cache),
        ):
            with self.subTest(algorithm=algorithm_name):
                trace = []
                result = run_search(
                    warehouse, algorithm_name, 10.0, 128.0, trace
                )

                self.assertIs(ALGORITHMS[algorithm_name], algorithm)
                self.assertEqual(result["status"], "SOLVED")
                self.assertEqual(result["total_cost"], 12)
                self.assertEqual(
                    len(result["trace_costs"]), len(trace)
                )
                self.assertEqual(
                    len(result["trace_heuristics"]), len(trace)
                )
                if algorithm_name == "astar-mst":
                    self.assertTrue(result["mst_cache_enabled"])
                elif algorithm_name == "astar-mst-no-cache":
                    self.assertFalse(result["mst_cache_enabled"])
                    self.assertEqual(result["mst_cache_hits"], 0)
                    self.assertEqual(result["mst_cache_misses"], 0)


if __name__ == "__main__":
    unittest.main()
