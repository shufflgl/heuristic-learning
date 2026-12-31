import unittest
from unittest.mock import Mock

from environment import DIRECTIONS, Game, legal_moves, slide


EMPTY = (0, 0, 0, 0)
DEAD = ((2, 4, 2, 4), (4, 2, 4, 2)) * 2


class SlideTests(unittest.TestCase):
    def test_single_use_and_score(self):
        board = ((2, 2, 2, 2), (2, 0, 2, 4), (4, 2, 2, 4), (8, 8, 8, 0))
        expected = ((4, 4, 0, 0), (4, 4, 0, 0), (4, 4, 4, 0), (16, 8, 0, 0))
        self.assertEqual(slide(board, "left"), (expected, 32))
        other = ((0, 0, 4, 4), (0, 0, 4, 4), (0, 4, 4, 4), (0, 0, 8, 16))
        self.assertEqual(slide(board, "right"), (other, 32))

    def test_vertical_and_large_tiles(self):
        row = (2048, 2, 0, 4)
        board = (row, EMPTY, row, row)
        merged = (4096, 4, 0, 8)
        self.assertEqual(slide(board, "up"), ((merged, row, EMPTY, EMPTY), 4108))
        self.assertEqual(slide(board, "down"), ((EMPTY, EMPTY, row, merged), 4108))

    def test_only_changed_directions_are_legal(self):
        self.assertEqual(legal_moves(((2, 4, 0, 0), EMPTY, EMPTY, EMPTY)), ("right", "down"))
        self.assertEqual(legal_moves(((2, 2, 4, 8),) + DEAD[1:]), DIRECTIONS)
        with self.assertRaises(ValueError):
            slide(DEAD, "diagonal")


class GameTests(unittest.TestCase):
    def test_initial_spawns_and_immutable_observations(self):
        game = Game(0)
        self.assertEqual(game.board, (EMPTY, (0, 0, 2, 0), EMPTY, (2, 0, 0, 0)))
        self.assertEqual(game.score, 0)
        with self.assertRaises(TypeError):
            game.board[0][0] = 4

    def test_spawn_choices_and_threshold(self):
        for draw, expected in [(0.8999, 2), (0.9, 4)]:
            game = Game(0)
            game.board = ((2, 2, 8, 4), (2, 0, 0, 8), DEAD[2], DEAD[3])
            game._rng = Mock()
            game._rng.choice.return_value = (1, 2)
            game._rng.random.return_value = draw
            self.assertTrue(game.step("left"))
            game._rng.choice.assert_called_once_with([(0, 3), (1, 2), (1, 3)])
            game._rng.random.assert_called_once_with()
            self.assertEqual(game.board, ((4, 8, 4, 0), (2, 8, expected, 0), DEAD[2], DEAD[3]))
            self.assertEqual(game.score, 4)

    def test_no_op_preserves_score_board_and_spawn_stream(self):
        game, twin = Game(1), Game(1)
        initial = ((2, 4, 0, 0), EMPTY, EMPTY, EMPTY)
        game.board = twin.board = initial
        self.assertFalse(game.step("left"))
        self.assertEqual((game.board, game.score), (initial, 0))
        for _ in range(20):
            direction = legal_moves(twin.board)[0]
            self.assertTrue(game.step(direction))
            self.assertTrue(twin.step(direction))
            self.assertEqual((game.board, game.score), (twin.board, twin.score))

    def test_terminal_and_full_but_mergeable(self):
        game = Game(0)
        game.board = DEAD
        self.assertTrue(game.done)
        self.assertEqual(legal_moves(game.board), ())
        for direction in DIRECTIONS:
            self.assertFalse(game.step(direction))
        game.board = (DEAD[0],) + DEAD[:3]
        self.assertFalse(game.done)
        self.assertEqual(legal_moves(game.board), ("up", "down"))
        self.assertTrue(game.step("up"))
        self.assertEqual(game.score, 24)
        self.assertEqual(sum(v == 0 for row in game.board for v in row), 3)
