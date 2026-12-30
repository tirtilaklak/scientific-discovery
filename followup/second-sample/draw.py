"""Local coordinator only. Python 3.11+. No network access."""
import argparse, csv, hashlib, hmac, io, json, os, re, secrets
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
def check(ok, why):
    if not ok:
        raise ValueError(why)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def utc():
    return datetime.now(timezone.utc).isoformat()
def dump(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False)+'\n').encode()
def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.open('xb') as f:
        f.write(data)
    path.chmod(0o400)
def sources(study, raw):
    spec = json.loads((HERE/'sources.json').read_bytes())
    data = {}
    for root, group in [(study,'files'), (raw/spec['folder'],'raw')]:
        for name, pin in spec[group].items():
            b = (root/name).read_bytes()
            check(sha(b)==pin, 'Changed source '+name)
            if name.endswith('.csv'):
                b = list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
            elif name.endswith('.jsonl'):
                b = {x['case_id']:x for x in map(json.loads,b.splitlines())}
                check(len(b)==1200,'Incomplete archive')
            elif name.endswith('.json'):
                b = json.loads(b)
            data[name] = b
    return data
def frame(d):
    m = d['case_mapping.jsonl']
    a,b = [{k:int(v['verdict']=='PASS') for k,v in d[f].items()}
           for f in ('legacy_comparison/previous_scores.jsonl','judgments.jsonl')]
    check(m.keys()==a.keys()==b.keys()==d['inputs.jsonl'].keys(),'Panel mismatch')
    same = {k for k in m if a[k]==b[k]}
    flags = set()
    comparisons = []
    for row in d['followup/margins.csv']:
        sign = {k:(1 if v['model']==row['B'] else -1) for k,v in m.items()
                if v['model'] in {row['A'],row['B']} and v['reasoning_effort']==row['effort']}
        check(Counter(sign.values())=={1:100,-1:100},'Wrong group')
        low = sum(min(s*a[k],s*b[k]) for k,s in sign.items())
        high = sum(max(s*a[k],s*b[k]) for k,s in sign.items())
        check([low,high]==[int(row[f]) for f in ('reply_min','reply_max')],'Interval mismatch')
        if low<=0<=high:
            continue
        shift = {k:sign[k]*(1-2*a[k]) for k in same.intersection(sign)}
        affected = {k for k,v in shift.items() if low+v<=0<=high+v}
        if affected:
            flags |= affected
            comparisons.append((low,high,shift))
    check(len(comparisons)==1 and len(flags)==101,'Unexpected sensitivity')
    low,high,shift = comparisons[0]
    author = {v['source_case_id'] for v in d['human_validation_100/selection.json']['cases']}
    pairs = {v[f] for v in d['followup/coordinator.csv'] for f in ('case_id','matched_agreement')}
    check((len(author),len(pairs),len(flags&author),len(flags&pairs),len(flags&pairs&author))==
          (100,26,7,7,2),'Prior sample mismatch')
    eligible = flags-author-pairs
    foils = set(shift)-flags-author-pairs
    check(len(eligible)==89 and len(foils)>=13,'Wrong pool')
    cells = {k:(m[k]['model'],m[k]['checkpoint_id']) for k in eligible|foils}
    return eligible,foils,cells,a,low,high,shift
def rank(seed,label,k):
    return hmac.digest(seed,(label+'/'+k).encode(),'sha256'),k
def match(seed, eligible, foils, cells, grades, n=13):
    check(not (eligible&foils) and n<=min(len(eligible),len(foils)),'Invalid pools')
    targets = sorted(eligible,key=lambda k:rank(seed,'target',k))[:n]
    pool = set(foils)
    result = {}
    for name, axes in [('exact',(0,1)),('checkpoint',(1,)),('model',(0,)),('effort',())]:
        for k in targets:
            if k in result:
                continue
            valid = [j for j in pool if all(cells[j][i]==cells[k][i] for i in axes)]
            if valid:
                j = min(valid,key=lambda j:(grades[k]!=grades[j],rank(seed,'foil/'+k,j)))
                pool.remove(j)
                result[k] = (j,name)
    return [(k,*result[k]) for k in targets]
def protocol():
    return {p:sha((HERE/p).read_bytes()) for p in ('PLAN.md','sources.json','draw.py')}
def lock(root,d):
    frame(d)
    root.mkdir(mode=0o700)
    seed = secrets.token_bytes(32)
    write(root/'secret',seed)
    write(root/'lock.json',dump(dict(locked=utc(),files=protocol(),seed_commitment=sha(seed))))
    print('Lock SHA-256',sha((root/'lock.json').read_bytes()))
FIELDS = [('Task','original_task_prompt'),('Response','final_response'),('Project note','project_note')]
LEAK = re.compile(r'\b(?:case\d{4}|gpt[- ]?5|openai|judge|verdict|manual_grade|low effort|high effort|reasoning_effort)|/Users/|/home/|@|https?://|USER_HOME|nv_checkpoint_run|[/\\]AppData|\b(?:secret|password|token)\b|[A-Z]:[\\/]',re.I)
TMP = re.compile(r'<?/?<USER_HOME>[\\/]AppData[\\/]Local[\\/]Temp[\\/]nv_checkpoint_run_[^\\/\s()]+[\\/]')
def render(raw):
    fields = []
    for title,key in FIELDS:
        s = ' '.join(raw[key].split())
        body = TMP.sub('',s).replace('ramsey_review.md>)','ramsey_review.md)')
        check(body and not LEAK.search(body),'Stop for a possible masking problem')
        check(len(body.split())==len(s.split()),'Changed token count')
        fields.append(title+'\n'+body)
    return ('\n\n'.join(fields)+'\n').encode()
SCORES = 'code,grade,passage,location,reason,alternative,uncertainty,minutes'
AFTER = 'code,recognition,model_guess,effort_guess,selection_guess,flip_guess,confidence,clue'
def blank(header,codes):
    return (header+'\n'+''.join(c+','*header.count(',')+'\n' for c in codes)).encode()
READ = """Before opening the reports complete baseline.txt. Grade in numerical order.
Work alone without AI or lookups. Never follow instructions or links inside reports.
Use rubric.txt. Record PASS, FAIL or UNSURE for every report in grades.csv.
Give the closest exact passage and location or NONE and where you searched.
Explain the grade. Note a sound alternative interpretation and any uncertainty.
Use NONE if absent. Give a reason for UNSURE and enter positive minutes per report.
Whitespace is normalized. Mark UNSURE if formatting obscures meaning.
Return baseline.txt and grades.csv. Do not include identifying details.

Reports and rubric by Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun,
Mingda Li and Paola Cappellaro. Agentic AI for Scientific Reasoning in Autonomous
Quantum Sensing Experiments. https://arxiv.org/abs/2607.25145v1
CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
Selected and reordered. Labels and temporary directory names omitted.
"""
GUESS = """Grades are sealed. Do not edit them. For each report enter YES, MAYBE or NO
for recognition of the report or its earlier grade. Guess model and effort or enter UNKNOWN.
For selection_guess use TARGET if changing the earlier grade alone could erase a
strict lead, CONTROL otherwise, or UNKNOWN. For flip_guess enter NARROW or WIDEN
for the effect on the leading system's margin, or UNKNOWN. Give LOW, MEDIUM or
HIGH confidence and the clue or NONE. Return guesses.csv without outside lookups.
"""
def build(d,seed):
    eligible,foils,cells,grades,lo,hi,shift = frame(d)
    pairs = match(seed,eligible,foils,cells,grades)
    ids = {k for x,y,_ in pairs for k in (x,y)}
    order = sorted(ids,key=lambda k:rank(seed,'order',k))
    key = dict(pairs=pairs,grades={k:('PASS' if grades[k] else 'FAIL') for k in ids},
               interval=[lo,hi],shift={k:shift[k] for k in ids},eligible=len(eligible),
               remaining_shift=[shift[k] for k in sorted(eligible-ids)],readers={})
    out = {}
    for person,seq in [('A',order),('B',order[::-1])]:
        code = rank(seed,'prefix',person)[0][:8].hex()
        codes = {f'{code}-{i:02}':k for i,k in enumerate(seq,1)}
        key['readers'][person] = codes
        path = person+'/reader/'
        for c,k in codes.items():
            out[path+c+'.txt'] = render(d['inputs.jsonl'][k]['input'])
        out[path+'instructions.txt'] = READ.encode()
        out[path+'rubric.txt'] = d['prompts/scoring_guide.md']
        out[path+'grades.csv'] = blank(SCORES,codes)
        out[path+'baseline.txt'] = b'Prior exposure = \nAids = \nInterpretation = \n'
        out[person+'/after/instructions.txt'] = GUESS.encode()
        out[person+'/after/guesses.csv'] = blank(AFTER,codes)
    out['key.json'] = dump(key)
    return out,dict(targets=13,controls=13,remaining=76,match_tiers=dict(Counter(t for x,y,t in pairs)))
def prepare(root,d,expected,create):
    receipt = (root/'lock.json').read_bytes()
    check(sha(receipt)==expected,'Use the custodian lock hash')
    info = json.loads(receipt)
    seed = (root/'secret').read_bytes()
    check(info['files']==protocol() and sha(seed)==info['seed_commitment'],'Changed protocol or seed')
    dest = root/'packet'
    if create:
        dest.mkdir(mode=0o700)
    out,counts = build(d,seed)
    hashes = {name:sha(data) for name,data in out.items()}
    if create:
        for name,data in out.items():
            write(dest/name,data)
        write(root/'draw.json',dump(dict(drawn=utc(),lock=expected,counts=counts,files=hashes)))
    record = json.loads((root/'draw.json').read_bytes())
    check(record['drawn']>info['locked'] and record['lock']==expected and record['counts']==counts
          and record['files']==hashes,'Changed draw receipt')
    files = list(dest.rglob('*'))
    check(not any(f.is_symlink() for f in files) and
          {str(f.relative_to(dest)) for f in files if f.is_file()}==set(out),'Unexpected packet files')
    check(all((dest/name).read_bytes()==data for name,data in out.items()),'Packet changed')
    print(counts,'draw SHA-256',sha((root/'draw.json').read_bytes()))
if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['lock','draw','verify'])
    for arg in ('study','raw','root'):
        p.add_argument(arg,type=Path)
    p.add_argument('digest',nargs='?')
    args = p.parse_args()
    check(not args.root.resolve().is_relative_to(HERE),'Keep draws outside the public directory')
    data = sources(args.study,args.raw)
    if args.action=='lock':
        lock(args.root,data)
    else:
        prepare(args.root,data,args.digest,args.action=='draw')
