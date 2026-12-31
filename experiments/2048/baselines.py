"""Two controls. Each episode gets a fresh policy independent of the game RNG."""
from random import Random

from environment import Board, DIRECTIONS, legal_moves, slide


def random_legal():
    rng = Random(1729)
    return lambda board: rng.choice(legal_moves(board))


def greedy(board: Board) -> str:
    """Take the largest immediate reward, breaking ties in DIRECTIONS order."""
    choices = []
    for direction in DIRECTIONS:
        after, gain = slide(board, direction)
        if after != board:
            choices.append((direction, gain))
    return max(choices, key=lambda item: item[1])[0]
