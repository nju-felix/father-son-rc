"""Test routed cable envelopes, not just thin centre-lines. Dimensions are provisional."""
import numpy as np
import trimesh as tm
from design import BAT, meshes, parts, rod, cable_routes
from hatch import AXIS

def intersects(m,p):
    if np.any(np.minimum(m.bounds[1],p.bounds[1]) <= np.maximum(m.bounds[0],p.bounds[0])+1e-6):
        return False
    return abs(tm.boolean.intersection([m,p],engine='manifold').volume)>1e-5

def check(ms=meshes):
    solids = {k:m for k,m in ms.items() if not parts[k]['paint']}
    # R7 seat sample: lower front feet leave a 6 x 9 through-passage.
    # Include these in the wire tests, even though they are workshop overlays.
    for side in [-1,1]:
        for i,(dx,dy,z,w,h) in enumerate([(335,-6,7,6,9),(335,6,7,6,9),
                                           (335,0,14.5,18,6),(367,0,10,18,15)]):
            center=[dx,side*223.5+dy,z]
            solids[f'seat{side}:{i}']=tm.creation.box([8,w,h,]).apply_translation(center)
    moving = {k:solids.pop(k) for k in list(solids) if k in parts and parts[k]['group']=='hatch'}
    probes=[]
    # Integer BAT slider, all 35 positions. Constant segments only need testing
    # once against static solids. Test changing segments again at every X.
    seen=set()
    for x, routes in cable_routes(list(range(125,160))).items():
        battery=meshes['BAT'].copy().apply_translation([x-BAT,0,0])
        if x==125:
            for route in routes:
                channel={'leadR':1,'leadL':2,'control':3}.get(route['id'])
                if channel:
                    p=meshes['pin'+str(channel-1)].bounds
                    end=route['pts'][-1 if channel==3 else 0]
                    assert np.allclose(end,[p[0,0], *p.mean(axis=0)[1:]]),route['id']
                if 'joinAt' in route:
                    assert len(route['ties'])==3 and route['seatPort'] in route['pts']
                    assert np.allclose(np.abs(route['seatPort']),[335,223.5,8.5])
                    # The optional sleeve must fit between ties 2 and 3 on the wing.
                    a,b=np.asarray(route['ties'][1:3])
                    assert np.allclose((a+b)/2,route['joinAt'])
                    assert np.linalg.norm(b-a)>24+2*5
        prior=[]
        for route in routes:
            pts=np.array(route['pts'])
            for tie in route['ties']:
                assert (pts==tie).all(axis=1).any()
            lead=[]
            for i,(a,b) in enumerate(zip(pts,pts[1:])):
                if i==route.get('inside'):
                    assert np.allclose(a,[104,-7,39]) and np.allclose(b,[74,-7,39])
                    continue
                tag=(route['id'],i,tuple(a),tuple(b))
                crossing=i==route.get('gap')
                if crossing:assert np.allclose((a+b)/2,route['port'])
                lead.append((tag,rod(a,b,route['radius'],12),{route['wall']} if crossing else set()))
                if i and i!=route.get('inside',-2)+1:
                    lead.append((tag+('bend',),tm.creation.icosphere(subdivisions=1,radius=route['radius']).apply_translation(a),set()))
            for tag,p,expected in lead:
                assert not intersects(battery,p),(x,tag,'BAT')
                if tag not in seen:
                    seen.add(tag)
                    hits={k for k,m in solids.items() if k!='BAT' and intersects(m,p)}
                    assert hits==expected,(x,tag,hits)
                    probes.append((tag,p))
                for other,q,_ in prior:
                    if x==125 or other[0]=='power' or tag[0]=='power':
                        assert not intersects(q,p),(x,tag,other)
            prior.extend(lead)
    for angle in range(91):
        rot=tm.transformations.rotation_matrix(np.radians(angle),[1,0,0],AXIS)
        for k,base in moving.items():
            m=base.copy().apply_transform(rot)
            for tag,probe in probes:
                assert not intersects(m,probe), (angle,k,tag)
    print('Cable envelopes OK at X125..159, 0..90 degrees. Only P0, SL, SR need passages.')

if __name__=='__main__':
    check()
