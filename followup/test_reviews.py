"""Offline sensitivity checks plus an optional round trip using synthetic answers."""
import csv
from fractions import Fraction
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from control_risk import risk
from prepare import check_or_create
from reviews import analyze, bounds, load, run
from verify import ledger, verify

CACHE = Path(sys.argv.pop()) if len(sys.argv) == 2 else None
LOW = 'low gpt-5.6-sol minus gpt-5.5'
HIGH = 'high gpt-5.5 minus gpt-5.4'


class TestReviews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.pairs = ledger(), verify()

    def test_single_corrections(self):
        hits, selected, random, matched = risk(self.data, self.pairs)
        self.assertEqual(list(hits.values()), [[LOW]] * 101)
        self.assertEqual((len(selected), random, matched), (7, Fraction(1313, 1147), Fraction(59, 9)))
        self.assertEqual(bounds(self.data, {}, selected[:1])[LOW]['min'], 0)
        self.assertEqual(bounds(self.data, {}, selected[:2])[LOW]['min'], -1)

    def test_uncertainty_and_challenge(self):
        # Neither abstention nor disagreement decides a disputed grade.
        a = {k: dict(grade='UNSURE', minutes='2', valid_alternative_or_none='NONE')
             for k in set(self.pairs) | set(self.pairs.values())}
        b = {k: dict(r) for k, r in a.items()}
        a['case0088']['grade'] = 'FAIL'
        b['case0088']['grade'] = 'PASS'
        a['case0722']['grade'] = 'PASS'
        audit = analyze(self.data, a, b)
        self.assertEqual(audit['disputes_open'], 13)
        self.assertIn('case0722', audit['challenged_controls'])
        self.assertEqual(audit['decisions_at_risk'], [LOW])
        self.assertEqual(audit['agreements_fixed'][HIGH], dict(min=0, max=6, decision='open'))
        self.assertEqual(audit['controls_reopened'][HIGH], dict(min=-1, max=11, decision='open'))
        self.assertEqual(audit['reader_minutes'], [52, 52])

    @unittest.skipUnless(CACHE, 'supply source cache to test private workflow')
    def test_round_trip(self):
        with TemporaryDirectory() as tmp:
            folders = [Path(tmp) / name for name in ('a', 'b')]
            for d in folders:
                key = check_or_create(CACHE, d, True)
                out = d / 'returned'
                out.mkdir()
                (out / 'baseline.txt').write_text('Synthetic test only')
                for name, section in [('scores.csv', 'reader'), ('guesses.csv', 'after-grading')]:
                    with (d / section / name).open() as f:
                        header = next(csv.reader(f))
                    with (out / name).open('w') as f:
                        writer = csv.writer(f)
                        writer.writerow(header)
                        for code in reversed(sorted(key)):
                            row = ['unknown'] * 4
                            if name == 'scores.csv':
                                grade = ('FAIL', 'PASS')[int(self.data[key[code]]['manual'])]
                                row = [grade, 'NONE', 'note', 'synthetic', 'NONE', '1', 'NONE']
                            writer.writerow([code] + row)
            a, b = [d / 'returned/scores.csv' for d in folders]
            original = a.read_bytes()
            for bad in (b.read_bytes(), original.replace(b',1,', b',NaN,'),
                        original.replace(b',NONE,note', b',invented text,note'),
                        original + original.splitlines()[-1]):
                a.write_bytes(bad)
                with self.assertRaises(ValueError):
                    load(folders[0], 'scores')
            a.write_bytes(original)
            run(folders, 'scores')
            with self.assertRaises(ValueError):
                run(folders, 'scores')
            a.write_bytes(original.replace(b',1,', b',2,'))
            with self.assertRaises(ValueError):
                run(folders, 'guesses')
            a.write_bytes(original)
            run(folders, 'guesses')
            result = run(folders, 'audit', CACHE)
            self.assertEqual(result['disputes_open'], 0)
            self.assertEqual(result['agreements_fixed'][HIGH], dict(min=4, max=4, decision='gpt-5.5'))
            self.assertFalse(result['decisions_at_risk'])


if __name__ == '__main__':
    unittest.main()
