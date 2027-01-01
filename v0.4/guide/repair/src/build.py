"""DD01 laminated 6 mm firewall. Preserve the original and the N86 proposal."""
from pathlib import Path
import runpy,csv,json
import numpy as np
import trimesh as tm
import shapely.geometry as geo
src=Path(__file__).resolve().parent
out=src.parent
g=runpy.run_path(str(out.parent/'nose/src/build.py'),run_name='dd01_geometry')
parts,meshes=g['parts'],g['meshes']
motor,disc,width,new,pin,screw,nuts,ring,join=(g[k] for k in ['motor','disc','width','new','pin','screw','nuts','ring','join'])
for k in 'N0 N1 N2L N2R N3L N3R D1 D2 D3'.split():
    del parts[k],meshes[k]
# Only the total thickness, bonding and through-bolt path are confirmed.
for a,k,n,c in [(-6,'P0F','前层木板','#ffd38a'),(-3,'P0R','后层木板','#c88049')]:
    prof=geo.box(-25,-6,25,44).difference(g['port'])
    for y,z in motor:prof=prof.difference(disc(y,z,1.6))
    if a==-6:
        for y,z in g['body']:prof=prof.difference(disc(y,z,3.1))
    prof=prof.difference(disc(0,22,4))
    new(k,n,width(a,3,prof),c,'两板粘合后总厚 6。各 50 × 50 × 3 为示意，板宽、高、单片厚及孔位待量。',('背面与后层木板粘合。木对木可用环氧 AB 胶，实际用胶待核。短钉头不得顶开贴合面。' if a==-6 else '前面与前层木板粘合。背面接旧木端及翼板，按实物检查木纤维、分层和松动。木对木建议用环氧 AB，裸 PP 用试过的泡沫胶。')+'孔、线窗和胶面留白。',(-45 if a==-6 else -12,0,0),glue='ab')
new('D1','穿板螺栓 ×4',join([screw(-8,14,y,z) for y,z in motor]),'#16777f','M3 × 14 为试算，螺栓头下量至尾端。数量及外孔按原架确认。','从前往后穿金属架、两层木板、后平垫，再锁防松螺母。不要把长螺栓伸进电机。',(-100,0,0))
new('D4','后平垫 ×4',join([ring(0,.5,y,z,3.5,1.6) for y,z in motor]),'#4e637a','模型外径 7、厚 0.5，实际垫片待量。','在舱内一侧垫平木面，木面不能被压陷。',(12,0,0))
new('D5','后防松螺母 ×4',join([nuts(.5,4.5,y,z) for y,z in motor]),'#285c6c','模型 M3 自锁螺母高 4。露出 1.5，按实物核查。','螺纹应完全穿过锁紧段。螺尾不能碰电调、线皮、插头或舱壁。',(24,0,0))
parts['M1'].update(how='内孔用原配短钉接电机固定端。外四孔用 D1 贯穿两层木板。查原架平面和裂纹。',explode=[-76,0,0])
parts['D0']['explode']=[-70,0,0]
parts['M0']['dim']='原电机 Ø27.6 × 27 试摆。轴心 Y0、Z22，X 位移待量。'
parts['ESC'].update(how='X8–66 为原电调占位。若螺栓头下 14，十字架 2，墙厚 6，螺尾入舱 6。与电调前端纵向仅余 2，未扣线束，须实查。',dim='58 × 26 × 16，原图位置待核。')
for i in '123':
    k='W'+i
    parts[k]['how']='沿原三相线实物路径逐根查绝缘及护边。线窗在机右为旧照参考，实际孔位、套管外径与弯曲余量待核。'
parts['M2']['dim']='轴径暂按 3.17，实测核实。已拆桨，原桨及夹头疑似脱出，待查。'
ids='P0F P0R M0 M1 D0 D1 D4 D5 W1 W2 W3 W4 M2 M3C'.split()
assert sum(meshes[k].extents[0] for k in ['P0F','P0R'])==6
assert abs(meshes['D1'].bounds[1,0]-6)<.001
for k in 'P0F P0R D1 D4 D5'.split():
    for j in ids+['ESC','A','H','SL','SR','PL','PR','UL','UR']:
        if k==j:continue
        u,v=meshes[k],meshes[j]
        if min(np.minimum(u.bounds[1],v.bounds[1])-np.maximum(u.bounds[0],v.bounds[0]))<.001:continue
        vol=tm.boolean.intersection([u,v],engine='manifold',check_volume=False).volume
        assert abs(vol)<.01,(k,j,vol)
glues=[]
def patch(parent,x,y,z,w,h,medium='ab'):
    glues.append(dict(parent=parent,center=[x,y,z],size=[.10,w,h],medium=medium))
for s in [-1,1]:
    patch('P0R',.06,s*22.5,12,3,19)
    patch('P0R',.06,s*17,-4,16,3)
patch('P0R',.06,0,0,50,5,'foam')
scene=tm.Scene()
for k,p in parts.items():
    mesh=meshes[k].copy().apply_transform(g['baseline']['T_GLTF'])
    mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(baseColorFactor=list(bytes.fromhex(p['color'].strip('#')+'ff')),roughnessFactor=.72))
    scene.add_geometry(mesh,node_name=k,geom_name=k)
    p['center']=[round(float(n),2) for n in p['center']]
(out/'DD01-557.glb').write_bytes(scene.export(file_type='glb'))
(src/'data.json').write_text(json.dumps(dict(repair=True,parts=parts,newids=ids,glues=glues),ensure_ascii=False,indent=1)+'\n')
with (out/'DD01-557.csv').open('w',encoding='utf-8-sig') as f:
    csv.writer(f,lineterminator='\n').writerows([['编号','中文名称','X Y Z 下限 mm','X Y Z 上限 mm','尺寸与依据','安装与复核'],['AUW','修后全备','','','实测 557 g，撞前 536 g','含电池、桨及桨夹，未装报警器'],['BB','低压报警器','','','单独实测 8.6 g','位置待定，未计入 557 g'],['AUW+BB','仅加报警器','','','合计估算 565.6 g','未计新增固定件和延长线，固定后复称'],['P0','双层防火墙','','','机主确认总厚 6 mm，两板粘合','金属架外螺栓贯穿两层。以下位置均为参考，未经实测']]+[[k,p['name'],*[' / '.join(map(str,b)) for b in p['bounds']],p['dim'],p['how']] for k in ids+list(k for k in parts if k not in ids) for p in [parts[k]]])
print('Laminated stack checked. Parts:',len(parts))
