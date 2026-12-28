"""Paper Swallow 840 DD01 v0.4. X aft from wing root LE, Y pilot right, Z up.
All dimensions in mm. Export GLB in metres with Y vertical."""
from pathlib import Path
import csv, json, subprocess
import hatch
from itertools import combinations
from math import sin, cos, atan2, radians, degrees, hypot, pi
import numpy as np
import trimesh as tm
from shapely.geometry import Polygon as P, box as rect
from shapely import affinity as af

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
PP,PLY,CFRP=163/450000,9/5000,1.55e-3
WOOD,FOAM,EQUIP,BU='椴木估算','整板折算','同批复称','安装估算'
BAT=137
parts={}; meshes={}; ledger=[]; pp={}; ply={}
palette=dict(paper='#f9faf6',ice='#d9ebe9',navy='#143449',ink='#102735',
    teal='#087f83',aqua='#47c4b7',fire='#ff622f',honey='#e6b474',oak='#be834a',
    rubber='#202936',steel='#9eafbc',silver='#d4dde1',brass='#efb047',
    graphite='#354556',blue='#057c99',hinge='#d8e3f3',pivot='#244451',copper='#d86722')
def plate(p,z,t):
    return tm.creation.extrude_polygon(p,t,engine='earcut').apply_translation([0,0,z])
def slab(p,y,t):
    return plate(p,0,t).apply_transform([[1,0,0,0],[0,0,-1,y+t/2],[0,1,0,0],[0,0,0,1]])
def block(a,b,c,d,e,f):
    return tm.creation.box([b-a,d-c,f-e]).apply_translation([(a+b)/2,(c+d)/2,(e+f)/2])
def rod(start,end,r,ns=32):
    return tm.creation.cylinder(segment=[start,end],radius=r,sections=ns)
def add(k,label,m,col,group,move=(0,0,0),decal=False):
    assert k not in parts and m.is_volume, (k,m.volume)
    meshes[k]=m
    parts[k]=dict(name=label,group=group,move=move,paint=decal,color=palette[col])
def weight(k,label,g,x,z,origin):
    ledger.append(dict(id=k,name=label,g=round(g,3),x=round(x,3),z=round(z,3),source=origin))
def count(k,source,area):
    x,y,z=meshes[k].center_mass
    weight(k,parts[k]['name'],area*(PP if source==FOAM else PLY),x,z,source)
def panel(k,name,p,z,col='paper',group='wing',move=(0,0,0),m=None):
    add(k,name,plate(p,z,5) if m is None else m,col,group,move)
    pp[k]=p
    count(k,FOAM,p.area)
def wood(k,label,m,w,h,group,move):
    add(k,label,m,'honey',group,move)
    ply[k]=(w,h)
    assert abs(m.volume-w*h*3)<.01
    count(k,WOOD,w*h)
def vv(cg):
    return sum(p.area*(p.centroid.x-cg) for p in [fin,fin,crest,spine,keel])/(outline.area*840)
def side(p,s):
    return af.scale(p,1,s,origin=(0,0))
def vert(p,y):
    return slab(af.translate(p,0,2.5),y,5)
def belly(p,y):
    return slab(P([(x,-2.5-z) for x,z in p.exterior.coords]),y,5)

# Separate the fixed joints from the hinge line by 20 mm.
outline=P([(0,-40),(0,40),(320,420),(525,420),(525,-420),(320,-420)])
base=outline.intersection(rect(0,-420,484,420))
for s in [-1,1]:
    base=base.difference(side(rect(464,68,490,379),s))
panel('A','主翼 · 固定段延至 X484',base,-2.5)
panel('T0','中段后缘 136 × 41',rect(484,-68,525,68),-2.5)
fin=P([(320,0),(389,94),(520,94),(545,65),(545,0)])
crest=P([(374,0),(488,50),(525,0)])
panel('K','中央折片 K · 高 50',crest,0,'teal','fins',(0,0,64),vert(crest,0))
spine=P([(0,0),(0,43),(275,43),(312,0)])
h=rect(0,-29,275,29)
for x in (14,25,36,47,247,258):
    h=h.difference(rect(x,-16,x+4,16))
panel('H','侧翻舱盖 · 六道通风口',h,45.5,'teal','hatch',(0,0,138))
# White stencil on the hatch; small decals are included in the finish budget.
D=P([(0,0),(14,0),(18,4),(18,20),(14,24),(0,24)],
    holes=[[(5,5),(11,5),(13,7),(13,17),(11,19),(5,19)]])
zero=rect(0,0,18,24).difference(rect(5,5,13,19))
one=P([(2,3),(8,0),(13,0),(13,24),(8,24),(8,6),(2,8)])
for i,p in enumerate([D,D,zero,one]):
    add('type'+str(i),'舱盖标记',plate(af.translate(p,93+i*23,-12),50.53,.05),
        'paper','hatch',(0,0,138),True)
for i,col in enumerate(['fire','paper']):
    add('slash'+str(i),'标记',plate(af.translate(P([(0,0),(6,0),(14,24),(8,24)]),191+i*10,-12),50.53,.05),col,'hatch',(0,0,138),True)

rl=hypot(37,43)
prof=P([(275,45.5),(312,2.5),(312+215/rl,2.5+185/rl),(275+215/rl,45.5+185/rl)])
panel('C','斜后盖',rect(0,0,rl,58),0,'teal','bay',(36,0,49),slab(prof,0,58))
keel=P([(0,0),(6,68.5),(206,68.5),(314,0)])
panel('B0','中央腹脊 · 末端 X314',keel,0,'teal','keel',(0,0,-85),belly(keel,0))
panel('B1','滑靴托底 200 × 24',rect(6,-12,206,12),-76,'ice','keel',(0,0,-85))
for i in range(2):
    wood('D'+str(i),'滑靴耐磨条 100 × 22',block(6+100*i,106+100*i,-11,11,-79,-76),100,22,'keel',(0,0,-85))
    wood('W'+str(i),'固定电池托板 75 × 38',block(70+75*i,145+75*i,-19,19,2.5,5.5),75,38,'tray',(0,0,27))
gus=P([(10,0),(30,24),(175,24),(195,0)])
wood('P0','前防火墙 50 × 50',block(-3,0,-25,25,-6,44),50,50,'nose',(-45,0,0))
for z,l in [(4,'T'),(-4,'B')]:
    add('R'+l,('上' if z>0 else '下')+'连续主杆 652 mm',rod([326,-326,z],[326,326,z],1.5),'graphite','spar',(0,0,z*8))
    weight('R'+l,parts['R'+l]['name'],652*CFRP*pi*1.5**2,326,z,'碳杆估算')

for s,l,cn in [(1,'R','右'),(-1,'L','左')]:
    mv=(0,s*65,30)
    panel('T'+l,cn+'固定翼尖后缘',side(rect(484,379,525,420),s),-2.5)
    cross=P([(464,2.5),(525,2.5),(525,-2.5),(469,-2.5)])
    panel('E'+l,cn+'升降副翼 309 × 61',side(rect(464,69,525,378),s),-2.5,
          'ice','elev'+l,(50,0,0),slab(cross,s*223.5,309))
    panel('F'+l,cn+'上折翼尖 · 高 94',fin,0,'navy','fins',mv,vert(fin,s*417.5))
    panel('S'+l,cn+'舱壁 · 净宽 48',spine,0,'paper','bay',(0,s*56,24),vert(spine,s*26.5))
    panel('G'+l,'腹脊根部补片',gus,0,'ice','keel',(0,0,-85),belly(gus,s*5))
    for k,pts,c in [
        ('lead',[(2,40),(317,413),(365,413),(40,40)],'navy'),
        ('aqua',[(48,42),(375,413),(386,413),(66,49)],'aqua'),
        ('pin',[(168,171),(222,235),(244,235),(191,171)],'fire'),
        ('hinge',[(454,69),(464,69),(464,378),(454,378)],'teal')]:
        add(k+l,'涂装示意',plate(side(P(pts),s),2.62 if k=='pin' else 2.51,.09),c,'wing',decal=True)
    for i,(y,w) in enumerate([(322,13),(344,5)]):
        add('badge'+l+str(i),'涂装示意',plate(side(rect(474,y,525,y+w),s),2.51,.09),'fire','elev'+l,(50,0,0),True)
    for j,(pts,col) in enumerate([
       ([(356,14),(406,76),(425,76),(375,14)],'aqua'),
       ([(416,14),(464,76),(514,76),(537,53),(537,14)],'fire'),
       ([(424,14),(454,51),(472,51),(443,14)],'paper')]):
        for face in [1,-1]:
            add('flag'+l+str(j)+('a' if face>0 else 'b'),'翼尖涂装',
                slab(P(pts),s*417.5+face*(2.59+.12*j),.1),col,'fins',mv,True)
    # Flat axial contact at X45 and X313. Cap plates under the joints.
    def twin(x1,x2,y1,y2,z1,z2):
        return block(x1,x2,*sorted([s*y1,s*y2]),z1,z2)
    wood('P'+l,'前座上侧片 60 × 19',twin(0,60,21,24,2.5,21.5),60,19,'nose',(-45,0,0))
    wood('U'+l,'前座翼下承座 45 × 16',twin(0,45,9,25,-5.5,-2.5),45,16,'nose',(-45,0,0))
    wood('V'+l,'前座下盖片 60 × 27',twin(0,60,10,37,-8.5,-5.5),60,27,'nose',(-45,0,0))
    wood('J'+l,'斜杆后端垫块 11.5 × 30',twin(313,324.5,292,322,-5.5,-2.5),11.5,30,'joint',(0,0,-35))
    wood('Q'+l,'后节点盖片 26 × 30',twin(305,331,292,322,-8.5,-5.5),26,30,'joint',(0,0,-60))
    vec=np.array([268,s*284,0]); dl=np.linalg.norm(vec); start=np.array([45,s*20,-4])
    cylinder=rod(start-vec*5/dl,start+vec*(1+5/dl),1.5)
    m=tm.boolean.intersection([cylinder,block(45,313,-320,320,-6,-2)],engine='manifold')
    add('Y'+l,'翼下斜杆 · 两端按 X 平面修齐',m,'graphite','spar',(0,0,-24))
    weight('Y'+l,parts['Y'+l]['name'],dl*CFRP*pi*1.5**2,179,-4,'碳杆估算')
    y=223.5*s
    add('servo'+l,'MG90S 舵机',block(339.5,362.5,y-6,y+6,2.5,24.5),'navy','servo',(0,0,60))
    add('arm'+l,'摆臂示意',rod([357,y,24.5],[357,y,30],3),'steel','servo',(0,0,60))

    add('horn'+l,'舵角 · 随舵面转动',slab(P([(470,2.5),(484,2.5),(477,17.5),(474,17.5)]),y,2.2),'fire','elev'+l,(50,0,0))
    link=tm.boolean.difference([rod([357,y,30],[475,y,17.5],.85),meshes['arm'+l],meshes['horn'+l]],engine='manifold')
    add('link'+l,'连杆 · 中立示意',link,'steel','link',(0,0,60))
    weight('servo'+l,'MG90S 单只',17,351,13.5,EQUIP)

add('BAT','3S 2200 · 电池外廓待实测',block(BAT-53,BAT+53,-17.5,17.5,5.5,32.5),'navy','battery',(0,0,75))
weight('BAT','3S 2200 电池',165.8,BAT,19,EQUIP)
for i,x in enumerate([115,161]):
    for j,m in enumerate([block(x,x+10,-19,19,32.5,34),block(x,x+10,-20,-19,2.5,34),block(x,x+10,19,20,2.5,34)]):
        add('strap'+str(i)+str(j),'固定绑带 · 锚固待试件',m,'fire','straps',(0,0,90))
add('ESC','好盈 30A V2 电调',block(8,66,-13,13,2.5,18.5),'rubber','gear',(0,0,55))
weight('ESC','好盈 30A V2',38.1,37,10.5,EQUIP)
for j in range(6):
    add('heat'+str(j),'散热示意',block(12+j*9,16+j*9,-12,12,18.5,20),'steel','gear',(0,0,55))
# Loose, mated plug above the front part of the tray. Its envelope and cable
# bends must be checked against the actual plug, strain relief and battery.
plug=tm.boolean.union([block(74,104,-14.5,.5,34.4,43.6),
                       block(87,90,-15,1,34,44)],engine='manifold')
add('XT60','XT60 主插头 · 插合占位',plug,'honey','gear',(0,-37,71))
add('RX','iA6B 接收机',block(246,294,-13.5,13.5,2.5,17.5),'blue','gear',(0,0,55))
weight('RX','iA6B 接收机',15,270,10,EQUIP)
for j in range(6):
    # View from nose with the label up. +Y is viewer left. Pitch illustrative.
    y=9-3*j
    pins=[block(238.9,246,y-.35,y+.35,z-.35,z+.35) for z in (7.46,10,12.54)]
    pin=(tm.boolean.union(pins+[block(231,239,y-1.4,y+1.4,6.25,13.75)],engine='manifold')
         if j<3 else tm.util.concatenate(pins))
    add('pin'+str(j),'PWM 插接位 CH'+str(j+1),pin,'brass','gear',(-6,0,55))

# Package and prop envelopes, no prescribed motor shim.


# 5. Simplified measured package. X0 thrust reference and X-42 prop centre
# share a horizontal Z22 axis. No assumed shim, no claim of pitch trim.
def motor(k,name,x0,x1,r,col):
    add(k,name,rod([x0,0,22],[x1,0,22],r,48),col,'motor',(-94,0,0))
motor('mount','安装座示意',-6,-3,15,'graphite')
motor('can','A2208 KV1800',-30,-6,14,'fire')
motor('head','电机端盖',-32,-30,12,'steel')
motor('hub','桨夹示意',-40,-32,5,'graphite')
motor('nut','桨帽示意',-48,-44,5,'silver')
# Swept silhouette placeholder; not a blade profile.
blade=P([(-7,0),(-7,21),(-3,60),(0,75),(3,76.1),(6,72),(9,30),(7,0)])
prop=blade.union(af.scale(blade,-1,-1,origin=(0,0)))
pm=plate(prop,-44,4).apply_transform([[0,0,1,0],[1,0,0,0],[0,1,0,22],[0,0,0,1]])
add('PROP','6040 桨 · 仅作外廓示意',pm,'rubber','motor',(-94,0,0))
weight('motor','A2208 含架和螺丝',47,-18,22,EQUIP)
weight('prop','6040 单桨（两支 13.5 g）',6.75,-42,22,'均分')
for k,n,g,x,z in [
 ('hardware','连杆、舵角与快调',10,414,14),
 ('bands','电池固定与防滑',6,143,15),
 ('nose','桨夹、接头与线束余量',14,68,12),
 ('glue','胶合、包带和配色预算',28,194,1),
 ('tail','后缘接头与铰链增量',5,475,2)]:
    weight(k,n,g,x,z,BU)

# The original 15 plywood cuts are unchanged. Additional brackets use offcuts.
hatch.fit_hatch(add, block, rod)
for tag,x in zip("FR",hatch.STATIONS):
    k="B"+tag
    weight(k,parts[k]['name'],(16*14+20*14+10*10)*PLY,x,meshes[k].center_mass[2],WOOD)
    for suffix in ('','b'):
        k='M'+tag+suffix
        weight(k,parts[k]['name'],3.6/4,x,meshes[k].center_mass[2],'四磁铁实测均分')

def cable_routes(positions):
    # One path definition drives GLB, mobile viewer, documentation and tests.
    js="import {routes} from './details.js'; console.log(JSON.stringify("+json.dumps(positions)+".map(x=>[x,routes(x)])))"
    return dict(json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=HERE)))

def wire_models():
    for r in cable_routes([BAT])[BAT]:
        pts=np.array(r['pts'])
        # Feed-throughs remain uncut. Do not render wire inside a connector or wall.
        pieces=[rod(a,b,r['radius'],12) for i,(a,b) in enumerate(zip(pts,pts[1:]))
                if i not in (r.get('gap'),r.get('inside'))]
        pieces.extend(tm.creation.icosphere(subdivisions=1,radius=r['radius']).apply_translation(p)
                      for i,p in enumerate(pts[1:-1],1) if i not in (r.get('inside'),r.get('inside',-2)+1))
        yield 'wire_'+r['id'],tm.util.concatenate(pieces),r['color']


def balance(bat=BAT,extra=0,omit=()):
    rows=[(r['g'],bat if r['id']=='BAT' else r['x'],r['z']) for r in ledger if r['id'] not in omit]
    g,x,z=np.array(rows+[(extra,475,0)]).T
    return sum(g),float(g@x/sum(g)),float(g@z/sum(g))

def nesting():
    # Sheet 1: transverse. Sheet 2: all detached parts with 8+ mm separation.
    boards=[{'A':af.translate(af.rotate(pp['A'],90,origin=(0,0)),450,8)},{}]
    for k,x,y,turn in [
      ('EL',10,10,90),('ER',330,10,90),('T0',650,10,90),('TR',800,10,0),('TL',850,10,0),
      ('FL',10,85,0),('FR',247,85,0),('B0',490,85,0),
      ('SL',10,190,0),('SR',334,190,0),('K',664,190,0),
      ('H',10,251,0),('C',300,251,0),('B1',370,251,0),('GL',590,251,0),('GR',590,287,0)]:
        q=af.rotate(pp[k],turn,origin=(0,0))
        boards[1][k]=af.translate(q,x-q.bounds[0],y-q.bounds[1])
    assert set(pp)==set(boards[0])|set(boards[1])
    cuts=[[('P0',0,0),('UR',52,0),('UL',52,18)],
          [('W0',0,0),('JL',78,0)],[('W1',0,0),('JR',78,0)],
          [('D0',0,0),('D1',0,24)],
          [('VL',0,0),('PL',0,29),('QL',62,0)],
          [('VR',0,0),('PR',0,29),('QR',62,0)]]
    woods=[{k:rect(x,y,x+ply[k][0],y+ply[k][1]) for k,x,y in sheet} for sheet in cuts]
    assert sorted(k for sh in woods for k in sh)==sorted(ply)
    for sheets,w,h,margin,gap in [(boards,900,500,6,8),(woods,100,50,0,2)]:
        for sheet in sheets:
            for k,p in sheet.items():
                assert rect(margin,margin,w-margin,h-margin).covers(p),k
            for a,b in combinations(sheet.values(),2):
                assert a.distance(b)>=gap-1e-6,(a.bounds,b.bounds,a.distance(b))
    return [{k:[list(r.coords) for r in [p.exterior,*p.interiors]] for k,p in board.items()}
            for board in boards+woods]

def overlap(ms,quiet=False):
    """Boolean volume after broad phase, nominal stationary solid parts only."""
    aabbs={k:m.bounds for k,m in ms.items() if not parts[k]['paint']}
    errors=[]
    for a,b in combinations(aabbs,2):
        (lo1,hi1),(lo2,hi2)=aabbs[a],aabbs[b]
        if np.min(np.minimum(hi1,hi2)-np.maximum(lo1,lo2))<1.e-5: continue
        mm=tm.boolean.intersection([ms[a],ms[b]],engine='manifold')
        if abs(mm.volume)>.002: errors.append((a,b,round(float(mm.volume),4)))
    if errors and not quiet: print('Overlap mm3',errors)
    return errors

def export():
    # When viewed from the tail, starboard Y maps to screen right (-GLB Z).
    scene=tm.Scene()
    geometry=[(k,m,parts[k]['color']) for k,m in meshes.items()]+list(wire_models())
    for k,m,hex_color in geometry:
        obj=m.copy()
        obj.apply_transform([[.001,0,0,0],[0,0,.001,0],[0,-.001,0,0],[0,0,0,1]])
        color=bytes.fromhex(hex_color[1:]) + bytes([255])
        obj.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            baseColorFactor=list(color),metallicFactor=.32 if k in ['head','nut','can','mount'] else .04,
            roughnessFactor=.62,doubleSided=True))
        scene.add_geometry(obj,node_name=k,geom_name=k)
    raw=scene.export(file_type='glb')
    (OUT/'DD01-v04.glb').write_bytes(hatch.animate(raw,parts))
    reload=tm.load_scene(OUT/'DD01-v04.glb')
    assert np.isclose(reload.geometry['A'].extents[2],.84)
    assert reload.geometry['ER'].centroid[2]<0<reload.geometry['EL'].centroid[2]
    assert len(reload.geometry)==len(geometry)

def gap(down):
    # Rigid nose-down rotation (positive) about transverse axis. Minimum height
    # on the actual skid contact plane or the tail. Tube axis X, prop R=76.2.
    a=radians(down)
    def low(m): return min(m.vertices[:,0]*sin(a)+m.vertices[:,2]*cos(a))
    floor=min(low(m) for k,m in meshes.items() if k!='PROP')
    return -42*sin(a)+(22-76.2)*cos(a)-floor

def run():
    assert not overlap(meshes)
    hatch.validate_hatch(meshes,parts,overlap,BAT)
    for bx in [125,159]:
        ms=meshes.copy()
        ms['BAT']=ms['BAT'].copy().apply_translation([bx-BAT,0,0])
        assert not overlap(ms)
        assert 70<=bx-53 and bx+53<=220
    for a in [-12,0,12]:
        ms=meshes.copy()
        # Linkage ends only indicative. Check the chord, horn, slot and adjacent fixed pieces.
        for k in list(ms):
            group=parts[k]['group']
            if group=='link': del ms[k]
            if group.startswith('elev'):
                r=tm.transformations.rotation_matrix(radians(a),[0,-1,0],[464,0,2.5])
                ms[k]=ms[k].copy().apply_transform(r)
        assert not overlap(ms)
    for a,b,x in [('UR','YR',45),('YR','JR',313),('UL','YL',45),('YL','JL',313)]:
        assert np.isclose(meshes[a].bounds[1,0],x) and np.isclose(meshes[b].bounds[0,0],x)
        m=meshes[b if x==45 else a]
        face=m.vertices[np.isclose(m.vertices[:,0],x)]
        other=meshes[a if x==45 else b].bounds
        assert np.all(face[:,1:]>=other[0,1:]-.001) and np.all(face[:,1:]<=other[1,1:]+.001)
    assert outline.area==319400
    assert (outline.area-sum(pp[k].area for k in ['A','EL','ER','T0','TR','TL']))==244
    assert dl*2+20+4<1000
    mass,x,z=balance()
    # Aligned symmetric horseshoe grid from review; run on the actual nominal
    # outline and flap stations, without the four 1 mm end slots.
    from aero import vlm
    grids=[vlm(n) for n in (1,2,3)]
    np_x=grids[-1]['np_mm']
    mac=2*(525-outline.centroid.x)
    options=[]
    for height in (86,90,94):
        alt=P([(320,0),(389,height),(520,height),(545,round(65*height/94)),(545,0)])
        d=2*PP*(alt.area-fin.area)
        cx=(mass*x+2*PP*(alt.centroid.x*alt.area-fin.centroid.x*fin.area))/(mass+d)
        proxy=vv(cx)+2*(alt.area*(alt.centroid.x-cx)-fin.area*(fin.centroid.x-cx))/(outline.area*840)
        options.append([height,mass+d,cx,proxy])
    result=dict(stack=hatch.STACK,tips=options,mass=mass,x=x,z=z,bat=BAT,area=outline.area/10000,mac=mac,ar=840**2/outline.area,
            neutral=np_x,vlm=grids,sm=100*(np_x-x)/mac,loading=mass/(outline.area/10000),
            side=vv(x),sideSlope=vv(1)-vv(0),roll=degrees(atan2(11,z+79)),
            rod=dl,clearance={d:gap(d) for d in (0,5,10,15,20)},
            sweep={b:[balance(b,g)[1] for g in (0,5,10,15)] for b in (125,BAT,159)},
            noDrive=balance(omit=('motor','prop','ESC'))[1],groups={
                src:round(sum(r['g'] for r in ledger if r['source']==src),3)
                for src in dict.fromkeys(r['source'] for r in ledger)})
    assert abs(grids[-2]['np_mm']-np_x)<1 and 0<gap(15)<gap(0)
    print(json.dumps(result,ensure_ascii=False,indent=1))
    data=dict(info=result,parts=parts,ledger=ledger,sheets=nesting())
    (HERE/'plan.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    with (OUT/'DD01-v04-mass.csv').open('w',encoding='utf-8-sig') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['编号','部件','质量 g','中心 X mm','中心 Z mm','依据'])
        wr.writerows(r.values() for r in ledger)
    export()

if __name__=='__main__':
    run()
