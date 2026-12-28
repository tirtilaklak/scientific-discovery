"""Exact pass-rate margins for two systems with paired grades. See EVALUATOR.md."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import json
from math import lcm

REQUIRED = ('case_id', 'model', 'effort', 'checkpoint', 'manual', 'judge')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def combine(pairs):
    support = {0}
    for x, y in pairs:
        support = {a+b for a in support for b in (x, y)}
    return sorted(support)


def evaluate(rows, left, right, effort):
    """Return integer supports in 1/lcm(n_left, n_right) units of pass rate."""
    require(left != right, "Choose two distinct models")
    seen, decisions, sizes = set(), [], Counter()
    for row in rows:
        require(None not in row and all(isinstance(row.get(f), str) and row[f].strip()
                for f in REQUIRED), "Missing or extra CSV field")
        cid = row['case_id']
        require(cid not in seen, "Duplicate case "+cid)
        seen.add(cid)
        require(all(row[f] in ('0', '1') for f in ('manual', 'judge')), "Nonbinary grade "+cid)
        if row['effort'] == effort and row['model'] in (left, right):
            sizes[row['model']] += 1
            decisions.append(row)
    require(sizes[left] and sizes[right], "Both requested models must have records at this effort")
    scale = lcm(sizes[left], sizes[right])
    checkpoint, individual = defaultdict(lambda: [0, 0]), {}
    for row in decisions:
        step = (1 if row['model'] == right else -1) * (scale // sizes[row['model']])
        pair = tuple(step*int(row[g]) for g in ('manual', 'judge'))
        individual[row['case_id']] = pair
        for pos, value in enumerate(pair):
            checkpoint[row['checkpoint']][pos] += value
    whole = sorted(set(map(sum, zip(*individual.values()))))
    grouped = combine(checkpoint.values())
    # Starting from the minimum, a disputed vote in a model has the same
    # upward step as every other disputed vote in that model.
    base = sum(min(pair) for pair in individual.values())
    sizes_by_case = {k:abs(m-j) for k, (m,j) in individual.items() if m!=j}
    steps = list(sizes_by_case.values())
    support = [base+x for x in combine((0, s) for s in steps)]
    require(set(whole) <= set(grouped) <= set(support), "Inconsistent group supports")
    pivotal = []
    if min(support) <= 0 <= max(support):
        for size in sorted(set(steps)):
            rest = steps.copy()
            rest.remove(size)
            # Flipping one verdict changes the sign (ties included) iff the
            # other decisions allow an interval [x,x+size] containing zero.
            if any(-size <= base+x <= 0 for x in combine((0,s) for s in rest)):
                pivotal += [k for k,v in sizes_by_case.items() if v == size]
    return dict(left=left, right=right, effort=effort, n=dict(sorted(sizes.items())),
                unit_percentage_points=str(Fraction(100, scale)),
                whole=whole, checkpoint=grouped, response=support,
                pivotal_by_response=sorted(pivotal))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv')
    for arg in ('left','right','effort'):
        parser.add_argument('--'+arg, required=True)
    args = parser.parse_args()
    with open(args.csv, newline='', encoding='utf-8') as source:
        rows = csv.DictReader(source, strict=True)
        cols = rows.fieldnames or []
        require(len(cols)==len(set(cols)) and set(REQUIRED) <= set(cols), 'Missing or duplicate header')
        print(json.dumps(evaluate(rows, args.left, args.right, args.effort), indent=2))


if __name__ == '__main__':
    main()
