"""Exploratory physics-only feasibility check on the original half-point grade grid."""
from pathlib import Path
import csv
from itertools import combinations
from fractions import Fraction as F

def need(ok):
    if not ok:raise ValueError('Physics cross-check failed')

def run():
    n=174
    totals={}
    for x in csv.DictReader((Path(__file__).resolve().parent/'means.csv').read_text().splitlines()):
        if x['domain']!='physics':continue
        totals[x['tutor']]=tuple([s for s in range(n*6+1)if abs(F(100*s,n*6)-F(x[key]))<=F(1,20)]for key in ('machine','human'))
    need(totals=={'GPT-4':([877],[963]),'MathMix':([533,534],[778]),'UltraChat':([390],[671]),'Vicuna':([298],[396])})
    # To narrow a lead, remove the highest possible old leading score and lowest
    # trailing score. Insert the lowest leading and highest trailing new scores.
    switches=[]
    for k in range(n+1):
        leads=0
        for a,b in combinations(totals,2):
            m,h=totals[a]
            x,y=totals[b]
            worst=min(m)-max(x)-min(min(m),6*k)+max(0,max(x)-6*(n-k))
            worst+=max(0,min(h)-6*(n-k))-min(max(y),6*k)
            leads+=int(worst>0)
        switches.append(leads)
    need([switches[k]for k in (0,7,8,26,174)]==[6,6,5,3,6])
    # A concrete witness for the first reversal, given totals only.
    for total,first in [(390,48),(298,0),(671,0),(396,48)]:
        remaining=total-first
        need(0<=remaining<=166*6)
        scores=[first//8]*8+[remaining//166+int(i<remaining%166)for i in range(166)]
        need(len(scores)==174 and sum(scores)==total and max(scores)<=6)
    need((390-48)-(298+48)==-4)
    print('Physics leads guaranteed after 0, 7, 8, 26, 174 switches:',[switches[k]for k in (0,7,8,26,174)])

if __name__=='__main__':run()
