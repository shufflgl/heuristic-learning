"""Two-axis afterstate heuristic and controlled search variants."""
from functools import lru_cache
from environment import DIRECTIONS, slide


def make_value(pair=700, cost=11, order=47, space=270):
    @lru_cache(maxsize=65536)
    def line(row):
        ranks = [v.bit_length() - 1 if v else 0 for v in row]
        occupied = [x for x in ranks if x]
        pairs = sum(a == b for a, b in zip(occupied, occupied[1:]))
        powers = [x**4 for x in ranks]
        rises = falls = 0
        for left, right in zip(powers, powers[1:]):
            if left > right:
                falls += left - right
            else:
                rises += right - left
        return (space * ranks.count(0) + pair * pairs - order * min(rises, falls)
                - cost * sum(x**3.5 for x in occupied))

    def value(board):
        a, b, c, d = board
        w, x, y, z = zip(*board)
        return (line(a) + line(b) + line(c) + line(d)
                + line(w) + line(x) + line(y) + line(z))

    return value


def spawns(board):
    for i, row in enumerate(board):
        for j, cell in enumerate(row):
            if not cell:
                for tile, weight in ((2, 9), (4, 1)):
                    new = row[:j] + (tile,) + row[j+1:]
                    yield board[:i] + (new,) + board[i+1:], weight


DEAD = -1e9


def search(board, value, mode='mean'):
    def reply(state):
        best = DEAD
        for direction in DIRECTIONS:
            child, _ = slide(state, direction)
            if child != state:
                best = max(best, value(child))
        return best

    def rate(after):
        if mode == 'static':
            return value(after)
        if mode == 'worst':
            return min(reply(b) for b, _ in spawns(after))
        total = weight = 0
        for state, w in spawns(after):
            total += w * reply(state)
            weight += w
        return total / weight

    options = []
    for d in DIRECTIONS:
        after, _ = slide(board, d)
        if after != board:
            options.append((d, rate(after)))
    return max(options, key=lambda item: item[1])[0]


standard = make_value()


def static(board):
    return search(board, standard, 'static')


def expect(board):
    return search(board, standard)


def worst(board):
    return search(board, standard, 'worst')
