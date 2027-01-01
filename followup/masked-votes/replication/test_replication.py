"""Offline regression tests. No source archive, network calls or API needed."""
import copy
from itertools import product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import arithmetic
import certificate
import decode
import lookup
import overlap
import pack
import repair
import score

HERE = pack.HERE


class Study(unittest.TestCase):
    def test_signed_final_value(self):
        self.assertEqual(arithmetic.extract(28064, "final -7", "final **7**."), (-7, 7))
        self.assertEqual(arithmetic.extract(28064, "−7", "final +7"), (-7, 7))
        for bad in ("7/7", "3.7", "final - 7", "final 1 / 7", "-1 * 7", "1 ÷ 7", "3 × 7", "missing"):
            with self.assertRaises(ValueError):
                arithmetic.extract(28064, bad, "7")

    def test_replay(self):
        score.check()
        arithmetic.check()

    def test_schema(self):
        refs=score.read(HERE/'references.json')
        calls=score.validate(score.read(HERE/'decisions.json'))
        score.panel(refs,calls)
        for i,v in [(0,False),(0,refs[1][0]),(1,-2),(1,0.0),(1,9),(4,2),(5,2)]:
            with self.subTest(i=i,v=v):
                changed=copy.deepcopy(refs)
                changed[0][i]=v
                with self.assertRaises(ValueError):
                    score.panel(changed,calls)
        for v in (False,-2,1.0,None):
            with self.subTest(bad=v):
                changed=copy.deepcopy(calls)
                changed[2][0]=v
                with self.assertRaises(ValueError):
                    score.panel(refs,changed)
        with self.assertRaises(ValueError):
            score.panel(refs[:-1],calls)
        with self.assertRaises(ValueError):
            score.panel(refs,calls+[calls[0]])

    def test_three_votes(self):
        row=[1,1,2,0,0,0]
        self.assertEqual(score.qualify(row,'majority'),0)
        self.assertEqual(score.qualify(row,'plurality'),-1)
        self.assertEqual(score.pair(row,[1]*4)['strict_against_unresolved'],1)
        for votes in [(2,0,1),(2,1,0),(3,0,0)]:
            ref=[1,*votes,-1,0]
            self.assertEqual(score.pair(ref,[1]*4)['opposite'],1)
            self.assertEqual(score.pair(ref,[1]*4)['opposite_all_three'],int(votes[0]==3))
            self.assertEqual(score.pair(ref,[0]*4)['shared_model_tie'],1)
            self.assertEqual(score.pair(ref,[1,1,0,1])['flagged'],1)
            self.assertEqual(score.pair(ref,[1,1,0,1])['opposite'],0)

    def test_blinding(self):
        files=dict(pack.layout())
        frozen=score.read(HERE/'freeze.json')
        self.assertEqual(set(files),set(frozen['packet_sha256']))
        self.assertEqual(len(files),16)
        codes={k for group in files.values() for _,k,_ in group}
        self.assertEqual(len(codes),80)
        roster={}
        for name,g in files.items():
            self.assertEqual(len(g),5)
            for r,k,flip in g:
                roster.setdefault(r,[]).append((name[-1],flip))
        self.assertEqual(set(roster),set(pack.ROWS))
        for groups in roster.values():
            self.assertEqual({side for side,f in groups},{'a','b'})
            self.assertEqual({f for side,f in groups},{True,False})

    def test_bad_replies(self):
        group=[(1,'x',False),(2,'y',True)]
        self.assertEqual(decode.parse(b'{"x":"A","y":"A"}',group),{1:-1,2:1})
        self.assertEqual(decode.parse(b'```json\n{"x":"tie","y":"B"}\n```',group),{1:0,2:-1})
        for raw in (b'{"x":"A","x":"B","y":"A"}',b'{"x":"A"}',
                    b'{"x":"A","y":"B","z":"B"}',b'{"x":"X","y":"B"}',
                    b'{"x":"A","y":"B"} more', b'{"x":"A","q":"B"}'):
            with self.assertRaises(ValueError):
                decode.parse(raw,group)
        with TemporaryDirectory() as path:
            with self.assertRaises(ValueError):
                decode.extract(Path(path))

    def test_independent_count(self):
        votes=score.read(HERE/'references.json')
        calls=score.read(HERE/'decisions.json')['decisions']
        self.assertTrue(all(max(x[1],x[3])==3 for x in votes))
        same=[(r,c) for r,c in zip(votes,calls) if c[0]==c[1]==c[2]==c[3]]
        opposites=[r[0] for r,c in same if (r[1]-r[3])*c[0]>0]
        self.assertEqual(len(same),36)
        self.assertEqual(opposites,[26690,27193,27859,28064,30253,30477])
        self.assertEqual(sum(r[0] in opposites and r[5] for r,c in same),3)


class Splits(unittest.TestCase):
    def test_replay(self):
        repair.run()
        certificate.check()

    def test_exact_bytes(self):
        full=score.read(HERE/'full_split.json')
        sql=score.read(HERE/'lookup.json')['sql']
        self.assertEqual(full['single']['shared_rows'],sql['identical_bytes'])
        for k in full['all']:
            self.assertEqual(full['all'][k],full['single'][k]+full['longer'][k])
        self.assertEqual((full['all']['shared_rows'],full['all']['validation']),(144,245))
        self.assertEqual((full['all']['unique_shared'],full['all']['unique_validation']),(141,239))

    def test_lookup(self):
        got=lookup.score([1,1,-1,-1],[(0,0),(-1,None),(1,None)])
        self.assertEqual(got['seven']['training_mode'],-1)
        self.assertEqual(got['direction']['counts']['all']['lookup_with_fallback'],2)
        self.assertEqual(got['seven']['counts']['all']['mode_only'],1)
        panel=score.read(HERE/'lookup.json')
        for field in ['each_row','first_per_triple']:
            for level in ['seven','direction']:
                c=panel[field][level]['counts']
                self.assertEqual(c['unmatched']['lookup_with_fallback'],c['unmatched']['mode_only'])
                self.assertEqual(c['matched']['total'],c['matched']['lookup_with_fallback'])
                for key in c['all']:
                    self.assertEqual(c['all'][key],c['matched'][key]+c['unmatched'][key])

    def test_repeated_rows(self):
        first={'a':[(1,(1,2,3)),(2,(1,2,3))],'b':[(3,(-1,0,1))]}
        second={'a':[(1,(1,2,3)),(2,(1,2,3))],'c':[(3,(-1,0,1))]}
        out=overlap.totals(first,second,['a','b'])
        self.assertEqual(out['shared_distinct_triples'],1)
        self.assertEqual(out['shared_validation_rows'],2)
        self.assertEqual(out['chosen_conflicting_score_patterns'],0)

    def test_bad_histogram(self):
        h=score.read(HERE/'contexts.json')
        for change in (0,False,5001,2.5):
            mutated=copy.deepcopy(h)
            mutated['single'][0][-1]=change
            with self.assertRaises(ValueError):
                repair.from_hist(mutated)
        with self.assertRaises(ValueError):
            repair.solve([[('validation',9,1)]])

    def test_optimizer_against_all_assignments(self):
        for candidate in [
            [([1],[1]),([1],[-1]),([],[-1])],
            [([1,-1],[]),([],[-1,1]),([1,1],[1])],
            [([1,1],[-1]),([],[-1]),([],[-1])],
            [([1],[1,1]),([-1],[-1]),([1],[])]
        ]:
            targets=repair.Counter(y for t,v in candidate for y in v)
            records=candidate+[([y],[]) for y,n in targets.items() for _ in range(n)]
            gs=[[('train',None,y) for y in t]+[('validation',None,y) for y in v] for t,v in records]
            for unique in (False,True):
                possible=[]
                for bits in product((False,True),repeat=len(records)):
                    held=[item for item,b in zip(records,bits) if b]
                    if unique and any(len(t+v)>1 for t,v in held):
                        continue
                    if repair.Counter(y for t,v in held for y in t+v)==targets:
                        possible.append((sum(len(v) for t,v in held),len(held)))
                best=max(possible)
                result,ids=repair.solve(gs,unique)
                self.assertEqual((result['retained_validation_rows'],len(ids)),best)
                self.assertEqual(certificate.attainable(repair.histogram({'s':gs})['s'],unique),best)


if __name__=='__main__':
    unittest.main(verbosity=2)
