"""Run complete games. Example: python3 evaluate.py baselines:greedy --seeds 0-7."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from importlib import import_module
import json
import math
from pathlib import Path
import platform
import shlex
import statistics
import sys
from time import perf_counter, process_time_ns

import environment
from environment import Game, DIRECTIONS, legal_moves

LIMIT_NS = 25_000_000
CODES = dict(zip(DIRECTIONS, 'LRUD'))


def seeds_from(text):
    """Comma-separated nonnegative numbers and inclusive ranges."""
    seeds = []
    for part in text.split(','):
        lo, sep, hi = part.partition('-')
        start = int(lo)
        stop = int(hi) if sep else start
        if start < 0 or stop < start:
            raise ValueError('expected ascending nonnegative seed ranges')
        seeds.extend(range(start, stop + 1))
    if len(set(seeds)) != len(seeds):
        raise ValueError('duplicate seeds')
    return seeds


def latency(times):
    return dict(p95_ms=sorted(times)[math.ceil(len(times) * .95) - 1] / 1e6,
                max_ms=max(times) / 1e6, decision_cpu_s=sum(times) / 1e9)


def episode(seed, choose):
    game = Game(seed)
    times, actions, incidents = [], [], []
    invalid = slow = 0
    while not game.done:
        board = game.board
        start = process_time_ns()
        action = choose(board)
        elapsed = process_time_ns() - start
        times.append(elapsed)
        late = elapsed > LIMIT_NS
        bad = action not in DIRECTIONS or action not in legal_moves(board)
        if bad or late:
            invalid += bad
            slow += late
            incidents.append(dict(move=len(actions), proposed=repr(action), cpu_ns=elapsed,
                                  invalid=bad, timeout=late))
            action = legal_moves(board)[0]
        if not game.step(action):
            raise RuntimeError('inconsistent move generator')
        actions.append(CODES[action])
    return dict(seed=seed, score=game.score, max_tile=max(map(max, game.board)),
                moves=len(times), actions=''.join(actions), invalid=invalid,
                timeouts=slow, incidents=incidents, **latency(times)), times


def run_job(job):
    spec, factory, seed = job
    module, name = spec.split(':')
    fn = getattr(import_module(module), name)
    return episode(seed, fn() if factory else fn)


def summarize(rows, times):
    scores = [r['score'] for r in rows]
    return dict(games=len(rows), mean=statistics.mean(scores),
                median=statistics.median(scores), maximum=max(scores),
                tiles=dict(sorted(Counter(r['max_tile'] for r in rows).items())),
                moves=len(times), invalid=sum(r['invalid'] for r in rows),
                timeouts=sum(r['timeouts'] for r in rows), **latency(times))


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('policy', help='module:callable')
    parser.add_argument('--factory', action='store_true', help='call once per game to get policy')
    parser.add_argument('--seeds', type=seeds_from, required=True, help='e.g. 0-7,20,25')
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--out', type=Path, help='exclusive-create trial JSON')
    args = parser.parse_args()
    if args.out and args.out.exists():
        parser.error('trial already exists')
    start = perf_counter()
    module = import_module(args.policy.split(':')[0])
    hashes = {Path(p).name: digest(p) for p in (__file__, environment.__file__, module.__file__)}
    jobs = [(args.policy, args.factory, s) for s in args.seeds]
    rows, times = [], []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for row, timing in pool.map(run_job, jobs):
            rows.append(row)
            times.extend(timing)
    summary = summarize(rows, times)
    summary['wall_s'] = perf_counter() - start
    result = dict(command=shlex.join(['python3', 'evaluate.py', *sys.argv[1:]]),
                  python=platform.python_version(), sha256=hashes, limit_ns=LIMIT_NS,
                  summary=summary, episodes=rows)
    if args.out:
        with args.out.open('x') as f:
            json.dump(result, f, indent=2)
            f.write('\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
