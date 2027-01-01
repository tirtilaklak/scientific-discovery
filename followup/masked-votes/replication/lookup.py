"""Check the published split independently with SQL, then benchmark a label lookup."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack import HERE, SHA, digest, require
from overlap import V_SHA


def insert(db, name, path):
    require(name in ('train','valid'), 'unknown table')
    db.execute(f'CREATE TABLE {name}(i INTEGER PRIMARY KEY, q TEXT, a TEXT, b TEXT, '
               'rating INTEGER, three INTEGER, raw TEXT)')
    # Separate parser and SQL equality join, independent of overlap.py's dictionary count.
    with gzip.open(path) as f:
        for line, raw in enumerate(f, 1):
            item = json.loads(raw)
            if item['domain'] != 'stem' or len(item['context']) != 1:
                continue
            turn, = item['context']
            require(turn['role'] == 'user', 'unexpected role')
            y = item['overall_preference']
            require(type(y) is int and abs(y) <= 3, 'expected integer rating')
            db.execute(f'INSERT INTO {name} VALUES (?,?,?,?,?,?,?)',
                       (line,turn['content'],item['response1'],item['response2'],y,
                        int(len(item['individual_preference']) == 3),digest(raw)))
    db.execute(f'CREATE INDEX {name}_key ON {name}(q,a,b)')


def check_sql(db):
    def n(s):
        return db.execute(s).fetchone()[0]

    return dict(train=n('SELECT count(*) FROM train'), valid=n('SELECT count(*) FROM valid'),
                unique_train=n('SELECT count(*) FROM (SELECT DISTINCT q,a,b FROM train)'),
                unique_valid=n('SELECT count(*) FROM (SELECT DISTINCT q,a,b FROM valid)'),
                valid_matched=n('SELECT count(DISTINCT v.i) FROM valid v JOIN train t USING(q,a,b)'),
                unique_matched=n('SELECT count(*) FROM (SELECT q,a,b FROM valid '
                                 'INTERSECT SELECT q,a,b FROM train)'),
                identical_bytes=n('SELECT count(*) FROM valid WHERE raw IN (SELECT raw FROM train)'),
                valid_three_votes=n('SELECT sum(three) FROM valid'),
                valid_three_votes_matched=n('SELECT count(DISTINCT v.i) FROM valid v JOIN train t '
                                            'USING(q,a,b) WHERE v.three AND t.three'))


def score(train, pairs):
    require(len(train)>0, 'empty training set')
    out = {}
    for level, transform in [('seven',int),('direction',lambda y:(y>0)-(y<0))]:
        freq = Counter(transform(y) for y in train)
        mode = min(freq, key=lambda v:(-freq[v],v))
        counts = {s:dict(total=0,lookup_with_fallback=0,mode_only=0)
                  for s in ('all','matched','unmatched')}
        for actual, copied in pairs:
            guess = transform(copied) if copied is not None else mode
            for group in ('all','unmatched' if copied is None else 'matched'):
                counts[group]['total'] += 1
                counts[group]['lookup_with_fallback'] += guess == transform(actual)
                counts[group]['mode_only'] += mode == transform(actual)
        out[level] = dict(training_mode=mode,training_mode_count=freq[mode],counts=counts)
    return out


def run(train, valid):
    require(digest(train.read_bytes())==SHA and digest(valid.read_bytes())==V_SHA, 'source drift')
    db = sqlite3.connect(':memory:')
    try:
        db.execute('PRAGMA temp_store = MEMORY')
        insert(db,'train',train)
        insert(db,'valid',valid)
        out = dict(sql=check_sql(db))
        rows = [y for y, in db.execute('SELECT rating FROM train')]
        for key, condition in [('each_row',''),('first_per_triple',
                'WHERE v.i IN (SELECT min(i) FROM valid GROUP BY q,a,b)')]:
            pairs = list(db.execute('SELECT v.rating,(SELECT t.rating FROM train t '
                        'WHERE v.q=t.q AND v.a=t.a AND v.b=t.b ORDER BY t.i LIMIT 1) '
                        'FROM valid v '+condition+' ORDER BY v.i'))
            out[key] = score(rows,pairs)
        return out
    finally:
        db.close()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('train', type=Path)
    cli.add_argument('validation', type=Path)
    opts = cli.parse_args()
    got = run(opts.train, opts.validation)
    require(json.dumps(got,sort_keys=True)==json.dumps(json.loads(
            (HERE/'lookup.json').read_bytes()),sort_keys=True), 'lookup mismatch')
    print('Matched SQL counts and both lookup baselines.')
