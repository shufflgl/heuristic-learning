import unittest
from unittest.mock import patch

import baselines
from environment import Game, legal_moves
from evaluate import LIMIT_NS, episode, latency, seeds_from, summarize
from replay import replay


class EvaluationTests(unittest.TestCase):
    def test_seed_ranges(self):
        self.assertEqual(seeds_from('0-2,8'), [0, 1, 2, 8])
        for invalid in ['-1', '3-2', '0-3,1', '']:
            with self.assertRaises(ValueError):
                seeds_from(invalid)

    def test_deterministic_and_legal(self):
        for policy in (baselines.greedy, baselines.random_legal()):
            row, times = episode(0, policy)
            self.assertEqual(row['invalid'], 0)
            self.assertGreater(row['score'], 0)
            self.assertEqual(row['moves'], len(times))
            replay(row)
        self.assertEqual(episode(0, baselines.random_legal())[0]['actions'], row['actions'])

    def test_overruns_and_invalid_stay_in_sample(self):
        ticks = iter(range(0, 10**15, LIMIT_NS + 1))
        with patch('evaluate.process_time_ns', side_effect=lambda: next(ticks)):
            row, times = episode(1, lambda board: 'bad')
        self.assertEqual(row['actions'][0], legal_moves(Game(1).board)[0][0].upper())
        replay(row)
        summary = summarize([row], times)
        self.assertGreater(summary['moves'], 0)
        self.assertEqual(summary['timeouts'], row['moves'])
        self.assertEqual(summary['invalid'], row['moves'])
        self.assertEqual(summary['mean'], row['score'])

    def test_nearest_rank(self):
        self.assertEqual(latency(list(range(1, 21)))['p95_ms'], 19 / 1e6)
