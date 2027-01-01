"""Exploratory physics-only feasibility check on the original half-point grade grid."""
from pathlib import Path
import csv
from itertools import combinations, product
from math import comb, prod
from fractions import Fraction as F

def need(ok):
    if not ok:raise ValueError('Physics cross-check failed')

def uniform_ceiling(n, k, machine_gap, human_leader):
    """Upper bound on the probability of a tie or reversal under a uniform k-subset.

    The inputs are lower bounds, on the 0 to 1 scale, on the machine lead
    and the leading tutor's mean human grade. See README for the proof.
    """
    slack = 2*k - n*machine_gap
    if slack < 0:
        return F(0)
    if slack >= 1:
        return F(1)
    return min(F(1), (1-human_leader)**k/(1-slack))


def check_small():
    """Enumerate the necessary low-score event for small fixed populations."""
    for scores in product((F(0), F(1,2), F(1)), repeat=4):
        for k in (1,2):
            draws = list(combinations(scores,k))
            products = [prod(1-x for x in draw) for draw in draws]
            mean = sum(scores)/4
            need(sum(products)/len(draws) <= (1-mean)**k)
            for slack in (F(-1,4), F(0), F(1,2), F(3,4), F(1)):
                hit = sum(sum(draw)<=slack for draw in draws)
                ceiling = uniform_ceiling(4,k,(2*k-slack)/4,mean)
                need(F(hit,len(draws))<=ceiling)


def random_eight(panel, totals):
    # Allow +/- 0.05 percentage points for the printed decimals throughout.
    k, n = 8, 174
    def mean(name, column, sign):
        return (F(panel[name][column]) + F(sign,20))/100
    gap = mean('UltraChat','machine',-1) - mean('Vicuna','machine',1)
    human = mean('UltraChat','human',-1)
    need(gap==F('0.088') and human==F('0.6425'))
    need(uniform_ceiling(n,7,gap,human)==0)
    bound = uniform_ceiling(n,k,gap,human)
    need(bound==F('0.3575')**8/F('0.312') and bound<F('0.00086'))
    # One possible population, using half points. Each of the first 62
    # questions costs 12 half points of lead. Each remaining question helps.
    prefix = 62
    def marks(total, first):
        a,b = divmod(total-first*prefix,n-prefix)
        scores = [first]*prefix + [a+int(i<b) for i in range(n-prefix)]
        need(len(scores)==n and sum(scores)==total and 0<=min(scores)<=max(scores)<=6)
        return scores
    machine_u,human_u = totals['UltraChat']
    machine_v,human_v = totals['Vicuna']
    start = min(machine_u)-max(machine_v)
    columns = [marks(min(machine_u),6), marks(max(machine_v),0),
               marks(min(human_u),0), marks(max(human_v),6)]
    loss = [m-v-h+w for m,v,h,w in zip(*columns)]
    need(start==92 and min(loss[:prefix])==12 and max(loss[prefix:])<0)
    need(k*12>start and (k-1)*12<start)
    example = F(comb(prefix,k),comb(n,k))
    need(F('0.00019') < example < bound)
    print(f'Uniform eight, tie or reversal ceiling {float(100*bound):.6f}%, '
          f'constructed reversal {float(100*example):.6f}%.')


def run():
    n=174
    check_small()
    panel={}
    totals={}
    for x in csv.DictReader((Path(__file__).resolve().parent/'means.csv').read_text().splitlines()):
        if x['domain']!='physics':continue
        need(x['n']==str(n) and x['tutor'] not in panel)
        panel[x['tutor']]=x
        totals[x['tutor']]=tuple([s for s in range(n*6+1)if abs(F(100*s,n*6)-F(x[key]))<=F(1,20)]for key in ('machine','human'))
    need(totals=={'GPT-4':([877],[963]),'MathMix':([533,534],[778]),'UltraChat':([390],[671]),'Vicuna':([298],[396])})
    # To narrow a lead, remove the highest possible old leading score and lowest
    # trailing score. Insert the lowest leading and highest trailing new scores.
    switches=[]
    for k in range(n+1):
        leads=0
        for a,b in combinations(sorted(totals, key=lambda name:max(totals[name][0]), reverse=True),2):
            m,h=totals[a]
            x,y=totals[b]
            worst=min(m)-max(x)-min(min(m),6*k)+max(0,max(x)-6*(n-k))
            worst+=max(0,min(h)-6*(n-k))-min(max(y),6*k)
            leads+=int(worst>0)
        switches.append(leads)
    need([switches[k]for k in (0,7,8,26,174)]==[6,6,5,3,6])
    random_eight(panel, totals)
    # A concrete witness for the first reversal, given totals only.
    for total,first in [(390,48),(298,0),(671,0),(396,48)]:
        remaining=total-first
        need(0<=remaining<=166*6)
        scores=[first//8]*8+[remaining//166+int(i<remaining%166)for i in range(166)]
        need(len(scores)==174 and sum(scores)==total and max(scores)<=6)
    need((390-48)-(298+48)==-4)
    print('Physics leads guaranteed after 0, 7, 8, 26, 174 switches:',[switches[k]for k in (0,7,8,26,174)])

if __name__=='__main__':run()
