"""Headless 2048. Boards contain tile values, with zero for an empty cell."""

from functools import lru_cache
from random import Random

Row = tuple[int, int, int, int]
Board = tuple[Row, Row, Row, Row]
DIRECTIONS = ("left", "right", "up", "down")


@lru_cache(maxsize=32768)
def _collapse(row: Row) -> tuple[Row, int]:
    """Remove gaps and consume each source tile exactly once, from the left."""
    tiles = [value for value in row if value]
    result = []
    gain = 0
    i = 0
    while i < len(tiles):
        value = tiles[i]
        i += 1
        if i < len(tiles) and tiles[i] == value:
            value *= 2
            gain += value
            i += 1
        result.append(value)
    return tuple(result + [0] * (4 - len(result))), gain


def slide(board: Board, direction: str) -> tuple[Board, int]:
    """Return the pre-spawn board and score increment without mutating state."""
    if direction not in DIRECTIONS:
        raise ValueError(f"Unknown direction: {direction!r}")
    vertical = direction in ("up", "down")
    reverse = direction in ("right", "down")
    rows = zip(*board) if vertical else board
    moved = []
    gain = 0
    for row in rows:
        merged, points = _collapse(row[::-1] if reverse else row)
        moved.append(merged[::-1] if reverse else merged)
        gain += points
    return (tuple(zip(*moved)) if vertical else tuple(moved)), gain


def legal_moves(board: Board) -> tuple[str, ...]:
    """Return all directions that change board, in DIRECTIONS order."""
    return tuple(d for d in DIRECTIONS if slide(board, d)[0] != board)


class Game:
    """An episode with a private, independently seeded spawn stream."""

    def __init__(self, seed: int):
        self._rng = Random(seed)
        self.board: Board = ((0, 0, 0, 0),) * 4
        self.score = 0
        self._spawn()
        self._spawn()

    def _spawn(self) -> None:
        empty = [(r, c) for r, row in enumerate(self.board)
                 for c, value in enumerate(row) if not value]
        r, c = self._rng.choice(empty)
        value = 2 if self._rng.random() < 0.9 else 4
        row = self.board[r]
        updated = row[:c] + (value,) + row[c + 1:]
        self.board = self.board[:r] + (updated,) + self.board[r + 1:]

    def step(self, direction: str) -> bool:
        """Advance one turn. An unchanged slide consumes no randomness."""
        moved, gain = slide(self.board, direction)
        if moved == self.board:
            return False
        self.board = moved
        self.score += gain
        self._spawn()
        return True

    @property
    def done(self) -> bool:
        return not any(slide(self.board, d)[0] != self.board for d in DIRECTIONS)
