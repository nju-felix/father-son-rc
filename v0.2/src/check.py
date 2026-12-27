"""Check exported GLB scale, control clearances, PDF, ledger, links and flat-wing reference."""
import struct,json,math,sys,re
import numpy as np
import fitz
from layout import HERE,OUT,checks,balance,clearance,rows
sys.path.insert(0,str(OUT.parent/'src'))
from flat import locate
checks()
assert abs(locate(ny=88,nx=14)-194.13)<.1
m,x=balance()
assert (round(m,1),round(x,1))==(525.6,169.4)
assert balance(exclude=('prop','motor'))[1]<194<balance(exclude=('prop','motor','esc'))[1]
assert len(rows)==33 and rows==json.loads((HERE/'plan.json').read_text())['rows']
assert math.isclose(18.8,clearance(0))
# Viewer's demonstration is a square-edged seam with a nominal 1.5 mm gap.
# Sweep the rotating front corners around the estimated hinge centre.
for rad in np.linspace(-.25,.25,101):
    for z in (-2.5,2.5):
        assert 425.75+.75*math.cos(rad)-(z-2.96)*math.sin(rad)>425
print('Square-edge sample sweep OK; no hinge hardware or tolerance simulated.')
f=OUT/'DD01-v02.glb'
data=f.read_bytes()
assert struct.unpack_from('<4sII',data,0)==(b'glTF',2,len(data))
n,tag=struct.unpack_from('<I4s',data,12)
assert tag==b'JSON'
d=json.loads(data[20:20+n])
assert len(d['meshes'])==120
assert not any('uri' in r for r in d['buffers']+d['images'])
start=28+n
def pose(node):
    return np.array(node.get('matrix',np.identity(4))).reshape(4,4).T
root=d['nodes'][0]
def positions(node):
    primitive=d['meshes'][node['mesh']]['primitives'][0]
    a=d['accessors'][primitive['attributes']['POSITION']]
    buf=d['bufferViews'][a['bufferView']]
    assert a['componentType']==5126 and a['type']=='VEC3'
    at=start+buf.get('byteOffset',0)+a.get('byteOffset',0)
    points=np.ndarray((a['count'],3),dtype='<f4',buffer=data,offset=at,strides=(buf.get('byteStride',12),4))
    assert np.isfinite(points).all()
    matrix=pose(root)@pose(node)
    return (points@matrix[:3,:3].T+matrix[:3,3])*1000
objects=[(d['nodes'][i]['name'],positions(d['nodes'][i])) for i in root['children']]
def bounds(name):
    points=np.concatenate([ps for key,ps in objects if name in key])
    return np.round([points.min(axis=0),points.max(axis=0)],3)
for name,lo,hi in [
 ('整板主翼',[0,-2.5,-330],[480,2.5,330]),('耐磨木条',[36,-82.5,-4],[236,-79.5,4]),
 ('托板  /',[91,-10.5,-16],[191,-7.5,16]),('3S 2200',[87,-39.5,-17.5],[193,-12.5,17.5]),
 ('前座板',[-3,-17.5,-25],[0,32.5,25]),('上横杆',[302.5,2.5,-310],[305.5,5.5,310]),
 ('左升降副翼',[426.5,-2.5,56],[480,2.5,306])]:
    actual=bounds(name)
    assert np.allclose(actual,[lo,hi],atol=.02),(name,actual)
    print(name,actual.tolist())
assert not any('纸模' in name or '参考平面' in name for name,ps in objects)
for md in [OUT/'README.md',OUT.parent/'README.md',OUT.parent/'docs'/'continuity.md',OUT.parent/'docs'/'log.md']:
    if md.exists():
        for link in re.findall(r'\]\(([^)]+)\)',md.read_text()):
            if not link.startswith(('https:','#')):
                assert (md.parent/link.split('?')[0].split('#')[0]).exists(),(md,link)
with fitz.open(OUT/'DD01-v02.pdf') as pdf:
    assert len(pdf)==len(pdf.get_toc())==6
    for page,key in zip(pdf,['525.6','P01','204.4','X299','18.8','971.9']):
        assert key in page.get_text(),key
        assert page.get_pixmap(matrix=fitz.Matrix(.7,.7)).width>350
print('v0.2 OK')
