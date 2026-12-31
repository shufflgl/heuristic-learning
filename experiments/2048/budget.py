"""Expectimax with a deterministic budget of four-slide decision nodes."""
from functools import lru_cache
from axes import DEAD, standard
from environment import DIRECTIONS, slide


@lru_cache(maxsize=65536)
def shifts(row):
    # Row lookup built from the public rule. No limit on tile magnitude.
    board = (row,) * 4
    return slide(board, 'left')[0][0], slide(board, 'right')[0][0]


def successors(board):
    """Vertical results stay transposed. The heuristic and chance law are symmetric."""
    for rows in (board, tuple(zip(*board))):
        (a, w), (b, x), (c, y), (d, z) = map(shifts, rows)
        left, right = (a, b, c, d), (w, x, y, z)
        if left != rows:
            yield left
        if right != rows:
            yield right


def choose(board, value=standard, share=9, units=1024):
    """Spend share/10 of spare child work on the more frequent 2 spawns."""
    memo = {}

    def chance(after, budget):
        rooms = sum(row.count(0) for row in after)
        if budget < 2 * rooms:
            return value(after)
        key = after, budget
        if key in memo:
            return memo[key]
        # Reserve one decision node for each (position, tile) before splitting.
        spare = budget - 2 * rooms
        b2 = spare * share // (10 * rooms)
        b4 = spare * (10 - share) // (10 * rooms)
        total = 0
        for i, row in enumerate(after):
            for j, cell in enumerate(row):
                if cell:
                    continue
                for tile, weight, extra in ((2, 9, b2), (4, 1, b4)):
                    new = row[:j] + (tile,) + row[j+1:]
                    state = after[:i] + (new,) + after[i+1:]
                    if extra < 2:
                        best = max(map(value, successors(state)), default=DEAD)
                    else:
                        replies = list(successors(state))
                        best = DEAD
                        if replies:
                            part = extra // len(replies)
                            for child in replies:
                                best = max(best, chance(child, part))
                    total += weight * best
        memo[key] = total / (10 * rooms)
        return memo[key]

    roots = []
    for d in DIRECTIONS:
        after, _ = slide(board, d)
        if after != board:
            roots.append((d, after))
    allowance = (units - 1) // len(roots)
    return max(roots, key=lambda item: chance(item[1], allowance))[0]


def equal(board):
    return choose(board, share=5)
