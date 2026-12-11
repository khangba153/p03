import unittest
from unittest.mock import Mock, patch

from Source.runner import ALGORITHMS, run_search


ISOLATED_MAP = {
    "grid": [".#######"] + ["########"] * 6 + ["######.."],
    "terrain": ["11111111"] * 8,
    "start": [0, 0],
    "depot": [0, 0],
    "targets": [[7, 6], [7, 7]],
}


class SearchLimitsTests(unittest.TestCase):
    def test_timeout_during_last_expansion_is_not_unsolvable(self):
        with patch("Source.runner.time.perf_counter", side_effect=[0, 0.5, 1]):
            result = run_search(ISOLATED_MAP, "bfs", timeout=1, memory_mib=128)

        self.assertEqual(result["expanded"], 1)
        self.assertEqual(result["status"], "TIMEOUT")
        self.assertIsNone(result["actions"])

    def test_memory_threshold_during_last_expansion_is_not_unsolvable(self):
        memory_after_expansion = (0, 1024 * 1024)
        with patch("Source.runner.tracemalloc.get_traced_memory", side_effect=[(0, 0), memory_after_expansion]):
            result = run_search(ISOLATED_MAP, "bfs", timeout=10, memory_mib=1)

        self.assertEqual(result["expanded"], 1)
        self.assertEqual(result["status"], "OUT_OF_MEMORY")
        self.assertIsNone(result["actions"])

    def test_action_returned_after_deadline_is_not_replayed(self):
        with (
            patch.dict(ALGORITHMS, {"bfs": Mock(return_value=["R"])}),
            patch("Source.runner.time.perf_counter", side_effect=[0, 1.01]),
            patch("Source.runner.replay") as replay,
        ):
            result = run_search(ISOLATED_MAP, "bfs", timeout=1, memory_mib=128)

        self.assertEqual(result["status"], "TIMEOUT")
        self.assertIsNone(result["actions"])
        self.assertIsNone(result["total_cost"])
        replay.assert_not_called()
