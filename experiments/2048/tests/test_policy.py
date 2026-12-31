import itertools
import unittest
from unittest.mock import patch

import policy
from environment import DIRECTIONS, Game, legal_moves, slide


def boards():
    game = Game(0)
    for i in range(40):
        yield game.board
        if game.done:
            break
        legal = legal_moves(game.board)
        game.step(legal[i % len(legal)])
    yield ((4, 2, 4, 2), (2, 2, 32, 64), (4, 8, 64, 128), (2, 64, 128, 256))
    yield ((8192, 2048, 256, 4), (1024, 512, 128, 2), (256, 128, 16, 8), (4, 8, 2, 2))


class PolicyTests(unittest.TestCase):
    def test_table_matches_frozen_rules(self):
        for row in itertools.product((0, 2, 4, 8, 16, 65536), repeat=4):
            expected = tuple(slide((row,) * 4, d)[0][0] for d in ('left', 'right'))
            self.assertEqual(policy._shifts(row), expected)

    def test_legal_slides_and_axes(self):
        for b in boards():
            actual = list(policy._slides(b))
            self.assertEqual(len(actual), 4)
            for d, child in zip(DIRECTIONS, actual):
                expected, _ = slide(b, d)
                if expected == b:
                    self.assertIsNone(child)
                elif d in ('up', 'down'):
                    self.assertEqual(child, tuple(zip(*expected)))
                else:
                    self.assertEqual(child, expected)

    def test_legal_deterministic_and_bounded(self):
        for b in boards():
            with patch('policy._slides', wraps=policy._slides) as nodes:
                move = policy.choose(b)
                self.assertLessEqual(4 * nodes.call_count, 4096)
            self.assertIn(move, legal_moves(b))
            self.assertEqual(policy.choose(b), move)

    def test_terminal(self):
        with self.assertRaises(ValueError):
            policy.choose(((2, 4, 2, 4), (4, 2, 4, 2)) * 2)

    def test_matches_research_rule_at_regressions_and_timeouts(self):
        import json
        from pathlib import Path
        import budget
        path = Path(__file__).resolve().parents[1] / 'trials' / '32_weighted.json'
        for row in json.loads(path.read_text())['episodes']:
            points = {incident['move'] for incident in row['incidents']}
            if row['seed'] in (0, 2, 20, 34, 41, 62):
                points.add(row['moves'] - 1)
            if not points:
                continue
            game = Game(row['seed'])
            for i, a in enumerate(row['actions']):
                if i in points:
                    self.assertEqual(policy.choose(game.board), budget.choose(game.board))
                game.step(DIRECTIONS['LRUD'.index(a)])
