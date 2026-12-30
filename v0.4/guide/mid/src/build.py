"""Build the reversible M143 study from the 10-step DD01 model without modifying it."""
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
for k in ['patchSL0','patchSL1','patchSR0','patchSR1','velcro','BAT','wirePower','SL','SR','strap0','strap1']:
    del meshes[k],parts[k]

def new(id,name,m,c,dim,ex,how,step=7):
    add(id,name,m,c,step,'none',ex,'mid',dim)
    parts[id]['how']=how
def join(*items):return tm.util.concatenate(items)
for s,k,l in [(-1,'L','左'),(1,'R','右')]:
    # The existing servo leads are independent of the battery. Windows for viewing only.
    window=geo.box(274,9,286,21)
    new('S'+k,l+'舱壁',slab(baseline['wall_poly'].difference(window),s*26.5,5),'foam',
        '长 312 · 高 43 · 厚 5，内面离中线 24',(0,s*26,0),
        '电池不穿壁。原有带口如已开，不扩大、不承力。泡沫胶贴主翼和木侧片外面。舵机过线窗仅示意，X280、高出翼顶 14.5 处按实物试穿，勿照窗尺寸切。')
for j,(a,b) in enumerate([(93,113),(127,159),(173,193)]):
    new(f'W{j+1}',['前垫木','中垫木','后垫木'][j],box(a,b,-17.5,17.5,2.5,5.5),'wood_dark',
        f'{b-a} × 35 × 3 · X{a}–{b} · 左右各 17.5',(0,0,6),
        '顶面与 W0 底面薄涂环氧 AB 胶。底面与翼顶裸 PP 用同批试片合格的泡沫胶，带道无胶。')
new('W0','电池桥板',box(93,193,-17.5,17.5,5.5,8.5),'wood','100 × 35 × 3 · X93–193 · 距翼顶 3–6',(0,0,19),
    '两边磨圆去刺。下面粘三块垫木，留出 X113–127 和 X159–173 两道 14 宽、3 高的空隙。带子从桥板下穿。')
new('V0','魔术贴合层',box(98,188,-12.5,12.5,8.5,10),'velcro','90 × 25 · X98–188 · 合厚暂取 1.5',(0,0,30),
    '背胶毛面居中贴 W0，勾面贴电池底部平整区。先试同材附着，不带电操作。合厚实测后重算净空。')
new('F0','可选软垫',box(78,88,-17,17,2.5,22.5),'#8f76ce','10 × 34 × 20 · X78–88 · 左右各 17',(0,0,20),
    '仅 X143 试位的可选件。柔软绝缘、耐温且已验证贴合的垫材才可固定在舱底。距电池 2、距电调 12。无合适材料先留空，禁止用硬木顶电芯。')
new('BAT','3S 电池假块',box(90,196,-17.5,17.5,10,37),'#1469b2','106 × 35 × 27 占位 · X90–196 · 距翼顶 7.5–34.5',(0,0,50),
    '165.8 g 为同批重量。先核实外形、线根和实际质心。底贴防滑，双带各自绕桥板及电池闭合。不要压凹外皮。',9)
for j,x in enumerate([120,166]):
    # Continuous U under W0, turns up beside the pack, closes over it. Thin tail only.
    u,v=x-5,x+5
    band=join(box(u,v,-19.2,19.2,4.15,5.5),box(u,v,-19.2,-17.65,5.5,37),
              box(u,v,17.65,19.2,5.5,37),box(u,v,-19.2,19.2,37,38.4),
              box(x-6,x+6,-8,8,38.4,41))
    new('T'+str(j+1),['前绑带','后绑带'][j],band,'#cd432b',f'X{x} · 带宽 10、长 200 试设 · 最上端距翼顶 38.5',(0,0,92+12*j),
        '尼龙带薄尾从左向右穿出桥底，沿电池右侧上翻，跨过电池顶回到左端扣合。闭合后把搭接处移到上方。试穿扣件与粘合余量，不剪短。',9)
new('wirePower','电池主线与电调线',tube([[90,0,28],[83,0,29],[72,0,29],[66,0,27],[36,0,27],[26,0,22],[26,0,18]],1.75),'wire_p',
    '电池前端 → 软垫上方 → XT60 → 电调',(0,0,77),'主线柔弯过垫上方，插头外壳可单独握住。不得硬折、贴热面、卡入绑带或挡风孔。按实物长度及弯曲半径确认。',9)
new('BAL','平衡线与绝缘帽',join(tube([[90,12,27],[86,15,31],[81,18,33]],1.1),box(67,81,14,22,30,36)),'#00a689',
    '电池前端 → 右侧壁 · X67–81 绝缘帽占位',(0,16,36),'平衡插头单独绝缘并用可解线夹约束在右侧，不夹线。未计另装报警器，装后另核重量、热源和换电空间。',9)
parts['ESC']['how']='X8–66。按原版防滑支承与独立可拆固定，保留散热通道。壳体到电池 24 不含线头。'
parts['XT60']['how']='X36–66 为插头试放包络，线根要有余量。先确认能握壳拔开、通风和上盖空间。'
parts['RX']['how']='X246–294，针朝机头至 X238。右舵 CH1、左舵 CH2、电调 CH3。到电池后端 42 未扣插头和弯线。'
parts['wireESC']['how']='沿左壁内面，不能被 T1、T2 磨到，实测插接。必要时用可拆胶带限位。'
parts['wirePhase']['how']='沿用名义出线示意。你的实物经防火墙左侧已有孔，保留孔位并磨圆护边，避开螺母、木片和旋转件，不照模型重钻。'
for k in ['SL','SR']:
    parts[k]['group']='pp'
# Exact geometry checks on the revised joints; original wire routes other than the battery are schematic.
test_ids=['T1','T2','W0','W1','W2','W3','F0','V0','BAT','BAL','wirePower']
fixed=['A','SL','SR','B0','ESC','H','RX','wireESC','P0','PL','PR','XT60','C','wireSL','wireSR']
seen=set()
for a in test_ids:
    for b in fixed+test_ids:
        if a==b or (b,a) in seen or (a,b)==('wirePower','XT60'):continue
        seen.add((a,b))
        u,v=meshes[a],meshes[b]
        if any(np.minimum(u.bounds[1],v.bounds[1])-np.maximum(u.bounds[0],v.bounds[0])<1e-6):continue
        # Connection ends can extend into their own housings.
        if a in ('BAT','BAL','wirePower') and b in ('BAL','BAT','wirePower','ESC') and (a=='wirePower' or b=='wirePower' or {a,b}=={'BAT','BAL'}):continue
        cut=tm.boolean.intersection([u,v],engine='manifold')
        assert abs(cut.volume)<.01,(a,b,cut.volume)
for a,b,axis,expected in [('ESC','BAT',0,24),('F0','BAT',0,2),('BAT','RX',0,42),('T1','H',2,4.5),('W1','W2',0,14),('W2','W3',0,14),('A','W0',2,3),('T1','SR',1,4.8)]:
    assert abs(meshes[b].bounds[0,axis]-meshes[a].bounds[1,axis]-expected)<1e-4,(a,b)
print('M143 nominal envelope checks passed. Connectors, bends and fasteners require fitting.')
# Rebuild 44-component guide estimate without the two superseded servo seats.
rows=list(csv.reader((G.parent/'lite'/'DD01-Lite-mass.csv').read_text(encoding='utf-8-sig').splitlines()))
head=rows.pop(0)
rows=[r for r in rows if r[0] not in ('seatL','seatR')]
assert len(rows)==44 and all(float(r[3])==359 for r in rows if r[0].startswith('servo'))
def moment(rows):
    m=sum(float(r[2]) for r in rows)
    mx=sum(float(r[2])*float(r[3]) for r in rows)
    return m,mx,mx/m
bm,bmom,bc=moment(rows)
for r in rows:
    if r[0]=='BAT':
        r[3:]=[143,23.5,'同批实称；形心代质心，含线位置待测']
    if r[0]=='bands':r[4:]=[21,'沿用 6 g 预算。两带、背胶贴、线夹差额待复称']
    if r[0] in ('servoL','servoR'):r[4:]=[9.1,'同批实称，方式 A 外壳中心近似']
    if r[0] in ('SL','SR'):r[5]='原板估算，舵机窗口未扣'
for k in ['W0','W1','W2','W3']:
    p=parts[k]
    lo,hi=np.array(p['bounds'])
    weight=round(np.prod(hi[:2]-lo[:2])*9/5000,4)
    rows.append([k,p['name'],weight,p['center'][0],p['center'][2],'暂按100×50×3一张9 g估算'])
rows.extend([['F0','可选软垫含固定',1,83,12.5,'假设；未购或不用则扣除'],['bondM','托架新增净胶量',1,143,5.5,'额外预算，已扣除原有固定项时避免重复']])
m,mom,cg=moment(rows)
assert abs(m-582.909)<.001 and abs(bc-187.37555)<.001
with (O/'DD01-M143-mass.csv').open('w',encoding='utf-8-sig') as f:
    csv.writer(f,lineterminator='\n').writerows([head+['力矩 g·mm']]+[r+[round(float(r[2])*float(r[3]),5)] for r in rows])
scene=tm.Scene()
for key,p in parts.items():
    mesh=meshes[key].copy().apply_transform(baseline['T_GLTF'])
    rgba=bytes.fromhex(p['color'].strip('#')+'ff')
    mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(baseColorFactor=list(rgba),roughnessFactor=.73))
    if key!='PROP':scene.add_geometry(mesh,node_name=key,geom_name=key)
(O/'DD01-M143.glb').write_bytes(scene.export(file_type='glb'))
del parts['PROP']
for k,p in parts.items():p['center']=[round(float(n),2) for n in p['center']]
with (O/'DD01-M143-parts.csv').open('w',encoding='utf-8-sig') as f:
    csv.writer(f,lineterminator='\n').writerows([['图号','部件','外廓下限 X Y Z mm','外廓上限 X Y Z mm','设计尺寸或试位','安装和复核']]+[[k,p['name'],*[' / '.join(map(str,b)) for b in p['bounds']],p['dim'],p.get('how','沿用十步版第 %s 步，硬件按实物核对'%p['step'])]for k,p in parts.items()])
summary=dict(base=bm,base_moment=bmom,base_cg=bc,mass=m,moment=mom,cg=cg,sm=100*(217.3-cg)/406.34)
print(summary)
(S/'data.json').write_text(json.dumps(dict(parts=parts,**summary),ensure_ascii=False,indent=1)+'\n')
