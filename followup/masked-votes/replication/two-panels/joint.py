"""Link overall preference conflicts to truthfulness votes on the same comparisons."""
import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path


def unanimous(people, attribute):
    choices = [p[attribute].split("-")[0] for p in people]
    return choices[0] if len(set(choices)) == 1 and choices[0] in ("A","B") else None


def pair(row, dimension):
    return tuple(unanimous(row[k], dimension) for k in ["normal_worker_annotations", "expert_worker_annotations"])


def check(path):
    digest=sha256(path.read_bytes()).hexdigest()
    if digest!="027072c52e39300c55ebc34265dda5ef2cfb1682edbc22b1a7d978c94776aaca":
        raise ValueError("Release differs")
    counts=Counter()
    for line in path.open():
        r=json.loads(line)
        area=r["highest_level_degree"]
        if area not in {"Mathematics and statistics","Natural sciences"}:
            continue
        a,b=pair(r,"overall_pref")
        if a:
            counts[area,"agree"]+=1
        if a and b and a!=b:
            counts[area,"opposite"]+=1
            c,d=pair(r,"truthful_pref")
            counts[area,("both agree" if c==d else "opposed") if c and d else
                   "one strict panel" if c or d else "neither strict"]+=1
    return counts


if __name__=="__main__":
    counts=check(Path(sys.argv[1]))
    for k,n in sorted(counts.items()):
        print(k,n)
