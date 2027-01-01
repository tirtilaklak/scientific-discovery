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


def paired(rows, machine, human):
    """Validate local tutor-grade exports. No raw answers or identities needed."""
    from fractions import Fraction as F
    targets = {r['tutor']:r for r in rows if r['domain']=='physics'}
    n, = {int(r['n']) for r in targets.values()}
    previous = None
    for label, stream in [('machine',machine), ('human',human)]:
        reader = csv.reader(stream, strict=True)
        require(next(reader,None)==['question_id','tutor','output_sha256','weight','score_pct'],
                'Unexpected columns')
        hashes = {}
        totals = Counter()
        questions = set()
        for fields in reader:
            require(len(fields)==5, 'Unexpected field count')
            q,t,digest,weight,score = fields
            require(q and q==q.strip() and t in targets, 'Missing question or unknown tutor')
            require((q,t) not in hashes, 'Duplicate question and tutor')
            require(re.fullmatch('[a-f0-9]{64}', digest), 'Invalid output digest')
            require(re.fullmatch(r'1(?:\.0+)?',weight), 'Expected unit weights')
            require(re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]{1,16})?',score) and F(score)<=100,
                    'Expected percentage from 0 to 100')
            hashes[q,t] = digest
            questions.add(q)
            totals[t] += F(score)
        # A unique subset of the n x tutors product with full cardinality
        # must contain every tutor exactly once on every question.
        require(len(questions)==n and len(hashes)==n*len(targets), 'Incomplete panel')
        if previous is not None:
            require(hashes==previous, 'Question, tutor or output differs between panels')
        for t,r in targets.items():
            require(abs(totals[t]/n-F(r[label]))<=F(1,20), 'Panel mean differs')
        previous = hashes
    return len(previous)


def test_pairing():
    """Synthetic two-question fixture. Order may differ. Keys and content may not."""
    rows = [dict(domain='physics',n='2',tutor=t,machine='50',human='60')for t in 'AB']
    header = 'question_id,tutor,output_sha256,weight,score_pct\n'
    records = [f'{i//2},{t},{str(i)*64},1,60\n' for i,t in enumerate('ABAB')]
    machine = header + ''.join(records).replace(',1,60\n',',1,50\n')
    human = header + ''.join(reversed(records))
    def trial(body):
        return paired(rows,io.StringIO(machine),io.StringIO(body))
    require(trial(human)==4, 'Shuffled pairs rejected')
    for bad in (human + records[0], human.replace(records[0],''),
                human.replace('0,A,','2,A,'),human.replace('0,A,','0,C,'),
                human.replace('0'*64,'a'*64),human.replace('0'*64,'bad'),
                human.replace(',1,60',',2,60',1),human.replace(',60\n',',60.21\n',1),
                human.replace(',60\n',',nan\n',1),
                human.replace('0,A,','2,A,').replace('0,B,','2,B,')):
        try:
            trial(bad)
        except ValueError:
            continue
        raise ValueError('Invalid paired panel accepted')
