import unittest
from pathlib import Path

from Source.engine import load_map
from Source.runner import ALGORITHMS, run_search


TESTS_DIR = Path(__file__).resolve().parent


class TraceMetricTests(unittest.TestCase):
    def test_each_algorithm_returns_its_own_trace_metrics(self):
        warehouse = load_map(TESTS_DIR / "sample.json")
        expected_fields = {
            "bfs": ("depth",),
            "dfs": ("depth",),
            "ucs": ("g",),
            "astar-zero": ("g", "h", "f"),
            "astar-mst": ("g", "h", "f"),
            "astar-mst-no-cache": ("g", "h", "f"),
        }

        for algorithm, fields in expected_fields.items():
            with self.subTest(algorithm=algorithm):
                trace = []
                result = run_search(
                    warehouse, algorithm, 10.0, 128.0, trace
                )
                metrics = result["trace_metrics"]

                self.assertEqual(result["status"], "SOLVED")
                self.assertIn(algorithm, ALGORITHMS)
                self.assertEqual(len(metrics), len(trace))
                self.assertTrue(metrics)
                self.assertEqual(tuple(metrics[0].keys()), fields)

                if fields == ("depth",):
                    self.assertEqual(metrics[0]["depth"], 0)
                    self.assertTrue(
                        all(item["depth"] >= 0 for item in metrics)
                    )
                elif fields == ("g",):
                    self.assertEqual(metrics[0]["g"], 0)
                    self.assertEqual(
                        [item["g"] for item in metrics],
                        result["trace_costs"],
                    )
                else:
                    self.assertEqual(metrics[0]["g"], 0)
                    self.assertEqual(
                        metrics[0]["f"],
                        metrics[0]["g"] + metrics[0]["h"],
                    )
                    self.assertEqual(
                        [item["g"] for item in metrics],
                        result["trace_costs"],
                    )
                    self.assertEqual(
                        [item["h"] for item in metrics],
                        result["trace_heuristics"],
                    )
                    for item in metrics:
                        self.assertEqual(item["f"], item["g"] + item["h"])


    def test_explicit_trace_metrics_buffer_stays_aligned_for_every_algorithm(self):
        warehouse = load_map(TESTS_DIR / "sample.json")
        expected_fields = {
            "bfs": ("depth",),
            "dfs": ("depth",),
            "ucs": ("g",),
            "astar-zero": ("g", "h", "f"),
            "astar-mst": ("g", "h", "f"),
            "astar-mst-no-cache": ("g", "h", "f"),
        }

        for algorithm, fields in expected_fields.items():
            with self.subTest(algorithm=algorithm):
                trace = []
                trace_metrics = []
                result = run_search(
                    warehouse, algorithm, 10.0, 128.0, trace, trace_metrics
                )

                self.assertEqual(result["status"], "SOLVED")
                self.assertIs(result["trace_metrics"], trace_metrics)
                self.assertEqual(len(trace), len(trace_metrics))
                self.assertTrue(trace_metrics)
                self.assertTrue(
                    all(tuple(item.keys()) == fields for item in trace_metrics)
                )

                if fields == ("g",):
                    self.assertEqual(
                        [item["g"] for item in trace_metrics],
                        sorted(item["g"] for item in trace_metrics),
                    )
                elif fields == ("g", "h", "f"):
                    for item in trace_metrics:
                        self.assertEqual(item["f"], item["g"] + item["h"])


    def test_trace_metrics_can_be_collected_without_state_trace(self):
        warehouse = load_map(TESTS_DIR / "sample.json")

        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm):
                trace_metrics = []
                result = run_search(
                    warehouse, algorithm, 10.0, 128.0, None, trace_metrics
                )

                self.assertEqual(result["status"], "SOLVED")
                self.assertIs(result["trace_metrics"], trace_metrics)
                self.assertTrue(trace_metrics)

if __name__ == "__main__":
    unittest.main()
