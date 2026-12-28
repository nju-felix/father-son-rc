"""DD01 v0.4 side-opening hatch. Millimetres in the airframe, metres in GLB."""
from math import radians, sqrt
from struct import pack, unpack_from
import json
import numpy as np
import trimesh as tm

from shapely.geometry import Polygon as P

AXIS = [0, -30.2, 51.7]
STATIONS = (60, 230)
# Installation example, not a measurement. Equivalent film on both contact faces
# represents the combined glue and retention tape outside the two 2 mm discs.
STACK = 4.7
TOP = 45.5 - STACK
CONTACT = 45.5 - STACK / 2


def fit_hatch(add, block, rod):
    # The two leaves share a pin. Alternating knuckles and two rows of holes
    # depict the supplied hinge. The hole pattern is illustrative, not a jig.
    hinge = np.asarray(AXIS)
    def leaf(mobile):
        shape = block(-5.5, 5.5, 1.55, 12.5, -1.2, -.4)
        for i, (lo, hi) in enumerate([(-5.5,-2.8),(-2.7,-.05),(.05,2.7),(2.8,5.5)]):
            if bool(i%2) != mobile:
                continue
            barrel = rod([lo,0,0],[hi,0,0],1.15)
            bore = rod([lo-.1,0,0],[hi+.1,0,0],.59)
            bridge = block(lo,hi,.55,1.65,-1,-.52)
            shape = tm.boolean.union([shape, barrel.difference(bore), bridge])
        for x in [-3.3, 3.3]:
            for y in [3.7,7.15,10.6]:
                shape = shape.difference(rod([x,y,-2],[x,y,0],.47,20))
        if not mobile:
            shape.apply_transform([[1,0,0,0],[0,0,-1,0],[0,-1,0,0],[0,0,0,1]])
        return shape

    def bracket(x):
        # 16 x 14 shelf, 20 x 14 back and two 10 x 10 gussets.
        # 0.05 overlap is solely for robust CAD unions, not a cut allowance.
        z = TOP - 3
        shelf = block(x - 8, x + 8, 10, 24, z, TOP)
        back = block(x - 10, x + 10, 21, 24, z - 14, z + .05)
        tri = P([(11, z+.05), (21.05, z+.05), (21.05, z-10)])
        g_base = tm.creation.extrude_polygon(tri, 3.0, engine='earcut')
        # Map extrude (u=Y, v=Z, w=X) -> airframe (X, Y, Z)
        g_base.apply_transform([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
        g_fore = g_base.copy().apply_translation([x - 8, 0, 0])
        g_aft = g_base.copy().apply_translation([x + 5, 0, 0])
        return tm.boolean.union([shelf, back, g_fore, g_aft], engine='manifold')

    upper, lower = leaf(True), leaf(False)
    for key,name,x in zip('FR','前后',STATIONS):
        h,m,b = 'H'+key,'M'+key,'B'+key
        offset=hinge+[x,0,0]
        add(h, name+'合页 · 盖叶',upper.copy().apply_translation(offset),'hinge','hatch',(0,0,138))
        add(h+'b', name+'合页 · 壁叶',lower.copy().apply_translation(offset),'hinge','latch',(0,-56,24))
        add(h+'p', name+'合页 · 轴销',rod(offset+[-5.65,0,0],offset+[5.65,0,0],.5),'pivot','latch',(-28,-56,24))
        add(m, name+'磁铁 · 盖下',rod([x,17,43.5],[x,17,45.5],5,48),'copper','hatch',(0,0,119))
        add(m+'b', name+'磁铁 · 台上',rod([x,17,TOP],[x,17,TOP+2],5,48),'blue','latch',(0,56,45))
        add('pad'+m,name+'盖侧胶带等效层',rod([x,17,CONTACT],[x,17,43.5],5,48),'ice','hatch',(0,0,119))
        add('pad'+m+'b',name+'台侧胶带等效层',rod([x,17,TOP+2],[x,17,CONTACT],5,48),'teal','latch',(0,56,45))
        add(b, name+'加强磁铁托台',bracket(x),'honey','latch',(0,56,24))


def validate_hatch(meshes, parts, overlap, battery):
    """Check actual solids. Reuse rest-state checks for invariant mesh pairs."""
    moving={k for k,p in parts.items() if k in meshes and p['group']=='hatch' and not p['paint']}
    stationary={k:m for k,m in meshes.items() if k not in moving and not parts[k]['paint']}
    for tag in 'FR':
        stack = ['H','M'+tag,'padM'+tag,'padM'+tag+'b','M'+tag+'b','B'+tag]
        stack = [k for k in stack if k in meshes]  # bare magnet pair at 4.0 mm
        for hi,lo in zip(stack,stack[1:]):
            assert np.isclose(meshes[hi].bounds[0,2],meshes[lo].bounds[1,2]),(hi,lo)
        assert np.isclose(meshes['B'+tag].bounds[1,2],meshes['M'+tag+'b'].bounds[0,2])
    # Union envelope for every battery position, without plug / wires.
    bounds = meshes['BAT'].bounds.copy()
    bounds[:,0] += [125-battery,159-battery]
    stationary['BAT']=tm.creation.box(bounds[1]-bounds[0]).apply_translation(bounds.mean(axis=0))
    sb={k:m.bounds for k,m in stationary.items()}
    for degree in range(91):
        transform=tm.transformations.rotation_matrix(radians(degree),[1,0,0],AXIS)
        for k in moving:
            mesh=meshes[k].copy().apply_transform(transform)
            lo,hi=mesh.bounds
            for j,(a,b) in sb.items():
                if (np.minimum(hi,b)-np.maximum(lo,a)).min() < 1e-5:
                    continue
                assert not overlap({k:mesh,j:stationary[j]}), (degree,k,j)
    print('Hatch sweep 0..90°, step 1°, battery envelope X72..212: OK')


def animate(glb, parts):
    """Place meshes under one offset pivot so GLB and the viewer use the same rig."""
    size=unpack_from('<I',glb,12)[0]
    doc=json.loads(glb[20:20+size])
    buf=bytearray(glb[28+size:])
    nodes=doc['nodes']
    roots=doc['scenes'][doc['scene']]['nodes']
    moving=[i for i in roots if nodes[i]['name'] in parts and parts[nodes[i]['name']]['group']=='hatch']
    assert {nodes[i]['name'] for i in moving}=={k for k,p in parts.items() if p['group']=='hatch'}
    pivot=len(nodes)
    doc['scenes'][doc['scene']]['nodes']=[i for i in roots if i not in moving]+[pivot]
    xyz=[0,AXIS[2]/1000,-AXIS[1]/1000]
    nodes.extend([dict(name='LidPivot',translation=xyz,children=[pivot+1]),
                  dict(name='LidRest',translation=[-v for v in xyz],children=moving)])
    def accessor(values, typ):
        raw=np.asarray(values,dtype='<f4')
        view=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=raw.nbytes))
        buf.extend(raw.tobytes())
        data=dict(bufferView=view,componentType=5126,count=len(raw),type=typ)
        if typ=='SCALAR':
            data.update(min=[float(raw.min())],max=[float(raw.max())])
        doc['accessors'].append(data)
        return len(doc['accessors'])-1

    start=[0,0,0,1]
    end=[sqrt(.5),0,0,sqrt(.5)]
    sampler={'input':accessor([0,1.4,2.6,4,4.8],'SCALAR'),
             'output':accessor([start,end,end,start,start],'VEC4'),'interpolation':'LINEAR'}
    doc['animations']=[dict(name='DD01_Hatch',samplers=[sampler],
                            channels=[dict(sampler=0,target=dict(node=pivot,path='rotation'))])]
    doc['buffers'][0]['byteLength']=len(buf)
    raw=json.dumps(doc,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    return (pack('<4sIII4s',b'glTF',2,28+len(raw)+len(buf),len(raw),b'JSON')+raw+
            pack('<I4s',len(buf),b'BIN\x00')+buf)
