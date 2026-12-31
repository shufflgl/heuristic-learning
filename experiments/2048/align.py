"""Measure orientation disagreements between parallel lines."""
from functools import partial, lru_cache
from allocation import choose
from axes import standard


@lru_cache(maxsize=65536)
def net(row):
    # Rises minus falls telescope, leaving just the endpoints.
    return max(0, row[-1].bit_length() - 1)**4 - max(0, row[0].bit_length() - 1)**4


def disagreement(rows):
    a, b, c, d = map(net, rows)
    return (abs(a) + abs(b) + abs(c) + abs(d) - abs(a + b + c + d)) // 2


def aligned(board, weight):
    return standard(board) - weight * (disagreement(board) + disagreement(zip(*board)))


weak = partial(choose, value=partial(aligned, weight=2))
strong = partial(choose, value=partial(aligned, weight=10))
