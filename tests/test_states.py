"""Check all 3,159 partial reviews directly against possible final scores."""
from collections import Counter
import csv
from itertools import product
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((ROOT/'data/cases.csv').open()))
f4=list(csv.DictReader((ROOT/'paper/figures/figure4.csv').open()))

def check(ok,message):
    if not ok:
        raise ValueError(message)

def decision(a,b):
    return 'gpt-5.5' if a>0 else 'gpt-5.4' if b<0 else 'tie' if a==b==0 else 'open'

def verify(effort, accept, expected):
    fixed=0
    weights=[]
    for r in rows:
        if r['effort']!=effort or r['model'] not in ('gpt-5.4','gpt-5.5'):
            continue
        w=1 if r['model']=='gpt-5.5' else -1
        if accept and r['review']:
            fixed+=w*int(r['review'])
        elif r['manual']==r['judge']:
            fixed+=w*int(r['manual'])
        else:
            weights.append(w)
    count,figure=Counter(),Counter()
    for partial in product('01?', repeat=len(weights)):
        final=[fixed+sum(w*x for w,x in zip(weights,g)) for g in
               product(*[(0,1) if x=='?' else [int(x)] for x in partial])]
        lo,hi=min(final),max(final)
        outcome=decision(lo,hi)
        count[outcome]+=1
        p,f=partial.count('1'),partial.count('0')
        if effort=='low':
            check((lo,hi)==(-3+p,(2 if accept else 4)-f),'low rule')
        else:
            favors=sum((v=='1' and w>0) or (v=='0' and w<0) for v,w in zip(partial,weights))
            check((lo,hi)==(favors,favors+partial.count('?')),'high rule')
        if accept:
            figure[p,f,lo,hi,outcome]+=1
    check([count[k] for k in ('gpt-5.5','gpt-5.4','tie','open')]==expected,'counts')
    if accept:
        stored={(int(r['pass']),int(r['fail']),int(r['minimum']),int(r['maximum']),r['outcome']):
                int(r['partial_assignments']) for r in f4}
        check(len(f4)==len(stored)==21 and stored==figure,'figure 4')
    return sum(count.values())

n=verify('low',False,[379,99,35,1674])+verify('low',True,[11,51,10,171])+verify('high',False,[665,0,1,63])
check(n==3159,'states')
print('Verified',n,'partial review states')
