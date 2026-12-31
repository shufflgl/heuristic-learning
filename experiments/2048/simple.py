"""One-slide experiments on space and a fixed serpentine path."""
from environment import DIRECTIONS, slide


def space_value(board, gain):
    return sum(row.count(0) for row in board), gain


def snake_value(board, gain):
    path = (board[0] + board[1][::-1] + board[2] + board[3][::-1])
    return sum(value * 0.72 ** i for i, value in enumerate(path)), gain


def best(board, value):
    choices = []
    for direction in DIRECTIONS:
        after, gain = slide(board, direction)
        if after != board:
            choices.append((direction, value(after, gain)))
    return max(choices, key=lambda item: item[1])[0]


def space(board):
    return best(board, space_value)


def snake(board):
    return best(board, snake_value)
