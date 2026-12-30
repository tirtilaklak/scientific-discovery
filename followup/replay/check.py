"""Check one aggregate return. No network, expected counts or grading."""
import json
from pathlib import Path
import sys

SOURCES = {
    'browser': ('b6d17e646009d6cb63d5dd7be78807b680693f61', 'tasks expert_pairs missed'),
    'science': ('7c0bf28e75703cd41c6088bebb64eefcdf348bd4', 'questions models splits same reverse tie_change'),
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(items):
    need(len(dict(items)) == len(items), 'Duplicate key')
    return dict(items)


def load(raw):
    need(len(raw) < 4096, 'Only a small count file is accepted')
    d = json.loads(raw, object_pairs_hook=unique)
    need(type(d) is dict and set(d) == {'protocol', 'study', 'source', 'counts'}, 'Check top-level fields')
    need(d['protocol'] == 'Ozdem-Replay-1.0', 'Check protocol')
    name = d['study']
    need(type(name) is str and name in SOURCES, 'Check study name')
    rev, fields = SOURCES[name]
    need(d['source'] == rev, 'Check source revision')
    c = d['counts']
    need(type(c) is dict and set(c) == set(fields.split()), 'Check count labels')
    need(all(type(n) is int and n >= 0 for n in c.values()), 'Fill all counts with nonnegative integers')
    if name == 'browser':
        need(c['tasks'] > 0 and c['missed'] <= c['expert_pairs'] <= c['tasks'], 'Check nested task counts')
    else:
        n = c['models']
        need(n >= 2 and c['questions'] > 0 and c['splits'] <= n * c['questions'], 'Check panel counts')
        need(c['same'] + c['reverse'] + c['tie_change'] == n * (n - 1) // 2, 'Check pair totals')
    return d


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3.11 -B check.py FILE.json')
    try:
        with Path(sys.argv[1]).open('rb') as handle:
            load(handle.read(4096))
    except (ValueError, OSError, RecursionError) as err:
        sys.exit(str(err))
    print('Format and arithmetic pass. Source accuracy and independence require separate review.')
