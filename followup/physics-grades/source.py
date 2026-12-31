"""Recheck Chevalier et al., version 2, without retaining any tutor response."""
import csv, hashlib, io, re, subprocess, sys
from collections import Counter

PAPER='https://arxiv.org/pdf/2402.11111v2'
DATA='https://raw.githubusercontent.com/princeton-nlp/LM-Science-Tutor/82c63dc719d13857468508adbd856c7be33840e1/tutoreval/human_gpt_grades.csv'

def require(value, reason):
    if not value:raise ValueError(reason)

def download(url,digest):
    blob=subprocess.check_output(['curl','-qfsSL','--max-time','45','--retry','2','--max-filesize','6500000',url])
    require(hashlib.sha256(blob).hexdigest()==digest,'Source revision or bytes changed')
    return blob

def verify(rows):
    pdf=download(PAPER,'39b356ae88245cfe459ecf5a76b07d60649816c5c1455705bb4e7d9515d28bfc')
    paper=subprocess.check_output(['pdftotext','-layout','-','-'],input=pdf).decode()
    domains=['math','CS','physics','environment','life']
    counts=re.search(r'(?m)^\s*Total\s+((?:\d+\s+){5})834\s*$',paper)
    require(counts,'Table 1 missing')
    counts=dict(zip(domains,counts[1].split()))
    names={'MathMix':'Llemma-7B-32K-MathMix','UltraChat':'Llemma-7B-32K-Ultrachat','Vicuna':'Vicuna-13B-16K','GPT-4':'GPT-4'}
    for panel,start,end in [('machine','Table 5:','Table 6:'),('human','Table 6:','Table 7:')]:
        table=paper.split(start)[1].split(end)[0]
        for r in rows:
            model=names[r['tutor']]
            lines=[s.split()for s in table.splitlines()if s.strip().startswith(model+' ')]
            require(len(lines)==1,'Expected one tutor row')
            score=dict(zip(['math','physics','CS','life','environment'],lines[0][1:6]))
            require(counts[r['domain']]==r['n']and score[r['domain']]==r[panel],'Mean or count differs')
    print('Verified 40 domain scores and 5 question counts from Tables 1, 5 and 6.')
    raw=download(DATA,'14ca0f6a143ea53e916546c23957f016eb7f9afbfe20564742e2c2bac9b80c01')
    csv.field_size_limit(6000000)
    data=csv.reader(io.StringIO(raw.decode(),newline=''))
    header=next(data)
    require(header[-4:]==['human_presentation','human_correctness','gpt-4-1106_presentation','gpt-4-1106_correctness'],'Missing fields')
    sizes=Counter()
    unequal=out_of_range=0
    for row in data:
        sizes[len(row)]+=1
        if len(row)==len(header):
            unequal+=row[-3]!=row[-1]
            out_of_range+=not 0<=float(row[-3])<=3
    require(sizes=={14:3324,11:12,4:12} and unequal==0 and out_of_range==1,'Unexpected grade file structure')
    print('CSV widths:',dict(sizes),'unequal correctness fields:',unequal,'out of range:',out_of_range)
