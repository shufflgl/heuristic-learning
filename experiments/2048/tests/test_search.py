import itertools
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import allocation
import axes
import baselines
import simple
from environment import DIRECTIONS, Game, slide, legal_moves


def frame(filename, seed, turn):
    path = Path(__file__).resolve().parents[1] / 'trials' / filename
    row = next(e for e in json.loads(path.read_text())['episodes'] if e['seed'] == seed)
    game = Game(seed)
    for letter in row['actions'][:turn]:
        game.step(DIRECTIONS['LRUD'.index(letter)])
    return game.board


class SearchTests(unittest.TestCase):
    def test_line_table(self):
        for row in itertools.product((0, 2, 4, 8, 16, 65536), repeat=4):
            expected = tuple(slide((row,) * 4, d)[0][0] for d in ('left', 'right'))
            self.assertEqual(allocation.shifts(row), expected)

    def test_successors_and_work(self):
        for b in [Game(3).board, frame('02_greedy.json', 8, 127),
                  frame('13_equal.json', 0, 1878), frame('13_equal.json', 7, 5717)]:
            expected = []
            for d in legal_moves(b):
                after, _ = slide(b, d)
                expected.append(tuple(zip(*after)) if d in ('up', 'down') else after)
            self.assertEqual(list(allocation.successors(b)), expected)
            for width in [2, 4]:
                with patch('allocation.successors', wraps=allocation.successors) as calls:
                    self.assertIn(allocation.choose(b, width=width), legal_moves(b))
                    self.assertLessEqual(4 * (1 + calls.call_count), 4096)

    def test_control_failures(self):
        b = frame('01_random.json', 23, 109)
        self.assertEqual(simple.space(b), 'left')
        b = frame('02_greedy.json', 8, 127)
        self.assertEqual(baselines.greedy(b), 'left')
        self.assertEqual(axes.static(b), 'left')
        self.assertEqual(axes.expect(b), 'up')
        self.assertEqual(axes.worst(b), 'up')
        up = slide(b, 'up')[0]
        left = slide(b, 'left')[0]
        self.assertTrue(all(legal_moves(state) for state, _ in axes.spawns(up)))
        self.assertFalse(legal_moves(list(axes.spawns(left))[1][0]))

    def test_chance_weights(self):
        b = frame('02_greedy.json', 58, 143)
        after = slide(b, 'up')[0]
        outcomes = list(axes.spawns(after))
        self.assertEqual(len(outcomes), 4)
        self.assertEqual([w for _, w in outcomes], [9, 1, 9, 1])
        def best(state):
            return max(axes.standard(slide(state, d)[0]) for d in legal_moves(state))
        score = sum(best(s) * w for s, w in outcomes) / 20
        search = allocation.Search(axes.standard, 4)
        self.assertAlmostEqual(search.chance(after, 4), score)
        self.assertEqual(search.chance(after, 3), axes.standard(after))

    def test_static_filter_discards_both_safe_moves(self):
        import selective
        b = frame('21_root.json', 3, 349)
        options = [(d, slide(b, d)[0]) for d in legal_moves(b)]
        kept = dict(selective.keep(options))
        self.assertEqual(set(kept), {'right', 'down'})
        for d, after in options:
            survival = sum(w for child, w in axes.spawns(after) if legal_moves(child))
            self.assertEqual(survival, 1 if d in kept else 10)
        self.assertEqual(allocation.choose(b), 'up')
