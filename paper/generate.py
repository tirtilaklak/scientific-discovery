"""Check the paper against a fresh computation, or use --write to refresh display data.

Run after audit.py and verify.py. The hand-compiled descriptions of the historical
measurements in Table 1 are source annotations, not inferred from binary grades.
"""
import argparse
from collections import Counter
from itertools import combinations, product
import csv
import io
import json
from pathlib import Path
import re
from verify_bounds import check, compute, MODELS, EFFORTS, CPS
from hashlib import sha256

P = Path(__file__).resolve().parent
ROOT = P.parent
LABELS = dict(zip(EFFORTS, ['Low','Medium','High','Extra high']))
NAMES = dict(zip(MODELS,['GPT-5.4','GPT-5.5','GPT-5.6 Sol']))
FLAGS = '2ced1ceec709551dbf8949257800d912c9ee85f501864d879ee56ce57fb9a6e4'
POLICIES = dict(all='Keep agreements and resolve disputes individually',
                review='Apply all 100 review decisions',
                unflagged='Apply 94, use the two original grades for flags',
                free_flags='Apply 94, allow either verdict on every flag',
                adverse='Permit one adverse change to any shared grade',
                dissents_only='Apply just the two dissents on agreed replies')


def read_csv(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f,strict=True))


def csv_bytes(rows):
    f = io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(rows)
    return f.getvalue().encode()


def pair_keys(report):
    # Comparison order is immaterial for this key-level check.
    spec = [('comparisons',('effort','A','B'),{(e,a,b) for e in EFFORTS for a,b in combinations(MODELS,2)}),
            ('adjacent_effort',('model','lower_effort','higher_effort'),
             {(m,a,b) for m in MODELS for a,b in zip(EFFORTS,EFFORTS[1:])})]
    for name, fields, expected in spec:
        keys = [tuple(r[f] for f in fields) for r in report[name]]
        check(len(keys)==len(set(keys)) and set(keys)==expected, 'Incomplete or repeated '+name)
        for pair in report[name]:
            for group in ('by_checkpoint','by_response'):
                s = pair[group]
                check(s and s==sorted(set(s)) and all(type(x) is int for x in s),'support')
            if name=='comparisons':
                z = pair['omit_min_checkpoint_response']
                check(len(z)==5 and all(len(v)==2 for v in z),'omissions')


def review_extrema(rows,flags,rule,right,override=None):
    lo=hi=0
    adverse=False
    for r in rows:
        cid=r['case_id']
        values={int(r['manual']),int(r['judge'])}
        sign=1 if r['model']==right else -1
        if override and cid in override:
            values={override[cid]}
        if r['review']:
            fixed={int(r['review'])}
            if rule=='review' or (rule=='dissents_only' and len(values)==1 and values!=fixed):
                values=fixed
            if rule in ('unflagged','free_flags'):
                if cid not in flags:
                    values=fixed
                elif rule=='free_flags':
                    values={0,1}
        if rule=='adverse' and values=={int(sign>0)}:
            adverse=True
        lo+=min(sign*x for x in values)
        hi+=max(sign*x for x in values)
    return lo-int(adverse),hi


def counts(rows):
    c=Counter(r['manual']+r['judge'] for r in rows)
    f,j,m,p = (c[k] for k in ('00','01','10','11'))
    return f,j,m,p,m+p,j+p,str(p)+'--'+str(p+j+m)


def generate():
    ledger=ROOT/'data/cases.csv'
    report=compute(ledger)
    pair_keys(report)
    rows=read_csv(ledger)
    idmap={r['case_id']:r for r in rows}
    flagged=ROOT/'data/review_flags.csv'
    check(sha256(flagged.read_bytes()).hexdigest()==FLAGS,'flag receipt')
    records=read_csv(flagged)
    flags={r['case_id'] for r in records if r['flagged']=='1'}
    sample={r['case_id'] for r in rows if r['review']}
    check(sample=={r['case_id'] for r in records} and len(sample)==100 and
          len({r['review_id'] for r in records})==len(records)==100,'review IDs')
    check(len(flags)==6 and len(sample-flags)==94 and len(set(idmap)-sample)==1100,'flags')
    check(all(idmap[i]['review']=='0' for i in flags),'flagged results')
    pairs=report['comparisons']
    outputs={'bounds.json':(json.dumps(report,indent=2)+'\n').encode()}
    tex=(P/'paper.tex').read_text(encoding='utf-8')
    summary=json.loads((ROOT/'results/summary.json').read_bytes())

    # All report data are regenerated from the records. Preserve the edited
    # captions, annotations, and the original vector layout in the TeX file.
    def table(label, entries):
        nonlocal tex
        cursor = tex.index(r'\label{tab:'+label+'}')
        a = tex.index('\\midrule\n', cursor)+len('\\midrule\n')
        b = tex.index(r'\bottomrule', a)
        lines = [v if isinstance(v,str) else '&'.join(map(str,v))+r'\\' for v in entries]
        tex=tex[:a]+'\n'.join(lines)+'\n'+tex[b:]

    def plot(var,values):
        nonlocal tex
        tag = '\\foreach '+var+' in {'
        check(tex.count(tag)==1, 'ambiguous plot '+var)
        a=tex.index(tag)+len(tag)
        b=tex.index('}{\n',a)
        tex=tex[:a]+values+tex[b:]

    def num(i):
        return '$'+str(i)+'$' if i<0 else str(i)

    def interval(s):
        return '$[%s,%s]$'%(min(s),max(s))

    def join(xs):
        return ','.join(map(str,xs))

    # Table 1 is historical context, transcribed from Isogawa et al. pp. 3-4.
    context=[
        ('1.5 MHz',r'Initial Ramsey scan with a $6\,\mu\mathrm{s}$ window.'),
        ('1.0 MHz','Longer scan after selecting a center of 3.8759 GHz.'),
        ('1.0 MHz','Shorter scan to examine the early oscillation.'),
        ('1.5 MHz','Repeat of the short scan at a different detuning.'),
        ('1.5 MHz','Longer scan after changing the center to 3.8765 GHz.')]
    table('cp',[(c[-2:]+' ',' '+det+' ',' '+text) for c,(det,text) in zip(CPS,context)])

    sensitivity=[['policy','effort','left','right','minimum_pp','maximum_pp','strict']]
    lookup={}
    for rule in POLICIES:
        for pair in pairs:
            a,b,e=pair['A'],pair['B'],pair['effort']
            subset=[r for r in rows if r['model'] in (a,b) and r['effort']==e]
            lo,hi=review_extrema(subset,flags,rule,b)
            lookup[rule,e,a,b]=(lo,hi)
            sensitivity.append([rule,e,a,b,lo,hi,int(lo>0)])
            if rule=='all':
                check(list(range(lo,hi+1))==pair['by_response'],'individual')
                if e=='high' and (a,b)==MODELS[:2]:
                    for grade,expected in enumerate([(1,6),(0,5)]):
                        check(review_extrema(subset,flags,rule,b,{'case0088':grade})==expected,'case0088')
    outputs['review_sensitivity.csv']=csv_bytes(sensitivity)

    def strict(rule):
        return sum(lo>0 for (r,e,a,b),(lo,hi) in lookup.items() if rule==r)

    check([strict(r) for r in POLICIES]==[10,10,10,10,9,10],'policies')
    # The added scenarios appear separately in the maintenance errata.
    errata_file = ROOT/'ERRATA.md' if (ROOT/'ERRATA.md').exists() else ROOT/'README.md'
    errata = errata_file.read_text(encoding='utf-8')
    for rule in list(POLICIES)[:5]:
        def label(e):
            lo,hi=lookup[rule,e,MODELS[0],MODELS[1]]
            return ('[%d, %d]'%(lo,hi)).replace('-','−')
        line='| %s | %s | %d |'%(label('low'),label('high'),strict(rule))
        check(errata.count(line)==1,'errata policy '+rule)

    cells={(e,m):counts([r for r in rows if (r['effort'],r['model'])==(e,m)]) for e,m in product(EFFORTS,MODELS)}
    t2,t4=[],[]
    for i,pair in enumerate(pairs):
        a,b,e=pair['A'],pair['B'],pair['effort']
        if i%3==0 and i:
            t2.append(r'\addlinespace[4pt]')
            t4.append(r'\addlinespace[3pt]')
        label=LABELS[e] if i%3==0 else ''
        def low(s):
            v=min(s)
            return r'$\mathbf{'+str(v)+'}$' if v<0 else r'\textbf{0}' if not v else v
        cp,rs=pair['by_checkpoint'],pair['by_response']
        t2.append((label,NAMES[b][4:]+' $-$ '+NAMES[a][4:]+' ',pair['manual'],num(pair['judge']),
                   low(cp),max(cp),low(rs),max(rs)))
        m=MODELS[i%3]
        t4.append((label,' '+NAMES[m],*cells[e,m]))
    table('all',t2)
    table('ledger',t4+[r'\midrule',(r'\multicolumn{2}{@{}l}{All responses}',*counts(rows))])
    stats=report['stability']
    t3=[('Response','Agreed grades fixed',stats['response']),
        ('Checkpoint','Agreed grades fixed',stats['checkpoint']),
        ('Response','One adverse shared-grade change',stats['agreed_one']),
        ('Response','Larger required difference',sum(min(p['by_response'])>=3 for p in pairs)),
        ('Response','Accept all 100 human reviews',strict('review')),
        ('Response','Remove 16 development cases',summary['strict_by_scenario']['exclude_dev']),
        ('Response','Omit any one checkpoint',stats['all_drops_response']),
        ('Checkpoint','Omit any one checkpoint',stats['all_drops_checkpoint'])]
    table('sens',[(r+' ',' '+name+' ',r' $\geq 3$' if i==3 else ' $>0$',n)
                  for i,(r,name,n) in enumerate(t3)])
    queue=sorted([idmap[k] for k in report['review_set']],
                 key=lambda r:(EFFORTS.index(r['effort']),r['model'],r['checkpoint'],r['case_id']))
    t5=[]
    grade={'':'---','0':'F','1':'P'}
    for i,r in enumerate(queue):
        if i==7:
            t5.append(r'\midrule')
        cid=r['case_id']
        t5.append(((LABELS[r['effort']] if i in (0,7) else '')+' ',
                   (' ' if i==7 else '')+NAMES[r['model']],
                   r'\id{'+cid[-4:]+'}'+(r'$^{\dagger}$' if r['development']=='1' else ''),
                   r['checkpoint'][-2:],r['replicate'],grade[r['manual']],grade[r['judge']],
                   grade[r['review']]+('$^{*}$' if cid in flags else '')))
    table('review',t5)
    table('effort',[(NAMES[p['model']] if p['lower_effort']=='low' else '',
                     LABELS[p['lower_effort']]+' to '+LABELS[p['higher_effort']].lower(),
                     num(p['manual']),num(p['judge']),interval(p['by_checkpoint']),interval(p['by_response']))
                    for p in report['adjacent_effort']])
    v=Counter(report['validation'])
    t7=[]
    for m,j in product('01',repeat=2):
        f,p=v[m+j+'0'],v[m+j+'1']
        t7.append(('Pass' if m=='1' else 'Fail','Pass' if j=='1' else 'Fail',f,p,p+f))
    table('sample',t7+[r'\midrule',(r'\multicolumn{2}{@{}l}{Total}',*(sum(x[i] for x in t7) for i in (2,3,4)))])

    f1=[['effort','manual_gpt54','manual_gpt55','judge_gpt54','judge_gpt55','checkpoint_support','response_support']]
    bars,ranges,dots=[],[],[]
    for n,p in enumerate(pairs[::3]):
        e=p['effort']
        vals=[cells[e,m][j] for j in (4,5) for m in MODELS[:2]]
        cp,rs=p['by_checkpoint'],p['by_response']
        bars.append('/'.join(map(str,[n,LABELS[e],*vals])))
        ranges.append('%s/%s/%s/%s'%(85-25*n,LABELS[e],min(rs),max(rs)))
        dots.append('%s/{%s}'%(85-25*n,join(cp)))
        f1.append([e,*vals,join(cp),join(rs)])
    plot(r'\i/\labx/\a/\b/\c/\d',join(bars))
    plot(r'\y/\k/\lo/\hi',join(ranges))
    plot(r'\y/\points',join(dots))
    outputs['figures/figure1.csv']=csv_bytes(f1)

    f2=[['effort','checkpoint','case_id','model','change_j_to_m','checkpoint_support','response_support']]
    for e,c,expected in [('low','cp02',[1,1,1,1]),('high','cp01',[1,1,-1,-1])]:
        q=[r for r in queue if r['effort']==e and r['checkpoint']==c]
        step=lambda r:(int(r['manual'])-int(r['judge']))*(1 if r['model']==MODELS[1] else -1)
        q.sort(key=step,reverse=True)
        check([step(r) for r in q]==expected,'signed changes')
        m,j=pairs[3*EFFORTS.index(e)]['per_checkpoint_MJ'][CPS.index(c)]
        rs=list(range(j+sum(min(0,step(r)) for r in q),j+sum(max(0,step(r)) for r in q)+1))
        check(rs==list(range(5) if e=='low' else range(-7,-2)),'figure 2 axes')
        for r in q:
            f2.append([e,c,r['case_id'],r['model'],step(r),join(sorted({m,j})),join(rs)])
    outputs['figures/figure2.csv']=csv_bytes(f2)

    f3=[['effort','checkpoint','manual','judge']]
    values=[]
    for panel,p in enumerate((pairs[0],pairs[6])):
        for k,(m,j) in enumerate(p['per_checkpoint_MJ']):
            f3.append([p['effort'],CPS[k],m,j])
            values.append('%d/%d/%d/%d'%(234*panel,90-20*k,m,j))
    plot(r'\x/\y/\m/\j',join(values))
    outputs['figures/figure3.csv']=csv_bytes(f3)
    f4=[['decided','pass','fail','open','minimum','maximum','outcome','partial_assignments']]
    lo,hi=lookup['review','low',MODELS[0],MODELS[1]]
    check((lo,hi)==(-3,2),'figure 4 base')
    counts4=Counter((v.count('p'),v.count('f')) for v in product('pfo',repeat=hi-lo))
    for p,f in sorted(counts4,key=lambda z:(sum(z),z[0])):
        label='gpt-5.5' if lo+p>0 else 'gpt-5.4' if hi-f<0 else 'tie' if lo+p==hi-f else 'open'
        f4.append([p+f,p,f,hi-lo-p-f,lo+p,hi-f,label,counts4[p,f]])
    outputs['figures/figure4.csv']=csv_bytes(f4)

    f5=[['effort','left','right','omitted_checkpoint','policy','minimum_passes','minimum_pp']]
    grid=[]
    for i,p in enumerate(pairs):
        values=[]
        for index,policy in enumerate(('checkpoint','response')):
            for c,margin in zip(CPS,p['omit_min_checkpoint_response']):
                x=margin[index]
                f5.append([p['effort'],p['A'],p['B'],c,policy,x,1.25*x])
                values.append(x)
        grid.append('%d/{%s}'%(i,join(values)))
    plot(r'\i/\vals','\n'+',\n'.join(grid))
    check(len(f5)==121,'figure 5 completeness')
    outputs['figures/figure5.csv']=csv_bytes(f5)
    outputs['paper.tex']=tex.encode()
    return outputs


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true',help='Refresh files in place in a scratch copy')
    args=parser.parse_args()
    fresh=generate()
    if not args.write:
        pair_keys(json.loads((P/'bounds.json').read_bytes()))
    for name,expected in fresh.items():
        path=P/name
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(expected)
        check(path.read_bytes()==expected, 'Mismatch with recomputation in '+name)
    print('Verified 7 tables, 5 figures, 21 supports, 120 omissions and 72 review-policy rows')
