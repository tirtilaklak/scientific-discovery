"""Check whether vote directions, strengths and complete annotations coincide."""
from collections import Counter
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from pack import HERE, ROWS, archive, digest, require
from score import read, validate, pair, panel, equal, summarize


def aggregate(items):
    records=[x for _,votes in items for x in votes]
    return dict(cases=len(items),scores=len(records),
                distinct_annotations=len({r[1] for r in records}),
                distinct_explanations=len({r[2] for r in records}),
                repeated_annotation_within_pair=sum(len({r[1] for r in votes})<3
                                                    for _, votes in items),
                equal_strength_and_direction=sum(len({r[0] for r in votes})==1
                                                 for _,votes in items))


def audit(path):
    rows=panel(read(HERE/'references.json'),validate(read(HERE/'decisions.json')))
    opposite={r[0] for r,c in rows if pair(r,c)['opposite']}
    items=[]
    for i,row in archive(path):
        if i not in ROWS:
            continue
        annotations=row['individual_preference']
        require(len(annotations)==3,'wrong annotation count')
        votes=[(v['score'],digest(json.dumps(v,sort_keys=True).encode()),
                digest(v['reasoning'].encode())) for v in annotations]
        items.append((i,votes))
    repeats={i for i,votes in items if len({v[1] for v in votes})<3}
    return dict(all_cases=aggregate(items),
                excluding_repeated=summarize([(r,c) for r,c in rows if r[0] not in repeats]),
                excluding_repeated_and_shared=summarize([(r,c) for r,c in rows
                                                         if r[0] not in repeats and not r[5]]),
                opposite_cases=aggregate([(i,votes) for i,votes in items if i in opposite]))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('train',type=Path)
    a=cli.parse_args()
    require(equal(audit(a.train),read(HERE/'votes.json')), 'vote counts changed')
    print('Matched vote profiles and duplicate counts.')
