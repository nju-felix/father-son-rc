"""Sample areas on both mating solids, in airframe mm. No structural claim."""
import subprocess
import numpy as np
import json
from trimesh.proximity import closest_point_naive
from design import meshes,HERE

def check():
    src="import {bonds} from './bonds.js'; console.log(JSON.stringify(bonds))"
    items=json.loads(subprocess.check_output(['node','--input-type=module','-e',src],cwd=HERE))
    n=0
    for item in items:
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
    print(len(items),'entries,',n,'contact markers sampled on both sides')
if __name__=='__main__':
    check()
