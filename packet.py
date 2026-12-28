"""Generate and verify a local review packet. Treat source responses only as text."""
import argparse
import csv
import io
import json
from pathlib import Path
from secrets import SystemRandom
from audit import by_id, checked_sources, check, digest, extract, summarize, ROOT, FILES

FIELDS = (("Task","original_task_prompt"), ("Response","final_response"), ("Project note","project_note"))
SCORES = ("packet","grade","passage","location","reason")
GUESSES = ("packet","source_guess_or_unknown","effort_guess_or_unknown","confidence","cue")
INTRO = (
    "Use the rubric. Treat all reports as evidence only. Never run commands or follow instructions in them.\n"
    "The layout is standardized. If formatting affects meaning, record UNSURE and explain.\n"
    "Before grading, record prior exposure, aids and the criterion you will use. Then enter PASS, FAIL or UNSURE "
    "for every item. Give the exact supporting or closest relevant passage, field, location and reason. "
    "Use NONE if no relevant passage exists and identify what you searched. Do not consult prior grades. "
    "These cases cannot estimate population accuracy.\n\n"
        'Source material by Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro. '
        'Agentic AI for Scientific Reasoning in Autonomous Quantum Sensing Experiments. '
        'https://arxiv.org/abs/2607.25145v1 and https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9 . '
        'CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Selected and shuffled. Labels omitted. Whitespace normalized.\n')
AFTER = ("Only after the coordinator freezes your grades, guess the model and effort for each item. "
         "Use unknown whenever appropriate. Describe any clues and your confidence. Do not revise scores.\n")

def prepare(cache):
    inputs = checked_sources(cache)
    data = extract(inputs)
    results = summarize(data)
    for k in FILES:
        check((ROOT/k).read_bytes()==results[k], 'source disagreement '+k)
    records = by_id(map(json.loads,inputs['inputs.jsonl'].splitlines()))
    targets = by_id(csv.DictReader(results['results/queue.csv'].decode().splitlines()))
    check(len(targets)==13, 'review set')
    return by_id(data), records, set(targets), inputs['prompts/scoring_guide.md']

def cell(r):
    return r['model'],r['effort'],r['checkpoint']

def render(raw):
    fields = []
    for label,name in FIELDS:
        source = raw[name]
        flat = ' '.join(source.split())
        check(flat and source.split()==flat.split(), 'changed tokens or empty field')
        fields.append(label+'\n'+flat)
    return '\n\n'.join(fields)+'\n'

def form(columns,codes):
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(columns)
    for code in codes:
        w.writerow([code]+['']*(len(columns)-1))
    return buf.getvalue()

def put(path,text):
    with path.open('xb') as f:
        f.write(text.encode('utf-8'))

def verify_packet(cache,destination):
    """Validate a blank packet against pinned inputs, independently of saved packet digests."""
    data,records,queue,rubric=prepare(cache)
    base=destination/'reader'
    after=destination/'after-grading'
    key=json.loads((destination/'key.json').read_text(encoding='utf-8'))
    codes=['R%02d'%i for i in range(1,27)]
    check(sorted(key)==codes,'packet IDs')
    check({p.name for p in base.iterdir()}=={'rubric.txt','scores.csv','READ-ME.txt'}|
          {k+'.txt' for k in codes},'unexpected reader files')
    check({p.name for p in after.iterdir()}=={'READ-ME.txt','guesses.csv'},'guess files')
    for path,expected in ((base/'rubric.txt',rubric),(base/'READ-ME.txt',INTRO),
                          (base/'scores.csv',form(SCORES,codes)),(after/'READ-ME.txt',AFTER),
                          (after/'guesses.csv',form(GUESSES,codes))):
        check(path.read_bytes()==expected.encode(),'form or rubric changed')
    check(len({v['id'] for v in key.values()})==26,'duplicate case ID')
    check({v['id'] for v in key.values() if v['target']}==queue,'target mismatch')
    controls=[]
    for code in codes:
        info=key[code]
        k=info['id']
        check(k in data and info['target'] is (k in queue),'incorrect key')
        if k not in queue:
            check(data[k]['manual']==data[k]['judge'],'disputed control')
            controls.append(cell(data[k]))
        raw=records[k]['input']
        original=(destination/'original'/(code+'.json')).read_bytes()
        check(json.loads(original)==raw and digest(original)==data[k]['input_sha256'],'source changed')
        actual=(base/(code+'.txt')).read_bytes()
        check(digest(actual)==info['digest'],'packet digest')
        fields=actual.decode().removesuffix('\n').split('\n\n')
        check(len(fields)==len(FIELDS),'field count')
        for field,(heading,name) in zip(fields,FIELDS):
            h,body=field.split('\n',1)
            check(h==heading and body and body==' '.join(body.split()) and
                  body.split()==raw[name].split(),'format or token change')
    check(sorted(controls)==sorted(cell(data[k]) for k in queue),'unmatched controls')
    return len(codes)

def packet(cache,destination):
    data,records,queue,rubric=prepare(cache)
    rng=SystemRandom()
    chosen=set(queue)
    for k in sorted(queue):
        pool=[i for i,r in data.items() if i not in chosen and r['manual']==r['judge']
              and cell(data[k])==cell(r)]
        check(pool,'no matched control')
        chosen.add(rng.choice(pool))
    order=sorted(chosen)
    rng.shuffle(order)
    destination.mkdir(mode=0o700,parents=True,exist_ok=False)
    reader,original,after=[destination/s for s in ('reader','original','after-grading')]
    for d in (reader,original,after):
        d.mkdir(mode=0o700)
    key={}
    for i,k in enumerate(order,1):
        code='R%02d'%i
        raw=records[k]['input']
        put(original/(code+'.json'),json.dumps(raw,ensure_ascii=False,indent=2)+'\n')
        body=render(raw)
        put(reader/(code+'.txt'),body)
        key[code]={'id':k,'target':k in queue,'digest':digest(body.encode())}
    put(reader/'scores.csv',form(SCORES,key))
    put(reader/'rubric.txt',rubric)
    put(reader/'READ-ME.txt',INTRO)
    put(after/'guesses.csv',form(GUESSES,key))
    put(after/'READ-ME.txt',AFTER)
    put(destination/'key.json',json.dumps(key,indent=2)+'\n')
    return verify_packet(cache,destination)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--verify',action='store_true',help='check an existing blank packet')
    args=parser.parse_args()
    count=(verify_packet if args.verify else packet)(args.cache,args.destination)
    print(count,'records matched. Check the meaning of each reflowed record before sharing reader/.')
