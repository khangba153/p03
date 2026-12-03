"""Generate the deterministic benchmark datasets."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "tests"


def write(name, n, depot, targets, walls=(), costs=None):
    costs, walls = costs or {}, set(walls)
    grid = ["".join("#" if (r, c) in walls else "." for c in range(n)) for r in range(n)]
    terrain = ["".join(str(costs.get((r, c), 1)) for c in range(n)) for r in range(n)]
    (ROOT / "maps" / f"{name}.json").write_text(json.dumps(
        dict(grid=grid, start=depot, depot=depot, targets=targets, terrain=terrain), indent=2), encoding="utf-8")


def main():
    (ROOT / "maps").mkdir(parents=True, exist_ok=True)
    (ROOT / "sample.json").write_text(json.dumps(
        dict(grid=[".....", ".#...", ".....", "...#.", "....."], start=[0, 0],
             depot=[0, 0], targets=[[0, 2], [2, 2]], terrain=["11111"] * 5), indent=2), encoding="utf-8")
    write("map01", 8, (0, 0), [(0, 2), (2, 2)], [(1, 1)])
    write("map02", 10, (2, 2), [(2, 6), (6, 6), (6, 2)])
    write("map03", 12, (1, 1), [(1, 9), (9, 9), (9, 1)], [(5, 5), (6, 5), (5, 6)])
    cells = {(0, 1), (1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)}
    write("map04", 8, (1, 1), [(0, 1), (1, 3)],
          {(r, c) for r in range(8) for c in range(8)} - cells, {(1, 2): 9})
    write("map05", 10, (1, 1), [(1, 8), (7, 8), (7, 2)], costs={(1, c): 8 for c in range(2, 8)})
    write("map06", 12, (2, 2), [(2, 9), (9, 9), (8, 2), (5, 8)],
          costs={(r, c): 6 for r in range(2, 10) for c in range(4, 7) if r != 7})
    write("map07", 8, (1, 1), [(1, 6), (6, 1)], [(r, 4) for r in range(8)])
    write("map08", 12, (0, 0), [(2, 2), (8, 8), (10, 10)],
          [(7, 8), (9, 8), (8, 7), (8, 9)])
    write("map09", 10, (1, 1), [(1, 7), (4, 7)], [(r, 4) for r in range(9)])
    write("map10", 14, (1, 1), [(1, 12), (12, 12), (12, 2)],
          [(r, 5) for r in range(12)] + [(r, 9) for r in range(2, 14)])
    write("map11", 18, (1, 1), [(1, 15), (8, 15), (15, 15), (15, 2), (8, 3)],
          [(r, 8) for r in range(18) if r not in (0, 8, 17)])
    write("map12", 20, (1, 1), [(1, 18), (6, 16), (13, 16), (18, 3), (9, 4)],
          [(r, c) for c, gap in [(7, 17), (12, 2)] for r in range(20) if r != gap])
    (ROOT / "invalid.json").write_text('{"grid":[".#","..."]}', encoding="utf-8")


if __name__ == "__main__":
    main()
