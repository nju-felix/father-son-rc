"""Run after model.py --side. Reject static part interference and verify nominal fit."""
from pathlib import Path
from itertools import combinations
import numpy as np
import trimesh as tr

s=tr.load(Path(__file__).resolve().parents[1]/'side/DD01-S.glb',force='scene')
parts={}
for key in s.graph.nodes_geometry:
    if key.startswith('livery'):
        continue
    xf,k=s.graph[key]
    parts[key]=s.geometry[k].copy().apply_transform(xf).apply_scale(1000)

def span(key,ax):
    return np.round(parts[key].bounds[:,ax],3)
assert np.isclose(span('BAT',0)[0]-span('ESC',0)[1],10)
checked=0
for a,b in combinations(parts,2):
    m,n=parts[a],parts[b]
    if not (np.minimum(m.bounds[1],n.bounds[1])-np.maximum(m.bounds[0],n.bounds[0])>.001).all():
        continue
    assert m.is_volume and n.is_volume,(a,b)
    v=tr.boolean.intersection([m,n],engine='manifold').volume
    assert abs(v)<.001,(a,b,v)
    checked+=1
print(len(parts),'parts,',checked,'overlapping bounds tested by volume. Static mock-up only.')
for side in 'LR':
    assert np.allclose(span('deck'+side,0), [347,371])
    assert np.allclose(np.sort(abs(span('deck'+side,2))),[196.5,236.5])
    assert np.isclose(span('deck'+side,1)[0]-span('A',1)[1],5)
    assert span('deck'+side,0)[0]-span('mask'+side,0)[1]==11
    assert np.allclose(span('servo'+side,0),[347.5,370.5])
    assert np.isclose(span('servo'+side,1)[0]-span('deck'+side,1)[1],.3)
    assert np.isclose(span('back'+side,0)[0]-474,2)
    print(side,'arm sweep clearance from case/straps and plate, no rod attached')
    for a in range(-45,46,5):
        arm=parts['arm'+side].copy().apply_transform(tr.transformations.rotation_matrix(
            np.radians(a),[0,0,1],[353,16.8,0]))
        for k in ('deck','tieI','tieO','ear','servo','wire_lead'):
            v=tr.boolean.intersection([arm,parts[k+side]],engine='manifold').volume
            assert abs(v)<.001,(a,k,side,v)

import fitz
root=Path(__file__).resolve().parents[1]/'side'
with fitz.open(root/'DD01-S.pdf') as d:
    assert len(d)==2
    assert all(abs(p.rect.width*25.4/72-210)<.01 for p in d)
    rects={tuple(round(v*25.4/72,2) for v in r['rect']) for r in d[1].get_drawings()}
    assert (145,43,195,43) in rects
    for x in [13,56]:
        assert (x,49,x+40,73) in rects
    for x in [105,117,129,141]:
        assert (x,49,x+9,73) in rects
    for x in [57,153]:
        assert (x-20,152,x+20,176) in rects
        for i in (x-20,x+11):
            assert (i,152,i+9,176) in rects
    print('2 A4, calibration ruler, 6 parts, 4 footprints checked.')
