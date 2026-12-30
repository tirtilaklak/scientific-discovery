"""Validate separate returns and report counts after both seals. Never use real data for tests."""
import argparse, csv, datetime, hashlib, io, json, math, os
from collections import Counter
from pathlib import Path

def require(ok, why):
    if not ok:
        raise ValueError(why)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def get(path):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size<4000000,'Invalid file')
    return path.read_bytes()
def checked(path,digest):
    data = get(path)
    require(sha(data)==digest,'Digest mismatch')
    return data
def valid(data,blank,stage):
    def parse(b):
        return list(csv.reader(io.StringIO(b.decode('utf-8-sig')),strict=True))
    rows,ref = parse(data),parse(blank)
    require(len(rows)==len(ref)==27 and rows[0]==ref[0],'Wrong header or count')
    out = {}
    for row,expected in zip(rows[1:],ref[1:]):
        require(len(row)==len(rows[0]) and row[0]==expected[0] and
                all(x.strip() for x in row),'Missing answer or wrong report')
        if stage=='grades':
            code,g,_,_,_,_,u,t = row
            require(g in ('PASS','FAIL','UNSURE') and
                    (g!='UNSURE' or u.strip().upper()!='NONE') and
                    math.isfinite(float(t)) and float(t)>0,'Grade or time invalid')
            out[code] = g
        else:
            code,r,_,_,s,f,c,_ = row
            require(r in ('NO','MAYBE','YES') and s in ('TARGET','CONTROL','UNKNOWN')
                    and f in ('NARROW','WIDEN','UNKNOWN') and c in ('LOW','MEDIUM','HIGH'),
                    'Recognition answer invalid')
            out[code] = (r,s,f)
    require(len(out)==26,'Repeated report')
    return out
def read_stage(root,stage,draw_hash,previous,expected=None):
    receipt = json.loads(checked(root/'draw.json',draw_hash))
    trusted = receipt['files']
    files, answers = {}, {}
    for person in 'AB':
        path = root/'returns'/person
        require(not path.is_symlink(),'Symlink')
        if stage=='grades':
            data = get(path/'baseline.txt')
            lines = data.decode('utf-8-sig').splitlines()
            require(len(lines)==3 and all(l.startswith(k+' = ') and l.partition('=')[2].strip()
                       for l,k in zip(lines,['Prior exposure','Aids','Interpretation'])),'Incomplete baseline')
            files[person+'/baseline.txt'] = sha(data)
        fname = stage+'.csv'
        name = person+('/reader/' if stage=='grades' else '/after/')+fname
        raw = get(path/fname)
        files[person+'/'+fname] = sha(raw)
        answers[person] = valid(raw,checked(root/'packet'/name,trusted[name]),stage)
    record = dict(files=files,draw=draw_hash,previous=previous,stage=stage)
    path = root/(stage+'-receipt.json')
    if expected is None:
        record['sealed'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        data = (json.dumps(record,sort_keys=True,indent=2)+'\n').encode()
        with path.open('xb') as f:
            f.write(data)
        path.chmod(0o400)
        print(stage,'custodian SHA-256',sha(data))
    else:
        saved = json.loads(checked(path,expected))
        saved.pop('sealed')
        require(saved==record,'Returns changed after seal')
    return answers
def analyze(key,grades,guesses):
    def rekey(d):
        return [{k:d[p][c] for c,k in key['readers'][p].items()} for p in 'AB']
    results,checks = rekey(grades),rekey(guesses)
    kept = [(x,y) for x,y,t in key['pairs'] if all(q[k][0]=='NO' for k in (x,y) for q in checks)]
    out = dict(retained_pairs=len(kept),excluded_pairs=len(key['pairs'])-len(kept))
    if len(kept)<5:
        return dict(out,withheld=True)
    exact = 0
    unfixed = []
    extra = key['remaining_shift'][:]
    retained = {x for x,y in kept}
    extra.extend(key['shift'][x] for x,y,t in key['pairs'] if x not in retained)
    categories = ('both_confirm','both_challenge','split','any_unsure')
    for i,group in enumerate(['TARGET','CONTROL']):
        counts = Counter({name:0 for name in categories})
        for pair in kept:
            k = pair[i]
            a,b = (r[k] for r in results)
            delta = key['shift'][k]
            status = ('any_unsure' if 'UNSURE' in (a,b) else 'split' if a!=b
                      else 'both_confirm' if a==key['grades'][k] else 'both_challenge')
            counts[status]+=1
            if status=='both_challenge':
                exact+=delta
            if status!='both_confirm':
                unfixed.append(delta)
            for q in checks:
                for name,pred,truth in [('selection',q[k][1],group),
                                        ('direction',q[k][2],'NARROW' if delta<0 else 'WIDEN')]:
                    counts[name+('_unknown' if pred=='UNKNOWN' else '_correct' if pred==truth else '_wrong')]+=1
        out[group] = dict(counts)
    low,high = key['interval']
    def interval(shifts):
        return [low+sum(min(0,x) for x in shifts),high+sum(max(0,x) for x in shifts)]
    return dict(out,original=[low,high],joint_reversals=[low+exact,high+exact],
                open_challenges=interval(unfixed),also_open_unexamined=interval(unfixed+extra))
def run(stage,root,draw,proofs):
    require(len(proofs)==['grades','guesses','report'].index(stage),'Wrong receipt count')
    g = read_stage(root,'grades',draw,None,proofs[0] if proofs else None)
    if stage=='grades':
        return
    q = read_stage(root,'guesses',draw,proofs[0],proofs[1] if len(proofs)==2 else None)
    if stage=='report':
        trusted = json.loads(checked(root/'draw.json',draw))['files']['key.json']
        key = json.loads(checked(root/'packet/key.json',trusted))
        return analyze(key,g,q)
if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['grades','guesses','report'])
    p.add_argument('root',type=Path)
    p.add_argument('draw')
    p.add_argument('proofs',nargs='*')
    a = p.parse_args()
    result = run(a.stage,a.root,a.draw,a.proofs)
    if result:
        print(json.dumps(result,indent=2))
