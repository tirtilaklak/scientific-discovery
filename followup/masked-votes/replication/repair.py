"""Minimum reassignment with no shared STEM context and fixed score margins."""
import argparse
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from pack import HERE, archive, require
from overlap import validation

SCORES=tuple(range(-3,4))


def groups(train,valid):
    cases={'single':defaultdict(list),'longer':defaultdict(list)}
    for side, rows in [('train',archive(train)),('validation',validation(valid,False))]:
        for i, row in rows:
            if row['domain']!='stem':
                continue
            context=json.dumps(row['context'],sort_keys=True,ensure_ascii=False,separators=(',',':'))
            cell='single' if len(row['context'])==1 else 'longer'
            y=row['overall_preference']
            require(type(y) is int and y in SCORES,'unsupported score')
            cases[cell][context].append((side,i,y))
    return {cell:list(d.values()) for cell,d in cases.items()}


def shapes(group):
    return (tuple(sorted(y for s,i,y in group if s=='train')),
            tuple(sorted(y for s,i,y in group if s=='validation')))


def histogram(data):
    return {cell:[[list(t),list(v),n] for (t,v),n in sorted(Counter(
                shapes(g) for g in groups).items())] for cell,groups in data.items()}


def from_hist(hist):
    require(type(hist) is dict and set(hist)=={'single','longer'},'bad strata')
    data={}
    for cell,rows in hist.items():
        out=[]
        for t,v,n in rows:
            require(type(t) is list and type(v) is list and 1<=len(t)+len(v)<=7 and
                    all(type(y) is int and y in SCORES for y in t+v),'bad group')
            require(type(n) is int and 0<n<=5000 and len(out)+n<=5000,'bad count')
            for _ in range(n):
                out.append([('train',None,y) for y in t]+[('validation',None,y) for y in v])
        data[cell]=out
    require(histogram(data)==hist,'non-canonical histogram')
    return data


def solve(data,unique=False):
    """Choose validation groups. Maximize old validation rows retained, then contexts."""
    target=Counter()
    singletons=defaultdict(list)
    same=defaultdict(list)
    mixed=[]
    for i,g in enumerate(data):
        train,valid=shapes(g)
        target.update(valid)
        if not valid:
            if len(g)==1:
                singletons[train[0]].append(i)
            continue
        if unique and len(g)>1:
            continue
        if len(set(train+valid))>1:
            mixed.append(i)
        else:
            same[valid[0]].append(i)
    # A training-only, non-singleton group can always be replaced by distinct
    # training singletons with the same score counts. Verify this before pruning.
    require(all(len(singletons[y])>=target[y] for y in SCORES),'insufficient singletons')
    require(len(mixed)<=12,'too many heterogeneous groups for exact enumeration')
    choices={}
    for y in SCORES:
        # At every occupied size keep the most retained old rows, breaking ties
        # by number of chosen contexts. Process each original group only once.
        states={0:(0,())}
        for i in same[y]:
            old_count=len(shapes(data[i])[1])
            size=len(data[i])
            for used,(kept,picked) in list(states.items()):
                k=used+size
                if k>target[y]:
                    continue
                now=(kept+old_count,picked+(i,))
                prev=states.get(k)
                if prev is None or (now[0],len(now[1]))>(prev[0],len(prev[1])):
                    states[k]=now
        # Fill unoccupied places with training singletons of the required score.
        for room in range(target[y]+1):
            candidates=[]
            for used,(kept,picked) in states.items():
                if used<=room:
                    ids=picked+tuple(singletons[y][:room-used])
                    candidates.append((kept,len(ids),ids))
            choices[y,room]=max(candidates,key=lambda e:e[:2])
    best=None
    for bits in product((False,True),repeat=len(mixed)):
        ids=[i for i,bit in zip(mixed,bits) if bit]
        occupied=Counter(y for i in ids for s,n,y in data[i])
        if any(occupied[y]>target[y] for y in SCORES):
            continue
        held=sum(len(shapes(data[i])[1]) for i in ids)
        for y in SCORES:
            k,num,take=choices[y,target[y]-occupied[y]]
            held+=k
            ids.extend(take)
        if best is None or (held,len(ids))>best[:2]:
            best=(held,len(ids),set(ids))
    require(best is not None,'no feasible solution')
    kept,count,ids=best
    require(len(ids)==count,'repeated group')
    require(Counter(y for i in ids for s,n,y in data[i])==target,'margin drift')
    require(not unique or all(len(data[i])==1 for i in ids),'context reuse')
    dropped=sum(len(shapes(g)[1]) for i,g in enumerate(data) if i not in ids)
    added=sum(len(shapes(g)[0]) for i,g in enumerate(data) if i in ids)
    require(dropped==added==sum(target.values())-kept,'row count drift')
    return dict(moved_rows=dropped+added,in_each_direction=dropped,
                retained_validation_rows=kept,validation_contexts=count),ids


def compute(data,output=None):
    report={}
    assignments=[]
    for cell,gs in data.items():
        old=[shapes(g) for g in gs]
        row=dict(groups=len(gs),original_validation_rows=sum(len(v) for t,v in old),
                 original_validation_contexts=sum(bool(v) for t,v in old),
                 validation_rows_with_training_context=sum(len(v) for t,v in old if t),
                 shared_contexts=sum(bool(t and v) for t,v in old),
                 unseen_contexts=sum(bool(v and not t) for t,v in old),
                 validation_rows_without_training_context=sum(len(v) for t,v in old if not t))
        sets=[]
        for rule, unique in [('fewest_moves',False),('unique_validation',True)]:
            result,selected=solve(gs,unique)
            row[rule]=result
            sets.append(selected)
        report[cell]=row
        if output is not None:
            for i,g in enumerate(gs):
                for oldside,n,y in g:
                    assignments.append([oldside,n]+['validation' if i in s else 'train' for s in sets])
    if output is not None:
        with output.open('x',newline='',encoding='utf-8') as f:
            w=csv.writer(f)
            w.writerow(['original_split','line_number','fewest_moves','unique_validation'])
            w.writerows(sorted(assignments))
    return report


def run(train=None,valid=None,path=None):
    hist=json.loads((HERE/'contexts.json').read_bytes())
    data=from_hist(hist)
    if train is not None:
        data=groups(train,valid)
        require(histogram(data)==hist,'source histogram differs')
    require(path is None or train is not None,'assignments require source files')
    calc=compute(data)
    require(json.dumps(calc,sort_keys=True)==json.dumps(json.loads(
        (HERE/'repair.json').read_bytes()),sort_keys=True),'allocation totals differ')
    if path is not None:
        compute(data,path)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sources',type=Path,nargs=2,metavar=('TRAIN','VALIDATION'))
    cli.add_argument('--assignments',type=Path,help='write a NEW local CSV with source line assignments')
    a=cli.parse_args()
    run(*(a.sources or ()),path=a.assignments)
    print('Matched both split repairs and all score margins.')
