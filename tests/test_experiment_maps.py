import unittest
from pathlib import Path

from Source.engine import load_map
from Source.runner import run_search


TESTS_DIR = Path(__file__).resolve().parent
ALGORITHMS = (
    "bfs",
    "dfs",
    "ucs",
    "astar-zero",
    "astar-mst",
    "astar-mst-no-cache",
)


def run_algorithm(filename, algorithm):
    warehouse = load_map(TESTS_DIR / "maps" / filename)
    trace = []
    result = run_search(
        warehouse,
        algorithm,
        timeout=10.0,
        memory_mib=128.0,
        trace=trace,
    )
    return result, trace


class ExperimentMapTests(unittest.TestCase):
    def test_complete_map_suite_has_twelve_maps_with_valid_dimensions(self):
        map_paths = sorted((TESTS_DIR / "maps").glob("map*.json"))
        self.assertEqual(len(map_paths), 12)
        weighted_map_count = 0

        for path in map_paths:
            with self.subTest(map=path.name):
                warehouse = load_map(path)
                rows = len(warehouse["grid"])
                cols = len(warehouse["grid"][0])
                target_count = len(warehouse["targets"])
                has_weighted_floor = any(
                    warehouse["grid"][row][col] != "#"
                    and warehouse["terrain"][row][col] != "1"
                    for row in range(rows)
                    for col in range(cols)
                )
                weighted_map_count += int(has_weighted_floor)

                self.assertGreaterEqual(rows, 8)
                self.assertLessEqual(rows, 20)
                self.assertGreaterEqual(cols, 8)
                self.assertLessEqual(cols, 20)
                self.assertGreaterEqual(target_count, 2)
                self.assertLessEqual(target_count, 5)

        self.assertGreaterEqual(weighted_map_count, 3)

    def test_uniform_open_map_shows_when_mst_astar_is_effective(self):
        filename = "map10_uniform_five_targets.json"
        expected = {
            "bfs": (54, 54, 6189),
            "ucs": (54, 54, 6189),
            "astar-zero": (54, 54, 6189),
            "astar-mst": (54, 54, 769),
            "astar-mst-no-cache": (54, 54, 769),
        }

        results = {}
        for algorithm, (steps, cost, expanded) in expected.items():
            with self.subTest(algorithm=algorithm):
                result, _ = run_algorithm(filename, algorithm)
                self.assertEqual(result["status"], "SOLVED")
                self.assertEqual(len(result["actions"]), steps)
                self.assertEqual(result["total_cost"], cost)
                self.assertEqual(result["expanded"], expanded)
                results[algorithm] = result

        self.assertEqual(
            results["astar-zero"]["total_cost"],
            results["astar-mst"]["total_cost"],
        )
        self.assertLess(
            results["astar-mst"]["expanded"],
            results["astar-zero"]["expanded"],
        )

        dfs_result, _ = run_algorithm(filename, "dfs")
        self.assertEqual(dfs_result["status"], "SOLVED")
        self.assertEqual(len(dfs_result["actions"]), 240)
        self.assertEqual(dfs_result["total_cost"], 240)
        self.assertGreater(
            dfs_result["total_cost"],
            results["bfs"]["total_cost"],
        )

    def test_weighted_maze_shows_distance_and_cost_are_different_objectives(self):
        filename = "map11_astar_maze_weighted.json"
        expected = {
            "bfs": (148, 298, 6184),
            "ucs": (148, 243, 6186),
            "astar-zero": (148, 243, 6186),
            "astar-mst": (148, 243, 5192),
            "astar-mst-no-cache": (148, 243, 5192),
        }

        results = {}
        for algorithm, (steps, cost, expanded) in expected.items():
            with self.subTest(algorithm=algorithm):
                result, _ = run_algorithm(filename, algorithm)
                self.assertEqual(result["status"], "SOLVED")
                self.assertEqual(len(result["actions"]), steps)
                self.assertEqual(result["total_cost"], cost)
                self.assertEqual(result["expanded"], expanded)
                results[algorithm] = result

        self.assertEqual(
            len(results["bfs"]["actions"]),
            len(results["ucs"]["actions"]),
        )
        self.assertGreater(
            results["bfs"]["total_cost"],
            results["ucs"]["total_cost"],
        )
        self.assertEqual(
            results["astar-mst"]["total_cost"],
            results["ucs"]["total_cost"],
        )
        self.assertLess(
            results["astar-mst"]["expanded"],
            results["astar-zero"]["expanded"],
        )

        dfs_result, _ = run_algorithm(filename, "dfs")
        self.assertEqual(dfs_result["status"], "SOLVED")
        self.assertEqual(len(dfs_result["actions"]), 182)
        self.assertEqual(dfs_result["total_cost"], 451)

    def test_second_wall_partition_map_is_unsolvable_for_all_algorithms(self):
        filename = "map12_vo_nghiem_phan_khu.json"

        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm):
                result, _ = run_algorithm(filename, algorithm)
                self.assertEqual(result["status"], "UNSOLVABLE")
                self.assertIsNone(result["actions"])

    def test_both_wall_based_unsolvable_maps_are_rejected(self):
        for filename, target in (
            ("map03_vo_nghiem.json", "(3, 3)"),
            ("map12_vo_nghiem_phan_khu.json", "(6, 10)"),
        ):
            for algorithm in ALGORITHMS:
                with self.subTest(map=filename, algorithm=algorithm):
                    result, _ = run_algorithm(filename, algorithm)
                    self.assertEqual(result["status"], "UNSOLVABLE")
                    self.assertIn(target, result["message"])
                    self.assertIn("tường cách ly", result["message"])


if __name__ == "__main__":
    unittest.main()
