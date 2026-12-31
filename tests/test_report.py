"""Check PDF caption openings, bibliographic metadata and figure descriptions with Poppler."""
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'paper'

def check(ok,label):
    if not ok:
        raise ValueError(label)

def plain(s):
    return ' '.join(unicodedata.normalize('NFKC',s).split())

pdf=subprocess.check_output(['pdftotext','-layout',str(P/'paper.pdf'),'-']).decode()
pages=[plain(p) for p in pdf.split('\f') if p.strip()]
check(len(pages)==20,'expected 17 pages and 3 credit pages')
check(all('NIH contributors to the paper' in page for page in pages[17:]), 'credit pages')
check('Ece Demir' in pages[17] and 'Luo Yan' in pages[18] and 'Canan Yılmaz' in pages[19],
      'contributor list')
text=(P/'paper.tex').read_text()
for kind,numbers in [('figure',[1,5,7,8,15]),('table',[3,6,9,13,14,15,16,17])]:
    openings=re.findall(r'\\captionof\{'+kind+r'\}\{([^{}\\$~]+)',text)
    check(len(openings)==len(numbers),'caption count')
    for i,(opener,page) in enumerate(zip(openings,numbers),1):
        title=kind.capitalize()+' '+str(i)
        check(title+' '+' '.join(plain(opener).split()[:5]) in pages[page-1],title)
        if kind=='figure':
            check('## '+title+'.' in (P/'figures/README.md').read_text(),title+' description')
            check((P/'figures'/('figure%d.csv'%i)).stat().st_size>100,title+' data')
abstract=(P/'abstract.txt').read_text().strip()
check(plain(abstract) in pages[0],'abstract')
check(abstract in (ROOT/'CITATION.cff').read_text(),'citation abstract')
doi=re.search(r'10\.5281/zenodo\.\d+', (P/'version.tex').read_text())[0]
check(doi=='10.5281/zenodo.25724697' and doi in pages[0],'report DOI')
for file in ('README.md','CITATION.cff','paper/BUILD.md','paper/citation.bib','paper/figures/README.md'):
    check(doi in (ROOT/file).read_text(),'missing DOI '+file)
check('Correction notice.' in pages[10] and 'case0088' in pages[16] and
      'case1122' in pages[16] and 'Kuboyama' in pages[9], 'correction coverage')
check('primary' in pages[0] and 'sensitivity analysis' in pages[0] and
      'unresolved case0088' in pages[0] and 'Neither grader recorded a tie' in pages[0],
      'policy and conditional tie')
check('masked AI readings' in pages[16] and 'unresolved' in pages[16] and
      'same AI model family' in pages[10], 'reader disclosure')
print('Verified 20 pages, 13 caption openings, 5 descriptions, abstract and DOI.')
