"""Temporary fault injection against an independent verifier. Run python mutate.py REPO CACHE."""
import csv
import copy
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
root, upstream = map(Path,sys.argv[1:])
sys.dont_write_bytecode=True
spec = spec_from_file_location("verify", root/"verify.py")
mod = module_from_spec(spec)
spec.loader.exec_module(mod)
checked=[]
with TemporaryDirectory() as tmp:
    t = Path(tmp)
    for f in ("data","results"):
        shutil.copytree(root/f,t/f)
    shutil.copy2(root/"sources.json", t/"sources.json")
    if mod.verify(t,upstream)["archive_files_checked"] != 9: raise ValueError("baseline")
    def reject(name, cache=None):
        try:
            mod.verify(t, cache)
        except (ValueError,KeyError,IndexError,StopIteration) as err:
            checked.append((name,str(err)))
        else:
            raise AssertionError(f"Undetected mutation: {name}")

    def altered_csv(fname):
        return list(csv.reader((root/fname).open()))
    def write(fname,lines):
        with (t/fname).open("w",newline="") as f:
            csv.writer(f,lineterminator="\n").writerows(lines)
    def restore(fname):
        shutil.copy2(root/fname,t/fname)

    p="results/contrasts.csv"
    for i in range(1,97):
        c=altered_csv(p)
        j=4 + (i-1)%15
        c[i][j]=str(float(c[i][j]) + 1 if j not in (8,11,16,17) else float(c[i][j]) + .000001)
        write(p,c)
        reject(f"contrast {i} column {c[0][j]}")
    c=altered_csv(p)
    write(p,c[:-1]);reject("deleted comparison")
    write(p,c[:-1]+[c[1]]);reject("replace comparison with duplicate")
    c[1],c[2]=c[2],c[1]
    write(p,c);reject("order changed")
    restore(p)
    p="results/queue.csv"
    for i in range(1,14):
        c=altered_csv(p)
        c[i][0]="case0001"
        write(p,c)
        reject(f"queued ID {i}")
    c=altered_csv(p)
    c[1][7]="1"
    write(p,c);reject("queue author label changed")
    write(p,c[:-1]);reject("queue truncated")
    restore(p)
    p="data/cases.csv"
    for j in range(10):
        c=altered_csv(p)
        c[3][j] = "1" if c[3][j] != "1" else "0"
        write(p,c)
        (t/"data/cases.sha256").write_text(sha256((t/p).read_bytes()).hexdigest()+"  data/cases.csv\n")
        reject("forged ledger and receipt "+c[0][j])
    restore(p)
    reject("receipt only")
    restore("data/cases.sha256")
    p="results/summary.json"
    baseline=json.load((root/p).open())
    def leaves(obj,path=()):
        if isinstance(obj,(dict,list)):
            for k in (obj if isinstance(obj,dict) else range(len(obj))):
                yield from leaves(obj[k],path+(k,))
        else:
            yield path
    for path in leaves(baseline):
        obj=copy.deepcopy(baseline)
        current=obj
        for k in path[:-1]:
            current=current[k]
        k=path[-1]
        current[k] += "?" if isinstance(current[k],str) else .000000000001 if isinstance(current[k],float) else 1
        (t/p).write_text(json.dumps(obj))
        reject("summary "+".".join(map(str,path)))
    obj=copy.deepcopy(baseline)
    obj["low"]["completion_counts_by_margin"]["2"]=True
    (t/p).write_text(json.dumps(obj)); reject("true for 1")
    restore(p)
    sources=json.loads((root/"sources.json").read_text())
    testcache=t/"cache"
    for k in sources["sha256"]:
        rel=Path(sources["path"])/k
        dest=testcache/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(upstream/rel,dest)
    for k in sources["sha256"]:
        rel=Path(sources["path"])/k
        dest=testcache/rel
        with dest.open('ab') as f: f.write(b' ')
        reject("modified source "+k,testcache)
        forged=copy.deepcopy(sources)
        forged["sha256"][k]=sha256(dest.read_bytes()).hexdigest()
        (t/"sources.json").write_text(json.dumps(forged))
        reject("modified source and pin "+k,testcache)
        restore("sources.json")
        shutil.copy2(upstream/rel,dest)
    if not mod.verify(t,testcache)["verified"]: raise ValueError("restoration")
print(json.dumps(dict(tests=len(checked),mutations_rejected=checked),indent=2))
