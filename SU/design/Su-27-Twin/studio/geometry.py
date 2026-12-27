"""Extract the PP5 R2 blank geometry in mm for the offline viewer."""
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shapely import LineString, box, union_all
from shapely.ops import split
import boards as r
from plan_90cm import MOTOR_Y, PROP_DIA, LENGTH, SPAN

def points(poly):
    return [[round(x, 6), round(y, 6)] for x,y in poly.exterior.coords[:-1]]

def cut(poly, axis):
    line = LineString([axis[:2],axis[2:4]])
    fixed, surface = sorted(split(poly,line).geoms,key=lambda p:p.area,reverse=True)
    assert abs(fixed.area+surface.area-poly.area)<1e-5
    return fixed,surface

with redirect_stdout(sys.stderr):
    r.validate()
fixed,ail=cut(r.wing,r.HINGES_RIGHT[0])
fixed,elev=cut(fixed,r.HINGES_RIGHT[1])
fin,rudder=cut(r.fin,r.FIN_HINGE)
assert union_all([fixed,ail,elev]).symmetric_difference(r.wing).area < 1e-6
assert union_all([fin,rudder]).symmetric_difference(r.fin).area < 1e-6
# Side wall trial notch for a surface-mounted cross spar. Do not change flat templates.
wall=r.wall.difference(box(538.3,48.8,541.7,53))
sizes={}
for k,p in r.C.items():
    u,v,x,y=p.bounds
    sizes[k]=[x-u,y-v]
assert sizes['D1']==[630,43] and sizes['D5']==[630,48]
assert sizes['S1']==[620,52] and sizes['H']==[240,68] and sizes['K']==[381,68]
assert sizes['E1']==[58,52] and sizes['E2']==[58,25]
assert r.guides[:2]==[((680,0),(680,400),'G1'),((330,85),(1040,85),'G2')]
print(json.dumps(dict(wing=points(fixed),ail=points(ail),elev=points(elev),
    nose=points(r.nose.simplify(0.00001)),fin=points(fin),rudder=points(rudder),
    wall=points(wall),sizes=sizes,guides=r.guides,joint=r.joint,
    axes=[h[:4] for h in r.HINGES_RIGHT],motorY=MOTOR_Y,diameter=PROP_DIA,
    length=LENGTH,span=SPAN)))
