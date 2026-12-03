"""Rebuild a route from predecessor links."""


def actions_to(parents, goal):
    actions, cursor = [], goal
    while parents[cursor] is not None:
        cursor, action = parents[cursor]
        actions.append(action)
    return actions[::-1]
