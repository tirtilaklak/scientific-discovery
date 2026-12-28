"""Check the source-level diagnostics in Appendix E using a downloaded mirror."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from check_sources import load_sources, J, H, index, check
from audit import checked_sources, flag_table, extract, FLAGS

def verify(cache):
    files, _ = load_sources(cache, False)
    def records(name, key='case_id', n=1200):
        return index((json.loads(line) for line in files[J+name].splitlines()),key,n)
    config = json.loads(files[J+'config.json'])
    inputs = {k:r['input'] for k,r in records('inputs.jsonl').items()}
    mapping = records('case_mapping.jsonl')
    manual = records('legacy_comparison/previous_scores.jsonl')
    aids = records(H+'reading_aids.jsonl','review_id',100)
    check(inputs.keys()==manual.keys()==mapping.keys(),'cases')
    primary = checked_sources(cache)
    flags = flag_table(primary,extract(primary))
    check(flags==(ROOT/FLAGS).read_bytes(), 'review flag map')
    multiline = {k for k,v in inputs.items() if '\n' in v['final_response']}
    model55 = {k for k,r in mapping.items() if r['model']=='gpt-5.5'}
    check(multiline==model55 and len(multiline)==400, 'response formatting')
    check((config['model'],config['reasoning_effort'])==('gpt-6.1-sol','high'),'judge')
    multiline_segments = set()
    sampled = set()
    norm = lambda t:' '.join(t.split())
    for r in csv.DictReader(flags.decode().splitlines()):
        k = r['case_id']
        sampled.add(k)
        aid = aids[r['review_id']]
        check((aid['translation_model'],aid['reasoning_effort'])==('gpt-6.1-sol','high'),'translation')
        for field,tag in [('final_response','F'),('project_note','N')]:
            english = [s['en'] for s in aid['segments'] if s['id'].startswith(tag)]
            check(norm(' '.join(english))==norm(inputs[k][field]),'English text '+k)
            if any('\n' in s for s in english):
                multiline_segments.add(k)
    check(multiline_segments==sampled & model55 and len(multiline_segments)==21,'English segments')
    grid = {k for k,r in manual.items() if 'grid' in r['rationale'].lower()}
    missing = {k for k in grid if all('grid' not in inputs[k][f].lower()
                                      for f in ('project_note','final_response'))}
    check(len(grid)==58 and missing=={'case0088'}, 'rationale text check')
    unique_rationales = {m:len({manual[k]['rationale'] for k,r in mapping.items() if r['model']==m})
                         for m in {r['model'] for r in mapping.values()}}
    check(unique_rationales=={'gpt-5.4':399,'gpt-5.5':12,'gpt-5.6-sol':399},'rationales')
    print('Verified all 1,200 formatting indicators, 100 translations, 58 rationale searches and 6 flags')

if __name__=='__main__':
    verify(Path(sys.argv[1]))
