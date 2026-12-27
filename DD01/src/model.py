import math,json
from shapely.geometry import Polygon,box,LineString
from shapely.affinity import translate,scale
from shapely.ops import unary_union
# mm coordinate origin at leading edge of 60mm chin, longitudinal positive aft
wing=Polygon([(0,-30),(0,30),(280,330),(480,330),(480,-330),(280,-330)])
fin=Polygon([(280,0),(340,65),(480,65),(480,0)])
wall=Polygon([(0,0),(0,42),(268,42),(372,0),(306,0),(306,4),(302,4),(302,0)])
lid=box(0,0,268,34)
keel=Polygon([(363,0),(428,38),(477,38),(477,0)])
pieces={'W':Polygon([(450+y,10+x) for x,y in wing.exterior.coords])}
for i,u in enumerate((10,846)):
 def nest(p,u,v):
  a,b,_,_=p.bounds
  return Polygon([(u+y-b,v+x-a) for x,y in p.exterior.coords])
 pieces['S'+str(i+1)]=nest(wall,u,10)
 pieces['C'+str(i+1)]=nest(lid,63 if i==0 else 801,10)
 pieces['F'+str(i+1)]=translate(fin,(120 if i==0 else 580)-280,15)
pieces['K']=translate(keel,120-363,102)
board=box(0,0,900,500)
for n,p in pieces.items():
 assert board.buffer(-9.99).covers(p),n
 for k,q in pieces.items():
  if n!=k:assert p.distance(q)>5,(n,k,p.distance(q))
for a,b,c,d in [(45,45,277,270),(304,0,304,310)]:
 assert wing.covers(LineString([(a,b),(c,d)]).buffer(1.5))
for i in [1,-1]:
 assert wing.covers(box(265,180*i-7,289,180*i+7))
 assert wing.covers(box(425,55*i,480,307*i))
assert wing.covers(box(0,-30,268,30))
assert 15+58<133-53<157+53<220 and 220+48<=268
area=wing.area/1e4
mac=2*(30*480**2+300*(480**2+480*200+200**2)/3)/wing.area
def foam(p,n=1):return p.area*n*163/450000
items=[('主翼含舵面',foam(wing),wing.centroid.x),('翼尖板一对',foam(fin,2),fin.centroid.x),('舱壁一对',foam(wall,2),wall.centroid.x),('折脊盖两片',foam(lid,2),134),('小背鳍',foam(keel),keel.centroid.x),('木座与加强件',15,18),('电池托垫及绑带',10,145),('桨叶单支折算',6.75,-43),('电机含支架螺钉',47,-20),('电调',38.1,44),('接收机',15,244),('3S 电池',165.8,145),('两只舵机',34,277),('拉杆和舵角',8,361),('横杆两条',13.6,304),('斜杆两条',7.1,161),('胶、胶带及涂装',24,242),('线束、桨夹和其余小件',15,180)]
mass=sum(v for n,v,x in items)
cg=sum(v*x for n,v,x in items)/mass
if __name__=='__main__':
 print('mass',mass,'cg',cg,'mac',mac,'area',area,'load',mass/area,'foam',sum(r[1] for r in items[:5]),'additional',mass-sum(r[1] for r in items[:5])-306.65)
 print(items)
if __name__=='__main__':
 with open('model.json','w') as f:json.dump(dict(mass=mass,cg=cg,fin=list(fin.exterior.coords)[:-1],wall=list(wall.exterior.coords)[:-1],keel=list(keel.exterior.coords)[:-1]),f)
