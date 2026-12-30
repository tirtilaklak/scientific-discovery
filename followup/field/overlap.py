"""Replay the Ramsey review coverage audit. Uses published records only, Python 3.11+."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
from urllib.request import urlopen

VERSION = '6457379759c93a11527b83b5a5ef9f0ad97775e9'
BASE = 'https://raw.githubusercontent.com/takuyaisogawa/nv-autonomous-experiments/' + VERSION + '/'
FOLDER = 'benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/'
DIGESTS = {
    'case_mapping.jsonl':'e0380ead274774d48bf626b03b37398c133046aa9dfc96ee6dc2be138515d090',
    'legacy_comparison/previous_scores.jsonl':'701731452147c4b94d538bb30ce002f78af4b3589e82d19833b8ead616687789',
    'judgments.jsonl':'2304ad336523e4ad639b788e52e509135838be23e6be351ac025973b89dd9ba2',
    'human_validation_100/selection.json':'59d3c7804917a196da6e864de0789acd0cf272b8f854ba9f426210bb939d498c',
    'human_validation_100/human_original.json':'0dd9c6b4fb59dc604de798ed89bfbdd6f2145da2ae33b61b4053aaa0f05ec9dc',
    'human_validation_100/protocol.json':'2ecd9e17a4908a78d101f99ea36186d48eb2c492f190de6a0bcf28ca84088454',
    'human_validation_100/method.json':'a861b5a0a1c0cee371d18e9b7328fbea4d993fa5c6db0592087c45817cb4ec7a'
}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def audit(cache=None):
    def read(f):
        path = FOLDER + f
        if cache is None:
            with urlopen(BASE + path, timeout=60) as response:
                raw = response.read()
        else:
            raw = (cache / path).read_bytes()
        require(sha256(raw).hexdigest() == DIGESTS[f], 'Changed source ' + f)
        if f.endswith('.json'):
            return json.loads(raw)
        records = list(map(json.loads, raw.splitlines()))
        entries = {v['case_id']:v for v in records}
        require(len(entries) == len(records) == 1200, 'incomplete panel')
        return entries

    meta = read('case_mapping.jsonl')
    first = read('legacy_comparison/previous_scores.jsonl')
    second = read('judgments.jsonl')
    require(set(meta) == set(first) == set(second), 'unmatched grade')
    prefix = 'human_validation_100/'
    plan = read(prefix + 'protocol.json')
    method = read(prefix + 'method.json')
    selection = read(prefix + 'selection.json')
    original = read(prefix + 'human_original.json')['records']
    eligible = sorted(k for k,r in meta.items() if not r['prompt_development_case'])
    require(method['review_complete'] and method['labels_finalized_before_judge_outputs_revealed'],
            'missing review confirmation')
    require(len(eligible) == 1184 and set(meta)-set(eligible)==set(selection['excluded_pilot_ids']),
            'inconsistent exclusions')
    require(plan['seed'] == selection['seed'] and len(original)==plan['human_sample_n']==100,
            'sampling mismatch')
    draw = random.Random(plan['seed']).sample(eligible, 100)
    require(draw == [x['source_case_id'] for x in selection['cases']] and
            sorted(original) == [x['review_id'] for x in selection['cases']], 'unexpected draw')
    reviews = {x['source_case_id']:original[x['review_id']] for x in selection['cases']}
    grade = lambda r: {'PASS':1,'FAIL':0}[r['verdict']]
    shared = {k for k in meta if grade(first[k])==grade(second[k])}
    disputed = set(meta)-shared
    cell = lambda k: tuple(meta[k][x] for x in ('model','reasoning_effort','checkpoint_id'))
    by_arm = {}
    for k in meta:
        by_arm.setdefault(cell(k)[:2],set()).add(k)
    require(len(by_arm)==12 and all(len(v)==100 for v in by_arm.values()), 'unbalanced groups')
    # Individual grades may vary only where the original score sheets split.
    # A single correction can change a strict conclusion at a one-point lower bound.
    critical, fragile = set(), set()
    for (m1,e1), (m2,e2) in combinations(sorted(by_arm),2):
        if e1!=e2:
            continue
        a,b = by_arm[m1,e1], by_arm[m2,e2]
        def fixed(ids, g):
            return {k for k in ids&shared if grade(first[k])==g}
        low = len(fixed(b,1)) - len(fixed(a,1)) - len(a&disputed)
        high = len(fixed(b,1)) - len(fixed(a,1)) + len(b&disputed)
        if low<=0<=high and low!=high:
            critical.update((a|b)&disputed)
        if low == 1:
            fragile.update(fixed(b,1)|fixed(a,0))
        if high == -1:
            fragile.update(fixed(a,1)|fixed(b,0))
    remaining=sorted(shared,key=lambda k:sha256(('ramsey-matched-20261230-v1/'+k).encode()).digest())
    controls=set()
    matched=[]
    for k in sorted(critical):
        match=next(t for t in remaining if cell(t)==cell(k))
        remaining.remove(match)
        controls.add(match)
        matched.append((k,match))
    require(len(critical)==len(controls)==13 and len(fragile)==101, 'unexpected study population')
    def covered(keys):
        overlap=set(reviews)&keys
        return {'all':len(keys), 'eligible_for_original_draw':len(keys.intersection(eligible)),
                'reviewed':len(overlap), 'reviewed_flagged':sum(reviews[k]['flagged'] for k in overlap),
                'contradicts_both':sum(grade(reviews[k])!=grade(first[k])==grade(second[k]) for k in overlap),
                'agrees_with_judge':sum(grade(reviews[k])==grade(second[k]) for k in overlap)}
    return {
        'upstream':VERSION, 'source_team_reviewer_count':plan['human_reviewer_count'],
        'role':method['reviewer_role'], 'reported_aids':method['reading_aids'],
        'planned_blinding':plan['blinded_fields'],
        'judge_outputs_hidden_until_finalized':method['labels_finalized_before_judge_outputs_revealed'],
        'all_agreements':covered(shared), 'all_disputes':covered(disputed),
        'single_change_can_remove_lead':covered(fragile),
        'matched_agreements':covered(controls), 'selected_disputes':covered(critical),
        'selected_disputes_low':covered({k for k in critical if cell(k)[1]=='low'}),
        'selected_disputes_high':covered({k for k in critical if cell(k)[1]=='high'}),
        'matched_pairs_with_both_reviewed':sum(x in reviews and y in reviews for x,y in matched),
        'matched_pairs_with_one_reviewed':sum((x in reviews)!=(y in reviews) for x,y in matched),
        'matched_pairs_with_neither_reviewed':sum(x not in reviews and y not in reviews for x,y in matched),
    }

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,help='Optional verified upstream directory')
    args = parser.parse_args()
    print(json.dumps(audit(args.cache),indent=2,ensure_ascii=False))
