"""Standalone 2048 policy. Call choose(board) on a nonterminal tuple of rows.

Cells are tile values or 0. No score, RNG, game object or search history needed.
"""
from functools import lru_cache

NODES = 1024  # Each decision node tries four directions including no-ops.
DEAD = -1e9


@lru_cache(maxsize=16384)
def _line(row):
    ranks = [v.bit_length() - 1 if v else 0 for v in row]
    occupied = [x for x in ranks if x]
    pairs = sum(a == b for a, b in zip(occupied, occupied[1:]))
    powers = [x**4 for x in ranks]
    rises = falls = 0
    for a, b in zip(powers, powers[1:]):
        rises += max(0, b - a)
        falls += max(0, a - b)
    return (270 * ranks.count(0) + 700 * pairs - 47 * min(rises, falls)
            - 11 * sum(x**3.5 for x in occupied))


def _value(board):
    a, b, c, d = board
    w, x, y, z = zip(*board)
    return (_line(a) + _line(b) + _line(c) + _line(d)
            + _line(w) + _line(x) + _line(y) + _line(z))


def _merge(cells):
    out = []
    i = 0
    while i < len(cells):
        v = cells[i]
        i += 1
        if i < len(cells) and cells[i] == v:
            v *= 2
            i += 1
        out.append(v)
    return tuple(out + [0] * (4 - len(out)))


@lru_cache(maxsize=16384)
def _shifts(row):
    cells = [v for v in row if v]
    return _merge(cells), _merge(cells[::-1])[::-1]


def _slides(board):
    # Vertical results stay transposed inside search. The spawn law and
    # evaluation are axis symmetric. Restore the original axes at the root.
    for rows in (board, tuple(zip(*board))):
        (a, w), (b, x), (c, y), (d, z) = map(_shifts, rows)
        left, right = (a, b, c, d), (w, x, y, z)
        yield left if left != rows else None
        yield right if right != rows else None


def _reply(state, spare, memo):
    children = [b for b in _slides(state) if b is not None]
    if not children:
        return DEAD
    part = spare // len(children)
    if part < 2:
        return max(map(_value, children))
    return max(_chance(b, part, memo) for b in children)


def _chance(after, budget, memo):
    rooms = sum(row.count(0) for row in after)
    if budget < 2 * rooms:
        return _value(after)
    key = after, budget
    if key in memo:
        return memo[key]
    # For each (cell, tile) fund one decision plus its share of deeper work.
    # Split remaining work 9:1 across tile types, uniformly over empty cells.
    spare = budget - 2 * rooms
    outcomes = ((2, 9, 9 * spare // (10 * rooms)), (4, 1, spare // (10 * rooms)))
    total = 0
    for i, row in enumerate(after):
        for j, cell in enumerate(row):
            if cell:
                continue
            for tile, weight, extra in outcomes:
                new = row[:j] + (tile,) + row[j+1:]
                state = after[:i] + (new,) + after[i+1:]
                total += weight * _reply(state, extra, memo)
    memo[key] = total / (10 * rooms)
    return memo[key]


def choose(board: tuple[tuple[int, ...], ...]) -> str:
    """Return 'left', 'right', 'up' or 'down', breaking ties in that order."""
    options = []
    for d, after in zip(('left', 'right', 'up', 'down'), _slides(board)):
        if after is not None:
            if d in ('up', 'down'):
                after = tuple(zip(*after))
            options.append((d, after))
    if not options:
        raise ValueError('no legal moves')
    memo = {}
    share = (NODES - 1) // len(options)
    return max(options, key=lambda p: _chance(p[1], share, memo))[0]
