"""Su-27 PP5 R3.1 bench model. mm, g; X aft, Y span, Z up. No flight limits."""
import math, sys, json, csv
from pathlib import Path
from itertools import combinations
from shapely import Polygon, box, LineString, Point, union_all
from shapely.ops import split
from shapely.affinity import translate
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import boards as b
from plan_90cm import PROP_DIA
R=PROP_DIA/2
PROP_X,AXIS_Y,AXIS_Z=1080,95,50
G4X,G4Z=1038.5,-10
# Layout is expressed in local trim coordinates for each part.
def rect(w,h):return box(0,0,w,h)
def pair(name,p):
    return {name+str(i):p for i in (1,2)}
def parts():
    rail=Polygon([(0,0),(155,0),(155,24),(35,24),(35,52),(0,52)])
    nose=b.nose.intersection(box(0,-80,100,80))
    py=Polygon([(0,0),(100,0),(100,77)])
    nk=Polygon([(0,0),(555,0),(555,25),(135,25),(0,12)])
    return dict(NK=nk,NT=translate(nose,0,-nose.bounds[1]),**pair('NB',rail),
                E0=rect(48,52),H0=rect(35,58),Q1=rect(34,44),Q2=rect(46,44),Q3=rect(22,44),Q4=rect(32,44),Q5=rect(46,44),Q6=rect(24,44),
                **{'PY'+str(i):py for i in range(1,5)},**pair('PC',rect(127,45)),T3=rect(100,40))
D=parts()
# Q1 120..154 Q2 166..212 Q3 224..246. PC is cut to fit the measured slope.
locations=dict(NK=(15,15),NT=(15,56),NB1=(137,56),NB2=(305,56),E0=(476,56),H0=(537,56),
               Q1=(585,56),Q2=(632,56),Q3=(691,56),PY1=(15,133),PY2=(130,133),PY3=(245,133),PY4=(360,133),
               PC1=(475,133),PC2=(615,133),T3=(758,133),Q4=(15,225),Q5=(60,225),Q6=(120,225))
layout={k:translate(p,*locations[k]) for k,p in D.items()}
# FW x1040..1043 Y70..120 Z-17.5..82.5. Two ledges flank G2, clear 4.
wood={'FW':(2,100,50,1041.5),'UP':(2,100,45,990),'BR':(2,40,34,1020),
      'L':(2,40,5,1020),'W':(2,40,25,1020),'BT1':(1,100,35,190),'BT2':(1,100,35,316)}
# 2 FW stock, 2 UP, 2 BT, 1 for BR pair, 1 for both L and W pairs.
rods=[ [('G1',800,680)], [('G2A',710,685),('G4',220,G4X)],
       [('G2B',710,685),('G5',230,925)],
       [('G3A',198.2,896.5),('G3B',198.2,896.5),('KR',410,350)] ]
def offcuts(length=1000,kerf=2):
    return [length-sum(c[1]+kerf for c in row) for row in rods]
def zclear(pitch, z=AXIS_Z, x=PROP_X):
    # Signed distance normal to flat ground, belly trailing edge at X1040.
    a=math.radians(pitch)
    return (z-R+50.5)*math.cos(a)-(x-1040)*math.sin(a)
def cone_gap(x=PROP_X,z=AXIS_Z):
    # Worst radial difference at the forward face of an assumed +/-6 axial envelope.
    assert x-6>=1040 and x+6<=1160
    half=20-.1*(x-6-1040)
    return math.hypot(AXIS_Y-half,abs(z)-2.5)-R
def check_bay(start=125,length=106,width=35,height=27,wrap=38.5,second=False):
    assert min(length,width,height,wrap)>0
    x0,x1,span=(251,374,48 if start<260 else 58) if second else (125,246,48)
    assert start>=x0 and start+length<=x1
    w=max(width+3.5,wrap,wood["BT2" if second else "BT1"][2]+3.5)  # two strap legs, 1.75 mm each
    assert w<=span-4
    assert 5+3+2+height+4<=52  # support + wood + pad + battery + buckle
    assert b.nose.covers(box(start,-w/2,start+length,w/2))
    return ((span-w)/2,x1-start-length)
def check_keel(x0=145,x1=555):
    assert 140<=x0<x1<=560
    assert D['NK'].boundary.covers(LineString([(x0-5,25),(x1-5,25)]))
def blocks(z=G4Z):
    # One side in world coordinates. Contact allowed, volume overlap prohibited.
    return {
     'G2': (330,1040,83.5,86.5,-5.5,-2.5),'G4':(1037,1040,0,110,z-1.5,z+1.5),
     'BR':(1000,1040,78,112,-8.5,-5.5),'L':(1000,1040,78,83,-5.5,-2.5),
     'W':(1000,1040,87,112,-5.5,-2.5),'FW':(1040,1043,70,120,-17.5,82.5),
     'UP':(940,1040,72.5,117.5,2.5,5.5),'G5':(923.5,926.5,0,115,2.5,5.5),
     'in1':(410,1036,71,76,-45.5,-2.5),'in2':(1036,1040,71,76,-45.5,-12.5),
     'in3':(1036,1040,71,76,-7.5,-2.5),'out':(410,1040,114,119,-45.5,-2.5),
     'floor':(410,1040,71,119,-50.5,-45.5),'fin root':(740,1010,122.5,127.5,2.5,170.5),
     'PY1':(940,1040,72.5,77.5,5.5,82.5),'PY2':(940,1040,112.5,117.5,5.5,82.5)}
def collisions(z=G4Z):
    q=blocks(z)
    return [(a,c) for a,c in combinations(q,2) if all(min(q[a][k+1],q[c][k+1])-max(q[a][k],q[c][k])>1e-7 for k in (0,2,4))]
def validate():
    assert not collisions(),collisions()
    assert ('G2','G4') in collisions(-4)
    assert min(offcuts())>=0 and set(layout)==set(D)
    assert all(box(10,10,890,490).covers(p) for p in layout.values())
    assert min(p.distance(q) for p,q in combinations(layout.values(),2))>=5
    check_bay()
    check_bay(251,second=True)
    assert 251-125-106==20
    assert wood["BT1"][2]==wood["BT2"][2]==35
    assert 7.5-1.75>2.5  # clearance under tray
    assert 154-140>=10 and 240-224>=10
    assert 280-266>=10 and 366-350>=10
    assert 105 + 5 + 15 == 125
    assert 105+155<266
    check_keel()
    assert b.nose.covers(box(105,-29,260,29))
    assert b.half.covers(box(940,72.5,1040,117.5))
    assert b.half.covers(box(923.5,0,926.5,115))
    assert b.half.covers(box(585,237,615,253))
    assert math.isclose(82.5-5.5,77)
    assert 126<math.hypot(100,77)<=127
    assert math.isclose(AXIS_Y*2-2*R,37.6)
    assert min(zclear(20),cone_gap())>0
    assert not b.half.intersects(box(1074,18.8,1086,171.2))
    for u,v in ((600,245),(908,204)):
        assert b.wing.covers(box(u-12,v-6,u+12,v+6))
    assert b.wing.intersection(LineString([(855,145),(938,325)])).distance(box(896,198,920,210))>1.5
    return True
def items(twin=True):
    # tuples: name, grams, X, basis. Foam 163g per sheet; wood 3mm, 0.60g/cm³; carbon 1.55g/cm³.
    rows=[]
    def foam(n,area,x):rows.append((n,163/450000*area,x,'板'))
    base=b.half.union(b.mirror(b.half))
    foam('翼身 W × 2 和机头 N',base.area,base.centroid.x)
    foam('垂尾 F × 2',b.fin.area*2,740+b.fin.centroid.x)
    foam('座舱 S × 2',b.wall.area*2,140+b.wall.centroid.x)
    foam('H 前盖',240*68,260)
    foam('K 后盖',381*68,570)
    foam('E2 后端板',58*25,757.5)
    foam('通道 D1–D6',630*(43*4+48*2),725)
    for tag,name,origin in [('NK','龙骨 NK',5),('NT','机头 NT',0),('NB','内壁 NB × 2',105),
                            ('PY','撑板 PY × 4',940),('PC','斜盖 PC × 2',None)]:
        pp=[p for k,p in D.items() if k.startswith(tag)]
        foam(name,sum(p.area for p in pp),990 if origin is None else origin+pp[0].centroid.x)
    foam('E0 前端板',48*52,107.5)
    foam('H0 前罩',35*58,122.5)
    for i,start in enumerate([120,166,224,248,292,350] if twin else [120,166,224],1):
        part=D['Q'+str(i)]
        foam('托垫 Q'+str(i),part.area,start+part.centroid.x)
    for tag,(n,l,w,x) in wood.items():
        if tag=='BT2' and not twin:continue
        rows.append((tag+' 木件 × '+str(n),n*l*w*3*.00060,x,'木'))
    for rodset in rods:
        for tag,l,x in rodset:rows.append((tag+' 碳杆',l*math.pi*1.5**2*.00155,x,'杆'))
    for n,g,x in [('双电机含支架螺丝',94,1056),('两支桨合称，桨夹待核',13.5,1080),('两只电调',76.2,220),
                  ('接收机',15,420),('分电线或两路接头',10 if twin else 15,220),('相线延长与接头',49,650),
                  ('副翼舵机一对',34,600),('升降舵机一对',34,908),('推杆及舵角',16,791),
                  ('舵机延长线及分支',42,550),('胶带、胶和紧固件',70,650),('绑带及电池托垫',10,190),
                  ('机头缓冲和前挡块',5,84),('前舱等重块 A',165.8,178)]:
        rows.append((n,g,x,'称' if n.startswith(('双电机','两支桨','两只电调','接收机','副翼舵机','升降舵机','前舱等重块')) else '估'))
    if twin:rows.extend([("后舱等重块 B",165.8,304,"估"),("后舱绑带和缓冲",10,316,"估")])
    return rows
def balance(rows):
    mass=sum(t[1] for t in rows)
    return mass,sum(g*x for n,g,x,s in rows)/mass
def summary():
    validate()
    mass,x=balance(items())
    return dict(weight_g=round(mass,2),cg_mm=round(x,2),
       plan_dm2=round(b.half.area*2/1e4,3),calc_load_gdm2=round(mass/(b.half.area*2/1e4),2),
       single_control=balance(items(False)),one_block_shift_10mm=round(165.8*10/mass,2),g2_g4_separation=3,
       g4_slot_z=[-12.5,-7.5],mm_above_ground={a:round(zclear(a),2) for a in (0,10,15,20,25,30)},
       cone_radial_mm=round(cone_gap(),2),rod_left_mm=[round(v,2) for v in offcuts()],
       foam_parts=len(D),wood_pieces=sum(z[0] for z in wood.values()),collision_pairs=collisions())
if __name__=='__main__':print(json.dumps(summary(),ensure_ascii=False,indent=2))
