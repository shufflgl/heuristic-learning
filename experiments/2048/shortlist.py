"""Screen the root after looking across all first spawns."""
from functools import partial
from allocation import Search
from axes import standard
from environment import DIRECTIONS, slide


def choose(board, k=2):
    search = Search(standard, 4)
    roots = []
    budget = 1023
    for d in DIRECTIONS:
        after, _ = slide(board, d)
        if after != board:
            roots.append((d, after))
    if len(roots) > k:
        costs = {d: 2 * sum(row.count(0) for row in b) for d, b in roots}
        budget -= sum(costs.values())
        roots.sort(key=lambda p: search.chance(p[1], costs[p[0]]), reverse=True)
        roots = roots[:k]
    allowance = budget // len(roots)
    return max(roots, key=lambda p: search.chance(p[1], allowance))[0]


three = partial(choose, k=3)
