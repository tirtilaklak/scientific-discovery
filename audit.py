"""Replay paired grades and bound fixed-archive contrasts. Python 3.9+, no dependencies."""
import argparse
import csv
from fractions import Fraction
import hashlib
import io
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import random
import subprocess

ROOT = Path(__file__).resolve().parent
MODELS = ('gpt-5.4','gpt-5.5','gpt-5.6-sol')
EFFORTS = ('low','medium','high','xhigh')
CP = tuple('cp%02d'%i for i in range(1,6))
COLUMNS = ('case_id','model','effort','checkpoint','replicate','manual','judge',
           'review','development','input_sha256')
FILES = ('data/cases.csv','results/contrasts.csv','results/queue.csv','results/summary.json')

def check(ok, detail):
    if not ok:
        raise ValueError(detail)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def write_csv(rows,fields):
    out = io.StringIO()
    w = csv.DictWriter(out,fieldnames=fields,lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()

def checked_sources(cache, fetch=False):
    info = json.loads((ROOT/'sources.json').read_text())
    base = 'https://raw.githubusercontent.com/takuyaisogawa/nv-autonomous-experiments/'
    inputs = {}
    for name,expected in info['sha256'].items():
        path = cache/info['path']/name
        if fetch and not path.exists():
            url = base+info['commit']+'/'+info['path']+name
            raw = subprocess.check_output(['curl','--proto','=https','--fail','--silent',
                                           '--show-error','--max-time','90','--retry','2',url])
            check(digest(raw)==expected, 'source mismatch '+name)
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(raw)
        raw = path.read_bytes()
        check(digest(raw)==expected,'source mismatch '+name)
        inputs[name] = raw.decode('utf-8')
    return inputs

def by_id(items,key='case_id'):
    items = list(items)
    out = {r[key]:r for r in items}
    check(len(out)==len(items), 'duplicate '+key)
    return out

def verdict(x):
    return {'FAIL':0,'PASS':1}[x['verdict']]

def extract(inputs):
    def records(file):
        return by_id(json.loads(s) for s in inputs[file].splitlines())
    m = records('case_mapping.jsonl')
    a = records('legacy_comparison/previous_scores.jsonl')
    b = records('judgments.jsonl')
    t = records('inputs.jsonl')
    h = by_id(json.loads(inputs['input_manifest.json']))
    check(set(m)==set(a)==set(b)==set(t)==set(h)=={'case%04d'%i for i in range(1,1201)},'join')
    p = 'human_validation_100/'
    plan = json.loads(inputs[p+'protocol.json'])
    pick = json.loads(inputs[p+'selection.json'])
    reviews = json.loads(inputs[p+'human_original.json'])['records']
    eligible = sorted(k for k,v in m.items() if not v['prompt_development_case'])
    check(len(eligible)==1184 and set(m)-set(eligible)==set(pick['excluded_pilot_ids']), 'development')
    check(plan['seed']==pick['seed'] and plan['human_sample_n']==len(reviews)==100, 'protocol')
    ids = random.Random(plan['seed']).sample(eligible,100)
    check(ids==[x['source_case_id'] for x in pick['cases']], 'review draw')
    check(list(sorted(reviews))==[x['review_id'] for x in pick['cases']], 'review IDs')
    authors = {x['source_case_id']:verdict(reviews[x['review_id']]) for x in pick['cases']}
    result = []
    for k,v in sorted(m.items()):
        raw = t[k]['input']
        canonical = (json.dumps(raw,ensure_ascii=False,indent=2)+'\n').encode()
        check(digest(canonical)==h[k]['input_sha256'], 'response '+k)
        for key in ('final_response','project_note'):
            check(digest(raw[key].encode())==h[k][key+'_sha256'],key+' '+k)
        vals = (k,v['model'],v['reasoning_effort'],v['checkpoint_id'],int(v['replicate']),
                verdict(a[k]),verdict(b[k]),authors.get(k,''),int(v['prompt_development_case']),digest(canonical))
        result.append(dict(zip(COLUMNS,vals)))
    check({(r['model'],r['effort'],r['checkpoint'],r['replicate']) for r in result}
          ==set(product(MODELS,EFFORTS,CP,range(1,21))), 'incomplete design')
    return result

def limits(rows,review=False,extra=0):
    """Count possible passes. Allow at most extra shared-label mistakes within this cell."""
    lo = hi = 0
    for r in rows:
        if review and r['review']!='':
            lo += r['review']
            hi += r['review']
        else:
            lo += min(r['manual'],r['judge'])
            hi += max(r['manual'],r['judge'])
    return max(0,lo-extra),min(len(rows),hi+extra)

def compare(left,right,review=False):
    x,y = limits(left,review),limits(right,review)
    return y[0]-x[1], y[1]-x[0]

def contrasts(rows):
    for variant in ['all','review','exclude_dev']+['omit_'+p for p in CP]:
        pop = [r for r in rows if variant!='omit_'+r['checkpoint']
               and not (variant=='exclude_dev' and r['development'])]
        for e in EFFORTS:
            for left,right in combinations(MODELS,2):
                x,y = [[r for r in pop if r['model']==m and r['effort']==e] for m in (left,right)]
                nx,ny = len(x),len(y)
                xl,xh = limits(x,variant=='review')
                yl,yh = limits(y,variant=='review')
                def pct(a,b):
                    return 100*(Fraction(b,ny)-Fraction(a,nx))
                def num(f):
                    return round(float(f),6)
                lo,hi = pct(xh,yl),pct(xl,yh)
                row = dict(scenario=variant,effort=e,left=left,right=right,n_left=nx,n_right=ny)
                for key in ['manual','judge']:
                    u,v = [sum(r[key] for r in group) for group in (x,y)]
                    row[key+'_left'],row[key+'_right'],row[key+'_pp'] = u,v,num(pct(u,v))
                row.update(left_min=xl,left_max=xh,right_min=yl,right_max=yh,
                           min_pp=num(lo),max_pp=num(hi),strict_lead=int(lo>0))
                yield row

def summarize(rows):
    comparisons = list(contrasts(rows))
    full = [t for t in comparisons if t['scenario']=='all']
    fragile = [t for t in full if not t['strict_lead']]
    # Include the exact union of the unfixed rows in non-strict contrasts.
    queue = []
    for r in rows:
        tags = [x['effort'] for x in fragile if r['effort']==x['effort']
                and r['model'] in (x['left'],x['right'])]
        if tags and r['manual']!=r['judge']:
            queue.append(r)
    q = [r for r in queue if r['effort']=='low']
    check(len(q)==7 and all(not r['development'] and r['manual']==1 and
          r['judge']==0 and r['model']==MODELS[1] for r in q), 'low margin premise')
    starts = [r for r in rows if r['effort']=='low' and r['model'] in MODELS[:2]]
    base = sum((1 if r['model']==MODELS[1] else -1)*r['judge'] for r in starts)
    rem = [r for r in q if r['review']=='']
    fixed = base+sum(r['review'] for r in q if r['review']!='')
    # Count configurations, not probabilities. For the hypergeometric calculation
    # the seven are a particular, fixed set, regardless of the outcomes of review.
    tail = lambda k: sum(comb(7,i)*comb(1177,100-i) for i in range(k,8))/comb(1184,100)
    pair = lambda t:(t['left'],t['right'],t['effort'])
    stable = [x for x in full if x['strict_lead'] and all(t['strict_lead'] for t in comparisons
              if t['scenario'].startswith('omit_') and pair(t)==pair(x))]
    out = {
      'unit':'one archived response, one laboratory project',
      'counts_manual_judge': {str(i)+str(j):sum((r['manual'],r['judge'])==(i,j) for r in rows)
                              for i,j in product(range(2),repeat=2)},
      'manual':sum(r['manual'] for r in rows), 'judge':sum(r['judge'] for r in rows),
      'development_changes':sum(r['manual']!=r['judge'] and r['development'] for r in rows),
      'author_review':{
       'n':sum(r['review']!='' for r in rows),
       'matches_judge':sum(r['review']==r['judge'] for r in rows),
       'covers_disputes':sum(r['manual']!=r['judge'] and r['review']!='' for r in rows),
       'contradicts_both':sum(r['manual']==r['judge'] and r['review'] not in ('',r['judge']) for r in rows)},
      'strict_by_scenario': {s:sum(t['strict_lead'] for t in comparisons if t['scenario']==s)
                             for s in sorted(set(x['scenario'] for x in comparisons))},
      'strict_full_and_every_omission':len(stable),
      'strict_despite_one_shared_error_total':sum(x['min_pp']>1 for x in full),
      'strict_at_three_point_minimum':sum(x['min_pp']>=3 for x in full),
      'disputes_in_unresolved':len(queue),
      'low':{'reviewed':len(q)-len(rem),'before':[base,base+len(q)],'after':[fixed,fixed+len(rem)],
             'completion_counts_by_margin':{str(fixed+i):comb(len(rem),i) for i in range(len(rem)+1)},
             'random_draw_at_least_4_of_7':round(tail(4),12),'random_draw_all_7':round(tail(7),12)}
    }
    return {FILES[0]:write_csv(rows,COLUMNS),FILES[1]:write_csv(comparisons,comparisons[0].keys()),
            FILES[2]:write_csv(queue,COLUMNS),
            FILES[3]:(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()}

FLAGS = "data/review_flags.csv"
FLAGS_SHA256 = "2ced1ceec709551dbf8949257800d912c9ee85f501864d879ee56ce57fb9a6e4"


def flag_table(inputs, rows):
    prefix = 'human_validation_100/'
    source = json.loads(inputs[prefix+'human_original.json'])['records']
    picked = json.loads(inputs[prefix+'selection.json'])['cases']
    mapping = by_id(picked,'source_case_id')
    sample = {r['case_id']:r['review'] for r in rows if r['review']!=''}
    check(len(picked)==len(sample)==len(source)==100 and set(mapping)==set(sample), 'sample IDs')
    check(set(by_id(picked,'review_id'))==set(source),'review IDs')
    flags = []
    for cid, grade in sorted(sample.items()):
        rid = mapping[cid]['review_id']
        record = source[rid]
        check(type(record['flagged']) is bool and verdict(record)==grade, 'review '+cid)
        flags.append(dict(case_id=cid,review_id=rid,flagged=int(record['flagged'])))
    raw = write_csv(flags,('case_id','review_id','flagged'))
    check(digest(raw)==FLAGS_SHA256, 'source flags')
    return raw


def check_rows(rows):
    check(len(rows)==1200 and set(by_id(rows))=={'case%04d'%i for i in range(1,1201)}, 'case IDs')
    check({(r['model'],r['effort'],r['checkpoint'],r['replicate']) for r in rows}
          ==set(product(MODELS,EFFORTS,CP,range(1,21))), 'incomplete design')
    for r in rows:
        check(tuple(r)==COLUMNS and all(r[k] in (0,1) for k in ('manual','judge','development'))
              and r['review'] in ('',0,1), 'case fields')
        check(len(r['input_sha256'])==64 and set(r['input_sha256'])<=set('0123456789abcdef'), 'digest')


def run(cache=None,fetch=False,build=False,root=ROOT):
    if cache:
        inputs = checked_sources(cache,fetch)
        rows = extract(inputs)
    else:
        raw = (root/FILES[0]).read_bytes()
        expect = (root/'data/cases.sha256').read_text().split()[0]
        check(digest(raw)==expect,'changed case ledger')
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        for r in rows:
            for k in ['replicate','manual','judge','review','development']:
                if r[k]!='':
                    r[k]=int(r[k])
    check_rows(rows)
    outputs = summarize(rows)
    check(digest(outputs[FILES[0]])=='6b04f1105c63bde818952f6a5d753ed3d9f1a7b97e3447df35ccbacc1c47aa61',
          'unexpected frozen ledger')
    if cache:
        outputs[FLAGS] = flag_table(inputs, rows)
    else:
        check(digest((root/FLAGS).read_bytes())==FLAGS_SHA256, 'review flag table')
    for name,raw in outputs.items():
        if build:
            check(cache is not None,'build requires primary sources')
            (root/name).write_bytes(raw)
        else:
            check((root/name).read_bytes()==raw,'changed output '+name)
    if build:
        (root/'data/cases.sha256').write_text(digest(outputs[FILES[0]])+'  data/cases.csv\n')
    else:
        check((root/'data/cases.sha256').read_bytes()==
              (digest(outputs[FILES[0]])+'  data/cases.csv\n').encode(),'ledger receipt')
    print(outputs[FILES[3]].decode())

if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,help='directory mirroring the pinned GitHub repository')
    p.add_argument('--fetch',action='store_true',help='fetch missing inputs into --cache')
    p.add_argument('--build',action='store_true',help='regenerate derived files from checked sources')
    opts = p.parse_args()
    if opts.fetch and not opts.cache:
        p.error('--fetch requires --cache')
    run(**vars(opts))
