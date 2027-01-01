"""Verify the two allocation optima by attainable-count bitsets."""
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from pack import HERE, require


def attainable(rows, unique):
    # A training-only context with several scores is allowed to split into
    # individual singletons in this relaxation. It can only increase the maximum.
    labels = range(-3,4)
    target = {s:sum(n*v.count(s) for t,v,n in rows) for s in labels}
    cross = [(t+v,len(v)) for t,v,n in rows if v and len(set(t+v))>1 for _ in range(n)]
    width = sum(target.values())+1
    enc = {}
    for s in labels:
        mask = [1]+[0]*target[s]
        for t,v,n in rows:
            if s not in t+v:
                continue
            multi = len(set(t+v))>1
            if multi and v:
                continue
            if multi:
                n *= t.count(s)
                weight,retained = 1,0
            else:
                weight,retained=len(t+v),len(v)
            if unique and weight>1:
                continue
            for _ in range(n):
                for slot in range(target[s],weight-1,-1):
                    mask[slot] |= mask[slot-weight] << (retained*width+1)
        for room,bits in enumerate(mask):
            if bits:
                enc[s,room]=bits.bit_length()-1
    values=[]
    for n in range(1 if unique else len(cross)+1):
        for subset in combinations(cross,n):
            counts={s:target[s]-sum(ss.count(s) for ss,k in subset) for s in labels}
            if any((s,k) not in enc for s,k in counts.items()):
                continue
            values.append(sum(enc[s,k] for s,k in counts.items())+
                          sum(kept*width+1 for ss,kept in subset))
    require(values,'no attainable allocation')
    return divmod(max(values),width)


def check():
    hist=json.loads((HERE/'contexts.json').read_bytes())
    totals=json.loads((HERE/'repair.json').read_bytes())
    for cell in ('single','longer'):
        for rule,unique in [('fewest_moves',False),('unique_validation',True)]:
            x=totals[cell][rule]
            require(attainable(hist[cell],unique)==
                    (x['retained_validation_rows'],x['validation_contexts']),
                    'upper bound differs from the assignment')


if __name__=='__main__':
    check()
    print('Both exact assignments meet the relaxed upper bounds.')
