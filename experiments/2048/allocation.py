"""Equal-budget expectimax, optionally narrowing only internal decisions."""
from functools import lru_cache
from axes import DEAD, make_value, standard
from environment import DIRECTIONS, slide


@lru_cache(maxsize=65536)
def shifts(row):
    # Table for individual 4-cell lines, independent of the game or search.
    cells = [v for v in row if v]
    def collapse(values):
        result = []
        i = 0
        while i < len(values):
            v = values[i]
            i += 1
            if i < len(values) and values[i] == v:
                v *= 2
                i += 1
            result.append(v)
        return tuple(result + [0] * (4 - len(result)))
    return collapse(cells), collapse(cells[::-1])[::-1]


def successors(board):
    # Transposition preserves legality, the spawn distribution and line features.
    for rows in (board, tuple(zip(*board))):
        (a, w), (b, x), (c, y), (d, z) = map(shifts, rows)
        left, right = (a, b, c, d), (w, x, y, z)
        if left != rows:
            yield left
        if right != rows:
            yield right


class Search:
    def __init__(self, value, width):
        self.value = value
        self.width = width
        self.memo = {}

    def chance(self, after, budget):
        rooms = sum(row.count(0) for row in after)
        if budget < 2 * rooms:
            return self.value(after)
        key = after, budget
        if key in self.memo:
            return self.memo[key]
        # One decision node reserved per spawn outcome before dividing the rest.
        extra = budget // (2 * rooms) - 1
        total = 0
        for i, row in enumerate(after):
            for j, cell in enumerate(row):
                if cell:
                    continue
                for tile, weight in ((2, 9), (4, 1)):
                    new = row[:j] + (tile,) + row[j+1:]
                    state = after[:i] + (new,) + after[i+1:]
                    total += weight * self.reply(state, extra)
        self.memo[key] = total / (10 * rooms)
        return self.memo[key]

    def reply(self, state, extra):
        if extra < 2:
            return max(map(self.value, successors(state)), default=DEAD)
        replies = list(successors(state))
        if not replies:
            return DEAD
        if len(replies) > self.width:
            replies.sort(key=self.value, reverse=True)
            replies = replies[:self.width]
        part = extra // len(replies)
        return max(self.chance(child, part) for child in replies)


def choose(board, value=standard, width=4, units=1024):
    search = Search(value, width)
    roots = []
    for d in DIRECTIONS:
        after, _ = slide(board, d)
        if after != board:
            roots.append((d, after))
    allowance = (units - 1) // len(roots)
    return max(roots, key=lambda item: search.chance(item[1], allowance))[0]
