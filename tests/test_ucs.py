import unittest
from pathlib import Path
from unittest.mock import patch

from Source.bfs import bfs
from Source.engine import load_map, replay
from Source.ucs import ucs
from Source.runner import ALGORITHMS, run_search


TESTS_DIR = Path(__file__).resolve().parent


class UcsTests(unittest.TestCase):
    def test_weighted_map_finds_lower_cost_route(self):
        warehouse = load_map(TESTS_DIR / "maps" / "map01_trong_so.json")
        stats = {}

        actions = ucs(warehouse, stats)
        completed, total_cost, message = replay(warehouse, actions)

        self.assertTrue(completed, message)
        self.assertEqual(total_cost, 12)
        self.assertEqual(len(actions), 12)
        self.assertGreater(stats["expanded"], 0)
        self.assertGreater(stats["generated"], 0)

    def test_uniform_cost_sample(self):
        warehouse = load_map(TESTS_DIR / "sample.json")

        actions = ucs(warehouse)
        completed, total_cost, message = replay(warehouse, actions)

        self.assertTrue(completed, message)
        self.assertEqual(total_cost, 8)
        self.assertEqual(len(actions), 8)

    def test_unreachable_target_returns_none(self):
        warehouse = load_map(TESTS_DIR / "maps" / "map03_vo_nghiem.json")

        self.assertIsNone(ucs(warehouse))

    def test_stale_priority_queue_entry_is_ignored(self):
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
        with patch("Source.ucs.neighbors", side_effect=fake_neighbors), patch(
            "Source.ucs.is_goal", side_effect=fake_is_goal
        ):
            actions = ucs({"start": [0, 0]}, stats=stats, trace=trace)

        self.assertEqual(actions, ["B", "A-cheaper", "C", "Goal"])
        self.assertEqual(trace.count(state_a), 1)
        self.assertEqual(stats["expanded"], 4)
        self.assertEqual(stats["trace_costs"], [0, 1, 2, 12])


    def test_runner_registers_ucs_and_replay_checks_result(self):
        warehouse = load_map(TESTS_DIR / "maps" / "map01_trong_so.json")

        trace = []
        result = run_search(warehouse, "ucs", 10.0, 128.0, trace)

        self.assertIs(ALGORITHMS["ucs"], ucs)
        self.assertEqual(result["status"], "SOLVED")
        self.assertEqual(result["total_cost"], 12)
        self.assertEqual(len(result["trace_costs"]), len(trace))
        self.assertEqual(result["trace_costs"][0], 0)
        self.assertEqual(result["trace_costs"], sorted(result["trace_costs"]))


    def test_four_target_corridor_requires_revisiting_shared_paths(self):
        warehouse = load_map(
            TESTS_DIR / "maps" / "map08_ucs_four_targets.json"
        )

        ucs_actions = ucs(warehouse)
        ucs_valid, ucs_cost, ucs_message = replay(warehouse, ucs_actions)

        bfs_actions = bfs(warehouse)
        bfs_valid, bfs_cost, bfs_message = replay(warehouse, bfs_actions)

        self.assertTrue(ucs_valid, ucs_message)
        self.assertTrue(bfs_valid, bfs_message)
        self.assertEqual(len(ucs_actions), 36)
        self.assertEqual(ucs_cost, 36)
        self.assertEqual(len(bfs_actions), 36)
        self.assertEqual(bfs_cost, 36)

    def test_weighted_maps_trade_more_steps_for_lower_total_cost(self):
        expected_results = {
            "map07_ucs_detour.json": {
                "bfs_steps": 20,
                "bfs_cost": 68,
                "ucs_steps": 26,
                "ucs_cost": 26,
            },
            "map09_ucs_five_targets.json": {
                "bfs_steps": 38,
                "bfs_cost": 152,
                "ucs_steps": 56,
                "ucs_cost": 104,
            },
        }

        for filename, expected in expected_results.items():
            with self.subTest(map=filename):
                warehouse = load_map(TESTS_DIR / "maps" / filename)

                ucs_actions = ucs(warehouse)
                ucs_valid, ucs_cost, ucs_message = replay(warehouse, ucs_actions)

                bfs_actions = bfs(warehouse)
                bfs_valid, bfs_cost, bfs_message = replay(warehouse, bfs_actions)

                self.assertTrue(ucs_valid, ucs_message)
                self.assertTrue(bfs_valid, bfs_message)
                self.assertEqual(len(bfs_actions), expected["bfs_steps"])
                self.assertEqual(bfs_cost, expected["bfs_cost"])
                self.assertEqual(len(ucs_actions), expected["ucs_steps"])
                self.assertEqual(ucs_cost, expected["ucs_cost"])
                self.assertLess(ucs_cost, bfs_cost)
                self.assertGreater(len(ucs_actions), len(bfs_actions))


if __name__ == "__main__":
    unittest.main()
