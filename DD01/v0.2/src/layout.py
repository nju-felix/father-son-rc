"""DD01 v0.2 — fixed GD, projected area and tentative mass budget. mm, g."""
import math, json
from pathlib import Path
from shapely.geometry import Polygon, box, LineString
from shapely.affinity import translate
import numpy as np
HERE=Path(__file__).resolve().parent
OUT=HERE.parent
rows=[]
def part(name,g,x,source='估算',code=''):
    rows.append(dict(name=name,g=g,x=x,source=source,code=code))
def foam(name,profile,n=1,station=None):
    part(name,profile.area*n*163/450000,profile.centroid.x if station is None else station,'板重折算')
def poly(a):return Polygon(a)
outline=[(0,-30),(0,30),(280,330),(480,330),(480,-330),(280,-330)]
wing=poly(outline)
fin=[(280,0),(332,48),(480,48),(480,0)]
crest=[(395,0),(460,27),(475,0)]
wall=[(0,-2.5),(302,-2.5),(302,-6.5),(306,-6.5),(306,-2.5),(365,-2.5),(260,-47.5),(0,-47.5)]
# 5 mm bevel-cut lower fairing, outer-surface area. Endcaps meet the chines.
slope=math.hypot(23,32)
side=[(0,0),(36,slope),(236,slope),(260,0)]
front=[(-30,0),(-7,math.hypot(36,32)),(7,math.hypot(36,32)),(30,0)]
back=[(-30,0),(-7,40),(7,40),(30,0)]
hood=[(0,2.5),(0,26.5),(80,17.5),(113,2.5)]
# Cover rests on the cheek walls. Rear tip bevelled to the wing.
top=[(0,26.5),(0,31.5),(80,22.5),(124,2.5),(113,2.5),(80,17.5)]
gap=box(425,55,480,307).area-box(426.5,56,480,306).area
w=wing.difference(box(425,55,480,307)).difference(box(425,-307,480,-55))
for sign in [-1,1]:
    w=w.union(box(426.5,sign*56,480,sign*306))
foam('主翼与舵面',w)
foam('两侧翼尖',poly(fin),2)
foam('中央三角片',poly(crest))
foam('舱侧壁一对',poly(wall),2)
foam('腹盖斜面一对',poly(side),2)
foam('腹盖平脊',box(36,0,236,14))
foam('腹盖前收面',poly(front),station=36*44/111)
foam('腹盖后收面',poly(back),station=260-24*44/111)
foam('尾部斜底板',box(0,0,math.hypot(105,45),50),station=312.5)
foam('前端封片',box(0,0,50,29),station=2.5)
foam('电调罩侧板',poly(hood),2)
foam('电调罩顶面',box(0,0,math.hypot(80,9)+math.hypot(44,20),50),station=63)
# two cross webs in the V, bottom width 6, upper width 46; outside battery envelope
foam('腹盖隔片两件',poly([(-23,0),(23,0),(3,26),(-3,26)]),2,136)
foam('托板间隔条',box(0,0,10,42),3,141)
ng=len(rows)
part('电池 3S 2200',165.8,140,'实称','bat')
part('A2208 含架和螺钉',47,-20,'实称','motor')
part('6040 单桨',6.75,-43,'两支均分','prop')
part('30A V2 电调',38.1,41,'实称','esc')
part('iA6B 接收机',15,259,'实称')
part('两只 MG90S',34,325,'实称单重')
# nominal 9 g per sheet as in SU bill; revise with scale.
wood=[('前座',50,50,1,-1.5),('座侧片',50,15,2,25),('杆端搭片',24,16,2,296),('电池托板',100,32,1,141),('脊底耐磨条',100,8,2,136)]
for name,a,b,n,x in wood:part(name,a*b*n*9/5000,x,'木料估算')
diag=math.hypot(299-38,270-40)
for title,l,x in [('上、下横杆',620,304),('两侧斜杆',diag,168.5)]:part(title,2*l*math.pi*1.5**2*0.00155,x,'碳杆估算')
part('绑带、缓冲与限位',8,141)
part('舵角、钢丝与铰链',8,387)
part('舱盖固定和补强',8,132)
part('线束余量与桨夹等',14,115)
part('胶、纤维带及涂装',26,220)
part('自定义增量',0,430,'待填')
def balance(b=140,exclude=(),tail=0):
    parts=[(r['g'],b if r['code']=='bat' else r['x']) for r in rows if r['code'] not in exclude]
    parts.append((tail,430))
    m=sum(g for g,x in parts)
    return m,sum(g*x for g,x in parts)/m
if __name__=='__main__':
    print('foam',sum(r['g'] for r in rows[:ng]),'diagonal',diag)
    for b in (118,125,130,140,145,150,166):
        print(b,balance(b),balance(b,tail=10))
    print('without',balance(140,('motor','prop','esc')))

def clearance(pitch):
    # negative pitch => front contact at 36. Aft contact beyond zero.
    t=math.radians(pitch)
    x=36 if pitch<=0 else 236
    return (12.5+82.5-76.2)*math.cos(t)+(x+43)*math.sin(t)
def diagram():
    # exact plan outlines in a common 900 x 500 sheet (nominal, no cut templates)
    pieces={}
    def put(key,q,x,y,swap=False):
        if swap:q=poly([(b,a) for a,b in q.exterior.coords])
        u,v,*_=q.bounds
        pieces[key]=translate(q,x-u,y-v)
    put('W',wing,120,10,True)
    for j in range(2):
        put('S'+str(j+1),poly(wall),10+j*835,10,True)
        put('V'+str(j+1),poly(side),65+j*730,10,True)
        put('F'+str(j+1),poly(fin),127+j*460,10)
        put('H'+str(j+1),poly(hood),127+j*530,69)
        put('D'+str(j+1),poly([(-23,0),(23,0),(3,26),(-3,26)]),787+31*j,425,True)
    put('A',poly(front),126,103)
    put('B',poly(back),713,103)
    put('K',poly(crest),684,154)
    put('R',box(0,0,50,math.hypot(105,45)),10,379)
    put('C',box(0,0,50,130),786,280)
    put('P',box(0,0,14,200),76,282)
    put('N',box(0,0,29,50),852,426)
    for j in range(3):put('T'+str(j+1),box(0,0,10,42),98,j*54+286)
    return pieces
# Two nominal 100 x 50 mm sheets. Includes 1 mm between adjacent blanks.
wood_slots=[
    [('前座',0,0,50,50),('座侧片',51,0,15,50),('座侧片',67,0,15,50),
     ('杆端搭片',83,0,16,24),('杆端搭片',83,25,16,24)],
    [('电池托板',0,0,100,32),('脊底耐磨条',0,33,100,8),('脊底耐磨条',0,42,100,8)]]
def checks():
    cut=[]
    for sheet in wood_slots:
        taken=[]
        for name,x,y,a,b in sheet:
            part=box(x,y,x+a,y+b)
            assert box(0,0,100,50).covers(part)
            assert all(part.distance(other)>=1 for other in taken)
            taken.append(part)
            cut.append((name,min(a,b),max(a,b)))
    assert sorted(cut)==sorted((name,min(a,b),max(a,b)) for name,a,b,n,_ in wood for i in range(n))
    for k,p in diagram().items():
        assert box(6,6,894,494).covers(p),k
        for a,q in diagram().items():
            if a!=k:assert p.distance(q)>3.99,(k,a,p.distance(q))
    for b in range(118,167):
        assert b-53>=50+15 and b+53<=235-16
        assert b-53<115 and b+53>167
        assert min(b+53,191)-max(b-53,91)>=78
    assert 620+diag+4<1000
    assert wing.covers(LineString([(38,40),(299,270)]).buffer(1.5))
    assert wing.covers(LineString([(304,-310),(304,310)]).buffer(1.5))
    assert box(284,256,308,272).covers(LineString([(299,270),(304,270)]))
    assert 1.5>2.5*math.sin(math.radians(20))
    assert clearance(-10)>0 and clearance(-15)<0
    assert math.isclose(wing.area,232800)
    assert math.isclose(wing.area-w.area,2*gap)
    assert balance(118,tail=10)[1]<balance()[1]<balance(166)[1]
    assert balance(140,('prop','motor','esc'))[1]>194
    print('Checks passed. Four angles, pitch ° / static mm',[(a,round(clearance(a),1)) for a in [0,-5,-10,-15]])
    print('Mass breakdown',[(i['name'],round(i['g'],2)) for i in rows])
if __name__=='__main__':
    checks()
    (HERE/'plan.json').write_text(json.dumps(dict(rows=rows,wing=outline,fin=fin,crest=crest,wall=wall,hood=hood,top=top,
        parts={k:list(v.exterior.coords) for k,v in diagram().items()}),ensure_ascii=False,indent=1))
