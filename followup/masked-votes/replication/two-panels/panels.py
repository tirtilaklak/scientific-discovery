"""Recount public MultiPref votes. No prompt text, answers or rater keys are emitted."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

DIGEST = "027072c52e39300c55ebc34265dda5ef2cfb1682edbc22b1a7d978c94776aaca"
FIELDS = ["normal_worker_annotations", "expert_worker_annotations"]
AREAS = {"Mathematics and statistics":"math", "Natural sciences":"science"}


def decode(s):
    if s == "Tie":
        return 0
    for i, label in [(-1,"A"), (1,"B")]:
        if s in (label+"-is-slightly-better", label+"-is-clearly-better"):
            return i
    raise ValueError("Unexpected rating")


def category(v):
    a,b=v
    if a==b and a:
        return "agree"
    if a==b:
        return "two_ties"
    if not a or not b:
        return "one_tie"
    return "split"


def panel(tab, field, reverse):
    totals=Counter()
    for row in tab:
        a,b=([decode(x[field]) for x in row[k]] for k in FIELDS[::(-1 if reverse else 1)])
        totals["pairs"]+=1
        totals[category(a)]+=1
        if category(a)=="agree":
            how=("same" if a==b else "opposite") if category(b)=="agree" else "other"
            totals[how]+=1
    if totals["agree"] != sum(totals[k] for k in ["same","opposite","other"]):
        raise ValueError("Bad cross-tabulation")
    return [totals[k] for k in ["pairs","agree","same","opposite","other","two_ties","one_tie","split"]]


def compute(file):
    raw=Path(file).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("Unexpected release")
    records=[json.loads(x) for x in raw.splitlines()]
    if len(records)!=10461 or len({r["comparison_id"] for r in records})!=len(records):
        raise ValueError("Check comparison keys")
    yield ["area","subset","dimension","screen","pairs","agree","same","opposite","other","two_ties","one_tie","split","non_distinct_ids","recorded_seconds"]
    for area,label in AREAS.items():
        all_rows=[r for r in records if r["highest_level_degree"]==area]
        by_prompt={}
        distinct=[]
        for r in sorted(all_rows,key=lambda row:row["comparison_id"]):
            if any(len(r[k])!=2 for k in FIELDS):
                raise ValueError("Expected exactly two submitted ratings per group")
            by_prompt.setdefault(r["prompt_id"],r)
            ids=[p["evaluator"] for k in FIELDS for p in r[k]]
            if all(ids) and len(set(ids))==4:
                distinct.append(r)
        clean={r["comparison_id"] for r in distinct}
        for name,rows in [("all",all_rows),("one_per_prompt",list(by_prompt.values())),("distinct",distinct)]:
            secs=[p["time_spent"] for r in rows for k in FIELDS for p in r[k]]
            time=sum(secs) if all(type(t) is int and 0<t<86400 for t in secs) else "withheld"
            for dim in ["overall_pref","truthful_pref"]:
                for reverse in [False,True]:
                    yield [label,name,dim,"routed" if reverse else "general",
                           *panel(rows,dim,reverse),sum(r["comparison_id"] not in clean for r in rows),time]


if __name__=="__main__":
    csv.writer(sys.stdout, lineterminator="\n").writerows(compute(sys.argv[1]))
