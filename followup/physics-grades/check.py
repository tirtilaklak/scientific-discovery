"""Python 3.11. Count strict leads under common question assignments."""
import argparse, csv, hashlib, io, itertools, re, sys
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

def read_panel(body):
    # Avoid silent truncation from int(20*Decimal(x)) on extra decimals.
    reader = csv.DictReader(io.StringIO(body), strict=True)
    require(reader.fieldnames == ['domain','n','tutor','machine','human'], 'score columns')
    sizes = dict(physics=174, math=362, CS=205, life=40, environment=53)
    tutors = ('GPT-4','MathMix','UltraChat','Vicuna')
    remaining = set(itertools.product(sizes, tutors))
    rows = list(reader)
    for row in rows:
        key = row['domain'], row['tutor']
        require(None not in row and key in remaining, 'unexpected or duplicate tutor')
        remaining.remove(key)
        require(row['n'] == str(sizes[row['domain']]), 'wrong question count')
        for k in ('machine','human'):
            v = row[k]
            require(v and re.fullmatch(r'[0-9]{1,3}\.[0-9]', v) and Decimal(v)<=100, 'score precision or range')
    require(not remaining, 'incomplete panel')
    return rows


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
    parser = argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--online',action='store_true')
    parser.add_argument('--paired',nargs=2,type=Path,metavar=('MACHINE','HUMAN'),
                        help='Compare two authorized, local physics grade CSVs offline.')
    args = parser.parse_args()
    if args.paired and (args.online or args.write):
        parser.error('Use --paired on its own for offline checks.')
    sys.path.insert(0,str(D))
    import source
    source.test_pairing()
    require(hashlib.sha256((D/'plan.md').read_bytes()).hexdigest()=='668702693505511bd52430e8b07871b65ab931d908f6dd6221c2426fd30cb301','plan')
    source_text=(D/'means.csv').read_text()
    rows=read_panel(source_text)
    for bad in (source_text.replace('37.4,','37.41,'),
                source_text.replace('physics,174,UltraChat','physics,174,MathMix'),
                source_text.replace('physics,174,','physics,173,'),
                source_text.replace('92.2','192.2')):
        try:
            read_panel(bad)
        except ValueError:
            continue
        raise ValueError('accepted a damaged panel')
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
        require([(r['leader'],r['follower'],r['first_open']) for r in physics
                 if r['first_open'] and int(r['first_open'])<=8] ==
                [('UltraChat','Vicuna','8')], 'first physics lead at risk')
    if args.write:(D/'bounds.csv').write_bytes(text.encode())
    require(text.encode()==(D/'bounds.csv').read_bytes(),'table')
    if args.online:
        source.verify(rows)
    if args.paired:
        try:
            with args.paired[0].open(newline='', encoding='utf-8') as a, args.paired[1].open(newline='', encoding='utf-8') as b:
                count = source.paired(rows,a,b)
        except (ValueError, OSError, csv.Error):
            parser.error('Cannot verify the local panels. Check completeness, keys, hashes, weights and means.')
        print(count,'matching question, tutor and output keys. Provenance needs separate verification.')
    print('Verified 120 comparisons and all three-question examples.')

if __name__=='__main__':main()
