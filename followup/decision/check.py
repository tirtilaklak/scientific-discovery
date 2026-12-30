"""Check the decision tables by rescoring each row and comparing unresolved pairs."""
import csv
from functools import lru_cache
from itertools import combinations
import reviews as r


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(name):
    with (r.HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def main():
    for file, data in r.output().items():
        require((r.HERE/file).read_bytes() == data, file)
    ledger = r.ledger()
    scores = {}
    for row in read('scores.csv'):
        w = row.pop('assignment')
        counts = dict.fromkeys(row, 0)
        for item in ledger:
            cp = int(item['checkpoint'][2:])-1
            key = item['model']+' '+item['effort']
            counts[key] += int(item[{'M':'manual','J':'judge'}[w[cp]]])
        require(counts == {k:int(v) for k,v in row.items()}, 'wrong score')
        scores[w] = counts
    require(len(scores)==32 and len(ledger)==1200, 'incomplete grid')
    require([sum(x['manual']!=x['judge'] for x in ledger if x['checkpoint']==f'cp0{i}')
             for i in range(1,6)] == [21,16,14,0,2], 'disputes')
    for goal, expected, worst, variable in [('leaders',0,0,0),('within',56,3,1),('all',88,3,5)]:
        pairs = [(a,b) for a,b in combinations(next(iter(scores.values())),2)
                 if goal=='all' or a.split()[1]==b.split()[1]]
        if goal == 'leaders':
            require(all(s['gpt-5.6-sol '+eff] > s[m+' '+eff] for s in scores.values()
                        for eff in ['low','medium','high','xhigh'] for m in ['gpt-5.4','gpt-5.5']),
                    'leader changed')
            pairs=[]
        labels = {w:tuple('tie' if s[a]==s[b] else max((a,b),key=s.get) for a,b in pairs)
                  for w,s in scores.items()}
        require(sum(len(set(x))>1 for x in zip(*labels.values()))==variable, 'uncertain pairs')

        @lru_cache(None)
        def cost(mask):
            group = [w for w in labels if all(c=='?' or c==x for c,x in zip(mask,w))]
            if len({labels[w] for w in group})==1:
                return 0,0
            trials = []
            for i,x in enumerate(mask):
                if x=='?':
                    a,b = [cost(mask[:i]+c+mask[i+1:]) for c in 'JM']
                    trials.append((len(group)+a[0]+b[0],1+max(a[1],b[1])))
            return tuple(map(min,zip(*trials)))

        require(cost('?????')==(expected,worst), 'optimal cost')
        rows = [q for q in read('routes.csv') if q['goal']==goal]
        choices = {}
        require(len(rows)==len({q['assignment'] for q in rows})==32, 'routes')
        for row in rows:
            w = row['assignment']
            path = row['adaptive_order'].strip('-')
            prefix = ''
            for digit in path:
                require(choices.setdefault(prefix,digit)==digit, 'uses unseen answer')
                prefix += digit+w[int(digit)-1]
            def resolved(seq):
                return all(labels[x]==labels[w] or any(w[int(d)-1]!=x[int(d)-1] for d in seq)
                           for x in labels)
            require(resolved(path),'early stop')
            valid = [''.join(d) for n in range(6) for d in combinations('12345',n) if resolved(d)]
            require((row['smallest_sets'].split()) == [v or '-' for v in valid if len(v)==len(valid[0])],
                    'missing minimal certificate')
        require(sum(len(q['adaptive_order'].strip('-')) for q in rows)==expected, 'route total')
    # A checkpoint-02 judge decision does not imply a strict GPT-5.4 win.
    def margin(w):
        return scores[w]['gpt-5.5 low'] - scores[w]['gpt-5.4 low']
    require(margin('MJMJJ') == 0 and margin('MJJJJ') == -1, 'tie counterexample')
    # Independent reply choices can erase a lead no shared policy can erase.
    high = [x for x in ledger if x['effort']=='high' and x['model']!='gpt-5.6-sol']
    require(sum(min(int(x[k])*(1 if x['model']=='gpt-5.5' else -1)
                    for k in ('manual','judge')) for x in high)==0, 'individual tie')
    require(min(s['gpt-5.5 high']-s['gpt-5.4 high'] for s in scores.values())==2,
            'shared minimum')
    print('32 assignments, 96 routes and three independent optima verified.')


if __name__ == '__main__':
    main()
