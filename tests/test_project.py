import unittest
from pathlib import Path

from Source.engine import Problem, replay
from Source.heuristic import Heuristic
from Source.search import ALGORITHMS, solve

ROOT = Path(__file__).resolve().parent


class ProjectTests(unittest.TestCase):
    def test_sample_and_state_history(self):
        problem = Problem.load(ROOT / "sample.json")
        self.assertFalse(problem.goal(problem.start()))
        states, cost = replay(problem, list("RRDDUULL"))
        self.assertEqual((states[0], states[-1], cost), ((0, 0, 0), (0, 0, 3), 8))
        for algorithm in ("bfs", "ucs", "astar-zero", "astar-mst"):
            result = solve(problem, algorithm)
            self.assertEqual((result["path_length"], result["total_cost"]), (8, 8))

    def test_weighted_tradeoff(self):
        problem = Problem.load(ROOT / "maps/map04.json")
        for algorithm, steps, cost in (("bfs", 6, 22), ("ucs", 10, 10), ("astar-mst", 10, 10)):
            result = solve(problem, algorithm)
            self.assertTrue(result["replay_verified"])
            self.assertEqual((result["path_length"], result["total_cost"]), (steps, cost))

    def test_goal_and_resources(self):
        problem = Problem.load(ROOT / "sample.json")
        with self.assertRaises(ValueError):
            replay(problem, list("RRLL"))
        with self.assertRaises(ValueError):
            replay(problem, ["U"])
        self.assertEqual(solve(problem, "ucs", timeout=0)["status"], "TIMEOUT")
        self.assertEqual(solve(problem, "ucs", memory_mb=0.000001)["status"], "OUT_OF_MEMORY")
        with self.assertRaises(ValueError):
            Problem.load(ROOT / "invalid.json")

    def test_benchmark_suite(self):
        paths = sorted((ROOT / "maps").glob("*.json"))
        self.assertEqual(len(paths), 12)
        for path in paths:
            with self.subTest(map=path.stem):
                problem = Problem.load(path)
                self.assertTrue(8 <= len(problem.grid) <= 20 and 2 <= len(problem.targets) <= 5)
                results = {algorithm: solve(problem, algorithm) for algorithm in ALGORITHMS}
                status = "UNSOLVABLE" if path.stem in ("map07", "map08") else "SOLVED"
                self.assertEqual({r["status"] for r in results.values()}, {status})
                for r in results.values():
                    self.assertEqual(r["replay_verified"], status == "SOLVED")
                self.assertEqual(len({results[a]["total_cost"] for a in ALGORITHMS[2:]}), 1)
                self.assertEqual(results["astar-mst"]["expanded"], results["astar-mst-uncached"]["expanded"])

    def test_heuristic_consistency_on_all_reachable_edges(self):
        problem = Problem.load(ROOT / "maps/map06.json")
        h = Heuristic(problem, True, True)
        todo = [problem.start()]
        seen = set(todo)
        while todo:
            state = todo.pop()
            if problem.goal(state):
                self.assertEqual(h(state), 0)
            for _, nxt, cost in problem.neighbors(state):
                self.assertLessEqual(h(state), cost + h(nxt))
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)


if __name__ == "__main__":
    unittest.main()
