"""Uniform-cost search and A* by priority queue."""
from heapq import heappop, heappush
from itertools import count

from .paths import actions_to


def run_weighted(problem, heuristic, resources, metrics, trace):
    start = problem.start()
    parents, best_g = {start: None}, {start: 0}
    serial = count()
    frontier = [(heuristic(start), next(serial), 0, start)]
    while frontier:
        limit = resources()
        if limit:
            return limit, None, []
        _, _, g, state = heappop(frontier)
        if best_g[state] != g:
            continue
        if problem.goal(state):
            return "SOLVED", g, actions_to(parents, state)
        metrics["expanded"] += 1
        if trace is not None:
            trace.append({"state": state, "g": g, "frontier": len(frontier)})
        for action, next_state, price in problem.neighbors(state):
            metrics["generated"] += 1
            new_g = g + price
            if next_state in best_g and new_g >= best_g[next_state]:
                continue
            best_g[next_state] = new_g
            parents[next_state] = state, action
            heappush(frontier, (new_g + heuristic(next_state), next(serial), new_g, next_state))
    return "UNSOLVABLE", None, []
