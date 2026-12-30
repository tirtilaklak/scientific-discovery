"""Count agreements whose single correction could remove a guaranteed lead."""
from collections import Counter
from fractions import Fraction

from reviews import bounds
from verify import ledger, verify


def risk(data, pairs):
    base = bounds(data, {}, ())
    shared = {k: r for k, r in data.items() if r['manual'] == r['judge']}
    at_risk = {}
    for case, row in shared.items():
        changed = bounds(data, {case: 1 - int(row['judge'])}, ())
        lost = [k for k, v in base.items() if v['decision'] != 'open' and
                v['decision'] != changed[k]['decision']]
        if lost:
            at_risk[case] = lost

    def cell(case):
        return tuple(data[case][k] for k in ('model', 'effort', 'checkpoint'))

    available = Counter(map(cell, shared))
    relevant = Counter(map(cell, at_risk))
    # Randomize the same number of controls in each cell, without replacement.
    matched = sum(Fraction(relevant[cell(k)], available[cell(k)]) for k in pairs)
    random = Fraction(len(pairs) * len(at_risk), len(shared))
    selected = sorted(set(pairs.values()) & at_risk.keys())
    return at_risk, selected, random, matched


if __name__ == '__main__':
    hits, drawn, random, matched = risk(ledger(), verify())
    print('Guaranteed leads vulnerable to one correction:', Counter(k for v in hits.values() for k in v))
    print('Agreements in the packet that could remove a lead:', ', '.join(drawn))
    print('Expected counts in 13 random agreements: all cells %.4f, same allocation %.4f' %
          (random, matched))
