"""Check the DD01 v0.1 baseline, package and local documentation links."""
from pathlib import Path
import sys,re,json
import fitz,openpyxl
from src import model as m
root=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root
assert len(m.pieces)==8 and m.area==23.28
assert round(m.mass,1)==509.1 and round(m.cg,1)==170.4
data=json.loads((root/'src/model.json').read_text())
assert abs(data['cg']-m.cg)<1e-5 and abs(data['mass']-m.mass)<1e-5
for name,n in [('design',4),('paper',1)]:
    with fitz.open(base/('DD01-'+name+'.pdf')) as pdf:
        assert len(pdf)==n
        for p in pdf:
            assert abs(min(p.rect.width,p.rect.height)*25.4/72-210)<0.05
            assert bool(p.rect.width>p.rect.height)==(name=='paper')
for data_only in [True,False]:
    sheet=openpyxl.load_workbook(base/'DD01-balance.xlsx',data_only=data_only).active
    for key,actual in [('B27',m.mass),('B28',m.cg)]:
        cell=sheet[key]
        if data_only:assert abs(cell.value-actual)<.0001
        else:assert cell.data_type=='f'
html=(base/'DD01-3D.html').read_text()
assert '纸燕' in html and '/*app*/' not in html and not re.search(r'<script[^>]+src=',html)
assert (base/'DD01-preview.png').read_bytes()==(root/'src/0.png').read_bytes()
for md in [*root.glob('*.md'),*root.glob('docs/*.md')]:
    for url in re.findall(r'\]\(([^)]+)\)',md.read_text()):
        if not url.startswith(('https://','#')):
            assert (md.parent/url.split('?')[0].split('#')[0]).exists(), (md,url)
print('DD01 v0.1 OK',base,round(m.mass,1),round(m.cg,1))

with fitz.open(root/'DD01-Project.pdf') as doc:
    assert len(doc)==7 and 'DD01' in doc[0].get_text()
    for start,n in [(2,'design'),(6,'paper')]:
        with fitz.open(root/('DD01-'+n+'.pdf')) as base_doc:
            for page in base_doc:
                copy=doc[start+page.number]
                assert copy.get_text()==page.get_text()
                assert copy.rect==page.rect
