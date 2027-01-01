"""Check released cross-tabs and independently selected synthetic decisions."""
import csv
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from panels import category, decode, FIELDS, panel


class Check(unittest.TestCase):
    def test_margins(self):
        with (HERE / "sci.csv").open(newline="") as f:
            records = list(csv.DictReader(f))
        self.assertEqual(len(records), 24)
        for r in records:
            self.assertEqual(int(r["non_distinct_ids"]), 0)
            self.assertEqual(int(r["pairs"]), sum(int(r[k]) for k in ["agree","one_tie","two_ties","split"]))
            self.assertEqual(int(r["agree"]), sum(int(r[k]) for k in ["same","opposite","other"]))
        main = [(int(r["agree"]), int(r["opposite"])) for r in records
                if r["screen"] == "general" and r["dimension"] == "overall_pref" and r["subset"] == "all"]
        self.assertEqual(main, [(221,10),(340,23)])

    def test_reversing(self):
        self.assertEqual(category([0,0]), "two_ties")
        self.assertEqual(category([1,0]), "one_tie")
        self.assertEqual(category([-1,1]), "split")
        with self.assertRaises(ValueError):
            decode("unrecorded")
        case = {k:[{"x":s+"-is-slightly-better"}]*2 for k,s in zip(FIELDS,["A","B"])}
        for reverse in (False, True):
            self.assertEqual(panel([case],"x",reverse)[:5], [1,1,0,1,0])


if __name__ == "__main__":
    unittest.main()
