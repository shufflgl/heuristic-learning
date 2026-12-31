"""Check trial provenance, totals and complete action trajectories."""
import json
import math
from collections import Counter
from pathlib import Path
import statistics
import sys

from evaluate import digest
from replay import replay


def check(path):
    data = json.loads(path.read_text())
    summary, rows = data['summary'], data['episodes']
    for file, expected in data['sha256'].items():
        if digest(file) != expected:
            raise ValueError(f'{path}: digest mismatch in {file}')
    if len(set(row['seed'] for row in rows)) != len(rows):
        raise ValueError(f'{path}: duplicate seeds')
    for row in rows:
        replay(row)
        if (row['moves'] != len(row['actions'])
                or row['invalid'] != sum(i['invalid'] for i in row['incidents'])
                or row['timeouts'] != sum(i['timeout'] for i in row['incidents'])):
            raise ValueError(f"{path}: inconsistent counts on seed {row['seed']}")
    scores = [row['score'] for row in rows]
    expected = dict(games=len(rows), mean=statistics.mean(scores), median=statistics.median(scores),
                    maximum=max(scores), max_ms=max(row['max_ms'] for row in rows),
                    tiles=Counter(str(row['max_tile']) for row in rows))
    for field in ('moves', 'invalid', 'timeouts'):
        expected[field] = sum(row[field] for row in rows)
    for field, value in expected.items():
        if summary[field] != value:
            raise ValueError(f'{path}: inconsistent {field}')
    if not math.isclose(summary['decision_cpu_s'], sum(r['decision_cpu_s'] for r in rows)):
        raise ValueError(f'{path}: inconsistent decision CPU total')
    return summary


if __name__ == '__main__':
    paths = list(map(Path, sys.argv[1:])) or sorted(Path('trials').glob('*.json'))
    if not paths:
        sys.exit('no trial files')
    totals = Counter()
    for path in paths:
        result = check(path)
        totals.update({k: result[k] for k in ('games', 'moves', 'invalid', 'timeouts',
                                              'decision_cpu_s', 'wall_s')})
    print('Verified', len(paths), 'trials:', dict(totals))
