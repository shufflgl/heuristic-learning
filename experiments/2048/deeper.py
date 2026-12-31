"""Extend all branches one more ply if the complete tree fits."""
from axes import standard, spawns, DEAD
from environment import DIRECTIONS, slide


def children(board):
    for direction in DIRECTIONS:
        after, _ = slide(board, direction)
        if after != board:
            yield direction, after


def extended(board, value=standard, cap=1024):
    # One unit = all four directional slides at a decision node.
    work = 1
    roots = []
    for direction, after in children(board):
        branches = []
        for state, weight in spawns(after):
            work += 1
            replies = [b for _, b in children(state)]
            if work <= cap:
                work += sum(2 * sum(row.count(0) for row in b) for b in replies)
            branches.append((weight, replies))
        roots.append((direction, branches))

    memo = {}

    def extra(b):
        if b not in memo:
            total = den = 0
            for state, weight in spawns(b):
                total += weight * max((value(c) for _, c in children(state)), default=DEAD)
                den += weight
            memo[b] = total / den
        return memo[b]

    rate = extra if work <= cap else value

    def expectation(option):
        total = den = 0
        for weight, replies in option[1]:
            total += weight * max(map(rate, replies), default=DEAD)
            den += weight
        return total / den

    return max(roots, key=expectation)[0]
