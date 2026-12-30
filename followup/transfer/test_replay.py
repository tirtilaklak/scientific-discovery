"""Offline policy checks using invented labels and the released aggregate counts."""
from collections import Counter
from itertools import product, permutations
from pathlib import Path
import csv
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import HERE, METHODS, grade, panel, replay, select


class Tests(unittest.TestCase):
    def test_bad_input(self):
        with self.assertRaises(ValueError):
            panel(b'wrong input')

    def test_interval_calls_against_enumeration(self):
        intervals = [(x,y) for x in range(3) for y in range(x,3)]
        for (x,y),(z,w) in product(intervals,repeat=2):
            goals = {int(a>b) - int(a<b)
                     for a in range(x,y+1) for b in range(z,w+1)}
            for a,b in product(range(3),repeat=2):
                ref = int(a>b)-int(a<b)
                out = grade([x,z],[y,w],[a,b])
                self.assertEqual(out[3], len(goals)>1)
                self.assertEqual(out[4], goals=={0})
                self.assertEqual(out[0], goals=={ref} and ref!=0)
                self.assertEqual(out[1], len(goals)==1 and 0 not in goals and ref not in goals)
                self.assertEqual(out[2], out[1] and ref==0)
                self.assertEqual(out[5], goals=={0} and ref==0)

    def test_priority_changes_with_overlap(self):
        # Two outer intervals touch only the middle one.
        self.assertEqual(select('priority', [[0],[2],[1]], [], [0,1,2], [1,2,3]),2)
        self.assertEqual(select('splits', [[0],[2],[1]], [], [0,1,2], [1,2,3]),0)
        self.assertEqual(select('priority', [[0],[2],[1]], [], [0,2,4], [1,3,5]),0)

    def test_censoring_and_cost(self):
        for policy in METHODS:
            for order in permutations(range(4)):
                for bits in product([0,1],repeat=4):
                    reads = []
                    def reveal(k):
                        reads.append(k)
                        return bits[k]
                    outputs, picks = replay([0,0,1,1],[0,1,0,0],[1,1,0,1],
                                            reveal,policy,order,[1,2,4],2)
                    self.assertEqual(picks,reads)
                    self.assertEqual(sorted(reads),[0,1,2,3])
                    if policy=='uniform':
                        self.assertEqual(reads,list(order))
                    else:
                        self.assertEqual(set(reads[:2]),{0,3})
                    ref = [sum(bits[:2]),sum(bits[2:])]
                    self.assertEqual(outputs[4],(ref,ref))
                    for step,(lo,hi) in outputs.items():
                        self.assertEqual(sum(hi)-sum(lo),2-len(set(reads[:step])&{0,3}))

    def test_held_labels_never_select_the_first_item(self):
        choices = set()
        for answers in product((0,1),repeat=3):
            _, picks = replay([0,1,2],[0]*3,[1]*3,answers.__getitem__,
                              'priority',[2,1,0],[1],3)
            choices.add(tuple(picks))
        self.assertEqual(choices,{(2,)})

    def test_aggregate(self):
        with (HERE/'summeval.csv').open(newline='',encoding='utf-8') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),240)
        self.assertEqual(len({(r['threshold'],r['pair'],r['policy'],r['budget']) for r in rows}),240)
        self.assertEqual({r['threshold'] for r in rows},{'4','5'})
        for r in rows:
            n = int(r['repetitions'])
            self.assertEqual(sum(int(r[k]) for k in ('correct','wrong','open','tie')),120*n)
            if r['policy']=='full':
                self.assertEqual([r['wrong'], r['open']],['0','0'])
                self.assertEqual(r['tie'], r['correct_tie'])
            if r['policy']=='all_splits':
                self.assertEqual(r['open'],'0')
        primary = Counter()
        for row in rows:
            if row['budget']=='100' and row['threshold']=='5':
                primary[row['policy']] += int(row['correct'])
        self.assertEqual(primary,{'priority':2438,'splits':3691,'uniform':916})


if __name__ == '__main__':
    unittest.main()
