"""Make the prop-off Lite teaching model. Preserve R7 shape and painted surfaces."""
import csv
import sys
import side_parts
SIDE = "--side" in sys.argv
import json
import struct
from pathlib import Path

import numpy as np
import trimesh as tr

OUT = Path(__file__).resolve().parents[1]
BASE = OUT.parent
src = (BASE / "DD01-v04.glb").read_bytes()
end = 20 + int.from_bytes(src[12:16], "little")
g = json.loads(src[20:end])
binary = bytearray(src[end + 8:])
items = {p["id"]: p for p in g["extras"]["dd01"]["positions"]["items"]}
g.pop("animations")
old = g.pop("nodes")
meshes = g.pop("meshes")
g["meshes"], g["nodes"] = [], []
g["asset"]["generator"] = "DD01 840 / Lite assembly"
g["extras"] = {"variant": "Lite B", "units": "m", "axes": ["aft", "up", "left"],
               "note": "双耳木座和两组紧固件均为试件，不得据此制孔。未装桨。电装尺寸、穿带及孔位待实测。报警器选装，图中未装。"}
if SIDE:
    OUT=OUT/'side'
    OUT.mkdir(exist_ok=True)
    g['extras'].update(variant='Lite S',note='翼面侧卧舵机试件。拆桨。实物待核。')
wood = "P0 PL PR UL UR VL VR JL JR QL QR".split()
pp = "A T0 TL TR EL ER FL FR K SL SR H C B0 B1 GL GR".split()
rods = "RB RT YL YR".split()
removed = set("D0 D1 W0 W1 PROP hub nut HF HFb HFp MF MFb padMF padMFb BF HR HRb HRp MR MRb padMR padMRb BR BB BBtray BBrail BBlead".split())
parents = {k: node["name"] for node in old for k in node.get("children", [])}
nodes = {}
for i, src_node in enumerate(old):
    key = src_node["name"]
    if (SIDE and key.startswith("servo")) or key in removed or key in {"mount","P0"} or key.startswith(("strap", "Lid", "arm", "link","wire_","horn")):
        continue
    assert "translation" not in src_node and "matrix" not in src_node
    mesh = meshes[src_node["mesh"]]
    if key.startswith("livery_"):
        info = {"paintOn": parents[i]}
    else:
        p = items[key.removeprefix("wire_")]
        info = {"num": p["number"], "title": p["name"]}
    nodes[key] = {"name": key, "mesh": len(g["meshes"]), "extras": info}
    if not SIDE and key.startswith("servo"):
        nodes[key]["translation"]=[.008,.001,0]
    if key == "BAT":
        nodes[key]["translation"] = [-.008, -.0015, 0] # provisional 1.5 mm hook and loop
    g["meshes"].append(mesh)


def acc(arr, typ, fmt):
    arr = np.asarray(arr, dtype="<f4" if fmt == 5126 else "<u4")
    binary.extend(bytes(-len(binary) % 4))
    g["bufferViews"].append(dict(buffer=0, byteOffset=len(binary), byteLength=arr.nbytes))
    binary.extend(arr.tobytes())
    g["accessors"].append(dict(bufferView=len(g["bufferViews"])-1, componentType=fmt,
                               count=len(arr), type=typ, min=arr.min(0).tolist(), max=arr.max(0).tolist()))
    return len(g["accessors"])-1


def box(x, z, y, dx, dz, dy, angle=0):
    m = tr.creation.box(extents=(dx,dz,dy))
    m.apply_transform(tr.transformations.rotation_matrix(angle, [0,0,1]))
    return m.apply_translation((x,z,y))


def add(k, no, label, color, boxes):
    m = tr.util.concatenate(boxes)
    pos = acc(m.vertices / 1000, "VEC3", 5126)
    ind = acc(m.faces.reshape(-1,1), "SCALAR", 5125)
    g["materials"].append(dict(doubleSided=True, pbrMetallicRoughness=dict(
        baseColorFactor=[v/255 for v in bytes.fromhex(color)] + [1], metallicFactor=0,roughnessFactor=.8)))
    nodes[k] = dict(name=k, mesh=len(g["meshes"]), extras=dict(num=no, title=label))
    g["meshes"].append(dict(name=k, primitives=[dict(attributes=dict(POSITION=pos),
            indices=ind, material=len(g["materials"])-1, mode=4)]))


add("hook","L1","仓底毛面与电池勾面","35646C",[box(145,3.25,0,150,1.5,25)])
for idx,x in enumerate([120,166]):
    # Continuous closed path around the belly. Do not model any precut hole.
    path = [box(x,31.7,0,10,1.4,40), box(x,-77.1,0,10,1.1,25)]
    for side in (-1,1):
        path += [box(x,17,side*20,10,28.8,1), box(x,-40,side*12.5,10,74.7,1),
                 box(x,-3,side*16.25,10,1,8.5)]
    add("loop"+str(idx),str(73+3*idx),"前绑带试位" if not idx else "后绑带试位","ED8724",path)
add("skid","L2","双层耐磨带","168E8B",[box(106,-76.15-.25*j,0,200,.25,20) for j in range(2)])
# Fastener positions are a fit demonstration only. Real hardware must be traced.
def tube(a,b,r,n=24):
    return tr.creation.cylinder(radius=r, segment=[a,b], sections=n)

def hole(m, tools):
    return tr.boolean.difference([m,*tools],engine="manifold")

def along(x1,x2,z,y,r,n=24):
    return tube([x1,z,y],[x2,z,y],r,n)

def vert(x,y,z1,z2,r):
    return tube([x,z1,y],[x,z2,y],r)

outer=[(22+v*13.5,h*13.5) for v in (-1,1) for h in (-1,1)]
inner=[(22+v*6.5,h*6.5) for v in (-1,1) for h in (-1,1)]
# One protected, provisional wire port on the aircraft right. No drill template.
port=along(-7,2,23,-17.6,3.35)
add("P0","05","防火墙 · 孔位仅示意","DBB575",
    [hole(box(-1.5,19,0,3,50,50),[along(-4,1,z,y,1.62) for z,y in outer]+[port])])
cross=[]
for a in [-np.pi/4,np.pi/4]:
    m=box(0,0,0,3,45,8)
    m.apply_transform(tr.transformations.rotation_matrix(a,[1,0,0]))
    cross.append(m.apply_translation([-4.5,22,0]))
plate=tr.boolean.union(cross+[along(-6,-3,22,0,11)],engine="manifold")
plate=hole(plate,[along(-7,-2,z,y,1.63) for z,y in outer+inner]+
           [along(-4.2,-2,z,y,2.8) for z,y in inner]+[along(-7,-2,22,0,4)])
add("mount","06","十字架 · 实样待核","3A536A",[plate])
add("inner","06a","内圈原配短钉 · 示意齐平",
    "F39D31",[part for z,y in inner for part in (along(-6,-4.2,z,y,1.35),along(-4.2,-3,z,y,2.6))])
add("bolts","06b","外圈穿板螺栓 · 位置示意",
    "3075AA",[part for z,y in outer for part in (along(-6,5.8,z,y,1.45),along(-8.4,-6,z,y,3,6))])
add("washer","06c","舱内平垫","AABCC3",
    [hole(along(0,.65,z,y,3.5),[along(-1,2,z,y,1.6)]) for z,y in outer])
add("lock","06d","防松螺母 · 核对扳手空间","146584",
    [hole(along(.65,4.45,z,y,3.18,6),[along(-1,6,z,y,1.6)]) for z,y in outer])
add("grommet","05a","三相线护圈 · 位置随实物","20635A",
    [hole(along(-3.6,.8,23,-17.6,3.3),[along(-5,2,23,-17.6,2.7)])])
# Keep the original intakes and adjacent aircraft parts. Regenerate all harnesses at X129.
import subprocess
js="import {routes} from './details.js';console.log(JSON.stringify(routes(129)))"
for n,r in enumerate(json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=BASE/'src'))):
    pts=[[x,z,-y] for x,y,z in r['pts']]
    k=r['id']
    if k=='phase':
        pts=[[-4.72,22,-11.95],[-4.72,23,-17.6],[2,23,-17.6],[10,26,-18],[21,23,-17],[25,14,-16],[25,14,-13]]
    if k.startswith('lead'):
        if SIDE: pts=side_parts.wire(pts)
        else: pts[-1]=[347.5,8.5,pts[-1][2]]
    cable=[tube(a,b,1.02 if k=='phase' else r['radius'],12) for j,(a,b) in enumerate(zip(pts,pts[1:]))
           if k=='phase' or j not in (r.get('gap'),r.get('inside'))]
    add('wire_'+k,'W'+str(n+1),'线束示意',
         dict(phase='D98816',power='CF4C28',control='7F509B',leadL='087D70',leadR='2159B9')[k],cable)

for side,sign in [("L",1),("R",-1)]:
    if SIDE:
        side_parts.assembly(side,sign,items,box,tube,add,hole)
        continue
    y = sign * 223.5
    label='左' if side=='L' else '右'
    num='02' if side=='L' else '03'
    # Pre-drilled example, 28 mm ear spacing. The wood cells are individual meshes.
    for j in range(13):
        k=('M' if j<7 else 'F')+str((j%7+1)+(0 if sign==1 else (7 if j<7 else 6)))
        if j<7:
            x,z=(343,13+3*j) if j<2 else (375,4+3*(j-2))
            a=box(x,z,y,8,3,18)
            if z>12:
                a=hole(a,[vert(345 if j<2 else 373,y,13.5,26,1)])
        else:
            z=4+3*((j-7)%3)
            a=box(343,z,y+(-6 if j<10 else 6),8,3,6)
        add(k,num+'·'+k,label+('前横片' if j<2 else '后座' if j<7 else '前脚'),
            'C3874D' if z in (7,13) else 'EBBE79',[a])
    # The shaft end is illustrative. Align horn with the actual arm pin, not the centreline.
    holes=[345,373]
    add('ear'+side,num+'a',label+'舵机两耳',
        '263E53',[hole(box(x,18.5,y,5,2,12),[vert(x,y,17,20,1.15)]) for x in holes])
    add('fix'+side,num+'b',label+'耳钉 · 长度待量','D77523',
        [m for x in holes for m in (vert(x,y,13.5,19.5,.9),vert(x,y,19.5,21.4,2))])
    end=y+sign*9
    add("arm"+side,items["arm"+side]["number"],"摆臂与快调器示意","778795",
        [vert(353,y,25.5,30,2.6),box(353,28,y+4.5*sign,4,2,10),box(353,30,end,3,4,3)])
    # Base beyond the hinge tape. An offset horn places its pin over the hinge.
    horn=tr.convex.convex_hull(np.array([[x,z,end+s] for x,z in [(476,2.5),(490,2.5),(462,18),(466,18)] for s in [-1.1,1.1]]))
    add("horn"+side,items["horn"+side]["number"],"舵角底座与前伸孔示意","D7612B",[horn])
    # Linkage ends indicate joints; do not infer cut lengths.
    rod=tube([354.7,29.81,end],[462.8,17.15,end],.88)
    rod=hole(rod,[horn,box(353,30,end,3,4,3),box(353,28,y+4.5*sign,4,2,10)])
    add("link"+side,items["link"+side]["number"],"钢丝拉杆试位","768794",[rod])
    add("tape"+side,"L4"+side,"舵面铰链带","22ABA2",[box(464,2.88,y,20,.37,309)])
    add("back"+side,"L5"+side,"舵角背板示意","DF832B",[box(483,-3.1,end,14,1.2,10)])
add("hinge","L6","左侧柔性铰链","16A8A4",[box(137.5,50.89,25.25,275,.45,7.5),box(137.5,44.25,29.37,275,12.5,.5)])
for i,x in enumerate([60,230]):
    add("tab"+str(i),"L"+str(7+i),"右侧折耳封条","EE9433",[
        box(x,50.9,-24.5,14,.55,9),box(x,41.5,-29.5,14,19,.55),box(x,32,-32,14,.5,5)])
add("rear","L9","斜盖可揭带","E99B37",
    [b for y in [-1,1] for b in [box(297.52,27.46,y*24,45,.55,10,-np.arctan(43/37)),
                box(294,22,y*29.5,42,10,.6,-np.arctan(43/37))]])
# No references to removed meshes or R7 contact metadata in Lite.
for key,node in nodes.items():
    if key.startswith("wire_"):
        node["extras"]["title"] = dict(wire_phase="电机三相线走向",wire_power="主线走向",
            wire_leadL="左舵机线",wire_leadR="右舵机线",wire_control="电调三芯线")[key]
    if key == "B1": node["extras"]["title"]="PP 滑靴托底"
    if key == "H": node["extras"]["title"]="胶带翻盖"
    if not SIDE and key.startswith("servo"):
        nodes[key]["translation"]=[.008,.001,0]
    if key == "BAT": node["extras"]["title"]="电池试位 X129"
g["nodes"] = list(nodes.values())
g["scenes"] = [{"nodes": list(range(len(nodes)))}]
g["scene"]=0
assert all(k in nodes for k in wood+pp+rods)
# Repack live resources only.
def trim(collection, refs):
    src = g[collection]
    ids = sorted(set(obj[key] for obj,key in refs))
    g[collection]=[src[k] for k in ids]
    for obj,key in refs:
        obj[key]=ids.index(obj[key])
prims = [p for m in g["meshes"] for p in m["primitives"]]
trim("materials", [(p,"material") for p in prims])
trim("accessors", [(p,"indices") for p in prims if "indices" in p] + [(p["attributes"],k) for p in prims for k in p["attributes"]])
trim("bufferViews",[(p,"bufferView") for p in g["accessors"]+g["images"]])
packed = bytearray()
for v in g["bufferViews"]:
    packed.extend(bytes(-len(packed)%4))
    offset = v.get("byteOffset",0)
    v["byteOffset"]=len(packed)
    packed.extend(binary[offset:offset+v["byteLength"]])
packed.extend(bytes(-len(packed)%4))
g["buffers"][0]["byteLength"]=len(packed)
data=json.dumps(g,separators=(",",":"),ensure_ascii=False).encode()
data+=b' '*(-len(data)%4)
(OUT/("DD01-S.glb" if SIDE else "DD01-Lite.glb")).write_bytes(struct.pack("<4sIII4s",b"glTF",2,28+len(data)+len(packed),len(data),b"JSON")
                                  + data + struct.pack("<I4s",len(packed),b"BIN\0")+packed)
with (BASE / "DD01-v04-mass.csv").open(encoding="utf-8-sig") as stream:
    baseline=list(csv.reader(stream))
rows=[row.copy() for row in baseline[1:] if row[0] not in removed]
for side in "LR":
    rows.append(["seat"+side,("左" if side=="L" else "右")+"舵机木座 13 片",str(1296*9/5000),"360.778","10.333","按每张 9 g 估算，不扣孔。新增胶钉差额实称"])
for r in rows:
    if r[0] in ('servoL','servoR'):
        r[3:]=["359","14.5","同批复称，位置和高度试摆"]
    if r[0]=="BAT":
        r[3:]=["129","17.5","165.8 g 同批实称，外形及魔术贴合厚 1.5 为试设"]
    elif r[0] in ("bands","glue","tail","nose","hardware"):
        r[-1]="沿用预算，须实称替换，换胶带、绑带、转接线等差额未计"
def check(rs):
    m=sum(float(r[2]) for r in rs)
    return m,sum(float(r[2])*float(r[3]) for r in rs)/m
assert len(rows)==46
assert [round(i,1) for i in check(rows)]==[574.7,188.8]
print("full -> revised B",check(baseline[1:]),check(rows))
if SIDE:
    side_parts.mass(rows)
    print("trial S",check(rows))
    assert [round(i,1) for i in check(rows)]==[575.2,188.9]
with (OUT/("DD01-S-mass.csv" if SIDE else "DD01-Lite-mass.csv")).open("w",encoding="utf-8-sig", newline="") as file:
    csv.writer(file,lineterminator="\n").writerows([baseline[0]]+rows)
