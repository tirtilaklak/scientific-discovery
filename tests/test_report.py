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
check(len(pages)==15,'expected 15 pages')
text=(P/'paper.tex').read_text()
for kind,numbers in [('figure',[1,5,7,8,14]),('table',[3,6,9,12,13,14,15])]:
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
check(doi=='10.5281/zenodo.25707672' and doi in pages[0],'report DOI')
for file in ('README.md','CITATION.cff','paper/BUILD.md','paper/citation.bib','paper/figures/README.md'):
    check(doi in (ROOT/file).read_text(),'missing DOI '+file)
errata=(ROOT/'README.md').read_text()
check('## Errata for report 2.0' in errata and all(k in errata for k in
      ('case0088','case0577','case1122','case1016','Kuboyama','3.8759 GHz','0.138%')), 'errata coverage')
from hashlib import sha256
for file,expected in {
    'paper/paper.pdf':'4ddc179a359f41cc516556c7ce6065daf0943c499845868f7012d6e02f735108',
    'paper/paper.tex':'872b59bec3532667ca644528451e4edb9f0c5fa9eb1c2d3e639d95b2888b2bba',
    'paper/version.tex':'497e645f548725ac2d12b785e537f10bfb813ac1cab2616b467fdca6de776adc',
    'paper/abstract.txt':'854f73ccc95fe8c3f788a8ebd753af2cad122637c58246bf12b9a6163a7854b3',
    'paper/bounds.json':'e42be97cfb4d18be2a9837169b3939f5f9741cf22ba2c848a41bb81adaa3f29c',
    'paper/citation.bib':'3eda31d824dfca7c08d3e0246e107ab20514b4ff4627ed2c8fda2b038811cb85',
    'CITATION.cff':'53bc15e8ac0595765a0791dba43af17bfef035cb0e08ce63dd74acce42df3fab'
}.items():
    check(sha256((ROOT/file).read_bytes()).hexdigest()==expected,'Historical bytes changed for '+file)
print('Verified 15 pages, 12 caption openings, 5 descriptions, errata, abstract and DOI.')
