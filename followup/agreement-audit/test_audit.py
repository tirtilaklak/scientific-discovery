"""Independent enumeration on small populations and checks of the released tables."""
import csv
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import audit


class AuditTest(unittest.TestCase):
    def test_exact_probabilities(self):
        # Enumerate draws directly, without the binomial formula in audit.py.
        for N in range(1, 11):
            for n in range(N+1):
                samples = list(combinations(range(N), n))
                counts = [[sum(i < k for i in sample) for sample in samples]
                          for k in range(N+1)]
                for m in range(1, N+1):
                    accept = {x for x in range(n+1)
                              if 20*sum(t <= x for t in counts[m]) <= len(samples)}
                    for k in range(N+1):
                        expected = Fraction(sum(x in accept for x in counts[k]), len(samples))
                        self.assertEqual(audit.approve(N, m, n, k), expected)
                        if k >= m:
                            self.assertLessEqual(20*expected, 1)

    def test_one_pass(self):
        self.assertEqual(audit.approve(101, 1, 95, 0), 0)
        self.assertEqual(audit.approve(101, 1, 96, 1), Fraction(5, 101))
        self.assertEqual(audit.minimum(186, 1), 177)
        self.assertEqual(audit.minimum(20, 1), 19)  # equality at 5%
        self.assertEqual(audit.approve(5, 6, 0, 0), 1)
        self.assertEqual(audit.approve(10, 1, 10, 1), 0)

    def test_dispute_resolution(self):
        # One reply per model. A split takes the third grade, even when both split.
        for a, b in product(range(8), repeat=2):
            rows = [dict(panel='demo', omitted=2, model=model,
                         **{f'n{i:03b}': int(i == code) for i in range(8)})
                    for model, code in [('a', a), ('b', b)]]
            row, = audit.pairs(rows)
            self.assertEqual(row['left_reference'], a % 2 - b % 2)
            self.assertEqual(row['left_after_splits'],
                             int(a.bit_count() >= 2) - int(b.bit_count() >= 2))
            if row['left_after_splits'] == 0:
                self.assertTrue(all(float(x['still_open']) == 1 for x in audit.outcomes([row])))

    def test_tables(self):
        with (ROOT / 'votes.csv').open(newline='') as src:
            rows = list(csv.DictReader(src))
        self.assertEqual(len(rows), 51)
        self.assertEqual(len(list(audit.pairs(rows))), 84)
        for name, total, descending in [('Maynez', 1956, 1956), ('FRANK-XSum', 700, 625),
                                        ('FRANK-CNN', 875, 632)]:
            r = [v for v in rows if v['panel'] == name and v['omitted'] == '2']
            self.assertEqual(sum(int(v[f'n{i:03b}']) for i in range(8) for v in r), total)
            self.assertEqual(sum(int(v[f'n{i:03b}']) for i in (0, 4, 6, 7) for v in r), descending)
        saved = list(audit.outcomes(audit.pairs(rows)))
        linked, = [r for r in saved if r['method'] == 'splits' and r['panel'] == 'linked']
        self.assertEqual([float(linked[k]) for k in ('correct', 'incorrect', 'still_open')], [8, 8, 2])
        with (ROOT / 'results.csv').open(newline='') as src:
            self.assertEqual(list(csv.DictReader(src)), [{k: str(v) for k, v in r.items()} for r in saved])


if __name__ == '__main__':
    unittest.main()
