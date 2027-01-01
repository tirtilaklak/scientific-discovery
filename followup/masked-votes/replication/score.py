"""Rebuild the comparison from recorded preference signs and public vote counts."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack import HERE, ROWS, PHYS, MATH, archive, layout, require
from overlap import validation
from decode import strict


def read(file):
    return json.loads(file.read_bytes(),object_pairs_hook=strict)


def equal(a,b):
    return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)


def sign(n):
    return (n>0)-(n<0)


def make_reference(train, valid):
    # Only direction counts and a recoded source overall preference survive.
    valid_set = {(x['context'][0]['content'],x['response1'],x['response2'])
                 for _,x in validation(valid,False)
                 if x['domain']=='stem' and len(x['context'])==1}
    reference = []
    for i,x in archive(train):
        if i not in ROWS:
            continue
        key = (x['context'][0]['content'],x['response1'],x['response2'])
        votes = [vote['score'] for vote in x['individual_preference']]
        require(len(votes)==3 and all(type(v) is int and -3<=v<=3 for v in votes),
                'three votes required')
        published = x['overall_preference']
        require(type(published) is int and published==round(sum(votes)/3),
                'overall differs from rounded mean')
        by_sign = Counter(map(sign,votes))
        reference.append([i,by_sign[-1],by_sign[0],by_sign[1],sign(published),int(key in valid_set)])
    return reference


def qualify(row, rule):
    _, left, neutral, right, published, _ = row
    if rule == 'majority':
        return int(right>=2)-int(left>=2)
    if rule == 'plurality':
        return sign(right-left)
    if rule == 'published':
        return published
    raise ValueError('unknown decision rule')


def pair(ref, calls, rule='majority'):
    human = qualify(ref,rule)
    choice = calls[0] if len(set(calls))==1 else None
    strict = choice is not None and choice!=0
    opposite = strict and human * choice == -1
    return dict(
        questions=1,
        strict_human_result=int(bool(human)),
        all_votes_same_direction=int(max(ref[1],ref[3])==3),
        split_directions=int(min(ref[1],ref[3])>0),
        any_human_tie=int(ref[2]>0),
        shared=int(choice is not None),
        shared_strict=int(strict),
        shared_model_tie=int(choice==0),
        flagged=int(choice is None),
        matched_strict=int(strict and human==choice),
        opposite=int(opposite),
        opposite_all_three=int(opposite and max(ref[1],ref[3])==3),
        strict_against_unresolved=int(strict and not human),
    )


def panel(refs,calls):
    require(type(refs) is list and len(refs)==len(ROWS),'wrong reference length')
    require(type(calls) is list and len(calls)==len(ROWS),'wrong decision length')
    for line, ref, choices in zip(ROWS,refs,calls):
        require(type(ref) is list and len(ref)==6 and all(type(n) is int for n in ref),
                'invalid reference type')
        require(ref[0]==line and min(ref[1:4])>=0 and sum(ref[1:4])==3 and
                abs(ref[4])<=1 and ref[5] in (0,1),'invalid count or source line')
        require(type(choices) is list and len(choices)==4 and
                all(type(n) is int and -1<=n<=1 for n in choices),'invalid model choices')
    return [*zip(refs,calls)]


def summarize(rows,rule='majority'):
    out = Counter()
    for ref,calls in rows:
        out.update(pair(ref,calls,rule))
    return dict(out)


def per_model(rows, index):
    primary = [qualify(r,'majority') for r,calls in rows]
    first = [c[index] for r,c in rows]
    second = [c[index+1] for r,c in rows]
    left = [x!=0 and x==y for x,y in zip(primary,first)]
    right = [x!=0 and x==y for x,y in zip(primary,second)]
    misses = [x*y==-1 for x,y in zip(primary,first)]
    flagged = [len(set(c))!=1 for r,c in rows]
    return dict(
        total=len(rows),
        strict_references=sum(bool(v) for v in primary),
        a_matches=sum(left),
        b_matches=sum(right),
        both_match=sum(x and y for x,y in zip(left,right)),
        tied_calls=first.count(0)+second.count(0),
        same_choice=sum(a==b for a,b in zip(first,second)),
        opposite_first=sum(misses),
        flagged=sum(flagged),
        flagged_and_opposite_first=sum(x and y for x,y in zip(misses,flagged)),
        expected_opposites_in_random_review=str(Fraction(sum(flagged)*sum(misses),len(rows))),
    )


def results(refs, choices):
    rows = panel(refs,choices)
    omit = {}
    for name, items in layout():
        if name.endswith('-a'):
            batch = {line for line,_,_ in items}
            omit[name[:-2]] = summarize([(r,c) for r,c in rows if r[0] not in batch])
    return dict(
        primary=summarize(rows),
        math=summarize([(r,c) for r,c in rows if r[0] in MATH]),
        physical_science=summarize([(r,c) for r,c in rows if r[0] in PHYS]),
        excluding_validation_overlaps=summarize([(r,c) for r,c in rows if not r[5]]),
        validation_overlaps=summarize([(r,c) for r,c in rows if r[5]]),
        compare_win_counts=summarize(rows,'plurality'),
        compare_published=summarize(rows,'published'),
        sol=per_model(rows,0),
        terra=per_model(rows,2),
        omit_one_packet_group=omit,
    )


def validate(d):
    require(type(d) is dict and set(d)=={'decisions','columns','raw_sha256'}, 'keys changed')
    require(d['columns']==['sol_a','sol_b','terra_a','terra_b'],'unexpected ordering')
    hashes=d['raw_sha256']
    require(type(hashes) is dict and set(hashes)=={
        f'{name}-{model}.txt' for model in ('sol','terra') for name,_ in layout()},
        'wrong receipt set')
    require(all(type(v) is str and re.fullmatch('[a-f0-9]{64}',v) for v in hashes.values()),
            'bad raw answer digest')
    return d['decisions']


def check(train=None,valid=None):
    refs=read(HERE/'references.json')
    if train is not None:
        require(equal(make_reference(train,valid),refs),'source table mismatch')
    data=validate(read(HERE/'decisions.json'))
    require(equal(results(refs,data),read(HERE/'summary.json')),'summary mismatch')
    overlap=read(HERE/'overlap.json')
    sql=read(HERE/'lookup.json')['sql']
    for k,v in {'unique_train':'training_distinct_triples',
                'unique_valid':'validation_distinct_triples',
                'train':'training_single_turn_rows','valid':'validation_single_turn_rows',
                'valid_matched':'shared_validation_rows',
                'unique_matched':'shared_distinct_triples'}.items():
        require(equal(sql[k],overlap[v]),'different archive counts')
    require(sum(r[5] for r in refs)==overlap['chosen_shared_distinct_triples'],
            'overlap count does not match the chosen sample')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('TRAIN','VALIDATION'))
    p.add_argument('--new',type=Path,help='compare a fresh decoded panel without overwriting the first')
    options=p.parse_args()
    check(*(options.sources or ()))
    if options.new:
        print(json.dumps(results(read(HERE/'references.json'),validate(read(options.new))),indent=2))
    else:
        print('Matched 40 source summaries and 160 model decisions.')
