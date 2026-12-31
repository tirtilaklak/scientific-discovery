"""Rebuild the anonymous triple counts from the two pinned public archives."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
import json
from urllib.request import urlopen

MAYNEZ = ('google-research-datasets/xsum_hallucination_annotations/'
          '4abdbb2c807cb93c1df1188a1992d20a55cdcc34/hallucination_annotations_xsum_summaries.csv',
          'fa7fb66a36cc0f32ede4135985d0d65591dc2a8d21103a0bacd0583d77d4c8ea')
FRANK = ('artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data/human_annotations_sentence.json',
         'a17c6fb1f66b14e3f2d2c11fa9037839a34fa6c3f4ac3932c1da6a4771ec111f')
X = ('BERTS2S', 'PtGen', 'TConvS2S', 'TranS2S')
CNN = ('bart', 'bert_sum', 'bus', 'pgn', 's2s')


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(source):
    name, digest = source
    with urlopen('https://raw.githubusercontent.com/' + name, timeout=60) as stream:
        data = stream.read()
    check(sha256(data).hexdigest() == digest, 'source changed ' + name)
    return data.decode()


def maynez(data):
    labels, text = defaultdict(set), {}
    for row in csv.DictReader(StringIO(data, newline='')):
        k = row['bbcid'], row['system']
        if k[1] == 'Gold':
            continue
        flag = row['hallucination_type']
        check(k[1] in X and flag in ('NULL', 'intrinsic', 'extrinsic'), 'unknown span')
        check(text.setdefault(k, row['summary']) == row['summary'], 'mixed texts')
        labels[k, row['worker_id']].add(int(flag == 'NULL'))
    ids = {i for i, m in text}
    counts = Counter(len(labels[k, f'wid_{j}']) for k in text for j in range(3))
    check(len(text) == 2000 and len(ids) == 500 and counts == {0: 1, 1: 5989, 2: 10},
          'unexpected missing or contradictory annotations')
    valid = {i for i in ids if all(len(labels[(i, m), f'wid_{j}']) == 1
                                  for m in X for j in range(3))}
    check(len(valid) == 489, 'incomplete XSum panel')
    votes = {k: tuple(next(iter(labels[k, f'wid_{j}'])) for j in range(3))
             for k in text if k[0] in valid}
    return votes, text


def frank(data):
    votes, text = {}, {}
    readers = [f'annotator_{j}' for j in range(3)]
    for d in json.loads(data):
        if d['split'] != 'test':
            continue
        k = d['hash'], d['model_name']
        check(k[1] in X + CNN and k not in text, 'invalid model or duplicate')
        sentences = d['summary_sentences_annotations']
        check(len(sentences) == len(d['summary_sentences']) > 0, 'bad sentence count')
        for s in sentences:
            check(sorted(s) == readers and all(v and ('NoE' not in v or v == ['NoE'])
                                               for v in s.values()), 'ambiguous annotation')
        text[k] = d['summary']
        votes[k] = tuple(int(all(s[r] == ['NoE'] for s in sentences)) for r in readers)
    for group in (X, CNN):
        ids = {i for i, m in votes if m in group}
        check(len(ids) == 175 and all((i, m) in votes for i in ids for m in group),
              'incomplete FRANK panel')
    return votes, text


def counts():
    a, original = maynez(read(MAYNEZ))
    b, new = frank(read(FRANK))
    shared = {k for k in new if k[1] in X}
    check(len(shared) == 700 and all(new[k] == original[k] for k in shared),
          'mismatched cross-study summary')
    paired = shared & set(a)
    for name, systems, keys in [('Maynez', X, set(a)), ('FRANK-XSum', X, shared),
                                ('FRANK-CNN', CNN, set(b) - shared), ('linked', X, paired)]:
        for ref in range(3):
            first, second = [j for j in range(3) if j != ref]
            for model in systems:
                c = Counter()
                for key in keys:
                    if key[1] != model:
                        continue
                    pair = a[key] if name in ('Maynez', 'linked') else b[key]
                    vote = int(sum(b[key]) >= 2) if name == 'linked' else pair[ref]
                    c[4 * pair[first] + 2 * pair[second] + vote] += 1
                yield dict(panel=name, omitted=ref, model=model,
                           **{f'n{i:03b}': c[i] for i in range(8)})
