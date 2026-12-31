"""Use weighted allocation in congested root states only."""
from budget import choose


def congested(board):
    gaps = sum(row.count(0) for row in board)
    return choose(board, share=9 if gaps <= 2 else 5)
