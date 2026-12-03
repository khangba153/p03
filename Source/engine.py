"""Warehouse map, transitions and solution verification."""
import json
from dataclasses import dataclass
from pathlib import Path

DIRECTIONS = {"R": (0, 1), "D": (1, 0), "L": (0, -1), "U": (-1, 0)}


@dataclass
class Problem:
    grid: tuple
    terrain: tuple
    depot: tuple
    targets: tuple
    bits: dict

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        grid = data.get("grid")
        if (not isinstance(grid, list) or not grid or
                any(not isinstance(row, str) or not row or
                    len(row) != len(grid[0]) or set(row) - set(".#DP") for row in grid)):
            raise ValueError("grid must be rectangular and use ., #, D or P.")
        terrain = data.get("terrain")
        if (not isinstance(terrain, list) or len(terrain) != len(grid) or
                any(not isinstance(row, str) or len(row) != len(grid[0]) or
                    set(row) - set("123456789") for row in terrain)):
            raise ValueError("terrain must match grid and use digits 1–9.")

        def coordinate(raw, name):
            if not isinstance(raw, list) or len(raw) != 2 or any(type(v) is not int for v in raw):
                raise ValueError(f"{name} must be [row, col].")
            r, c = raw
            if not (0 <= r < len(grid) and 0 <= c < len(grid[0])) or grid[r][c] == "#":
                raise ValueError(f"{name} {raw} is outside the map or on a wall.")
            return r, c

        depot = coordinate(data.get("depot"), "depot")
        if coordinate(data.get("start"), "start") != depot:
            raise ValueError("start must match depot.")
        raw_targets = data.get("targets")
        if not isinstance(raw_targets, list) or not 1 <= len(raw_targets) <= 8:
            raise ValueError("Expected 1–8 targets.")
        targets = tuple(coordinate(raw, "target") for raw in raw_targets)
        if len(set(targets)) != len(targets) or depot in targets:
            raise ValueError("Targets must be distinct and outside the depot.")
        marked_depots = {(r, c) for r, row in enumerate(grid) for c, char in enumerate(row) if char == "D"}
        marked_targets = {(r, c) for r, row in enumerate(grid) for c, char in enumerate(row) if char == "P"}
        if (marked_depots and marked_depots != {depot}) or (marked_targets and marked_targets != set(targets)):
            raise ValueError("Grid markers disagree with depot or targets.")
        return cls(tuple(grid), tuple(tuple(map(int, row)) for row in terrain),
                   depot, targets, {position: 1 << i for i, position in enumerate(targets)})

    def start(self):
        return (*self.depot, 0)

    def goal(self, state):
        return state[:2] == self.depot and state[2] == (1 << len(self.targets)) - 1

    def step(self, state, action):
        dr, dc = DIRECTIONS[action]
        r, c, mask = state
        r, c = r + dr, c + dc
        if 0 <= r < len(self.grid) and 0 <= c < len(self.grid[0]) and self.grid[r][c] != "#":
            return (r, c, mask | self.bits.get((r, c), 0)), self.terrain[r][c]
        return None

    def neighbors(self, state):
        for action in DIRECTIONS:
            result = self.step(state, action)
            if result is not None:
                yield action, *result


def replay(problem, actions):
    state = problem.start()
    states, cost = [state], 0
    for action in actions:
        result = problem.step(state, action)
        if result is None:
            raise ValueError(f"Illegal move {action} from {state[:2]}.")
        state, price = result
        cost += price
        states.append(state)
    if not problem.goal(state):
        raise ValueError("Route has not visited every target and returned to depot.")
    return states, cost
