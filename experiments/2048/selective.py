"""Narrow decisions by estimated damage rather than fixed rank."""
from functools import partial
from allocation import Search, successors, choose
from axes import DEAD, standard
from environment import DIRECTIONS, slide


def keep(options):
    rated = [(standard(b), key, b) for key, b in options]
    floor = max(score for score, _, _ in rated) - 30000
    return [(key, b) for score, key, b in rated if score >= floor]


class Pruned(Search):
    def reply(self, state, extra):
        if extra < 2:
            return super().reply(state, extra)
        options = list(enumerate(successors(state)))
        if not options:
            return DEAD
        replies = keep(options)
        part = extra // len(replies)
        return max(self.chance(child, part) for _, child in replies)


def select(board, prune_root=True, prune_internal=True):
    search = (Pruned if prune_internal else Search)(standard, 4)
    roots = []
    for d in DIRECTIONS:
        after, _ = slide(board, d)
        if after != board:
            roots.append((d, after))
    if prune_root:
        roots = keep(roots)
    allowance = 1023 // len(roots)
    return max(roots, key=lambda item: search.chance(item[1], allowance))[0]


root = partial(select, prune_internal=False)
internal = partial(select, prune_root=False)
half = partial(choose, units=512)
