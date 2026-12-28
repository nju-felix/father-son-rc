"""Static clearance checks on the teaching geometry. No live hardware or load test."""
from pathlib import Path
from itertools import combinations
import numpy as np
import trimesh as tr

s=tr.load(Path(__file__).resolve().parents[1]/'DD01-Lite.glb',force='scene')
parts={}
for key in s.graph.nodes_geometry:
    if key.startswith('livery'):
        continue
    xf,k=s.graph[key]
    parts[key]=s.geometry[k].copy().apply_transform(xf).apply_scale(1000)

def span(key,ax):
    return np.round(parts[key].bounds[:,ax],3)
for suffix,j in [('L',1),('R',7)]:
    assert np.allclose(span('servo'+suffix,0),[347.5,370.5])
    assert abs(np.mean(span('servo'+suffix,2)))==223.5
    assert np.allclose(span('F'+str(j),0),[339,347])
    assert span('F'+str(j),0)[0]-336==3
    assert np.isclose(span('servo'+suffix,1)[0]-span('A',1)[1],1)
    assert np.isclose(span('fix'+suffix,1)[0]-11.5,2)
    assert span('back'+suffix,0)[0]>span('tape'+suffix,0)[1]
assert np.isclose(span('ESC',0)[0]-span('bolts',0)[1],2.2)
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
