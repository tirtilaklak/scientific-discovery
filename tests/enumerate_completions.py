from pathlib import Path
from itertools import product,combinations
from collections import Counter
from fractions import Fraction
import csv,json,sys
p=Path(sys.argv[1])
rows=list(csv.DictReader((p/'data/cases.csv').open()))
pairs=list(csv.DictReader((p/'results/contrasts.csv').open()))
def check(ok,reason):
 if not ok: raise ValueError(reason)

schemes=['all','review','exclude_dev']+['omit_cp0'+str(i) for i in range(1,6)]
expected=set(product(schemes, ('low','medium','high','xhigh'),
                     combinations(('gpt-5.4','gpt-5.5','gpt-5.6-sol'),2)))
actual=[(r['scenario'],r['effort'],(r['left'],r['right'])) for r in pairs]
check(len(actual)==len(set(actual))==96 and set(actual)==expected,'comparison identities')
check(len(rows)==len({r['case_id'] for r in rows})==1200,'case identities')
results=[]
for t in pairs:
 scheme=t['scenario']
 q=[r for r in rows if r['model'] in (t['left'],t['right']) and r['effort']==t['effort']
    and 'omit_'+r['checkpoint']!=scheme and not(scheme=='exclude_dev' and r['development']=='1')]
 x=sum(r['model']==t['left'] for r in q);y=len(q)-x
 free=[]
 base=0
 for r in q:
  w=x if r['model']==t['right'] else -y
  if scheme=='review' and r['review']!='':base+=w*int(r['review'])
  elif r['manual']==r['judge']:base+=w*int(r['judge'])
  else:free.append(w)
 dist=Counter(base+sum(values) for values in product(*((0,w) for w in free)))
 check(sum(dist.values())==2**len(free),'count')
 for op,field in [(min,'min_pp'),(max,'max_pp')]:
  check(round(float(Fraction(op(dist)*100,x*y)),6)==float(t[field]),field)
 check(int(t['strict_lead'])==int(all(k>0 for k in dist)),'strict lead')
 results.append(dict(scenario=scheme,effort=t['effort'],models=[t['left'],t['right']],free=len(free),completions=sum(dist.values()),lhs=sum(n for k,n in dist.items()if k<0),tie=dist[0],rhs=sum(n for k,n in dist.items()if k>0)))
print(json.dumps({'total_assignments_across_contrasts':sum(r['completions'] for r in results),'contrasts':results},indent=2))
