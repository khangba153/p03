import unittest
from pathlib import Path
from unittest.mock import patch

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


    def test_runner_registers_ucs_and_replay_checks_result(self):
        warehouse = load_map(TESTS_DIR / "maps" / "map01_trong_so.json")

        result = run_search(warehouse, "ucs", 10.0, 128.0)

        self.assertIs(ALGORITHMS["ucs"], ucs)
        self.assertEqual(result["status"], "SOLVED")
        self.assertEqual(result["total_cost"], 12)


if __name__ == "__main__":
    unittest.main()
