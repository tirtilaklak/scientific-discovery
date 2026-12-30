"""Optimal checkpoint queries for three ranking questions on the same archive."""
import csv
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import combinations, product, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent / 'data/cases.csv'
PIN = '6b04f1105c63bde818952f6a5d753ed3d9f1a7b97e3447df35ccbacc1c47aa61'
MODELS = ('gpt-5.4', 'gpt-5.5', 'gpt-5.6-sol')
CONFIGS = list(product(MODELS, ('low', 'medium', 'high', 'xhigh')))
PAIRS = list(combinations(range(12), 2))
SAME = [(i,j) for i,j in PAIRS if CONFIGS[i][1] == CONFIGS[j][1]]
INDEX = range(5)


def ledger():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('Unexpected grade file')
    return list(csv.DictReader(StringIO(raw.decode())))


def worlds(rows):
    cells, changes = Counter(), Counter()
    for r in rows:
        i = int(r['checkpoint'][-1])-1
        j = CONFIGS.index((r['model'], r['effort']))
        for key, sheet in [('M','manual'), ('J','judge')]:
            cells[i,j,key] += int(r[sheet])
        changes[i] += int(r['manual'] != r['judge'])
    scores = {''.join(w): tuple(sum(cells[i,j,w[i]] for i in INDEX) for j in range(12))
              for w in product('JM', repeat=5)}
    return scores, changes


def label(scores, goal):
    if goal == 'leaders':
        return tuple(tuple(i for i in range(e,12,4) if scores[i] == max(scores[e::4]))
                     for e in range(4))
    return tuple((scores[i]>scores[j])-(scores[i]<scores[j])
                 for i,j in (SAME if goal == 'within' else PAIRS))


def solve(labels):
    @lru_cache(None)
    def visit(group):
        if len({labels[w] for w in group}) == 1:
            return 0, 0, {w:'' for w in group}
        options = []
        for i in INDEX:
            if len({w[i] for w in group}) == 1:
                continue
            left, right = [visit(tuple(w for w in group if w[i]==v)) for v in 'JM']
            paths = {w:str(i+1)+path for branch in (left,right)
                     for w,path in branch[2].items()}
            options.append((len(group)+left[0]+right[0], 1+max(left[1],right[1]), i, paths))
        cost, worst, _, paths = min(options)
        return cost, worst, paths
    return visit(tuple(labels))[2]


def fixed(labels, order):
    paths = {}
    for w in labels:
        rest = set(labels)
        steps = ''
        for i in order:
            if len({labels[x] for x in rest}) == 1:
                break
            steps += str(i+1)
            rest = {x for x in rest if x[i] == w[i]}
        paths[w] = steps
    return paths


def stats(paths):
    return sum(map(len, paths.values())), max(map(len, paths.values()))


def table(rows):
    buf = StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    return buf.getvalue().encode()


def output():
    scores, changes = worlds(ledger())
    plans = [['goal','rule','order','sum_queries','assignments','average','maximum']]
    routes = [['goal','assignment','adaptive_order','smallest_sets']]
    for goal in ('leaders','within','all'):
        labels = {w:label(s,goal) for w,s in scores.items()}
        optimal = solve(labels)
        orders = list(permutations(INDEX))
        best = min(orders, key=lambda seq: stats(fixed(labels, seq)))
        popular = tuple(sorted(INDEX, key=lambda i:-changes[i]))
        for rule, order in [('adaptive',()), ('best_fixed',best), ('most_disputes',popular),
                            ('chronological',tuple(INDEX))]:
            paths = fixed(labels,order) if order else optimal
            cost, worst = stats(paths)
            plans.append([goal,rule,''.join(str(i+1) for i in order),cost,len(labels),
                          cost/len(labels),worst])
        for w in labels:
            rivals = [x for x in labels if labels[x]!=labels[w]]
            for n in range(6):
                sets = [''.join(str(i+1) for i in s) or '-' for s in combinations(INDEX,n)
                        if all(any(w[i]!=x[i] for i in s) for x in rivals)]
                if sets:
                    routes.append([goal,w,optimal[w] or '-', ' '.join(sets)])
                    break
    return {'plans.csv':table(plans), 'routes.csv':table(routes),
            'scores.csv':table([['assignment']+[' '.join(c) for c in CONFIGS]]+
                               [[w,*s] for w,s in scores.items()])}


if __name__ == '__main__':
    for name, payload in output().items():
        (HERE / name).write_bytes(payload)
