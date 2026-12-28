"""Offline release checks. Requires no previous logs or CI access."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import shutil

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'paper')]
from generate import generate, pair_keys
from audit import check

def one_record(pairs):
    obj=dict(pairs)
    check(len(obj)==len(pairs),'duplicate JSON field')
    return obj

def clean_json(b):
    return json.loads(b,object_pairs_hook=one_record)

def compare(raw,expected):
    obj=clean_json(raw)
    pair_keys(obj)
    check(raw==expected,'changed bound evidence')

def enumeration(raw):
    val=clean_json(raw)
    rows=val['contrasts']
    expected={(r['scenario'],r['effort'],r['left'],r['right'])
              for r in csv.DictReader((ROOT/'results/contrasts.csv').open())}
    keys=[(v['scenario'],v['effort'],*v['models']) for v in rows]
    check(set(keys)==expected and len(keys)==len(expected)==96,'contrast keys')
    for row in rows:
        check(row['completions']==sum(row[k] for k in ['lhs','rhs','tie'])==2**row['free'],'completion')
    check(sum(r['completions'] for r in rows)==val['total_assignments_across_contrasts']==112438,'total')

def reject(fn,blob):
    try:
        fn(blob)
    except (ValueError,KeyError):
        return
    raise RuntimeError('Altered evidence accepted')

def main():
    pdf=(ROOT/'paper/paper.pdf').read_bytes()
    check(pdf.startswith(b'%PDF-') and pdf.rstrip().endswith(b'%%EOF'),'PDF envelope')
    for name,expected in generate().items():
        check((ROOT/'paper'/name).read_bytes()==expected,'regeneration '+name)
    expected=(ROOT/'paper/bounds.json').read_bytes()
    bounds=lambda raw: compare(raw,expected)
    bounds(expected)
    reject(bounds,b'')
    reject(bounds,expected[:-5])
    for key in ['comparisons','adjacent_effort']:
        for action in ['missing','duplicate','empty']:
            obj=clean_json(expected)
            if action=='missing':
                obj[key].pop()
            if action=='duplicate':
                obj[key][-1]=obj[key][0]
            if action=='empty':
                obj[key][0]['by_response']=[]
            reject(bounds,json.dumps(obj).encode())
    raw=(ROOT/'tests/enum.json').read_bytes()
    enumeration(raw)
    fresh=subprocess.check_output([sys.executable,'-B','-O',str(ROOT/'tests/enumerate_completions.py'),str(ROOT)])
    check(raw==fresh,'enumeration changed')
    for n in (0,95):
        obj=clean_json(raw)
        del obj['contrasts'][n:]
        reject(enumeration,json.dumps(obj))
    obj=clean_json(raw)
    obj['contrasts'][1]=obj['contrasts'][0]
    reject(enumeration,json.dumps(obj))
    with TemporaryDirectory() as tmp:
        scratch=Path(tmp)
        shutil.copytree(ROOT/'data',scratch/'data')
        shutil.copytree(ROOT/'results',scratch/'results')
        path=scratch/'results/contrasts.csv'
        lines=path.read_bytes().splitlines(keepends=True)
        path.write_bytes(b''.join(lines[:-1]+[lines[-2]]))
        failed=subprocess.run([sys.executable,'-B','-O',str(ROOT/'tests/enumerate_completions.py'),str(scratch)],
                              capture_output=True)
        check(failed.returncode!=0 and b'comparison identities' in failed.stderr,'missing-pair control')
    print('Recomputed and checked complete evidence. Rejected 12 corruptions under optimized Python.')

if __name__=='__main__':
    main()
