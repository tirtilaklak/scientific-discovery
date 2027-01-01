"""Secondary check. Do identical single-turn STEM answer pairs cross file boundaries?"""
import argparse
from collections import Counter, defaultdict
import gzip
import json
import sys
from pathlib import Path
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack import archive, digest, HERE, require, ROWS, SOURCE, REV

V_SHA = 'cd0d8b6efd7869a44c1b5ff91701232062555829b3c838abfd770d7dab6c7861'
V_URL = SOURCE + REV + '/preference/validation.jsonl.gz'


def validation(path, fetch):
    if fetch and not path.exists():
        with urllib.request.urlopen(V_URL, timeout=100) as stream:
            raw = stream.read(6_000_000)
        require(digest(raw) == V_SHA, 'unexpected validation bytes')
        with path.open('xb') as f:
            f.write(raw)
    require(digest(path.read_bytes()) == V_SHA, 'unexpected validation archive')
    with gzip.open(path) as f:
        for i, row in enumerate(f, 1):
            yield i, json.loads(row)


def records(rows):
    found = defaultdict(list)
    for i, row in rows:
        if row['domain'] != 'stem' or len(row['context']) != 1:
            continue
        key = row['context'][0]['content'], row['response1'], row['response2']
        scores = tuple(x['score'] for x in row['individual_preference'])
        found[key].append((i, scores))
    return found


def same(first, second, k):
    return {v for _, v in first[k]} == {v for _, v in second[k]}


def totals(first, second, chosen):
    common = set(first) & set(second)
    require(len(chosen) == len(set(chosen)) and all(k in first for k in chosen),
            'missing or repeated chosen keys')
    overlap = common.intersection(chosen)
    return dict(
        training_single_turn_rows=sum(map(len,first.values())),
        training_distinct_triples=len(first),
        validation_single_turn_rows=sum(map(len,second.values())),
        validation_distinct_triples=len(second),
        shared_distinct_triples=len(common),
        shared_validation_rows=sum(len(second[k]) for k in common),
        shared_identical_ordered_score_sets=sum(same(first, second, k) for k in common),
        chosen_training_rows=sum(len(first[k]) for k in chosen),
        chosen_distinct_triples=len(chosen),
        chosen_repeated_in_training=sum(len(first[k]) > 1 for k in chosen),
        chosen_conflicting_score_patterns=sum(len({v for _, v in first[k]})>1 for k in chosen),
        chosen_shared_distinct_triples=len(overlap),
        chosen_shared_identical_ordered_score_sets=sum(same(first, second, k) for k in overlap),
        chosen_training_multiplicity=dict(sorted(Counter(str(len(first[k])) for k in chosen).items())),
    )


def run(train, valid, fetch):
    first, second = records(archive(train, fetch)), records(validation(valid, fetch))
    chosen = [k for k, ls in first.items() if any(i in ROWS for i, _ in ls)]
    require(len(chosen) == len(ROWS), 'wrong chosen set')
    return totals(first, second, chosen)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('train', type=Path)
    p.add_argument('validation', type=Path)
    p.add_argument('--fetch', action='store_true')
    a = p.parse_args()
    out = run(a.train, a.validation, a.fetch)
    require(json.dumps(out,sort_keys=True) ==
            json.dumps(json.loads((HERE/'overlap.json').read_bytes()),sort_keys=True),
            'expected overlap changed')
    print('Matched archive overlap table.')
