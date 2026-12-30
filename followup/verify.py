"""Rebuild fixed-archive supports, conditional resampling bands and a matched draw."""
import argparse
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from audit import CP, EFFORTS, MODELS, by_id, check, write_csv

SHEETS = ('manual', 'judge')
DRAW = 'ramsey-matched-20261230-v1'


def ledger():
    path = ROOT / 'data/cases.csv'
    check(sha256(path.read_bytes()).hexdigest() ==
          '6b04f1105c63bde818952f6a5d753ed3d9f1a7b97e3447df35ccbacc1c47aa61', 'ledger changed')
    with path.open(encoding='utf-8', newline='') as f:
        return by_id(csv.DictReader(f))


def bands(counts):
    """Distribution of B passes plus A failures, shifted down by 100."""
    weights = [1]
    for count in counts:
        for _ in range(20):
            weights = [a * (20 - count) + b * count
                       for a, b in zip(weights + [0], [0] + weights)]
    total = 20 ** 200
    check(sum(weights) == total, 'resampling mass')
    check(sum(i * w for i, w in enumerate(weights)) == sum(counts) * total, 'resampling mean')
    cumulative, out = 0, []
    for i, weight in enumerate(weights):
        cumulative += weight
        while len(out) < 2 and cumulative * 40 >= (1, 39)[len(out)] * total:
            out.append(i - 100)
    return out


def supports(rows, b, fixed=None):
    """Each fixed case constrains its entire checkpoint under the shared rule."""
    lo = hi = 0
    deltas = {cp: [0, 0] for cp in CP}
    constraint = {}
    for r in rows:
        sign = 1 if r['model'] == b else -1
        cp = r['checkpoint']
        grades = [int(r[s]) for s in SHEETS]
        for j, grade in enumerate(grades):
            deltas[cp][j] += sign * grade
        if fixed and fixed[0] == r['case_id']:
            constraint[cp] = grades.index(fixed[1])
            grades = [fixed[1]]
        lo += min(sign * g for g in grades)
        hi += max(sign * g for g in grades)
    choices = [[v[constraint[cp]]] if cp in constraint else v for cp, v in deltas.items()]
    return list(range(lo, hi + 1)), sorted(set(map(sum, product(*choices))))


def matched(data, targets):
    # Rank agreements once and take the first unused case in the same stratum.
    remaining = sorted((k for k, r in data.items() if r['manual'] == r['judge']),
                       key=lambda k: sha256((DRAW + '/' + k).encode()).digest())
    def cell(k):
        return tuple(data[k][f] for f in ('model', 'effort', 'checkpoint'))
    pairs = {}
    for case in sorted(targets):
        control = next(k for k in remaining if cell(k) == cell(case))
        pairs[case] = control
        remaining.remove(control)
    return pairs


def tables(data):
    published = json.loads((ROOT / 'paper/bounds.json').read_text())
    reference = {(r['effort'], r['A'], r['B']): r for r in published['comparisons']}
    margins, disputes = [], []
    for effort in EFFORTS:
        for a, b in combinations(MODELS, 2):
            rows = [r for r in data.values() if r['model'] in (a, b) and r['effort'] == effort]
            individual, shared = supports(rows, b)
            ref = reference[effort, a, b]
            check(individual == ref['by_response'] and shared == ref['by_checkpoint'], 'support')
            result = dict(effort=effort, A=a, B=b, reply_min=individual[0],
                          reply_max=individual[-1], checkpoint_set=json.dumps(shared))
            for sheet in SHEETS:
                counts = []
                for model in (b, a):
                    for cp in CP:
                        labels = [int(r[sheet]) for r in rows
                                  if r['model'] == model and r['checkpoint'] == cp]
                        check(len(labels) == 20, 'cell size')
                        counts.append(sum(labels) if model == b else 20 - sum(labels))
                result[sheet] = sum(counts) - 100
                check(result[sheet] == ref[sheet], 'sheet margin')
                result[sheet + '_p025'], result[sheet + '_p975'] = bands(counts)
            margins.append(result)
            if 0 not in individual:
                continue
            for r in rows:
                if r['manual'] == r['judge']:
                    continue
                row = {k: r[k] for k in ('case_id', 'effort', 'model', 'checkpoint', 'manual', 'judge')}
                for grade, label in enumerate(('fail', 'pass')):
                    u, v = supports(rows, b, (r['case_id'], grade))
                    row[label + '_reply_min'] = u[0]
                    row[label + '_reply_max'] = u[-1]
                    row[label + '_checkpoint_set'] = json.dumps(v)
                disputes.append(row)
    check(len(margins) == 12 and len(disputes) == 13, 'design')
    index = by_id(disputes)
    check(sorted(index) == sorted(published['review_set']), 'review IDs')
    pairs = matched(data, index)
    for case, control in pairs.items():
        index[case]['matched_agreement'] = control
    r = index['case0088']
    check((r['fail_reply_min'], r['fail_reply_max'], r['pass_reply_min'],
           r['pass_reply_max']) == (1, 6, 0, 5), 'case0088')
    return {'margins.csv': write_csv(margins, margins[0]),
            'coordinator.csv': write_csv(disputes, disputes[0])}, pairs


def verify(write=False):
    files, pairs = tables(ledger())
    for name, payload in files.items():
        path = HERE / name
        if write:
            path.write_bytes(payload)
        check(path.read_bytes() == payload, 'mismatch in ' + name)
    return pairs


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate both derived CSVs')
    verify(parser.parse_args().write)
    print('12 comparisons, 24 conditional bands, 13 disputes and 13 distinct matches verified.')
