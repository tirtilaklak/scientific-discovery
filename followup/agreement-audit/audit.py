"""Single-draw audits of one strict lead. Python 3.11+, standard library."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import combinations
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from source import check, counts

LEDGER = '6b04f1105c63bde818952f6a5d753ed3d9f1a7b97e3447df35ccbacc1c47aa61'
BUDGETS = (26, 100, 400)


def mass(N, K, n, x):
    """Number of n-subsets of N containing exactly x of K marked items."""
    return comb(K, x) * comb(N-K, n-x)


def cutoff(N, m, n):
    """Largest adverse count that passes the one-sided 5% test. -1 means none."""
    check(0 <= n <= N and m > 0, 'invalid audit')
    if m > N:
        return n
    total, tail = comb(N, n), 0
    for x in range(min(m, n)+1):
        tail += mass(N, m, n, x)
        if 20 * tail > total:
            return x - 1
    raise ValueError('incomplete probability mass')


def approve(N, m, n, adverse):
    check(0 <= adverse <= N, 'invalid adverse count')
    c = cutoff(N, m, n)
    return Fraction(sum(mass(N, adverse, n, x) for x in range(c+1)), comb(N, n))


def minimum(N, m):
    return next(n for n in range(N+1) if cutoff(N, m, n) >= 0)


def ramsey(path):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == LEDGER, 'Ramsey ledger changed')
    cells = defaultdict(list)
    for row in csv.DictReader(StringIO(raw.decode())):
        cells[row['effort'], row['model']].append(
            row['manual'] if row['manual'] == row['judge'] else '?')
    for effort in ('low', 'medium', 'high', 'xhigh'):
        for left, right in combinations(sorted(m for e, m in cells if e == effort), 2):
            a, b = cells[effort, left], cells[effort, right]
            low = a.count('1') - b.count('1') - b.count('?')
            high = low + a.count('?') + b.count('?')
            row = dict(effort=effort, left=left, right=right, left_min=low, left_max=high)
            if low <= 0 <= high:
                yield dict(row, leader='open', margin='', target='', all_agreed='',
                           target_min='', uniform_min='')
                continue
            win, lose = (a, b) if low > 0 else (b, a)
            m = max(low, -high)
            target = win.count('1') + lose.count('0')
            all_agreed = len(a) + len(b) - (high-low)
            yield dict(row, leader=left if low > 0 else right, margin=m,
                       target=target, all_agreed=all_agreed,
                       target_min=minimum(target, m), uniform_min=minimum(all_agreed, m))


def pairs(rows):
    panels = defaultdict(dict)
    for row in rows:
        v = [int(row[f'n{i:03b}']) for i in range(8)]
        cells = panels[row['panel'], int(row['omitted'])]
        check(min(v) >= 0 and row['model'] not in cells, 'bad vote counts')
        cells[row['model']] = v
    for (panel, ref), cells in panels.items():
        for left, right in combinations(sorted(cells), 2):
            a, b = cells[left], cells[right]
            check(sum(a) == sum(b), 'unequal groups')
            # After resolving every split, use the shared grade on every agreement.
            score = lambda v: v[3] + v[5] + v[6] + v[7]
            third = lambda v: v[1] + v[3] + v[5] + v[7]
            margin = score(a) - score(b)
            actual = third(a) - third(b)
            win, lose = (a, b) if margin > 0 else (b, a)
            split = sum(a[2:6]) + sum(b[2:6])
            harm, help_ = win[6] + lose[1], win[1] + lose[6]
            check((margin if margin > 0 else -margin) - harm + help_ ==
                  (actual if margin > 0 else -actual), 'margin identity')
            target = sum(win[6:]) + sum(lose[:2])
            yield dict(panel=panel, omitted=ref, left=left, right=right, splits=split,
                       left_after_splits=margin, left_reference=actual,
                       adverse=harm if margin else '', favorable=help_ if margin else '',
                       target=target if margin else '', all_agreed=sum(a)+sum(b)-split)


def outcomes(pairs):
    totals = defaultdict(lambda: [0, 0, 0, Fraction(0), Fraction(0)])
    for row in pairs:
        m = abs(row['left_after_splits'])
        good = row['left_after_splits'] * row['left_reference'] > 0
        for method, budgets in [('splits', (0,)), ('target', BUDGETS), ('all_agreed', BUDGETS)]:
            for budget in budgets:
                t = totals[row['panel'], method, budget]
                t[0] += 1
                t[1] += row['splits']
                if not m:
                    continue
                if method == 'splits':
                    p = Fraction(1)
                else:
                    N = row[method]
                    n = min(budget, N)
                    t[2] += n
                    p = approve(N, m, n, row['adverse'])
                    if not good:
                        check(20*p <= 1, 'incorrect call probability exceeds 5%')
                t[3 if good else 4] += p
    for (panel, method, budget), (k, splits, extra, yes, no) in totals.items():
        yield dict(panel=panel, method=method, cap=budget, pairs=k, splits=splits, extra=extra,
                   correct=f'{float(yes):.9f}', incorrect=f'{float(no):.9f}',
                   still_open=f'{float(k-yes-no):.9f}')


def save_or_check(name, rows, write):
    rows = list(rows)
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path = HERE / name
    if write:
        path.write_bytes(output.getvalue().encode())
    check(output.getvalue().encode() == path.read_bytes(), 'changed ' + name)
    return rows


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--online', action='store_true', help='rebuild votes from both archives')
    parser.add_argument('--write', action='store_true', help='replace tables, requires --online')
    parser.add_argument('--ledger', type=Path, default=HERE.parents[1] / 'data/cases.csv')
    args = parser.parse_args()
    if args.write and not args.online:
        parser.error('--write needs --online')
    if args.online:
        votes = save_or_check('votes.csv', counts(), args.write)
    else:
        with (HERE/'votes.csv').open(newline='') as src:
            votes = list(csv.DictReader(src))
    save_or_check('ramsey.csv', ramsey(args.ledger), args.write)
    decisions = save_or_check('pairs.csv', pairs(votes), args.write)
    save_or_check('results.csv', outcomes(decisions), args.write)
    print('Verified', len(votes), 'vote tables and', len(decisions), 'comparisons.')


if __name__ == '__main__':
    run()
