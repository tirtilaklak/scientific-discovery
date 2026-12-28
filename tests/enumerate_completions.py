from pathlib import Path
from itertools import product
from collections import Counter
from fractions import Fraction
import csv,json,sys
p=Path(sys.argv[1])
rows=list(csv.DictReader((p/'data/cases.csv').open()))
pairs=list(csv.DictReader((p/'results/contrasts.csv').open()))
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
 assert sum(dist.values())==2**len(free)
 for op,field in [(min,'min_pp'),(max,'max_pp')]:
  assert round(float(Fraction(op(dist)*100,x*y)),6)==float(t[field])
 assert int(t['strict_lead'])==int(all(k>0 for k in dist))
 results.append(dict(scenario=scheme,effort=t['effort'],models=[t['left'],t['right']],free=len(free),completions=sum(dist.values()),lhs=sum(n for k,n in dist.items()if k<0),tie=dist[0],rhs=sum(n for k,n in dist.items()if k>0)))
print(json.dumps({'total_assignments_across_contrasts':sum(r['completions'] for r in results),'contrasts':results},indent=2))
