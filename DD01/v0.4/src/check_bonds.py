"""Sample areas on both mating solids, in airframe mm. No structural claim."""
import subprocess
import numpy as np
import json
from trimesh.proximity import closest_point_naive
from design import meshes,HERE
import trimesh as tm
from shapely.geometry import Polygon

def check_kit(item):
    # Rebuild the four workshop pieces. CAD unions in hatch.py have a 0.05 mm
    # overlap, so compare each assembled exterior bound and the joint planes.
    parts=[]
    for p in item['kit']['pieces']:
        a,b=p['span']
        m=tm.creation.extrude_polygon(Polygon(p['section']), b-a, engine='earcut')
        m.apply_transform([[0,0,1,a],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        parts.append(m)
    assert len(parts)==4 and len(item['kit']['seams'])==5
    assert np.allclose(tm.util.concatenate(parts).bounds,meshes[item['base'][0]].bounds)
    for seam in item['kit']['seams']:
        points=np.array(seam['face']['p'])
        for key in ['a','b']:
            m=parts[seam[key]]
            assert max(closest_point_naive(m,np.vstack([points,points.mean(0)]))[1])<1.e-5
    return len(item['kit']['seams'])


def check():
    src="import {bonds} from './bonds.js'; console.log(JSON.stringify(bonds))"
    items=json.loads(subprocess.check_output(['node','--input-type=module','-e',src],cwd=HERE))
    n=internal=0
    for item in items:
        if 'kit' in item:
            internal+=check_kit(item)
        for patch in item['glue']:
            if 'p' in patch:
                a,b,c,d=np.array(patch['p'])
                # Interpolate on a quad, including non-rectangular gussets.
                pts=[(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v
                     for u in (.075,.29,.51,.77,.92) for v in (.12,.58,.86)]
            elif 'a' in patch:
                pts=np.linspace(patch['a'],patch['b'],7)
            else:
                pts=[np.array(patch['at'])+[i,j,0] for i,j in [(0,0),(3,0),(0,3),(-3,0),(0,-3)]]
            if 'holes' in patch:
                pts=[pt for pt in pts if min(np.linalg.norm(pt-h) for h in patch['holes'])>=.68]
            for side in ('base','lift'):
                distance=np.min([closest_point_naive(meshes[k],np.array(pts))[1]
                                 for k in item[side]],axis=0)
                # The small diagonal rod end marker straddles its cutting plane.
                assert max(distance)<.1,(item['id'],side,max(distance),pts[np.argmax(distance)])
            n+=1
    assert internal==10
    print(len(items),'entries,',n,'installed and',internal,'internal markers sampled on both sides')
if __name__=='__main__':
    check()
