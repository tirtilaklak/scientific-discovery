"""Transform a local set of masked model answers into source-order preference signs."""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack import HERE, ROWS, digest, layout, require

MODELS = ('sol','terra')
VALUES = {'A': -1, 'B': 1, 'tie': 0}


def strict(pairs):
    d = dict(pairs)
    require(len(d)==len(pairs), 'duplicate JSON key')
    return d


def parse(raw, group):
    s = raw.decode('utf-8').strip()
    m = re.fullmatch(r'```(?:json)?\s*(.*?)\s*```',s,re.S)
    obj = json.loads(m[1] if m else s, object_pairs_hook=strict)
    require(type(obj) is dict and set(obj)=={code for _,code,_ in group}, 'unexpected answer IDs')
    require(all(type(v) is str and v in VALUES for v in obj.values()),'unexpected judgment')
    return {line: -VALUES[obj[code]] if flipped else VALUES[obj[code]]
            for line,code,flipped in group}


def extract(folder):
    expected = {f'{name}-{model}.txt' for name,g in layout() for model in MODELS}
    require({f.name for f in folder.iterdir()}==expected,'unexpected local response set')
    cells = {line:{} for line in ROWS}
    hashes = {}
    for name, group in layout():
        for model in MODELS:
            file = folder/f'{name}-{model}.txt'
            raw = file.read_bytes()
            col = model+'_'+name[-1]
            hashes[file.name] = digest(raw)
            for line, value in parse(raw, group).items():
                require(col not in cells[line], 'repeated judgment')
                cells[line][col] = value
    columns = ['sol_a','sol_b','terra_a','terra_b']
    return dict(columns=columns,decisions=[[cells[i][k] for k in columns] for i in ROWS],
                raw_sha256=hashes)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--original',action='store_true')
    a = p.parse_args()
    data = extract(a.directory)
    if a.original:
        require(data==json.loads((HERE/'decisions.json').read_bytes()),'decision mismatch')
        print('Reconstructed the original 160 judgments.')
    else:
        print(json.dumps(data,indent=2))
