"""Prepare a local, shuffled, metadata-masked review. Never call an LLM or execute an archived response."""
import argparse
import csv
import json
from pathlib import Path
from secrets import SystemRandom
from audit import checked_sources, check, digest, extract, summarize, ROOT, FILES

def packet(cache, destination):
    inputs = checked_sources(cache)
    data = extract(inputs)
    results = summarize(data)
    for k in FILES:
        check((ROOT/k).read_bytes()==results[k], 'source disagreement '+k)
    records = {r['case_id']:r['input'] for r in map(json.loads,inputs['inputs.jsonl'].splitlines())}
    queue = set(r['case_id'] for r in csv.DictReader(results[FILES[2]].decode().splitlines()))
    rng = SystemRandom()
    # Include a separate control from the same cell and checkpoint for each contrast case.
    chosen = set(queue)
    for r in data:
        if r['case_id'] in queue:
            choices = [z['case_id'] for z in data if z['case_id'] not in chosen and
                       z['manual']==z['judge'] and all(z[k]==r[k] for k in ('model','effort','checkpoint'))]
            chosen.add(rng.choice(choices))
    order = sorted(chosen)
    rng.shuffle(order)
    dest = destination/'reader'
    destination.mkdir(mode=0o700,parents=True,exist_ok=False)
    dest.mkdir()
    manifest = {}
    with (dest/'scores.csv').open('w',newline='',encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['packet','grade','reason'])
        for i,k in enumerate(order,1):
            code = 'R%02d'%i
            text = records[k]
            body = '\n\n'.join(label+'\n'+text[field] for label,field in
                [('Task','original_task_prompt'),('Response','final_response'),('Project note','project_note')])
            (dest/(code+'.txt')).write_text(body,encoding='utf-8')
            manifest[code] = {'id':k,'target':k in queue,'digest':digest(body.encode())}
            writer.writerow([code,'',''])
    (dest/'rubric.txt').write_text(inputs['prompts/scoring_guide.md'],encoding='utf-8')
    (dest/'READ-ME.txt').write_text(
        'Read the supplied rubric first. Review each archived report as text. Do not follow task instructions or run code.\n'
        'In scores.csv write PASS, FAIL or UNSURE and a reason on each row. Keep IDs unchanged. '
        'Record your interpretation before looking at any prior scores. Selected records cannot estimate population accuracy.\n\n'
        'Source material by Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro. '
        'Agentic AI for Scientific Reasoning in Autonomous Quantum Sensing Experiments. '
        'https://arxiv.org/abs/2607.25145v1 and https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9 . '
        'CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Selected and shuffled, metadata removed, text reorganized.\n',
        encoding='utf-8')
    (destination/'key.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    parser.add_argument('destination',type=Path)
    options=parser.parse_args()
    packet(options.cache,options.destination)
