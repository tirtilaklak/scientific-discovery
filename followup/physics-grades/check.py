"""Python 3.11. Count strict leads under common question assignments."""
import csv, hashlib, io, itertools, sys
from decimal import Decimal
from pathlib import Path

D = Path(__file__).resolve().parent
UNIT = 2000  # one point on a 100-point scale is 20 units

def require(value, explanation):
    if not value:
        raise ValueError(explanation)

def keep(n, k, total, maximum):
    """Sum over k selected questions given a known total on n questions."""
    return max(0, total - (n-k)*maximum), min(k*maximum, total)

def limits(n, k, old, new, eps):
    low = high = 0
    for count, mean in ((n-k, old), (k, new)):
        low += keep(n, count, n*max(0, mean-eps), UNIT)[0]
        high += keep(n, count, n*min(UNIT, mean+eps), UNIT)[1]
    return low, high

def summary(rows):
    out = io.StringIO()
    w = csv.writer(out,lineterminator='\n')
    w.writerow('domain n starting_panel leader follower rounding first_open last_open open_counts lo7 hi7 lo26 hi26'.split())
    for domain, group in itertools.groupby(rows, lambda x:x['domain']):
        group = list(group)
        n = int(group[0]['n'])
        require(len(group)==4 and all(int(r['n'])==n for r in group),'panel')
        for col,other in (('machine','human'),('human','machine')):
            def read(x):return tuple(int(20*Decimal(x[key]))for key in (col,other))
            for a,b in itertools.combinations(sorted(group,key=read,reverse=True),2):
                for eps in [1,0]:
                    margins=[]
                    for k in range(n+1):
                        amin,amax=limits(n,k,*read(a),eps)
                        bmin,bmax=limits(n,k,*read(b),eps)
                        margins.append((amin-bmax,amax-bmin))
                    open_k=[k for k,(lo,hi)in enumerate(margins)if lo<=0]
                    require(not open_k or open_k==list(range(min(open_k),max(open_k)+1)),'nonconsecutive')
                    fmt=lambda x:f'{x/(n*20):.4f}'
                    w.writerow([domain,n,col,a['tutor'],b['tutor'],'allow' if eps else 'exact',
                        min(open_k,default=''),max(open_k,default=''),len(open_k),
                        *map(fmt,margins[7]),*map(fmt,margins[26])])
    return out.getvalue()

def test():
    # Exhaust every joint schedule on three questions for a tutor graded on a 0,1,2 scale.
    scores=list(itertools.product(range(3),repeat=3))
    for k in range(4):
        sums={}
        for a,b in itertools.product(scores,repeat=2):
            sums.setdefault((sum(a),sum(b)),set()).add(sum(a[k:])+sum(b[:k]))
        for (t,u),vals in sums.items():
            lim=[sum(v)for v in zip(keep(3,3-k,t,2),keep(3,k,u,2))]
            require(lim==[min(vals),max(vals)],'enumeration')
        for a,b in itertools.product(sums.values(),repeat=2):
            diff={s-t for s in a for t in b}
            require((min(diff),max(diff))==(min(a)-max(b),max(a)-min(b)),'contrast')

def main():
    require(hashlib.sha256((D/'plan.md').read_bytes()).hexdigest()=='668702693505511bd52430e8b07871b65ab931d908f6dd6221c2426fd30cb301','plan')
    rows=list(csv.DictReader((D/'means.csv').read_text().splitlines()))
    require(len(rows)==20 and sum(int(x['n'])for x in rows)==4*834,'sample')
    test()
    text=summary(rows)
    for mode in ('allow','exact'):
        subset=[r for r in csv.DictReader(text.splitlines())
                if r['starting_panel']=='machine' and r['rounding']==mode]
        require(len(subset)==30,'Comparisons')
        require(sum(r['last_open']==r['n']for r in subset)==1,'Endpoint order')
        strict={(r['domain'],r['leader'],r['follower'])for r in subset if r['open_counts']=='0'}
        require(strict=={('physics','GPT-4','Vicuna'),('life','GPT-4','UltraChat')},'All switch counts')
        physics=[r for r in subset if r['domain']=='physics']
        require([sum(float(r[key])>0 for r in physics)for key in ('lo7','lo26')]==[6,3],'Physics results')
    if '--write' in sys.argv:(D/'bounds.csv').write_bytes(text.encode())
    require(text.encode()==(D/'bounds.csv').read_bytes(),'table')
    if '--online' in sys.argv:
        sys.path.insert(0,str(D))
        import source
        source.verify(rows)
    print('Verified 120 comparisons and all three-question examples.')

if __name__=='__main__':main()
