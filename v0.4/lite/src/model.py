"""Make the prop-off Lite teaching model. Preserve R7 shape and painted surfaces."""
import csv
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
g["extras"] = {"variant": "Lite 11", "units": "m", "axes": ["aft", "up", "left"],
               "note": "装配示意，未装桨。电装尺寸、穿带及孔位待实测。报警器选装，图中未装。"}
wood = "P0 PL PR UL UR VL VR JL JR QL QR".split()
pp = "A T0 TL TR EL ER FL FR K SL SR H C B0 B1 GL GR".split()
rods = "RB RT YL YR".split()
removed = set("D0 D1 W0 W1 PROP hub nut HF HFb HFp MF MFb padMF padMFb BF HR HRb HRp MR MRb padMR padMRb BR BB BBtray BBrail BBlead".split())
parents = {k: node["name"] for node in old for k in node.get("children", [])}
nodes = {}
for i, src_node in enumerate(old):
    key = src_node["name"]
    if key in removed or key.startswith(("strap", "Lid", "arm", "link")):
        continue
    assert "translation" not in src_node and "matrix" not in src_node
    mesh = meshes[src_node["mesh"]]
    if key.startswith("livery_"):
        info = {"paintOn": parents[i]}
    elif key.startswith("wire_"):
        info={"num":"W" + str(i-88)}
    else:
        p = items[key.removeprefix("wire_")]
        info = {"num": p["number"], "title": p["name"]}
    nodes[key] = {"name": key, "mesh": len(g["meshes"]), "extras": info}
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
        path += [box(x,14,side*20,10,35,1), box(x,-40,side*12.5,10,74.7,1),
                 box(x,-3,side*16.25,10,1,8.5)]
    add("loop"+str(idx),str(73+3*idx),"前绑带试位" if not idx else "后绑带试位","ED8724",path)
add("skid","L2","双层耐磨带","168E8B",[box(106,-76.15-.25*j,0,200,.25,20) for j in range(2)])
for side,sign in [("L",1),("R",-1)]:
    y = sign * 223.5
    arm=tr.creation.cylinder(radius=2.6,height=4,sections=24)
    arm.apply_transform(tr.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    arm.apply_translation([357,26.5,y])
    end = y+sign*9
    add("arm"+side,items["arm"+side]["number"],"摆臂与快调器示意","778795",
        [arm,box(357,27,y+4.5*sign,4,2,10),box(357,29,end,3,4,3)])
    rod = tr.creation.cylinder(radius=.88, segment=[[357,29,end],[475,16.8,y]], sections=16)
    add("link"+side,items["link"+side]["number"],"钢丝拉杆试位","768794",[rod])
    add("wrap"+side,"L3"+side,"舵机压带","EBA646",[
        box(346,24.82,y,8,.55,12.8),
        *[box(346,13.7,y+d*6.4,8,22.3,.6) for d in [-1,1]],
        *[box(346,2.96,y+d*14,8,.48,15.2) for d in [-1,1]]])
    add("tape"+side,"L4"+side,"舵面铰链带","22ABA2",[box(464,2.88,y,20,.37,309)])
    add("back"+side,"L5"+side,"舵角背板示意","DF832B",[box(479,-3.1,y,9,1.2,10)])
add("hinge","L6","左侧柔性铰链","16A8A4",[box(137.5,50.89,25.25,275,.45,7.5),box(137.5,44.25,29.37,275,12.5,.5)])
for i,x in enumerate([60,230]):
    add("tab"+str(i),"L"+str(7+i),"右侧折耳封条","EE9433",[
        box(x,50.9,-24.5,14,.55,9),box(x,41.5,-29.5,14,19,.55),box(x,32,-32,14,.5,5)])
add("rear","L9","斜盖可揭带","E99B37",
    [b for y in [-1,1] for b in [box(296,29,y*24,45,.55,10,-np.arctan(43/37)),
                box(294,21.5,y*29.5,42,10,.6,-np.arctan(43/37))]])
# No references to removed meshes or R7 contact metadata in Lite.
for key,node in nodes.items():
    if key.startswith("wire_"):
        node["extras"]["title"] = dict(wire_phase="电机三相线走向",wire_power="主线走向",
            wire_leadL="左舵机线",wire_leadR="右舵机线",wire_control="电调三芯线")[key]
    if key == "B1": node["extras"]["title"]="PP 滑靴托底"
    if key == "H": node["extras"]["title"]="胶带翻盖"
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
(OUT/"DD01-Lite.glb").write_bytes(struct.pack("<4sIII4s",b"glTF",2,28+len(data)+len(packed),len(data),b"JSON")
                                  + data + struct.pack("<I4s",len(packed),b"BIN\0")+packed)
with (BASE / "DD01-v04-mass.csv").open(encoding="utf-8-sig") as stream:
    baseline=list(csv.reader(stream))
rows=[row.copy() for row in baseline[1:] if row[0] not in removed]
for r in rows:
    if r[0]=="BAT":
        r[3:]=["129","17.5","165.8 g 同批实称，外形及魔术贴合厚 1.5 为试设"]
    elif r[0] in ("bands","glue","tail","nose","hardware"):
        r[-1]="沿用预算，须实称替换，换胶带、绑带、转接线等差额未计"
def check(rs):
    m=sum(float(r[2]) for r in rs)
    return m,sum(float(r[2])*float(r[3]) for r in rs)/m
assert len(rows)==44
assert [round(i,1) for i in check(rows)]==[570.1,186.9]
print("full -> lite",check(baseline[1:]),check(rows))
with (OUT/"DD01-Lite-mass.csv").open("w",encoding="utf-8-sig", newline="") as file:
    csv.writer(file,lineterminator="\n").writerows([baseline[0]]+rows)
