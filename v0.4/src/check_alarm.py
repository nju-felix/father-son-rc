"""Check the trial installation. No tests of structural loads, signal, thermal or acoustic performance."""
import json
import subprocess
from pathlib import Path
from itertools import pairwise
import numpy as np
import trimesh as tm
from design import meshes, BAT, block, parts, cable_routes
from hatch import AXIS
from check_wires import intersects

src=Path(__file__).resolve().parent
script="""
import * as T from '../../src/node_modules/three/build/three.module.js'
import {alarmParts,alarmGeometry,alarmFit} from './alarm-spec.js'
const out=[]
for(const h of [33,28])for(const aft of [true,false])for(let b=125;b<=159;b++){
 const units=alarmParts(b,aft,h)
 const lines=units.filter(p=>p.shape==='wire').map(p=>{
  const g=alarmGeometry(T,p)
  return Array.from(g.attributes.position.array)
 })
 out.push({aft,b,h,fit:alarmFit(b,aft,h),pieces:b===125?units.filter(p=>p.shape!=='wire'):[],lines})
}
console.log(JSON.stringify(out))
"""
cases=json.loads(subprocess.check_output(['node','--input-type=module','-e',script],cwd=src))
routes=cable_routes(list(range(125,160)))
fixed={k:m for k,m in meshes.items() if not parts[k]['paint'] and k!='BAT' and parts[k]['group']!='hatch'}
moving={k:m for k,m in meshes.items() if not parts[k]['paint'] and parts[k]['group']=='hatch'}
def solid(p):
    d=p['coords']
    if p['shape']=='box':
        return block(*d)
    x,y,z,Z,r=d
    return tm.creation.cylinder(radius=r,height=Z-z,sections=32).apply_translation([x,y,(z+Z)/2])

def overlaps(bounds,other):
    return ((np.minimum(bounds[1],other[1])-np.maximum(bounds[0],other[0]))>.001).all(axis=-1)
def assert_clear(lines,lo,hi,who):
    # Each 9-vertex ring of the rendered four-wire tubes. Test consecutive ring
    # envelopes including end caps against conservative component bounds.
    if np.any(overlaps(lines,(lo,hi))):
        bad=overlaps(lines,(lo,hi))
        raise AssertionError((who, np.argwhere(bad)[:4],lines[0][bad][:2],lines[1][bad][:2]))

for case in cases:
    b=case['b'];x=case['fit']['x'];aft=case['aft']
    assert abs(case['fit']['routed']-156)<.01
    if b==125:
        pieces=[(p,solid(p)) for p in case['pieces']]
        for p,m in pieces:
            for k,part in fixed.items():
                assert not intersects(m,part),(k,p['name'])
        for angle in range(91):
            rot=tm.transformations.rotation_matrix(np.radians(angle),[1,0,0],AXIS)
            for k,part in moving.items():
                item=part.copy().apply_transform(rot)
                # Lid and moving hardware stay above the route or away from its X range.
                if k in ['H','HF','HR','MF','MR','padMF','padMR']:
                    assert item.bounds[0,2]>42 or item.bounds[1,0]<68 or item.bounds[0,0]>226,(k,angle)
                for p,m in pieces:
                    assert not intersects(m,item),(angle,k,p['name'])
    bat=meshes['BAT'].copy().apply_translation([b-BAT,0,0])
    hits=[p['name'] for p,m in pieces if intersects(m,bat)]
    assert bool(hits)==(b+53>x-(10 if case['h']==28 else 0)),(aft,b,hits)
    if hits:continue
    pts=np.array(case['lines']).reshape(4,-1,9,3)[:,:,:,[0,2,1]]*[1,-1,1]
    lo=pts.min(axis=2);hi=pts.max(axis=2)
    lines=(np.minimum(lo[:,:-1],lo[:,1:]),np.maximum(hi[:,:-1],hi[:,1:]))
    assert pts[:,:,:,2].max()<42 and pts[:,:,:,0].min()>68
    for k,m in [*fixed.items(),('BAT',bat)]:
        if k=='A':continue
        assert_clear(lines,*m.bounds,(b,k))
    for p,m in pieces:
        if p['group']!='plug':assert_clear(lines,*m.bounds,(b,p['name']))
    for line in routes[b]:
        for u,v in pairwise(line['pts']):
            r=line['radius']
            box=(np.minimum(u,v)-r,np.maximum(u,v)+r)
            assert_clear(lines,*box,(b,line['id'],u))
            for p,m in pieces:
                assert not overlaps(m.bounds,box),(b,line['id'],u,p['name'])
    if b in (125,137,150,159):print(case['h'],x,b,'gap',case['fit']['gap'],'route',round(case['fit']['length'],2))
print('R6 envelope checks OK at high and low plug positions.')
