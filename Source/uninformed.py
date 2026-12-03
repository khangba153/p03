"""BFS and DFS using the same warehouse transitions."""
from collections import deque

from .paths import actions_to


def run_uninformed(problem, algorithm, resources, metrics, trace):
    start = problem.start()
    parents, costs = {start: None}, {start: 0}
    frontier = deque([start])
    while frontier:
        limit = resources()
        if limit:
            return limit, None, []
        state = frontier.popleft() if algorithm == "bfs" else frontier.pop()
        cost = costs[state]
        if problem.goal(state):
            return "SOLVED", cost, actions_to(parents, state)
        metrics["expanded"] += 1
        if trace is not None:
            trace.append({"state": state, "g": cost, "frontier": len(frontier)})
        edges = list(problem.neighbors(state))
        if algorithm == "dfs":
            edges.reverse()
        for action, next_state, price in edges:
            metrics["generated"] += 1
            if next_state in costs:
                continue
            costs[next_state] = cost + price
            parents[next_state] = state, action
            frontier.append(next_state)
    return "UNSOLVABLE", None, []
