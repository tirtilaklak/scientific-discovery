"""Post hoc final-value checks on the four mathematical disagreements."""
import argparse
from fractions import Fraction as Q
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack import archive, HERE, MATH, require
from score import read, panel, pair, validate

# Last numerical statements, transcribed from the answers in source order.
# "s" is the Laplace variable in the last case. The coefficient multiplies sin(3t).
END = {
    26690: ((Q(3,2),-2,Q(1,2)),(-4,4,0)),
    27859: (Q(1,3),Q(1,3)),
    28064: (7,7),
    30253: (9,Q(26,3)),
}


def extract(i,a,b):
    # Parse the relevant expressions in each response. Reject unexpected forms.
    if i==26690:
        m = re.search(r'\\boxed\{\\left\(\\frac\{(\d+)\}\{(\d+)\}, (-?\d+), '
                      r'\\frac\{(\d+)\}\{(\d+)\}\\right\)\}',a[-200:])
        n = re.search(r'x = (-?\d+), y = (-?\d+), z = (-?\d+)',b[-310:])
        require(m and n,'changed final vectors')
        x,y,z,u,v = map(int,m.groups())
        return (Q(x,y),z,Q(u,v)),tuple(map(int,n.groups()))
    if i==27859:
        m = re.search(r'C = (\d+)/(\d+)',a[-80:])
        n = re.search(r'\\frac\{(\d+)\}\{(\d+)\}',b[-100:])
        require(m and n,'changed constants')
        return Q(*map(int,m.groups())),Q(*map(int,n.groups()))
    if i==28064:
        # Parse only a final standalone integer. Never drop a minus sign,
        # or reinterpret a fractional answer as its denominator.
        def number(s):
            m = re.search(r'(?:^|\s|=)(?:\*\*)?([+−-]?\d+)(?:\*\*)?\.?\s*$', s)
            require(m and not re.search(r'[-+−/.*×÷^%·]\s*$', s[:m.start()]),
                    'ambiguous last value')
            return int(m[1].replace('−', '-'))
        return tuple(number(s) for s in (a,b))
    if i==30253:
        m = re.search(r'2 - 2 \\cos\(3t\) \+ (\d+) \\sin\(3t\)',a[-75:])
        n = re.search(r'2 - 2cos\(3t\) \+ \((\d+)/(\d+)\)sin\(3t\)',b[-220:])
        require(m and n,'changed sine factors')
        return int(m[1]),Q(*map(int,n.groups()))
    raise ValueError('unexpected question')


def residual(i, value):
    if i==26690:
        x,y,z=value
        return (x+y+z, x+3*z-3, 2*x+y+2*z-2)
    if i==27859:
        # A constant density on [2,5) must integrate to one.
        return (3*value-1,)
    if i==28064:
        # Evaluate the constant-ratio rule both answers use.
        return (6*value-42,)
    if i==30253:
        # The numerator of L[2-2cos(3t)+k sin(3t)] is 18+3ks after clearing
        # s(s^2+9). Its target numerator is 18+26s.
        return (3*value-26,)
    raise ValueError('unexpected case')


def check(path=None):
    if path:
        got={i:extract(i,r['response1'],r['response2'])
             for i,r in archive(path) if i in END}
        require(got==END,'source changed')
    rows=panel(read(HERE/'references.json'),validate(read(HERE/'decisions.json')))
    cases={r[0]:c[0] for r,c in rows if r[0] in MATH and pair(r,c)['opposite']}
    require(set(cases)==set(END),'unexpected mathematical disagreements')
    calc={}
    for i, automated in cases.items():
        # Source score -1 refers to answer 1, +1 to answer 2.
        idx=int(automated==1)
        calc[i]=[tuple(int(v) if int(v)==v else v for v in residual(i,END[i][a]))
                 for a in (idx,1-idx)]
    require(calc=={26690:[(0,0,0),(0,-7,-6)],27859:[(0,),(0,)],
                   28064:[(0,),(0,)],30253:[(0,),(1,)]},'unexpected numerical residuals')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('train',nargs='?',type=Path)
    check(p.parse_args().train)
    print('Matched all four mathematical final-value checks.')
