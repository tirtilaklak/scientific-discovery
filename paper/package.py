"""Assemble deterministic archives from an explicit list. Requires a new output folder."""
from pathlib import Path
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
TEX=['paper.tex','version.tex','abstract.txt']
FIG=['README.md']+['figure%d.csv'%i for i in range(1,6)]
SLIM=['ERRATA.md','LICENSE','CITATION.cff','sources.json','audit.py','verify.py','check_sources.py','packet.py',
      'evaluator.py','EVALUATOR.md','review/README.md','data/cases.csv','data/cases.sha256',
      'data/review_flags.csv','results/contrasts.csv','results/queue.csv','results/summary.json',
      'tests/enumerate_completions.py','tests/enum.json','tests/test_evaluator.py','tests/test_states.py',
      'paper/verify_bounds.py','paper/bounds.json','paper/BUILD.md','paper/generate.py',
      'paper/review_sensitivity.csv','paper/citation.bib']+['paper/'+p for p in TEX]+[
        'paper/figures/'+p for p in FIG]

def source(root,item):
    if item=='ERRATA.md':
        text=(ROOT/'README.md').read_text(encoding='utf-8')
        section=text[text.index('## Errata for report 2.0'):text.index('## Reproduce the study')]
        return (section.strip()+chr(10)).encode()
    return (root/item).read_bytes()

def build(dest):
    dest.mkdir(parents=True,exist_ok=False)
    for name,root,items in [('maintenance-source',ROOT,SLIM),('arxiv-source',ROOT/'paper',TEX),
                            ('figures',ROOT/'paper/figures',FIG)]:
        path=dest/(name+'.zip')
        with zipfile.ZipFile(path,'x') as archive:
            for item in sorted(items):
                info=zipfile.ZipInfo(item,(2026,12,28,0,0,0))
                info.external_attr=0o100644<<16
                archive.writestr(info,source(root,item),zipfile.ZIP_DEFLATED,compresslevel=9)
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() or archive.namelist()!=sorted(set(items)):
                raise ValueError('Unexpected ZIP contents')
            for item in items:
                if archive.read(item)!=source(root,item):
                    raise ValueError('Archive mismatch for '+item)
        print(path,len(items))

if __name__=='__main__':
    build(Path(sys.argv[1]))
