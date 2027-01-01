"""Post hoc comparison of exact source lines across the STEM split."""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack import digest, require, SHA, HERE
from overlap import V_SHA


def counts(path, sha):
    require(digest(path.read_bytes()) == sha,'archive mismatch')
    out = Counter()
    with gzip.open(path) as f:
        for line in f:
            row = json.loads(line)
            if row['domain'] == 'stem':
                out[(len(row['context']) == 1, digest(line))] += 1
    return out


def totals(t,v):
    out = {}
    for label, want in [('all',None),('single',True),('longer',False)]:
        training = [k for k in t if want is None or k[0] == want]
        valid = [k for k in v if want is None or k[0] == want]
        shared = [k for k in valid if k in t]
        out[label] = dict(train=sum(t[k] for k in training),unique_train=len(training),
                          validation=sum(v[k] for k in valid),unique_validation=len(valid),
                          shared_rows=sum(v[k] for k in shared),unique_shared=len(shared))
    return out


def run(train, valid):
    return totals(counts(train,SHA),counts(valid,V_SHA))


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('train',type=Path)
    cli.add_argument('validation',type=Path)
    a=cli.parse_args()
    result=run(a.train,a.validation)
    require(json.dumps(result,sort_keys=True)==json.dumps(
            json.loads((HERE/'full_split.json').read_bytes()),sort_keys=True),
            'exact line counts changed')
    print('Matched the full STEM file comparison.')
