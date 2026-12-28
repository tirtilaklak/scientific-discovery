"""Compare the reusable evaluator to exhaustive choices, including uneven designs."""
import csv
import itertools as it
import json
from math import lcm
from fractions import Fraction
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evaluator import evaluate, require

ledger=list(csv.DictReader((ROOT/'data/cases.csv').open()))
ref=json.loads((ROOT/'paper/bounds.json').read_text())
observed=set()
for p in ref['comparisons']:
    out=evaluate(ledger,p['A'],p['B'],p['effort'])
    require(out['response']==p['by_response'] and out['checkpoint']==p['by_checkpoint'], 'Ramsey')
    observed.update(out['pivotal_by_response'])
require(sorted(observed)==ref['review_set'], 'Ramsey review set')

def sign(x):
    return (x>0)-(x<0)

def brute(rows):
    n=len(rows)
    a=sum(r['model']=='A' for r in rows)
    b=n-a
    scale=lcm(a,b)
    out=evaluate(rows,'A','B','e')
    require(Fraction(out['unit_percentage_points'])==Fraction(100,scale), 'unit')
    def margin(pattern):
        return sum((scale//b if r['model']=='B' else -(scale//a))*int(r[p]) for r,p in zip(rows,pattern))
    d={p:margin(p) for p in it.product(('manual','judge'),repeat=n)}
    common=[v for p,v in d.items() if all(p[i]==p[j] or rows[i]['checkpoint']!=rows[j]['checkpoint']
                                             for i,j in it.combinations(range(n),2))]
    whole=[v for p,v in d.items() if len(set(p))==1]
    pivotal=[]
    for i,r in enumerate(rows):
        if any(sign(m)!=sign(d[p[:i]+('judge',)+p[i+1:]]) for p,m in d.items() if p[i]=='manual'):
            pivotal.append(r['case_id'])
    require(out['response']==sorted(set(d.values())) and out['checkpoint']==sorted(set(common))
            and out['whole']==sorted(set(whole)) and out['pivotal_by_response']==sorted(pivotal), 'brute')

n=0
for a,b in [(1,1),(1,2),(2,2),(2,3)]:
    for pairs in it.product(('00','01','10','11'),repeat=a+b):
        example=[dict(case_id=str(i),effort='e',checkpoint=str(i%2),model='A' if i<a else 'B',
                      manual=v[0],judge=v[1]) for i,v in enumerate(pairs)]
        brute(example)
        n+=1
for bad in ([],example[:1],example+example[:1],example+[dict(example[0],case_id='x',manual='na')]):
    try:
        evaluate(bad,'A','B','e')
    except ValueError:
        continue
    raise RuntimeError('Invalid rows accepted')
print('Verified 12 Ramsey pairs and', n, 'exhaustive fixtures')
