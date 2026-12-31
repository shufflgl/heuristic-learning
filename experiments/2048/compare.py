"""Pair complete trials by seed, including the common probe if one is a subset."""
import json
from pathlib import Path
from statistics import mean, median
import argparse


def scores(path):
    rows = json.loads(path.read_text())['episodes']
    result = {r['seed']: r['score'] for r in rows}
    if len(result) != len(rows):
        raise ValueError('duplicate seeds')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('trials', type=Path, nargs='+')
    args = parser.parse_args()
    base = scores(args.reference)
    for path in args.trials:
        other = scores(path)
        keys = base.keys() & other.keys()
        if not keys or len(keys) < min(len(base), len(other)):
            parser.error('one seed set must contain the other')
        diffs = {s: other[s] - base[s] for s in sorted(keys)}
        d = list(diffs.values())
        print(path.stem, 'n', len(d), 'means', mean(base[s] for s in keys),
              mean(other[s] for s in keys), 'mean delta', mean(d), 'median delta',
              median(d), 'W/T/L', sum(x > 0 for x in d), d.count(0), sum(x < 0 for x in d),
              'worst/best (seed,delta)', min(diffs.items(), key=lambda p: p[1]),
              max(diffs.items(), key=lambda p: p[1]))
        if len(d) <= 8:
            print('scores', [other[s] for s in sorted(keys)])


if __name__ == '__main__':
    main()
