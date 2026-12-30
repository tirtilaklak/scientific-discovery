"""Compare three equal-item review policies on archived SummEval judgments."""
import argparse
import csv
from hashlib import sha256
from itertools import combinations
import io
import json
from pathlib import Path
import random
import subprocess

HERE = Path(__file__).resolve().parent
URL = 'https://storage.googleapis.com/sfr-summarization-repo-research/model_annotations.aligned.jsonl'
DIGEST = 'f0d4166e0cdeb439b387c4449634b067b7e9f721b9ef4c2b722f6b7550d3d6ab'
METHODS = ('priority', 'splits', 'uniform')
BUDGETS = (26, 100, 400)
SEEDS = 50
FIELDS = ('correct', 'wrong', 'expert_tie_called_strict', 'open', 'tie', 'correct_tie')


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def panel(raw):
    check(sha256(raw).hexdigest() == DIGEST, 'Source bytes changed')
    records = {}
    for line in raw.splitlines():
        row = json.loads(line)
        key = (row['model_id'], row['id'])
        check(key not in records, 'Duplicate system and article')
        pair = []
        for col, n in [('turker_annotations', 5), ('expert_annotations', 3)]:
            scores = tuple(x['consistency'] for x in row[col])
            check(len(scores) == n and all(type(s) is int and 1 <= s <= 5 for s in scores),
                  'Incomplete or invalid consistency ratings')
            pair.append(scores)
        records[key] = pair
    systems = sorted({a for a, b in records})
    check(len(systems) == 16 and len({b for a, b in records}) == 100
          and len(records) == 1600, 'Unbalanced panel')
    rows = [records[k] for k in sorted(records)]
    return [systems.index(k[0]) for k in sorted(records)], rows


def grade(lo, hi, truth):
    correct = wrong = ties_as_strict = unknown = ties = exact_tie = 0
    for a, b in combinations(range(len(lo)), 2):
        if lo[a] > hi[b] or lo[b] > hi[a]:
            winner, loser = (a, b) if lo[a] > hi[b] else (b, a)
            if truth[winner] > truth[loser]:
                correct += 1
            else:
                wrong += 1
                ties_as_strict += truth[a] == truth[b]
        elif lo[a] == hi[a] == lo[b] == hi[b]:
            ties += 1
            exact_tie += truth[a] == truth[b]
        else:
            unknown += 1
    return (correct, wrong, ties_as_strict, unknown, ties, exact_tie)


def select(policy, queues, shared, lo, hi):
    """Choose a review without access to any unrevealed expert votes."""
    if policy == 'uniform':
        return shared.pop()
    if not any(queues):
        return shared.pop()
    choices = []
    for i, queue in enumerate(queues):
        if queue:
            # This system has positive width. An overlap includes a possible tie.
            weight = 0
            if policy == 'priority':
                weight = sum(lo[i] <= hi[j] and lo[j] <= hi[i]
                             for j in range(len(lo)) if i != j)
            choices.append((-weight, queue[-1], i))
    return queues[min(choices)[2]].pop()


def replay(model, low, high, reveal, method, order, limits, n):
    check(method in METHODS, 'Unknown policy')
    lo, hi = [0] * n, [0] * n
    queues, shared = [[] for _ in lo], []
    for pos in reversed(range(len(order))):
        k = order[pos]
        i = model[k]
        lo[i] += low[k]
        hi[i] += high[k]
        if method == 'uniform' or low[k] == high[k]:
            shared.append(pos)
        else:
            queues[i].append(pos)
    answers, asked = {}, []
    for step in range(1, max(limits) + 1):
        k = order[select(method, queues, shared, lo, hi)]
        x = reveal(k)
        check(x in (0, 1), 'Bad expert vote')
        asked.append(k)
        i = model[k]
        lo[i] += x - low[k]
        hi[i] += x - high[k]
        if step in limits:
            answers[step] = (lo[:], hi[:])
    check(len(set(asked)) == len(asked), 'Repeated query')
    return answers, asked


def counts(model, values, n=16):
    out = [0] * n
    for i, value in zip(model, values):
        out[i] += value
    return out


def evaluate(raw):
    model, panel_rows = panel(raw)
    output = []
    orders = []
    for seed in range(SEEDS):
        order = list(range(len(model)))
        random.Random(seed).shuffle(order)
        orders.append(order)
    for threshold in (5, 4):
        expert = [int(sum(t >= threshold for t in e) >= 2) for _, e in panel_rows]
        truth = counts(model, expert)
        for a, b in combinations(range(5), 2):
            low = [int(min(c[a], c[b]) >= threshold) for c, _ in panel_rows]
            high = [int(max(c[a], c[b]) >= threshold) for c, _ in panel_rows]
            split = sum(high) - sum(low)
            challenged = sum(l == h != t for l, h, t in zip(low, high, expert))
            def save(method, budget, reps, values):
                output.append(dict(threshold=threshold, pair=f'p{a+1}{b+1}', splits=split,
                                   challenges=challenged, policy=method, budget=budget,
                                   repetitions=reps, **dict(zip(FIELDS, values))))
            save('start', 0, 1, grade(counts(model, low), counts(model, high), truth))
            filled = counts(model, [e if l != h else l for l, h, e in zip(low, high, expert)])
            save('all_splits', split, 1, grade(filled, filled, truth))
            save('full', len(model), 1, grade(truth, truth, truth))
            for method in METHODS:
                totals = {bgt: [0] * len(FIELDS) for bgt in BUDGETS}
                for order in orders:
                    decisions, _ = replay(model, low, high, expert.__getitem__,
                                          method, order, BUDGETS, 16)
                    for bgt, (lo, hi) in decisions.items():
                        for j, value in enumerate(grade(lo, hi, truth)):
                            totals[bgt][j] += value
                for bgt in BUDGETS:
                    save(method, bgt, SEEDS, totals[bgt])
    return output


def serialize(rows):
    f = io.StringIO()
    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue().encode()


def report(rows):
    check(len(rows) == 240, 'Row count')
    for t in [5, 4]:
        data = [r for r in rows if int(r['threshold']) == t]
        starts = [r for r in data if r['policy'] == 'start']
        check(len(starts) == 10, 'Missing pairs')
        print('Threshold', t, 'challenges / agreements', sum(int(r['challenges']) for r in starts),
              '/', sum(1600-int(r['splits']) for r in starts))
        for r in data:
            m = int(r['repetitions'])
            check(sum(int(r[k]) for k in ('correct', 'wrong', 'open', 'tie')) == 120*m,
                  'Comparisons do not add up')
            check(int(r['expert_tie_called_strict']) <= int(r['wrong'])
                  and int(r['correct_tie']) <= int(r['tie']), 'Tie counts')
        print('Policy, budget,', ', '.join(FIELDS))
        for method in ('start', 'all_splits', 'full') + METHODS:
            for budget in BUDGETS if method in METHODS else [None]:
                subset = [r for r in data if r['policy'] == method and
                          (budget is None or int(r['budget']) == budget)]
                check(len(set(r['pair'] for r in subset)) == len(subset) == 10, 'Pair count')
                den = sum(int(r['repetitions']) for r in subset)
                print(method, budget if budget is not None else
                      sum(int(r['budget']) for r in subset)/10,
                      *(f"{sum(int(r[k]) for r in subset)/den:.3f}" for k in FIELDS))
        for other in METHODS[1:]:
            values = {(r['pair'], r['policy']): int(r['correct']) for r in data
                      if int(r['budget']) == 100}
            delta = [values[r['pair'], 'priority'] - values[r['pair'], other] for r in starts]
            print('Correct strict vs', other, 'at 100 (win, tie, loss):',
                  sum(x > 0 for x in delta), delta.count(0), sum(x < 0 for x in delta))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group()
    src.add_argument('--source', type=Path)
    src.add_argument('--online', action='store_true')
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    target = HERE / 'summeval.csv'
    if args.online or args.source:
        raw = args.source.read_bytes() if args.source else subprocess.check_output(
            ['curl', '-fsSL', '--proto', '=https', '--max-time', '90', URL])
        rebuilt = serialize(evaluate(raw))
        if args.write:
            target.write_bytes(rebuilt)
        check(rebuilt == target.read_bytes(), 'Different replay results')
    elif args.write:
        p.error('Choose a source before writing')
    with target.open(newline='', encoding='utf-8') as f:
        report(list(csv.DictReader(f)))
