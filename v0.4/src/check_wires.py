"""Check the proposed paths against the same meshes as the interactive atlas.
The 0.05 mm probe tests centre-lines only. It is not a wire size or drilling jig.
"""
import json
from math import radians
import subprocess
import numpy as np
import trimesh as tm
from design import HERE, BAT, meshes, parts, rod
from hatch import AXIS

def check():
    js = """import {routes} from './details.js'
            console.log(JSON.stringify([125,137,159].map(x=>[x,routes(x)])))"""
    data = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js], cwd=HERE))
    solids = {k:m for k,m in meshes.items() if not parts[k]['paint']}
    moving = {k:solids.pop(k) for k in list(solids) if parts[k]['group']=='hatch'}
    probes = []
    for x, routes in data:
        solids['BAT'] = meshes['BAT'].copy().apply_translation([x-BAT,0,0])
        for route in routes:
            pts = np.array(route['pts'])
            for tie in route['ties']:
                assert (pts==tie).all(axis=1).any()
            for i,(a,b) in enumerate(zip(pts,pts[1:])):
                # Allow the end of the lead to touch the device at its terminal.
                unit = (b-a)/np.linalg.norm(b-a)
                probe = rod(a+(.2*unit if i==0 else 0),
                            b-(.2*unit if i==len(pts)-2 else 0), .05, 12)
                tag = (x, route['id'], i)
                hits = {k for k,m in solids.items() if intersects(m,probe)}
                crossing = i==route.get('gap')
                assert hits == ({route['wall']} if crossing else set()), (tag, hits)
                if crossing:
                    assert np.allclose((a+b)/2, route['port'])
                if x==137 or route['id']=='power':
                    probes.append((tag,probe))
    # Static cables against moving parts over the entire opening sequence.
    for angle in range(91):
        rot=tm.transformations.rotation_matrix(radians(angle),[1,0,0],AXIS)
        for k,base in moving.items():
            m=base.copy().apply_transform(rot)
            for tag,probe in probes:
                assert not intersects(m,probe), (angle,k,tag)
    print('Five paths at X125, X137, X159 and hatch 0..90° OK. Only P0, SL, SR need passages.')

def intersects(m,p):
    if np.any(np.minimum(m.bounds[1],p.bounds[1]) <= np.maximum(m.bounds[0],p.bounds[0])):
        return False
    return abs(tm.boolean.intersection([m,p],engine='manifold').volume)>1e-5

if __name__=='__main__':
    check()
