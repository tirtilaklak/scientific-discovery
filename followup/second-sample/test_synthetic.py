"""All tests use invented records in temporary directories."""
import importlib.util, json, tempfile, unittest
from pathlib import Path

def load(name):
    spec = importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+'.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
d,r = load('draw'),load('review')
class Synthetic(unittest.TestCase):
    def test_draw(self):
        a = {str(i) for i in range(89)}
        b = {str(i) for i in range(100,190)}
        cells = {k:(int(k)%2,int(k)%3) for k in a|b}
        args = (b'test',a,b,cells,dict.fromkeys(a|b,0))
        pairs = d.match(*args)
        self.assertEqual(pairs,d.match(*args))
        self.assertEqual(len({k for x,y,t in pairs for k in [x,y]}),26)
        self.assertTrue(all(t=='exact' for x,y,t in pairs))
        with self.assertRaises(ValueError):
            d.match(b'test',a,a,cells,{})
    def test_cue(self):
        with self.assertRaises(ValueError):
            d.render({k:'verdict' for _,k in d.FIELDS})
    def test_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ids = [str(i) for i in range(26)]
            key = dict(readers={},grades=dict.fromkeys(ids,'PASS'),interval=[1,15],
                       pairs=[[ids[i],ids[i+13],'test'] for i in range(13)],
                       shift={k:(-1 if int(k)<13 else 1) for k in ids},remaining_shift=[-1]*76)
            hashes = {}
            def packet(name,data):
                d.write(root/'packet'/name,data)
                hashes[name] = d.sha(data)
            for p,seq in [('A',ids),('B',ids[::-1])]:
                codes = {p+str(i):k for i,k in enumerate(seq)}
                key['readers'][p] = codes
                packet(p+'/reader/grades.csv',d.blank(d.SCORES,codes))
                packet(p+'/after/guesses.csv',d.blank(d.AFTER,codes))
                ret = root/'returns'/p
                ret.mkdir(parents=True)
                (ret/'baseline.txt').write_text('Prior exposure = NONE\nAids = NONE\nInterpretation = test\n')
                rows = [c+','+('FAIL' if k=='0' or (p=='B' and k=='1') else 'UNSURE' if k=='2' else 'PASS')+',text,here,why,NONE,test,1' for c,k in codes.items()]
                (ret/'grades.csv').write_text('\n'.join([d.SCORES]+rows))
                rows = [c+',NO,UNKNOWN,UNKNOWN,UNKNOWN,UNKNOWN,LOW,NONE' for c in codes]
                (ret/'guesses.csv').write_text('\n'.join([d.AFTER]+rows))
            packet('key.json',d.dump(key))
            meta = d.dump(dict(files=hashes))
            d.write(root/'draw.json',meta)
            def run(action,*proof):
                return r.run(action,root,d.sha(meta),proof)
            def receipt(stage):
                return d.sha((root/(stage+'-receipt.json')).read_bytes())
            with self.assertRaises(ValueError):
                run('report')
            run('grades')
            with self.assertRaises(FileExistsError):
                run('grades')
            g = receipt('grades')
            run('guesses',g)
            q = receipt('guesses')
            report = run('report',g,q)
            self.assertEqual(report['joint_reversals'],[0,14])
            self.assertEqual(report['open_challenges'],[-2,15])
            self.assertEqual(report['also_open_unexamined'],[-78,15])
            self.assertEqual(report['TARGET']['split'],1)
            self.assertEqual(report['TARGET']['any_unsure'],1)
            path = root/'returns/B/guesses.csv'
            path.write_text(path.read_text().replace(',NO,',',MAYBE,'))
            with self.assertRaises(ValueError):
                run('report',g,q)
            answers = {p:{c:('MAYBE','UNKNOWN','UNKNOWN') for c in codes} for p,codes in key['readers'].items()}
            self.assertTrue(r.analyze(key,{p:dict.fromkeys(v,'PASS') for p,v in key['readers'].items()},answers)['withheld'])
if __name__=='__main__':
    unittest.main()
