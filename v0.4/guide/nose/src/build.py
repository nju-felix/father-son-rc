"""DD01 N86 ground fit. All dimensions mm, aircraft axes. Keep the 10-step original intact."""
import csv, json, runpy, tempfile, shutil
from pathlib import Path
import numpy as np
import trimesh as tm
import shapely.geometry as geo

S=Path(__file__).resolve().parent
O=S.parent
G=O.parent
with tempfile.TemporaryDirectory() as tmp:
    copy=Path(tmp)/'src'/'build_model.py'
    copy.parent.mkdir()
    shutil.copyfile(G/'src'/copy.name,copy)
    baseline=runpy.run_path(str(copy))
meshes=baseline['meshes']
parts=baseline['meta_parts']
box,add,tube,slab=(baseline[k] for k in ['box','add','tube','slab_xz'])
for k in ['P0','motor','PROP','wirePhase']:
    del meshes[k],parts[k]
from math import pi,cos,sin
cyl,plate=baseline['cyl'],baseline['plate']
join=tm.util.concatenate
def disc(y,z,r):
    return geo.Point(y,z).buffer(r,quad_segs=36)
def width(x,th,outline):
    return plate(outline,0,th).apply_transform([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
def new(k,name,shape,color,dim,how,ex=(0,0,0),kind='fixed',glue='mech'):
    add(k,name,shape,color,5,glue,ex,kind,dim)
    parts[k]['how']=how
def pin(a,b,y,z,r,n=32):
    return cyl([a,y,z],[b,y,z],r,n)
def ring(a,b,y,z,r,ir,n=32):
    return width(a,b-a,geo.Point(y,z).buffer(r,n//4).difference(disc(y,z,ir)))
def hexagon(y,z,r):
    return geo.Polygon([(y+r*cos(i*pi/3),z+r*sin(i*pi/3)) for i in range(6)])
def nuts(a,b,y,z):
    return width(a,b-a,hexagon(y,z,3.175).difference(disc(y,z,1.52)))
def screw(a,length,y,z,r=2.75,h=2.5):
    return join([pin(a,a+length,y,z,1.5),width(a-h,h,disc(y,z,r).difference(hexagon(y,z,1.4))),pin(a-h+.7,a,y,z,1.45,6)])
outer=[(y,z) for y in (-35,35) for z in (11,33)]
motor=[(y,z) for y in (-12.5,12.5) for z in (9.5,34.5)] # display ONLY
body=[(-9.5,22),(9.5,22),(0,14),(0,30)] # illustrative OEM, NOT verified
port=geo.LineString([(13.5,20.5),(13.5,23.5)]).buffer(3.5)
profiles=[]
for i in [0,1]:
    prof=geo.box(-43,-6,43,44).difference(port)
    for y,z in outer:prof=prof.difference(disc(y,z,1.6))
    for y,z in motor:prof=prof.difference(disc(y,z,4.5 if not i else 1.6))
    prof=prof.difference(disc(0,22,5 if not i else 13))
    assert prof.is_valid and prof.geom_type=='Polygon'
    profiles.append(prof)
new('N0','固定底座',width(-3,3,profiles[0]),'#bd7b3f','86 × 50 × 3 · X−3 至 0 · 顶 Z44，底 Z−6。轴心 Y0、Z22。',
    '后面贴齐健全的木端、两侧加长片及上角撑，用环氧 AB 胶。碰到裸 PP 的地方仅用试过的泡沫胶。前面干装，四个避让孔要容下 N1 背面的螺母和垫圈。中心 Ø10 试让轴尾。',(-25,0,0),glue='ab')
new('N1','可换电机板',width(-6,3,profiles[1]),'#ffd38a','86 × 50 × 3 · X−6 至 −3 · 对齐 N0 四边。前面朝桨。',
    '两面不涂胶。Ø26 中窗仅示意，先确认能避开原机短螺丝头，板背不能凸出。金属架外孔必须实物转印。单独备一片，破裂整片换。',(-82,0,0),'module')
for s,k,l in [(-1,'L','左'),(1,'R','右')]:
    a,b=sorted([s*18,s*21])
    new('N2'+k,l+'加长侧片',box(0,34,a,b,2.5,43.5),'#e5a95d','34 长 × 41 高 × 3 · X0–34 · 离中线 18–21 · Z2.5–43.5。',
        '下段外侧与原 P'+k+' 内面搭接 34 × 19，前端与 N0 背面用环氧 AB 胶。底边与裸 PP 用试片合格的泡沫胶。上段外侧留空。', (0,s*18,3),glue='ab')
    new('N3'+k,l+'上角撑',plate(geo.Polygon([(0,s*18),(20,s*18),(0,s*6)]),40.5,3),'#f79b34','20 × 12 直角三角片，厚 3 · Z40.5–43.5 · 平放，顶面齐 N2。',
        '20 边贴 N2 内面，12 边贴 N0 背面，用环氧 AB 胶。直角在 X0、距中线 18。顶盖下余 2，核实风道及胶角。',(4,s*5,19),glue='ab')
new('D2','外圈拆装螺栓 ×4',join([join([screw(-6.5,12,y,z),ring(-6.5,-6,y,z,3.5,1.6)]) for y,z in outer]),'#318a99','试用 M3 × 12，前平垫外径 7、厚 0.5。Y±35，Z11 / 33，孔 Ø3.2。',
    '从机头向后穿 N1 和 N0。前后各一平垫，后加防松螺母。交叉逐步锁紧，不压陷木面。拆前先断电、拔三相线并托住组件。',(-113,0,0),'service')
new('D3','外圈后垫和防松螺母 ×4',join([join([ring(0,.5,y,z,3.5,1.6),nuts(.5,4.5,y,z)]) for y,z in outer]),'#2b667d','M3 自锁螺母高暂取 4，平垫 0.5。离舱外壁到孔心 6，孔心到板侧边 8。',
    '用薄套筒在舱外扶住。按模型螺纹穿过锁紧段后露出 1 mm。量手边工具，外径 10 只有 1 mm 侧隙。拆装后复查锁紧力。',(20,0,0),'service')
# Factory X bracket. Both hole patterns are placeholders to be transferred, not drilling dimensions.
profile=disc(0,22,11.6)
for y,z in motor:profile=profile.union(geo.LineString([(0,22),(y,z)]).buffer(4.0))
for y,z in body:profile=profile.union(disc(y,z,3.4))
for y,z in motor+body:profile=profile.difference(disc(y,z,1.6))
profile=profile.difference(disc(0,22,4))
new('M1','原配金属十字架',width(-8,2,profile),'#808e9c','厚 2 占位，中心 Y0、Z22。内孔示例 19 / 16，外四孔用真架描点。',
    '先查变形和孔边裂纹。内孔用原机短螺钉从架背面拧入电机固定端。外孔用 D1 锁到 N1。网页示例的孔距不可作钻模。',(-103,0,0),'module')
new('D1','原架外圈螺栓组 ×4',join([join([screw(-8,10,y,z),ring(-3,-2.5,y,z,3.5,1.6),nuts(-2.5,1,y,z)]) for y,z in motor]),'#516273','M3 × 10 试算，穿原架和 N1，背面平垫及防松螺母。外孔图示 25 × 25，待量。',
    '只夹紧 M1 和 N1。背面五金穿过 N0 的避让孔，全程不得顶板。先量孔径、间距、露丝和工具空间，不能与电机短螺丝混用。',(-103,0,0),'module')
new('D0','电机原配短螺钉 ×4',join([join([pin(-8,-6,y,z,1.45),width(-6,2,disc(y,z,2.7).difference(hexagon(y,z,1.35)))]) for y,z in body]),'#3a4a54','螺纹、有效长度、孔数以原厂为准。头高暂取 2，净余 1。',
    '从十字架背面向前进电机固定端。先测允许旋入深度，手转无刮擦，防止顶绕组。模型省略电机内部螺纹。',(-102,0,0),'module')
# Front bell, vent cutouts, shaft, windings. No propeller on this ground-only mockup.
vent=disc(0,22,13.8).difference(disc(0,22,3.8))
for i in range(6):
    a=(i+.5)*pi/3
    vent=vent.difference(disc(8.7*cos(a),22+8.7*sin(a),3.18))
new('M0','A2208 无刷电机',join([width(-35,2,vent),ring(-33,-13,0,22,13.8,12.4),pin(-13,-11,0,22,13.2),pin(-11,-8,0,22,8.8)]),'#ee6815',
    '外形 Ø27.6 × 27 试摆，X−35 至 −8。轴心较翼顶高 19.5，沿原轴线前移 3。',
    '撞后先查轴弯、轴承、磁钢、外壳、出线和固定端。异常停用。装饰开孔示意，机身上保留原推力角。',(-136,0,0),'module')
new('M2','轴与电机外环',join([pin(-47,-34,0,22,1.585),pin(-36,-33,0,22,3.78),ring(-25,-17,0,22,13.95,13.81)]),'#a7b6c2',
    '轴径暂取 Ø3.17，露出约 12。脱落过的桨与夹头不装入本模型。','测轴径和跳动，核对夹头内径、锁紧及有效夹持长度。疑损件换新。',(-136,0,0),'module')
new('M3C','电机内部示意',pin(-32.5,-14,0,22,11.85),'#883a17','电机内件合并示意，不另下料。','电机不可开壳穿长螺钉，按原厂要求复检。',(-136,0,0),'module')
# Lead path and removable contacts. Separate neutral colour sleeve, three individually insulated connections.
for i,(c,lab) in enumerate([('#263040','黑'),('#f8b51c','黄'),('#d73a30','红')]):
    z=19.35+i*2.65
    path=[(-9.55,8,z),(-9.55,13.4,z),(-8,14.5,z),(-6,14.5,z),(0,13.5,z),(6,12,z+1),(12,10-2.8*i,24+5*i),(17,8-2*i,24+5*i)]
    new('W'+str(i+1),lab+'色相线',tube(path,1.04),c,'Ø2.08 示意，右侧线窗中心 Y+13.5、Z22，净孔须按带护套实测。',
        '按 A、B、C 给两端同号，先穿 N1 再穿 N0，一次穿一个绝缘插头。线根离转壳、木边和螺纹，弯曲半径按实物确认。',(-82,0,0),'module')
new('W4','三对绝缘接头与电调端',join([join([pin(17,32,8-2*i,24+5*i,2.1),tube([(32,8-2*i,24+5*i),(33.5,10,24+5*i),(33.5+2.8*i,11,23+5*i),(33.5+2.8*i,11,18)],.96)]) for i in range(3)]),'#48617c',
    '3.5 香蕉头，套管外廓按 Ø4.2 × 15 示意。X17–32，实际外形及线长待量。',
    '每对接头独立绝缘，靠舱上方可拔处收线，用可拆扎带或线夹约束到固定木片，不贴电调热面、不挡通风。拆时握绝缘套，先解线夹。',(0,0,0),'wire')
parts['ESC'].update(name='好盈 30A 电调',how='X8–66。距 N0 背 8，距 D1 螺尖名义 6。两侧各余 5，不含线束。保持通风，不能拿电调顶住前板。')
parts['BAT']['how']='原十步版占位。165.8 g 同批实称。以实机重心为准，核实绑带、线头和盖下净空。'
parts['A']['how']='原翼保留。X0 是主翼窄端中点，Y 向飞行员右侧，Z0 是翼厚中面。前面不切槽、不钻穿。'
# Colour overlays only for the exploded adhesive view, in parent-part coordinates.
glues=[]
def face(parent,center,size,medium='ab'):
    glues.append(dict(parent=parent,center=center,size=size,medium=medium))
for s,k in [(-1,'L'),(1,'R')]:
    for y,z,w,h in [(19.5,23,3,41),(22.5,12,3,19),(12,42,12,3),(17,-4,16,3)]:
        face('N0',[.06,s*y,z],[.1,w,h])
    face('N0',[.06,s*26.5,23.25],[.1,5,41.5],'foam')
    face('N2'+k,[17,s*21.06,12],[34,.10,19])
    face('N2'+k,[10,s*17.94,42],[20,.10,3])
    face('N2'+k,[17,s*19.5,2.44],[34,3,.10],'foam')
    face('P'+k,[17,s*20.94,12],[34,.1,19])
    face('A',[17,s*19.5,2.56],[34,3,.1],'foam')
face('N0',[.06,0,0],[.1,80,5],'foam')
# Register the original unmodified wing with a visual reference for its lightning livery.
for s,k,l in [(-1,'L','左'),(1,'R','右')]:
    for h,(pts,col,lab) in enumerate([
        ([(45,85),(45,65),(312,382),(312,402)],'#ed5640','红'),
        ([(45,60),(45,45),(312,362),(312,377)],'#1687c9','蓝'),
        ([(161,100),(263,193),(253,157),(312,213),(221,109),(231,144)],'#ffb023','闪电')]):
        new('Art'+k+str(h),l+'翼'+lab+'涂装参考',plate(geo.Polygon([(x,s*y) for x,y in pts]),2.505,.02),col,'原翼色带与闪电仅作方位示意。','保留现有涂装，不按此重贴。粘接处露出合格基材，干配合面和通风口不贴纸。',kind='finish',glue='none')
wood=['N0','N1','N2L','N2R','N3L','N3R']
newids=[k for k in parts if parts[k]['group'] in ('fixed','service','module')]+['W4']
for k in wood:
    parts[k]['mass']=round(meshes[k].volume*9/(100*50*3),3)
old=baseline['p0_drilled'].volume*9/15000
# Check mating boundaries and clearances for major solids; wires use envelope only.
rigid=[k for k in newids if not k.startswith('W')]
fixed='PL PR UL UR VL VR H SL SR A B0 ESC XT60 BAT'.split()
conflicts=[]
for a in rigid:
    for b in fixed+rigid[rigid.index(a)+1:]:
        if set([a,b]) in [{'D0','M0'},{'M0','M2'}]:continue
        u,v=meshes[a],meshes[b]
        if min(np.minimum(u.bounds[1],v.bounds[1])-np.maximum(u.bounds[0],v.bounds[0]))<.001:continue
        cut=tm.boolean.intersection([u,v],engine='manifold',check_volume=False)
        if abs(cut.volume)>.005:conflicts.append((a,b,round(cut.volume,3)))
print('Nominal rigid collisions (mm³)',conflicts)
print('New wood g',[(k,parts[k]['mass']) for k in wood],sum(parts[k]['mass'] for k in wood),'old',old)
assert not conflicts
for a in 'W1 W2 W3 W4'.split():
    for b in rigid+fixed+['wirePower']+['W1','W2','W3','W4']:
        if a==b:continue
        u,v=meshes[a],meshes[b]
        if min(np.minimum(u.bounds[1],v.bounds[1])-np.maximum(u.bounds[0],v.bounds[0]))<.001:continue
        cut=tm.boolean.intersection([u,v],engine='manifold',check_volume=False)
        if b not in ("M0","W4","ESC") and a!="W4":assert abs(cut.volume)<.01,(a,b,cut.volume)
        if a=="W4" and b not in ("ESC","W1","W2","W3"):assert abs(cut.volume)<.01,(a,b,cut.volume)
scene=tm.Scene()
for key,p in parts.items():
    mesh=meshes[key].copy().apply_transform(baseline['T_GLTF'])
    rgba=bytes.fromhex(p['color'].strip('#')+'ff')
    mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(baseColorFactor=list(rgba),roughnessFactor=.68,metallicFactor=.12 if key in ['M0','M2','M1','D2','D1','D3'] else 0))
    scene.add_geometry(mesh,node_name=key,geom_name=key)
    p['center']=[round(float(n),2) for n in p['center']]
    if 'how' not in p:p['how']='保留十步版第 %s 步。'%p['step']+dict(ab='木接触面用环氧 AB 胶。',foam='PP 接触面用同材试胶通过的泡沫胶。',mech='沿用原可拆固定。',tape='沿用原胶带固定。').get(p['glue'],'位置及走线按实物检查。')
# A derived fit study may request the checked geometry without regenerating N86 files.
if __name__ != 'dd01_geometry':
    (O/'DD01-N86.glb').write_bytes(scene.export(file_type='glb'))
    with (O/'DD01-N86.csv').open('w',encoding='utf-8-sig') as f:
        csv.writer(f,lineterminator='\n').writerows([['图号','部件','外廓下限 X Y Z mm','外廓上限 X Y Z mm','设计尺寸或试位','安装和复核','木件估重 g']]+[[k,p['name'],*[' / '.join(map(str,b)) for b in p['bounds']],p['dim'],p['how'],p.get('mass','')] for k in newids+list(k for k in parts if k not in newids) for p in [parts[k]]])
    (S/'data.json').write_text(json.dumps(dict(parts=parts,glues=glues,newids=newids,old=old),ensure_ascii=False,indent=1)+'\n')
