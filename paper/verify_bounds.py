"""Verify edition 2 of Which Model Leads When the Grades Change?

Requires Python >=3.9 and the 1,200-row ledger published with analysis v1.0.0.
No network access. Pass the CSV path on the command line, or place this file
under paper/ within the reproduction repository. Output is deterministic JSON.
"""
import csv
import hashlib
import itertools as it
import json
import math
from pathlib import Path
import sys
from collections import Counter, defaultdict
from fractions import Fraction

LEDGER = "6b04f1105c63bde818952f6a5d753ed3d9f1a7b97e3447df35ccbacc1c47aa61"
EFFORTS = ("low", "medium", "high", "xhigh")
MODELS = ("gpt-5.4", "gpt-5.5", "gpt-5.6-sol")
CPS = tuple(f"cp0{i}" for i in range(1,6))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def differences(rows, model):
    """Signed pass counts, one two-vector per response."""
    return [(r, (1 if r["model"] == model else -1) * int(r["manual"]),
                (1 if r["model"] == model else -1) * int(r["judge"])) for r in rows]


def blocks(triples, by):
    """Exact attainable support for any partition, by integer convolution."""
    groups = defaultdict(lambda:[0,0])
    for r, m, j in triples:
        key = tuple(r[k] for k in by)
        groups[key][0] += m
        groups[key][1] += j
    values = {0}
    for pair in groups.values():
        values = {s+x for s in values for x in pair}
    check(min(values)==sum(map(min,groups.values())), "lower bound")
    check(max(values)==sum(map(max,groups.values())), "upper bound")
    return sorted(values)


def by_enumeration(triples, omitted=None):
    cps = [c for c in CPS if c != omitted]
    totals = []
    for labels in it.product(["manual","judge"],repeat=len(cps)):
        use = dict(zip(cps, labels))
        totals.append(sum(m if use[r["checkpoint"]]=="manual" else j
                          for r,m,j in triples if r["checkpoint"] in use))
    return sorted(set(totals))


def compute(file):
    check(hashlib.sha256(file.read_bytes()).hexdigest()==LEDGER, "Unexpected ledger")
    with file.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    check(len(rows)==len({r["case_id"] for r in rows})==1200,"case count")
    counts = Counter((r["model"],r["effort"],r["checkpoint"]) for r in rows)
    check(counts==Counter({k:20 for k in it.product(MODELS,EFFORTS,CPS)}),"cells")
    report, involved = [],set()
    for e in EFFORTS:
        for a,b in it.combinations(MODELS,2):
            pair=[r for r in rows if r["model"] in (a,b) and r["effort"]==e]
            signed=differences(pair,b)
            global_set=blocks(signed,())
            checkpoint=blocks(signed,("checkpoint",))
            separate=blocks(signed,("case_id",))
            check(checkpoint==by_enumeration(signed),"checkpoint enumeration")
            check(set(global_set)<=set(checkpoint)<=set(separate),"nesting")
            check(separate==list(range(min(separate),max(separate)+1)),"no gaps")
            flips=[r["case_id"] for r,m,j in signed if m!=j]
            if min(separate)<=0<=max(separate):
                involved.update(flips)
            cp=[]
            for k in CPS:
                entries=[(m,j) for r,m,j in signed if r["checkpoint"]==k]
                cp.append([sum(m for m,j in entries),sum(j for m,j in entries)])
            check(sum(abs(m-j) for m,j in cp)==max(checkpoint)-min(checkpoint),"width")
            check(sum(m!=j for r,m,j in signed)==max(separate)-min(separate),"disputes")
            omissions=[]
            for k in CPS:
                rest=[t for t in signed if t[0]["checkpoint"]!=k]
                omissions.append([min(by_enumeration(signed,k)),min(blocks(rest,("case_id",)))])
            report.append(dict(effort=e,A=a,B=b,manual=sum(m for r,m,j in signed),
                               judge=sum(j for r,m,j in signed),per_checkpoint_MJ=cp,
                               by_checkpoint=checkpoint,by_response=separate,
                               omit_min_checkpoint_response=omissions))
    cp_lo=[min(p["by_checkpoint"]) for p in report]
    r_lo=[min(p["by_response"]) for p in report]
    worst=lambda r,i:min(k[i] for k in r["omit_min_checkpoint_response"])
    stability=dict(checkpoint=sum(x>0 for x in cp_lo),response=sum(x>0 for x in r_lo),
                   agreed_one=sum(x>1 for x in r_lo),
                   all_drops_checkpoint=sum(x>0 and worst(p,0)>0 for x,p in zip(cp_lo,report)),
                   all_drops_response=sum(x>0 and worst(p,1)>0 for x,p in zip(r_lo,report)))
    check(len(involved)==13,"review set")
    check((stability["checkpoint"],stability["response"],stability["agreed_one"],
           stability["all_drops_response"])==(11,10,9,7),"rank counts")
    check(report[0]["per_checkpoint_MJ"]==[[-1,-3],[4,0],[1,0],[0,0],[0,0]],"low")
    check(report[6]["by_checkpoint"]==[2,4] and report[6]["by_response"]==list(range(7)),"high")
    adjacent=[]
    for m in MODELS:
        for a,b in zip(EFFORTS,EFFORTS[1:]):
            signed=[]
            for r in rows:
                if r["model"]==m and r["effort"] in (a,b):
                    sign=1 if r["effort"]==b else -1
                    signed.append((r,sign*int(r["manual"]),sign*int(r["judge"])))
            by_cp=blocks(signed,("checkpoint",))
            check(by_cp==by_enumeration(signed), "adjacent enumeration")
            adjacent.append(dict(model=m,lower_effort=a,higher_effort=b,
                                 manual=sum(mg for r,mg,jg in signed),
                                 judge=sum(jg for r,mg,jg in signed),by_checkpoint=by_cp,
                                 by_response=blocks(signed,("case_id",))))
    check([min(t["by_response"]) for t in adjacent]==[3,2,1,5,0,6,16,9,-12],
          "adjacent comparisons")
    validation=Counter((r["manual"],r["judge"],r["review"]) for r in rows if r["review"])
    m=math.comb
    p=Fraction(sum(m(7,i)*m(1177,100-i) for i in range(4,8)),m(1184,100))
    return dict(stability=stability,validation={"".join(k):v for k,v in sorted(validation.items())},
                          p_at_least_four=float(p),review_set=sorted(involved),comparisons=report,adjacent_effort=adjacent)


if __name__=="__main__":
    file = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"data"/"cases.csv"
    print(json.dumps(compute(file),indent=2))
